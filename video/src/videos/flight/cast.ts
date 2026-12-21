// Our cast as lit flat sprites in the 3D world. Each frame every character asks for a drawing (a key + a draw call);
// the pool keeps one canvas per distinct drawing, so soldiers marching in step share canvases (7 head shapes x 4
// outfits). Characters are yaw-only billboards shaded by cardShade() (scene tint, bright floor, side gradient toward
// the sun, painted crescent in the drawing); standing ones get a soft multiply contact blob. Effects are unlit cards.
// Cards, effects and blobs live on the NOINK layer so the world ink pass never outlines their quads.
import * as THREE from "three";
import {
  Pen, bodyFront, bodySide, fxBurst, fxShadow, fxContact, fxPuff, fxStatic, fxFire, fxShout, fxCrab, fxCall, fxField, fxStars,
  Outfit, Expr, FrontOpts, SideOpts, CAPTAIN, COPILOT, SALESMAN, FISHERMAN, STRANGER, OPERATOR, SAILOR, NEWSBOY, WIFE, SISTER, MUM, YELLER, KIDO, civilian,
} from "./toon";
import {
  FPS, D0, SHOTS, V3, smooth, clamp01, groundY, PART, w, CK, CB, TR, GL, FLY, SEARCH, TERMINAL, STREET, FIRE, PILE, BEACH, PARK, FAM, door as DOOR, cop as COP,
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
const vOf = (i: number) => (i * 7 + (i >> 2)) % 4;
/** head-shape seed: 7 shapes, so marching soldiers in step still share canvases */
const seedOf = (i: number) => ((i * 5 + 3) % 7) + 1;
/** drawing resolution by distance: [canvas w, h, scale from the 600 x 1000 design]; sized for the 1440 x 2560 final */
const tier = (d: number): [number, number, number] =>
  d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : d < 16 ? [480, 800, 0.8] : [240, 400, 0.4];

// ---------------- light ----------------
const SUN = new THREE.Vector3(0.5, 0.75, -0.4).normalize();
const tmp = new THREE.Vector3();
let LNAME = "day";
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
const CONTACT: Record<string, [number, number, number]> = { day: [0.2, 0.21, 0.33], golden: [0.24, 0.2, 0.33], night: [0.32, 0.34, 0.48], fog: [0.42, 0.43, 0.5], lamp: [0.3, 0.27, 0.34] };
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

// ---------------- Flight staging ----------------
export type Glow = { x: number; y: number; z: number; r: number; col: [number, number, number] };
export type Stage = { places: Place[]; fx: FxPlace[]; glows: Glow[] };
const LP = LEAD;
type Look = { side?: boolean; mirror?: boolean };
/** one character, front view unless told otherwise, with its contact shadow (y defaults to the ground) */
const put = (out: Stage, cam: CamInfo, i: number, o: Outfit, okey: string, x: number, z: number, fo: FrontOpts, opts: { y?: number; view?: Look; so?: SideOpts; scale?: number; noBlob?: boolean; t?: number } = {}) => {
  const y = opts.y ?? groundY(x, z), v = { side: false, mirror: false, ...opts.view };
  const pl = person(cam, { i, o, okey }, x, y, z, v, { blink: lidAt(opts.t ?? 0, i), ...fo }, opts.so ?? {}, opts.scale ?? 1);
  if (v.mirror && !v.side) pl.mirror = true;
  out.places.push(pl);
  if (!opts.noBlob && fo.mode !== "sit") blob(out, x, y, z, opts.scale ?? 1);
  return pl;
};
const T2 = (t: number, a: number) => t >= a - LP;
const after = (t: number, i: number) => T2(t, w(i));
const ph = (t: number, rate = 1) => ((t * rate) % 1 + 1) % 1;

/** fog / mist puff drawn in the night-fog colour (soft card) */
const fxMist = (p: Pen, col: string, seed: number) => {
  const g = p.g;
  for (let k = 0; k < 7; k++) {
    const a = seed * 3.1 + k * 0.9, x = 250 + Math.cos(a) * 120 * ((k % 3) / 3 + 0.3), y = 250 + Math.sin(a * 1.3) * 60, r = 90 + (k % 4) * 25;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, col + "cc"); gr.addColorStop(1, col + "00");
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 6.3); g.fill();
  }
};
/** a candle in a jar on the ground */
const fxJar = (p: Pen, t: number) => {
  p.poly([[200, 300], [300, 300], [310, 480], [190, 480]], "#cfe0e8", 6);
  p.poly([[225, 330], [275, 330], [275, 470], [225, 470]], "#f4ecd8", 4);
  const fl = 1 + 0.15 * Math.sin(t * 40);
  p.ell(250, 300 - 40 * fl, 22, 42 * fl, "#ffb347", 0); p.ell(250, 305 - 30 * fl, 11, 22 * fl, "#fff4c0", 0);
};
/** a big compass for the explainer: needle angle a (rad, 0 = up) */
const fxCompass = (p: Pen, a: number) => {
  p.ell(250, 250, 220, 220, "#c9a24a", 12); p.ell(250, 250, 185, 185, "#f4f1ea", 8);
  for (let k = 0; k < 12; k++) { const b = (k / 12) * 6.28; p.stroke([[250 + Math.sin(b) * 150, 250 - Math.cos(b) * 150], [250 + Math.sin(b) * 175, 250 - Math.cos(b) * 175]], k % 3 ? 5 : 10); }
  const L = 150, s = Math.sin(a), c = Math.cos(a), n = (k: number): [number, number] => [250 + s * k, 250 - c * k], q = (k: number): [number, number] => [250 + c * k, 250 + s * k];
  p.poly([n(L), q(22), q(-22)], "#d23a32", 6); p.poly([n(-L), q(22), q(-22)], "#f4f1ea", 6); p.dot(250, 250, 16);
};
const fxSpring = (p: Pen, t: number) => { const s: [number, number][] = []; for (let j = 0; j <= 24; j++) s.push([250 + 40 * Math.cos(j * 1.3), 420 - j * 14 * (0.5 + 0.5 * t)]); p.stroke(s, 10, "#c9ccd2"); fxBurst(p, Math.min(1, t * 2), "#fff3b0", 8, 30, 180); };

const candleGlow = (out: Stage, x: number, y: number, z: number, r = 0.32) => out.glows.push({ x, y, z: z - 0.06, r, col: [1.6, 0.95, 0.35] });
/** the families holding candles at the runway edge (n people around FAM) */
const families = (out: Stage, cam: CamInfo, t: number, n: number, expr: Expr, skip: number[] = []) => {
  const G = D0;
  for (let i = 0; i < n; i++) {
    if (skip.includes(i)) continue;
    const x = FAM.x - 4.2 + (i % 6) * 1.5 + (hh(i, 3) - 0.5) * 0.4, z = FAM.z + (i >= 6 ? 1.6 : 0.5) + hh(i, 4) * 0.4;
    const o = civilian(i + 3);
    put(out, cam, 50 + i, o, "fam" + i, x, z, { mode: "stand", item: "candle", k: t + i, expr: i % 3 === 0 ? "pained" : expr, facing: 0, look: 0 }, { t });
    candleGlow(out, x + (i % 2 ? 0.02 : -0.02), G + 1.32, z - 0.08);
  }
};
/** jar candles along the south runway edge, near the parking spot */
const jars = (out: Stage, t: number) => {
  for (let k = 0; k < 26; k++) {
    const x = PARK.x - 40 + k * 3.2, z = -17.6;
    out.fx.push({ key: `jar${q(ph(t, 0.8 + (k % 3) * 0.1), 12)}`, cw: 200, ch: 200, draw: (p) => fxJar(p, ph(t, 0.8 + (k % 3) * 0.1)), x, y: D0 + 0.14, z, w: 0.28, h: 0.28 });
    out.glows.push({ x, y: D0 + 0.26, z, r: 0.7, col: [2.2, 1.3, 0.45] });
  }
};
/** fog streaming past the plane in flight (FLY), night-fog colour */
const fogStream = (out: Stage, t: number, n = 26, speed = 32) => {
  for (let k = 0; k < n; k++) {
    const x = FLY.x + 40 - ((t * speed + k * 7 + hh(k, 1) * 40) % 80), y = FLY.y - 3 + hh(k, 2) * 7, z = FLY.z + 2 + hh(k, 3) * 12;
    const s = 3 + hh(k, 4) * 4;
    out.fx.push({ key: `mist${k % 5}`, cw: 500, ch: 500, draw: (p) => fxMist(p, "#9aa8c8", k % 5), x, y, z, w: s, h: s * 0.7, soft: true });
  }
};
/** the passengers stepping down the airstairs and walking away toward the families (part 1 end) */
const disembark = (out: Stage, cam: CamInfo, t: number, t0: number, n: number, gap = 0.55) => {
  const G = D0, dx = DOOR[0];
  for (let i = 0; i < n; i++) {
    const u = t - t0 - i * gap;
    if (u < 0) continue;
    const s = u * 1.3; // metres along the path
    let y: number, z: number;
    if (s < 3.4) { z = -1.5 - s; y = G + 1.39 - (s / 3.4) * 1.3; } else { z = -4.9 - (s - 3.4); y = G; }
    if (z < -16) continue;
    const x = dx + (i % 2 ? 0.25 : -0.2) * Math.min(1, Math.max(0, (s - 3.4) / 2));
    put(out, cam, 80 + i, civilian(i * 2 + 1), "pas" + i, x, z, { mode: "stroll", phase: ph(u, 1.6), expr: i % 3 ? "relief" : "smile", lift: 40 }, { y, t, noBlob: s < 3.4 });
  }
};

/** everything with a face in shot `id` at time t */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [], glows: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  const G = D0;
  if (PART === 1) switch (id) {
    case 3: {
      put(out, cam, 1, CAPTAIN, "capt", CK.x + 0.15, CK.z - 0.55, { mode: "sit", expr: after(t, 29) ? "smile_closed" : "smile", facing: 1, look: 1 }, { y: 0.39, t, noBlob: true, scale: 0.78 });
      put(out, cam, 2, COPILOT, "cop", CK.x + 0.15, CK.z + 0.55, { mode: "sit", expr: "neutral", facing: -1 }, { y: 0.39, t, noBlob: true, scale: 0.78 });
      break;
    }
    case 4: if (t < w(43) - LP) fogStream(out, t); break;
    case 5: case 6: {
      const sx = CB.x + 4.72, sz = CB.z - 0.5;
      let item: FrontOpts["item"] = "suitcase";
      if (id === 6) item = t < w(68) - LP ? "suitcase" : t < w(73) ? "suitcase_down" : undefined;
      put(out, cam, 3, SALESMAN, "sales", sx, sz, { mode: "sit", item, expr: id === 6 && !item ? "smile_closed" : "nervous", facing: 1, look: id === 6 ? 0 : -1 }, { y: 0.36, t, noBlob: true, scale: 0.78 });
      for (let r = 0; r < 6; r++) for (const zz of [-1.0, -0.5, 0.5, 1.0]) {
        const k = r * 4 + (zz + 1) * 2;
        if ((r === 0 && zz === -0.5) || hh(k, 8) < 0.3) continue;
        put(out, cam, 10 + k, civilian(k), "cab" + k, CB.x + 4.72 - r * 0.95, CB.z + zz, { mode: "sit", expr: (["neutral", "smile_closed", "dazed", "neutral"] as Expr[])[k % 4] }, { y: 0.36, t, noBlob: true, scale: 0.78 });
      }
      break;
    }
    case 8: {
      put(out, cam, 1, CAPTAIN, "capt", CK.x + 0.2, CK.z - 0.55, { mode: "sit", item: "tap", k: ph(t, 2.5), expr: after(t, 92) ? "nervous" : "stern", facing: 1 }, { y: 0.39, t, noBlob: true, scale: 0.78 });
      if (after(t, 92)) out.fx.push({ key: `static${q(ph(t, 1.5), 20)}`, cw: 480, ch: 420, draw: (p) => fxStatic(p, q(ph(t, 1.5), 20)), x: CK.x + 0.95, y: 1.12, z: CK.z - 0.15, w: 0.3, h: 0.26, soft: true });
      break;
    }
    case 9: if (t < w(105) - LP) put(out, cam, 1, CAPTAIN, "capt", CK.x + 0.2, CK.z - 0.55, { mode: "sit", expr: after(t, 100) ? "shock" : "nervous", facing: -1, look: -1 }, { y: 0.39, t, noBlob: true, scale: 0.78 }); break;
    case 10: case 16: {
      if (id === 16 && t < w(191) - LP - 0.0 && t < w(185)) break; // exterior first
      const shock = id === 10 ? after(t, 119) : after(t, 191) && !after(t, 197);
      const fo: FrontOpts = id === 16 && after(t, 197) ? { mode: "sit", item: "mic", expr: "grin", facing: 1 } : { mode: "sit", expr: shock ? "shock" : id === 16 ? "dazed" : "neutral", facing: 1, look: 1 };
      put(out, cam, 4, OPERATOR, "op", TR.x + 0.1, TR.z + 0.35, fo, { y: 0.39, t, noBlob: true, scale: 0.78 });
      if (id === 16 && after(t, 191)) out.fx.push({ key: `static${q(ph(t, 1.5), 20)}`, cw: 480, ch: 420, draw: (p) => fxStatic(p, q(ph(t, 1.5), 20)), x: TR.x + 1.2, y: 1.45, z: TR.z + 1.0, w: 0.5, h: 0.42, soft: true });
      break;
    }
    case 12: {
      const shrug = after(t, 140);
      put(out, cam, 5, SAILOR, "sailor", SEARCH.x, SEARCH.z - 1.0, shrug ? { mode: "stand", pose: "shrug", expr: "nervous" } : { mode: "stand", item: "binoc", expr: "neutral" }, { y: 1.28 + 0.05 * Math.sin(t * 1.3), t, noBlob: true });   // y = deck height on the big boat at the searcher
      break;
    }
    case 14: put(out, cam, 6, NEWSBOY, "boy", TERMINAL.x, TERMINAL.z + 14, { mode: "stand", item: "paper", expr: "shock" }, { t }); break;
    case 15: {
      jars(out, t);
      families(out, cam, t, 10, "nervous", [1]);
      put(out, cam, 7, WIFE, "wife", FAM.x, FAM.z, { mode: "stand", item: "candle", k: t, expr: "pained" }, { t });
      candleGlow(out, FAM.x, G + 1.32, FAM.z - 0.08);
      break;
    }
    case 17: { jars(out, t); if (t < w(208) - LP) families(out, cam, t, 10, after(t, 202) ? "shock" : "nervous"); break; }
    case 18: {
      jars(out, t);
      disembark(out, cam, t, w(209), 6, 0.42);
      if (after(t, 216)) put(out, cam, 9, STRANGER, "stranger", DOOR[0], -1.5, { mode: "stand", expr: "neutral" }, { y: G + 1.39, t, noBlob: true });
      break;
    }
  }
  if (PART === 2) switch (id) {
    case 1: {
      jars(out, t);
      disembark(out, cam, t, -6.5, 9);
      const u = Math.max(0, t - 0.6), s2 = Math.min(3.4, u * 1.0);
      put(out, cam, 9, STRANGER, "stranger", DOOR[0], -1.5 - s2, { mode: "stroll", phase: ph(u, 1.2), expr: "neutral", lift: 35 }, { y: G + 1.39 - (s2 / 3.4) * 1.3, t, noBlob: true });
      break;
    }
    case 2: case 15: {
      jars(out, t);
      if (id === 2) families(out, cam, t, 10, after(t, 11) ? "shock" : "nervous");
      else { families(out, cam, t, 10, "pained", [1, 2]); put(out, cam, 7, WIFE, "wife", FAM.x, FAM.z, { mode: "stand", item: "candle", k: t, expr: "pained" }, { t }); candleGlow(out, FAM.x, G + 1.32, FAM.z - 0.08); }
      break;
    }
    case 3: if (t < w(27) - LP) fogStream(out, t, 30, 30); break;
    case 4: {
      const td = w(48) + 0.5;
      if (t > td - 0.05 && t < td + 1.6) for (let k = 0; k < 8; k++) { // sand spray behind the wheels
        const u = (t - td) / 1.6, x = BEACH.x - 30 + 38 * (t - td) - 1 - k * 0.8, z = BEACH.z + (k % 2 ? 4.6 : -4.6);
        out.fx.push({ key: `puff${q(u, 20)}`, cw: 300, ch: 300, draw: (p) => fxPuff(p, q(u, 20)), x, y: groundY(x, z) + 0.6 + k * 0.1, z, w: 2.2 + k * 0.3, h: 2.2 + k * 0.3, soft: true });
      }
      break;
    }
    case 5: {
      if (t < w(62) - LP) {
        for (let i = 0; i < 7; i++) { const x = BEACH.x + 8 + i * 2.1, z = BEACH.z - 6 - hh(i, 2) * 3; put(out, cam, 20 + i, civilian(i * 3), "bp" + i, x, z, { mode: "stand", pose: i % 3 === 0 ? "cheer" : undefined, k: ph(t + i), expr: i % 2 ? "relief" : "smile" }, { t }); }
        put(out, cam, 1, CAPTAIN, "capt", BEACH.x + 4, BEACH.z - 5, { mode: "stand", expr: "relief" }, { t });
      } else {
        const broke = after(t, 65);
        put(out, cam, 2, COPILOT, "cop", COP[0], COP[2], { mode: "stand", item: broke ? "radio_broken" : "wires", k: t, expr: broke ? "shock" : "nervous" }, { t });
        if (broke && t < w(65) + 0.6) { const u = (t - w(65)) / 0.6; out.fx.push({ key: `spring${q(u, 20)}`, cw: 500, ch: 500, draw: (p) => fxSpring(p, q(u, 20)), x: COP[0], y: groundY(COP[0], COP[2]) + 1.5, z: COP[2] - 0.2, w: 0.7, h: 0.7 }); }
      }
      break;
    }
    case 6: {
      for (let i = 0; i < 2; i++) { const x = -1.0 + i * 0.25, z = BEACH.z - 11.3 + i * 0.75; put(out, cam, 20 + i, civilian(i * 3), "bp" + i, x, z, { mode: "stand", pose: i === 2 && after(t, 73) ? "point" : undefined, expr: after(t, 75) ? "shock" : "neutral", facing: 1, look: 1 }, { t, view: { mirror: i === 2 } }); }
      fire(out, t);
      break;
    }
    case 7: case 8: case 10: case 12: case 13: {
      if (id !== 13 || t < w(193) - LP) fire(out, t);
      const fy = groundY(FIRE.x, FIRE.z);
      if (id === 7) {
        const standing = after(t, 96);
        const fo: FrontOpts = !standing ? { mode: "sit", item: after(t, 80) && !after(t, 88) ? "wave_big" : undefined, k: ph(t, 1.4), expr: "grin" }
          : after(t, 102) ? { mode: "stand", item: "coconut", expr: "smile" } : { mode: "stand", pose: "shrug", expr: "smile_closed" };
        put(out, cam, 30, FISHERMAN, "fish", FIRE.x + 1.3, FIRE.z + 0.75, fo, { y: standing ? fy : fy + 0.29, t, noBlob: !standing });
        if (after(t, 102)) for (let k = 0; k < 3; k++) { const x = FIRE.x + 2.4 - ((t - w(102)) * 0.35 + k * 0.5), z = FIRE.z + 0.2 + k * 0.25; out.fx.push({ key: `crab${q(ph(t, 2), 12)}`, cw: 500, ch: 400, draw: (p) => fxCrab(p, q(ph(t, 2), 12)), x, y: groundY(x, z) + 0.07, z, w: 0.2, h: 0.16 }); }
        if (!standing) for (let i = 0; i < 3; i++) put(out, cam, 20 + i, civilian(i * 3), "bp" + i, FIRE.x - 2.8 - i * 0.9, FIRE.z - 1.2 - i * 0.3, { mode: "stand", expr: "shock", facing: 1 }, { t });
      }
      if (id === 8 && t < w(113) - LP) {
        put(out, cam, 30, FISHERMAN, "fish", FIRE.x - 0.85, FIRE.z + 0.6, { mode: "stand", item: "compass", k: clamp01((t - w(108)) / 1.0), expr: after(t, 112) ? "stern" : "neutral" }, { t });
        put(out, cam, 1, CAPTAIN, "capt", FIRE.x + 0.1, FIRE.z + 1.0, { mode: "stand", expr: after(t, 115) ? "shock" : "neutral", facing: -1, look: -1 }, { t });
      }
      if (id === 10) {
        const open = after(t, 139);
        if (t < w(142) - LP) {
          put(out, cam, 3, SALESMAN, "sales", FIRE.x - 2.3, FIRE.z + 1.3, { mode: "stand", item: open ? "hands_mouth" : undefined, expr: open ? "nervous" : "neutral", facing: 1 }, { t });
          put(out, cam, 30, FISHERMAN, "fish", FIRE.x - 0.4, FIRE.z + 1.1, { mode: "stand", pose: open ? "point" : undefined, expr: "stern", facing: -1 }, { t, view: { mirror: true } });
        } else if (t < w(142) + 0.5) { const u = (t - w(142)) / 0.5; out.fx.push({ key: `spark${q(u, 15)}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, q(u, 15), "#fff3a0", 8, 20, 200), x: FIRE.x - 1.05, y: fy + 0.15, z: FIRE.z + 0.35, w: 0.4, h: 0.4 }); }
      }
      if (id === 12) {
        out.glows.push({ x: FIRE.x + 60, y: fy + 320, z: FIRE.z + 600, r: 34, col: [2.6, 2.6, 3.2] }); // the North Star
        const pt = after(t, 177);
        put(out, cam, 30, FISHERMAN, "fish", FIRE.x + 1.2, FIRE.z + 0.6, { mode: "stand", item: pt ? "pointup" : undefined, expr: pt ? "grin" : "smile" }, { t });
        put(out, cam, 1, CAPTAIN, "capt", FIRE.x + 0.2, FIRE.z + 0.2, { mode: "stand", expr: pt ? "relief_open" : "neutral", facing: 1, look: 1 }, { t });
        put(out, cam, 2, COPILOT, "cop", FIRE.x + 2.3, FIRE.z + 0.9, { mode: "stand", expr: pt ? "grin" : "neutral", facing: -1, look: -1 }, { t });
      }
      if (id === 13) {
        if (t < w(193) - LP) {
          put(out, cam, 2, COPILOT, "cop", COP[0], COP[2], { mode: "stand", item: "wires", k: t, expr: after(t, 186) ? "grin" : "stern" }, { t });
          if (after(t, 186) && t < w(186) + 0.5) { const u = (t - w(186)) / 0.5; out.fx.push({ key: `spark${q(u, 15)}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, q(u, 15), "#fff3a0", 8, 20, 200), x: COP[0], y: groundY(COP[0], COP[2]) + 1.35, z: COP[2] - 0.2, w: 0.5, h: 0.5 }); }
        } else for (let i = 0; i < 5; i++) {
          const u = t - w(193) - i * 0.25, x = PILE.x + 3 - i * 1.4 + Math.max(0, u) * 1.1, z = PILE.z - 2.5 - (i % 2) * 0.8;
          put(out, cam, 20 + i, civilian(i * 3), "bp" + i, x, z, { mode: u < 0.6 ? "stand" : "stroll", phase: ph(u, 1.6), item: u < 0.6 ? "suitcase_down" : undefined, expr: "smile" }, { t });
        }
      }
      break;
    }
    case 9: {
      const a = 0.0 + 0.05 * Math.sin(t * 2);
      out.fx.push({ key: `field${q(ph(t, 0.4), 20)}`, cw: 1000, ch: 1000, draw: (p) => fxField(p, q(ph(t, 0.4), 20)), x: GL.x, y: 1.6, z: GL.z, w: 4.2, h: 4.2, soft: true });
      out.fx.push({ key: `compass${q(a, 60)}`, cw: 500, ch: 500, draw: (p) => fxCompass(p, q(a, 60)), x: GL.x - 2.6, y: 1.25, z: GL.z - 0.9, w: 0.8, h: 0.8 });
      break;
    }
    case 11: {
      const st = STREET, yell = after(t, 159);
      put(out, cam, 40, KIDO, "kid", st.x + 0.2, st.z, { mode: "stand", expr: yell ? "shock" : after(t, 153) ? "nervous" : "neutral", facing: yell ? 1 : 0, look: yell ? 1 : 0 }, { t });
      put(out, cam, 41, MUM, "mum", st.x + 6.5, st.z + 52, { mode: "stand", item: "wave_big", k: ph(t, 1.3), expr: "grin" }, { t });
      if (after(t, 153)) out.fx.push({ key: `call${q(ph(t, 0.8), 16)}`, cw: 500, ch: 500, draw: (p) => fxCall(p, q(ph(t, 0.8), 16)), x: st.x + 5.7, y: G + 1.8, z: st.z + 51.5, w: 1.6, h: 1.6 });
      if (yell) {
        put(out, cam, 42, YELLER, "yell", st.x + 0.95, st.z + 0.25, { mode: "stand", item: "hands_mouth", expr: "laugh", facing: -1, look: -1 }, { t, view: { mirror: true } });
        out.fx.push({ key: `shout${q(ph(t, 1.6), 16)}`, cw: 500, ch: 500, draw: (p) => fxShout(p, q(ph(t, 1.6), 16)), x: st.x + 0.55, y: G + 1.45, z: st.z + 0.12, w: 0.5, h: 0.5, rot: Math.PI });
      }
      break;
    }
    case 16: {
      jars(out, t);
      families(out, cam, t, 10, "relief", [1, 2]);
      const hug = after(t, 236);
      put(out, cam, 7, WIFE, "wife", FAM.x, FAM.z, hug ? { mode: "stand", pose: "cheer", k: ph(t), expr: after(t, 243) ? "shock" : "laugh" } : { mode: "stand", item: "candle", k: t, expr: "pained" }, { t });
      if (!hug) candleGlow(out, FAM.x, G + 1.32, FAM.z - 0.08);
      if (hug) put(out, cam, 8, SISTER, "sister", FAM.x - 0.75, FAM.z - 0.2, { mode: "stand", pose: "cheer", k: ph(t + 0.3), expr: "laugh", facing: 1 }, { t });
      if (after(t, 243)) { const u = clamp01((t - w(243)) / 0.8); put(out, cam, 30, FISHERMAN, "fish", FAM.x + 2.2 - 0.9 * smooth(u), FAM.z - 0.3, { mode: u < 1 ? "stroll" : "stand", phase: ph(t, 1.6), expr: "grin", facing: -1, look: -1 }, { t, view: { mirror: true } }); }
      break;
    }
  }
  return out;
};
/** campfire flames card + glow */
const fire = (out: Stage, t: number) => {
  const fy = groundY(FIRE.x, FIRE.z);
  out.fx.push({ key: `fire${q(ph(t, 1.5), 24)}`, cw: 500, ch: 500, draw: (p) => fxFire(p, q(ph(t, 1.5), 24)), x: FIRE.x, y: fy + 0.42, z: FIRE.z, w: 0.95, h: 0.95 });
  out.glows.push({ x: FIRE.x, y: fy + 0.5, z: FIRE.z, r: 1.3, col: [1.6, 0.8, 0.28] });
};
void fxStars; void smooth; void PILE; void BEACH;
type SideOpts0 = SideOpts; type V3n = V3;
export { FPS };
