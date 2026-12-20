// Our cast as lit flat sprites in the 3D world. Each frame every character asks for a drawing (a key + a draw call);
// the pool keeps one canvas per distinct drawing, so soldiers marching in step share canvases (7 head shapes x 4
// outfits). Characters are yaw-only billboards shaded by cardShade() (scene tint, bright floor, side gradient toward
// the sun, painted crescent in the drawing); standing ones get a soft multiply contact blob. Effects are unlit cards.
// Cards, effects and blobs live on the NOINK layer so the world ink pass never outlines their quads.
import * as THREE from "three";
import {
  Pen, bodyFront, bodySide, fxBurst, fxStars, fxShadow, fxContact, fxPuff, pig, fxBang, fxFirework, fxSteam,
  Outfit, Expr, FrontOpts, SideOpts, PigOpts, US_SOLDIER, UK_MARINE, FARMER, OWNER, MAGISTRATE, GOVERNOR, ADMIRAL, KAISER, NEIGHBOR_A, NEIGHBOR_B,
} from "./toon";
import {
  FPS, D0, SHOTS, V3, smooth, clamp01, BEAT, FARM, FACE, LAND, FORT, JETTY, EASEL, YARD, CAMP_UK, CAMP_US, PARTY, HILL, GRAVE, KAISER_AT, groundY, shipX, SHIPS,
} from "./story";
import { NOINK } from "./ink";
import { cardShade, blobMaterial, CARD_K } from "./cardshade";

// ---------------- canvas pool ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
const makeEntry = (w: number, h: number): Entry => {
  const cv = document.createElement("canvas");
  cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, tex, w, h };
};
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: Req = { key: `${w}x${h}|${key}`, w, h, k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = i >= 0 ? this.free.splice(i, 1)[0] : makeEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g));
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

// ---------------- sprite meshes ----------------
const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
export const SU = 0.00216; // metres per design unit: 1000 units = 2.16 m
export const SU_SWING = 2.3 / 1830; // swing canvas: rope of 1830 units = 2.3 m
const BODY = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();
const CARD = new THREE.PlaneGeometry(1, 1);
/** world roots that hold actors (to find the scene's sun when world.ts does not pass it) */
const ROOTS = new Set<THREE.Object3D>();

/** lit flat character: cardShade() material, receives shadows (dims to the bright floor only), casts its silhouette
 *  when world.ts says so (golden). Drawn after the contact blobs (renderOrder 1). */
export class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; dmat: THREE.MeshDepthMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D, geo: THREE.BufferGeometry = BODY) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.mat.alphaToCoverage = false; // A2C + MSAA left 1 px sky-depth seams on blurred far cards (POST)
    this.dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.customDepthMaterial = this.dmat;
    // rim width is in output pixels: tell the card shader the render height (1920 = 1080 x 1920 frame)
    this.mesh.onBeforeRender = (r) => { const rt = r.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : r.domElement.height) / 1920; };
    this.mesh.castShadow = false; this.mesh.receiveShadow = true; this.mesh.visible = false;
    this.mesh.rotation.order = "YXZ"; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
    ROOTS.add(parent);
  }
  bind() { const t = this.r?.tex; if (t) { this.mat.map = t; this.dmat.map = t; } }
}
/** unlit effect card: hard cut-out (ink drawings), soft see-through (dust, mist) or a multiply ground blob */
export class Fx {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; blob: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mat.alphaToCoverage = false; // A2C + MSAA left 1 px sky-depth seams on blurred far cards (POST)
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blank);
    this.mesh = new THREE.Mesh(CARD, this.mat);
    this.mesh.visible = false; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  use(soft: boolean) { this.mesh.material = soft ? this.soft : this.mat; }
  bind() {
    const t = this.r?.tex;
    if (!t) return;
    if (this.r!.key.includes("|blob|")) {
      // no mipmaps: at grazing views the mip chain averages the blob with its white surround and it fades out
      if (t.generateMipmaps) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; }
      this.blob.map = t; this.mesh.material = this.blob; this.mesh.renderOrder = 0.5;
    }
    else { this.mat.map = t; this.soft.map = t; this.mesh.renderOrder = 0; }
  }
}

// ---------------- placements ----------------
export type Place = {
  key: string; draw: (p: Pen) => void; x: number; y: number; z: number;
  scale?: number; mirror?: boolean; yaw?: number; geo?: "body" | "swing"; roll?: number; size?: [number, number, number];
};
export type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; rot?: number; soft?: boolean };
/** sun = world direction TOWARD the sun (optional: when absent the scene's shadow-casting light is used) */
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; sun?: THREE.Vector3 };

const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const BLUE = [0, 1, 2, 3].map((v) => US_SOLDIER(v));
const RED = [0, 1, 2, 3].map((v) => UK_MARINE(v));
const vOf = (i: number) => (i * 7 + (i >> 2)) % 4;
/** head-shape seed: 7 shapes, so marching soldiers in step still share canvases */
const seedOf = (i: number) => ((i * 5 + 3) % 7) + 1;
/** drawing resolution by distance: [canvas w, h, scale from the 600 x 1000 design]; sized for the 1440 x 2560 final */
const tier = (d: number): [number, number, number] =>
  d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : d < 16 ? [480, 800, 0.8] : [240, 400, 0.4];

// ---------------- light ----------------
const SUN = new THREE.Vector3(0.5, 0.75, -0.4).normalize();
const tmp = new THREE.Vector3();
let LNAME: "day" | "golden" = "day";
const sunOf = (root: THREE.Object3D) => {
  let s: THREE.DirectionalLight | null = null;
  root.traverse((o) => { if (!s && o instanceof THREE.DirectionalLight && o.castShadow) s = o; });
  return s as THREE.DirectionalLight | null;
};
/** the sun of the world that is calling: the attached root whose sun target sits on this camera's view axis */
const findSun = (cam: CamInfo, out: THREE.Vector3) => {
  if (cam.sun) return out.copy(cam.sun).normalize();
  let best: THREE.DirectionalLight | null = null, err = Infinity;
  for (const r of ROOTS) {
    if (!r.parent) continue;
    const s = sunOf(r);
    if (!s) continue;
    const d = tmp.copy(s.target.position).sub(cam.pos), e = Math.abs(d.dot(cam.right)) / (d.length() || 1);
    if (e < err) { err = e; best = s; }
  }
  return best ? out.copy(best.position).sub(best.target.position).normalize() : out;
};
/** canvas angle the sun comes FROM on an upright card facing the camera, in 45-degree steps (small texture cache) */
const light2D = (cam: CamInfo, mirror: boolean) => {
  const sx = SUN.dot(cam.right) * (mirror ? -1 : 1), sy = -SUN.y;
  return Math.round(Math.atan2(sy, sx) / (Math.PI / 4)) * (Math.PI / 4);
};

/** front / side view and mirroring for someone at (x, z) walking along (dx, dz); fs = foreshortening of the walk */
const viewOf = (cam: CamInfo, x: number, z: number, dx: number, dz: number) => {
  const tx = cam.pos.x - x, tz = cam.pos.z - z, tl = Math.hypot(tx, tz) || 1;
  const c = (tx * dx + tz * dz) / tl;
  return { side: c < 0.57, mirror: dx * cam.right.x + dz * cam.right.z < 0, fs: Math.round(Math.sqrt(Math.max(0, 1 - c * c)) * 20) / 20 };
};

// ---------------- life: blinks and reaction timing ----------------
/** reference expression and action changes land 0-3 f before the word onset */
const LEAD = 2 / FPS;
/** eyelid 0 open .. 1 shut. Reference: gaps 0.5-2.3 s, 4-frame blink half / shut / shut / half, plus a blink across
 *  every expression swap (the shut frames hide the swap) */
const LID = [0.5, 1, 1, 0.5];
const SWAPS: Record<number, number[]> = { 1: [BEAT.bang1], 4: [BEAT.catches, BEAT.bang2], 5: [BEAT.hundred], 10: [BEAT.refuses], 12: [], 16: [BEAT.gave] };
const lidAt = (t: number, i: number, swaps: number[] = []) => {
  const f = Math.round(t * FPS);
  for (const ts of swaps) { const k = f - Math.round((ts - LEAD) * FPS) + 1; if (k >= 0 && k < 4) return LID[k]; }
  let s = Math.round(-60 * hh(i, 9));
  for (let n = 0; s <= f && n < 400; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID[k];
    s += Math.round(15 + 54 * hh(i * 31 + n, 13)); // next blink 0.5-2.3 s later
  }
  return 0;
};
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));

type Who = { i: number; o: Outfit; okey: string };
/** one character drawing in the 600 x 1000 design space, sized by distance, lit from the scene's sun */
const person = (cam: CamInfo, who: Who, x: number, y: number, z: number, view: { side: boolean; mirror: boolean }, fo: FrontOpts, so: SideOpts, scale = 1): Place & { tierKey: string } => {
  const d = cam.pos.distanceTo(tmp.set(x, y + 1.2, z)) / scale;
  const [w, h, k] = tier(d);
  const mirror = view.side && view.mirror, light = light2D(cam, mirror), seed = seedOf(who.i);
  const f2: FrontOpts = { ...fo, light, seed }, s2: SideOpts = { ...so, light, seed };
  const key = view.side ? `S|${who.okey}|${fkey(s2)}` : `F|${who.okey}|${fkey(f2)}`;
  return {
    key, x, y, z, scale, mirror, tierKey: `${w}`,
    draw: (p) => (view.side ? bodySide(p, who.o, s2) : bodyFront(p, who.o, f2)),
    size: [w, h, k],
  };
};

/** ground shadow under a standing / sitting card (review rounds 2-4), multiply, blue-violet: a TIGHT contact pool right under
 *  the feet (~.5 on screen at the core) so nobody floats, plus by day (cards cast no real shadow) a lighter soft tail
 *  stretched AWAY from the sun, length ~1.6 m / tan(sun elevation), capped. Golden: world.ts casts real card shadows. */
const CONTACT: Record<"day" | "golden", [number, number, number]> = { day: [0.2, 0.21, 0.33], golden: [0.24, 0.2, 0.33] };
const TAIL: [number, number, number] = [0.42, 0.44, 0.62];
const toSrgb = (v: number) => { const c = clamp01(v); return c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055; };
const hexOf = (c: [number, number, number], k: number) => "#" + c.map((v) => Math.round(255 * toSrgb(1 - (1 - v) * k)).toString(16).padStart(2, "0")).join("");
const blob = (out: Stage, x: number, y: number, z: number, sc = 1, k = 1) => {
  const hl = Math.hypot(SUN.x, SUN.z) || 1, ox = -SUN.x / hl, oz = -SUN.z / hl, rot = Math.atan2(-ox, -oz);
  if (LNAME === "day") {
    const el = Math.asin(Math.min(0.99, Math.max(0.1, SUN.y)));
    const len = Math.min(2.4, Math.max(0.5, 1.6 / Math.tan(el))) * sc, h = len + 0.55 * sc, c = 0.3 * h; // feet at v = .2 of the card
    const tc = hexOf(TAIL, k);
    out.fx.push({ key: `blob|shadow|${tc}`, cw: 128, ch: 256, draw: (p) => fxShadow(p, tc), x: x + ox * c, y: y + 0.018, z: z + oz * c,
      w: 0.72 * sc, h, flat: true, rot });
  }
  const cc = hexOf(CONTACT[LNAME], k);
  out.fx.push({ key: `blob|contact|${cc}`, cw: 128, ch: 128, draw: (p) => fxContact(p, cc), x: x + ox * 0.03 * sc, y: y + 0.022, z: z + oz * 0.03 * sc,
    w: 0.52 * sc, h: 0.4 * sc, flat: true, rot });
};

// ---------------- Pig War staging ----------------
export type Stage = { places: Place[]; fx: FxPlace[] };
const LP = LEAD;
type Look = { side?: boolean; mirror?: boolean };
/** one standing character on the island ground (or at y), front view unless told otherwise, with its contact shadow */
const put = (out: Stage, cam: CamInfo, i: number, o: Outfit, okey: string, x: number, z: number, fo: FrontOpts, opts: { y?: number; view?: Look; so?: SideOpts; scale?: number; noBlob?: boolean } = {}) => {
  const y = opts.y ?? groundY(x, z), v = { side: false, mirror: false, ...opts.view };
  const pl = person(cam, { i, o, okey }, x, y, z, v, { blink: lidAt(fo.light ?? 0, i), ...fo }, opts.so ?? {}, opts.scale ?? 1);
  if (v.mirror && !v.side) pl.mirror = true;
  out.places.push(pl);
  if (!opts.noBlob && fo.mode !== "sit") blob(out, x, y, z, opts.scale ?? 1);
  return pl;
};
/** the pig as a lit card (side view facing screen-right unless mirrored) */
const pigAt = (out: Stage, cam: CamInfo, x: number, y: number, z: number, po: PigOpts, mirror = false, scale = 1, shadow = true) => {
  const d = cam.pos.distanceTo(tmp.set(x, y + 0.5, z)) / scale, [w, h, k] = tier(d * 0.7);
  const light = light2D(cam, mirror), p2 = { ...po, light };
  out.places.push({ key: `PIG|${fkey(p2)}`, x, y, z, scale, mirror, draw: (p) => pig(p, p2), size: [w, h, k] });
  if (shadow) blob(out, x, y, z, 1.6 * scale);
};
const bang = (out: Stage, t: number, t0: number, at: V3, size = 1.2) => {
  const u = (t - t0) / 0.7;
  if (u < 0 || u >= 1) return;
  out.fx.push({ key: `bang${q(u, 30)}`, cw: 500, ch: 500, draw: (p) => fxBang(p, q(u, 30)), x: at[0], y: at[1], z: at[2], w: size, h: size, soft: true });
};
const T2 = (t: number, a: number) => t >= a - LP;

// the stand-off lines (hook, luckily, unluckily): 6 marines left, 6 soldiers right, front pair nose to nose
const standoff = (out: Stage, cam: CamInfo, t: number, mode: "glare" | "stiff" | "sit") => {
  for (let i = 0; i < 12; i++) {
    const red = i < 6, k = i % 6, row = k >> 1, col = k & 1;
    const x = red ? FACE.red + row * 0.8 + col * 0.35 : FACE.blue - row * 0.8 - col * 0.35, z = FACE.z + col * 1.1 + row * 0.6;
    const v = k % 4, o = red ? RED[v] : BLUE[v];
    const expr: Expr = mode === "sit" ? (["dazed", "neutral", "smile_closed", "nervous"] as Expr[])[i % 4] : mode === "stiff" ? (k === 0 ? "nervous" : "stern") : "stern";
    const fo: FrontOpts = { mode: mode === "sit" ? "sit" : "stand", expr, facing: red ? 1 : -1, look: red ? 1 : -1, light: t };
    put(out, cam, i, o, (red ? "r" : "b") + v, x, z, fo);
  }
};

const farmer = (out: Stage, cam: CamInfo, t: number, fo: FrontOpts) => put(out, cam, 1, FARMER, "farmer", FARM.farmer[0], FARM.farmer[1], { mode: "stand", light: t, ...fo });

// the 64 landing soldiers: 4 files x 16 rows walking up the beach toward the island (+z)
const landing = (out: Stage, cam: CamInfo, t: number) => {
  const front = 9.5 + 1.35 * (t - BEAT.landing), ph = ((t * 1.0) % 1 + 1) % 1;
  for (let i = 0; i < 64; i++) {
    const row = i >> 2, file = i & 3, z = front - row * 1.35 + (hh(i, 2) - 0.5) * 0.1;
    if (z < LAND.boatZ + 1.6) continue;
    const x = LAND.x - 2.1 + file * 1.4 + (hh(i) - 0.5) * 0.1, v = vOf(i);
    const view = viewOf(cam, x, z, 0, 1);
    const expr: Expr = T2(t, BEAT.sixtyfour) && i % 3 === 0 ? "grin" : "stern";
    put(out, cam, i + 10, BLUE[v], "b" + v, x, z, { mode: "march", phase: ph, expr, lift: 55, light: t }, { view, so: { mode: "march", phase: ph, expr, stride: view.fs, stomp: 1 } });
  }
};

// the redoubt: more and more soldiers dig in (shot 8)
const redoubt = (out: Stage, cam: CamInfo, t: number) => {
  const n = Math.round(Math.min(52, 10 + 42 * smooth((t - BEAT.more) / (BEAT.cannons - BEAT.more - 0.6))));
  for (let i = 0; i < n; i++) {
    const a = hh(i, 3) * Math.PI * 2, r = 9.8 + hh(i, 4) * 6, x = FORT.x + Math.cos(a) * r, z = FORT.z + Math.sin(a) * r * 0.85;
    if (Math.abs(a - 1.2) < 0.25) continue;
    const dig = i % 3 !== 2, v = vOf(i), k = q(0.5 + 0.5 * Math.sin(t * 5 + i), 12);
    put(out, cam, 100 + i, BLUE[v], "b" + v, x, z, dig ? { mode: "stand", pose: "dig", k, expr: i % 4 ? "stern" : "grin", light: t } : { mode: "stand", expr: "stern", light: t },
      { view: { mirror: i % 2 === 0 } });
    if (dig && k > 0.9) out.fx.push({ key: `puff${q((t * 3 + i) % 1, 10)}`, cw: 300, ch: 300, draw: (p) => fxPuff(p, q((t * 3 + i) % 1, 10)), x: x - 0.4, y: D0 + 0.2, z, w: 0.6, h: 0.6, soft: true });
  }
  // a gunner by the middle cannon for the close-up
  if (t < BEAT.cannons - LP) put(out, cam, 99, BLUE[1], "b1", FORT.x + 2.0, FORT.z - 2.6, { mode: "stand", expr: "stern", facing: -1, light: t });
};

const fireworks = (out: Stage, t: number) => {
  const cols = ["#ff6a5a", "#ffd75a", "#7ab8ff", "#f4f1ea", "#ff9ad5"];
  for (let k = 0; k < 9; k++) {
    const t0 = BEAT.visiting - 0.3 + k * 0.32, u = (t - t0) / 1.3;
    if (u < 0 || u >= 1) continue;
    const c = cols[k % 5], x = PARTY.x + (hh(k, 1) - 0.5) * 7, y = D0 + 5.6 + hh(k, 2) * 2.6, z = PARTY.z + 9 + hh(k, 3) * 3;
    out.fx.push({ key: `fw${c}${q(u, 30)}`, cw: 500, ch: 500, draw: (p) => fxFirework(p, q(u, 30), c), x, y, z, w: 3.6, h: 3.6 });
  }
};

/** everything with a face in shot `id` at time t */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  const G = D0;
  switch (id) {
    case 1: {
      if (t < BEAT.because) { standoff(out, cam, t, "glare"); break; }
      const shot = T2(t, BEAT.bang1);
      farmer(out, cam, t, { pose: "aim", expr: shot ? "shock" : "stern", facing: 1 });
      pigAt(out, cam, FARM.pig[0], G, FARM.pig[1], { expr: shot ? "dead" : "munch", phase: t }, true);
      bang(out, t, BEAT.bang1, [FARM.farmer[0] - 0.68, G + 1.25, FARM.farmer[1] - 0.15], 0.9);
      break;
    }
    case 3: {
      put(out, cam, 20, RED[0], "r0", HILL.x - 0.75, HILL.z - 0.8, { mode: "stand", pose: "point", expr: "stern", facing: 1, light: t });
      put(out, cam, 21, BLUE[2], "b2", HILL.x + 0.75, HILL.z - 0.8, { mode: "stand", pose: "point", expr: "stern", facing: 1, light: t }, { view: { mirror: true } });
      break;
    }
    case 4: {
      const aim = T2(t, BEAT.so), shot = T2(t, BEAT.bang2);
      farmer(out, cam, t, aim ? { pose: "aim", expr: shot ? "shock" : "stern", facing: 1 } : { expr: T2(t, BEAT.catches) ? "shock" : "neutral", facing: 1, look: 1 });
      pigAt(out, cam, FARM.pig[0], G, FARM.pig[1], { expr: shot ? "dead" : "munch", phase: t }, true);
      bang(out, t, BEAT.bang2, [FARM.farmer[0] - 0.68, G + 1.25, FARM.farmer[1] - 0.15], 0.9);
      break;
    }
    case 5: {
      farmer(out, cam, t, { pose: "offer", expr: "smile", facing: 1 });
      const dem = T2(t, BEAT.hundred);
      put(out, cam, 2, OWNER, "owner", FARM.owner[0], FARM.owner[1], dem ? { mode: "stand", pose: "demand", expr: "grin", facing: -1, light: t } : { mode: "stand", expr: "stern", facing: -1, light: t });
      pigAt(out, cam, FARM.deadPig[0], G, FARM.deadPig[1], { expr: "dead" }, true);
      break;
    }
    case 6: {
      if (t < BEAT.landing) {
        farmer(out, cam, t, { expr: "nervous", facing: 1 });
        put(out, cam, 3, MAGISTRATE, "mag", FARM.owner[0], FARM.owner[1], { mode: "stand", pose: "point", k: q((t * 2.2) % 1, 12), expr: "stern", facing: -1, light: t }, { view: { mirror: true } });
        pigAt(out, cam, FARM.deadPig[0], G, FARM.deadPig[1], { expr: "dead" }, true);
      } else landing(out, cam, t);
      break;
    }
    case 7: {
      for (let i = 0; i < 3; i++) if (t >= BEAT.warships - 0.02 && t < BEAT.warships + 0.9) {
        const [x, z] = [shipX(i, t), SHIPS[i][1]];
        bang(out, t, BEAT.warships + i * 0.12, [x + 4, 4.0, z + 4.2], 7);
      }
      break;
    }
    case 8: redoubt(out, cam, t); break;
    case 9: case 10: {
      const [gx, gz] = JETTY.gov, [ax, az] = JETTY.adm, y = JETTY.deck;
      const refused = id === 10;
      put(out, cam, 4, GOVERNOR, "gov", gx, gz, refused ? { mode: "stand", expr: T2(t, BEAT.squabble) ? "shock" : "stern", facing: 1, light: t } : { mode: "stand", pose: "fist", k: q((t * 1.6) % 1, 16), expr: "stern", facing: 1, light: t }, { y });
      const shake = refused && T2(t, BEAT.refuses) ? 6 * Math.sin((t - BEAT.refuses) * 9) * Math.max(0, 1 - (t - BEAT.refuses) / 1.4) : 0;
      put(out, cam, 5, ADMIRAL, "adm", ax, az, refused ? { mode: "stand", pose: "cross", expr: "stern", facing: -1, headTilt: q(shake, 4), light: t } : { mode: "stand", expr: "neutral", facing: -1, light: t }, { y });
      if (!refused) { const u = ((t - 29.0) % 0.9) / 0.9; out.fx.push({ key: `steam${q(u, 20)}`, cw: 500, ch: 400, draw: (p) => fxSteam(p, q(u, 20)), x: gx, y: y + 2.55, z: gz, w: 0.9, h: 0.72, soft: true }); }
      break;
    }
    case 11: standoff(out, cam, t, "stiff"); break;
    case 12: standoff(out, cam, t, "sit"); break;
    case 14: {
      const Y = YARD;
      put(out, cam, 30, NEIGHBOR_A, "na", Y.x + 1.0, Y.z - 3.0, { mode: "stand", pose: "point", k: q((t * 1.5) % 1, 12), expr: "stern", facing: 1, light: t });
      put(out, cam, 31, NEIGHBOR_B, "nb", Y.x - 1.0, Y.z + 4.1, { mode: "stand", pose: "point", k: q((t * 1.5 + 0.5) % 1, 12), expr: "stern", facing: 1, light: t }, { view: { mirror: true } });
      pigAt(out, cam, Y.x, G, Y.z, { expr: T2(t, BEAT.pigBetween) ? "smug" : "happy", blink: lidAt(t, 33) }, false);
      break;
    }
    case 15: {
      if (t < BEAT.visiting - LP) {
        for (let i = 0; i < 16; i++) { // tiny figures in the camps for the aerial
          const uk = i < 8, c = uk ? CAMP_UK : CAMP_US, x = c.x + (hh(i, 5) - 0.5) * 22, z = c.z - 8 + hh(i, 6) * 2;
          put(out, cam, 200 + i, uk ? RED[i % 4] : BLUE[i % 4], (uk ? "r" : "b") + (i % 4), x, z, { mode: "stand", expr: "smile", light: t });
        }
        break;
      }
      for (let i = 0; i < 8; i++) {
        const red = i % 2 === 0, back = i >= 4, x = PARTY.x - 1.3 + (i % 4) * 0.85 + (back ? 0.42 : 0) + (hh(i) - 0.5) * 0.15, z = PARTY.z + (back ? 1.5 : 0) + hh(i, 2) * 0.3, v = vOf(i);
        const pose = i % 3 === 1 ? "cheer" : "toast", hop = Math.max(0, Math.sin(t * 7 + i * 1.3)) * 0.12;
        put(out, cam, 300 + i, red ? RED[v] : BLUE[v], (red ? "r" : "b") + v, x, z, { mode: "stand", pose, k: q((t * 1.4 + i * 0.3) % 1, 12), expr: i % 2 ? "laugh" : "grin", facing: i % 4 < 2 ? -1 : 1, light: t }, { y: G + hop });
      }
      fireworks(out, t);
      break;
    }
    case 16: {
      const gave = T2(t, BEAT.gave);
      put(out, cam, 40, KAISER, "kaiser", KAISER_AT[0], KAISER_AT[1], { mode: "stand", pose: T2(t, BEAT.pick) ? "point" : "cross", k: 0.25, expr: gave ? "smile_closed" : "stern", facing: 1, light: t });
      break;
    }
    case 17: {
      const u = smooth((t - 63.75) / 2.1), y = G + 0.35 + 2.0 * u + 0.06 * Math.sin(t * 3);
      pigAt(out, cam, GRAVE.x, y, GRAVE.z + 0.1, { expr: "angel", blink: lidAt(t, 34) }, false, 0.9, false);
      const k = (t * 0.8) % 1;
      out.fx.push({ key: `stars${q(k, 30)}`, cw: 420, ch: 210, draw: (p) => fxStars(p, q(k, 30)), x: GRAVE.x, y: y + 1.45, z: GRAVE.z, w: 0.8, h: 0.4 });
      break;
    }
  }
  return out;
};
export { FPS };
