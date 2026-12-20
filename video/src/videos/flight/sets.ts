// Scenery of "The Flight That Disappeared": the airport island (runway, tower, terminal, hangar, a street of houses),
// the destination island, the lost beach island (palms, jungle, the wreck, the campfire), and the interior sets far to
// the west (cockpit, cabin, tower room, the globe). Dynamic pieces (the plane, search boats and planes, the compass
// needle, the fuel needle, the radar scope, the suitcase lid, the luggage pile) are returned to world.ts.
import * as THREE from "three";
import { Batch, V, lam, boxGeo, prop, house, Kit, Ray, setSight, addVeg } from "./build";
import { ctex, rng, grassHD } from "./paint";
import { twoTone } from "./shade";
import { NOINK } from "./ink";
import { D0, HOME, DEST, ISLE, RUNWAY, TOWER, TERMINAL, STREET, SEARCH, FIRE, WRECK, PILE, CK, CB, TR, GL, ell, groundY, PARK, BEACH, V3 } from "./story";

// ---------------- materials ----------------
/** unlit glowing material (windows, lamps): colour may exceed 1 so the bloom picks it up */
export const glowMat = (key: string, r: number, g: number, b: number) => {
  const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), fog: true });
  m.name = key; return m;
};
const sandTex = () => ctex("beachSand2", 512, 512, (g, r) => {
  g.fillStyle = "#ecdcae"; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 900; k++) { g.fillStyle = r() < 0.5 ? "rgba(200,170,120,0.3)" : "rgba(255,248,225,0.4)"; g.beginPath(); g.arc(r() * 512, r() * 512, 1 + r() * 3, 0, 6.3); g.fill(); }
});
const runwayTex = () => ctex("runway", 256, 2048, (g, r) => {
  g.fillStyle = "#4a4d55"; g.fillRect(0, 0, 256, 2048);
  for (let k = 0; k < 2500; k++) { g.fillStyle = r() < 0.5 ? "rgba(30,30,36,0.25)" : "rgba(120,120,128,0.18)"; g.fillRect(r() * 256, r() * 2048, 2 + r() * 4, 2 + r() * 4); }
  g.fillStyle = "#e9e6dc";
  for (let y = 120; y < 1930; y += 90) g.fillRect(122, y, 12, 50); // centre dashes
  for (const y0 of [20, 1968]) for (let i = 0; i < 8; i++) g.fillRect(20 + i * 28 + (i >= 4 ? 16 : 0), y0, 14, 60); // threshold bars
  g.fillRect(8, 0, 5, 2048); g.fillRect(243, 0, 5, 2048); // side stripes
});
const panelTex = () => ctex("cockpitPanel", 1024, 256, (g, r) => {
  g.fillStyle = "#2c2f36"; g.fillRect(0, 0, 1024, 256);
  for (let i = 0; i < 12; i++) {
    const x = 60 + i * 82, y = i % 2 ? 80 : 170, R = 30;
    g.fillStyle = "#15161a"; g.beginPath(); g.arc(x, y, R + 5, 0, 6.3); g.fill();
    g.fillStyle = "#e9e6dc"; g.beginPath(); g.arc(x, y, R, 0, 6.3); g.fill();
    g.strokeStyle = "#2c2f36"; g.lineWidth = 2;
    for (let k = 0; k < 12; k++) { const a = (k / 12) * 6.28; g.beginPath(); g.moveTo(x + Math.cos(a) * R * 0.75, y + Math.sin(a) * R * 0.75); g.lineTo(x + Math.cos(a) * R * 0.95, y + Math.sin(a) * R * 0.95); g.stroke(); }
    const a = r() * 6.28; g.strokeStyle = "#d23a32"; g.lineWidth = 4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * R * 0.8, y + Math.sin(a) * R * 0.8); g.stroke();
  }
  for (let i = 0; i < 20; i++) { g.fillStyle = r() < 0.5 ? "#e8c45a" : "#d23a32"; g.beginPath(); g.arc(30 + r() * 960, 20 + r() * 220, 5, 0, 6.3); g.fill(); }
});
/** a round instrument face: ring, ticks, optional red zone (fuel); the needle is a separate mesh */
const dialTex = (key: string, red: boolean) => ctex("dial" + key, 256, 256, (g) => {
  g.fillStyle = "#1b1c21"; g.beginPath(); g.arc(128, 128, 126, 0, 6.3); g.fill();
  g.fillStyle = "#c9a24a"; g.beginPath(); g.arc(128, 128, 120, 0, 6.3); g.fill();
  g.fillStyle = "#f4f1ea"; g.beginPath(); g.arc(128, 128, 104, 0, 6.3); g.fill();
  if (red) { g.strokeStyle = "#d23a32"; g.lineWidth = 18; g.beginPath(); g.arc(128, 128, 88, Math.PI * 0.75, Math.PI * 1.05); g.stroke(); }
  g.strokeStyle = "#241726";
  for (let k = 0; k < 36; k++) { const a = (k / 36) * 6.28, big = k % 9 === 0; g.lineWidth = big ? 7 : 3; g.beginPath(); g.moveTo(128 + Math.cos(a) * (big ? 70 : 84), 128 + Math.sin(a) * (big ? 70 : 84)); g.lineTo(128 + Math.cos(a) * 100, 128 + Math.sin(a) * 100); g.stroke(); }
  if (!red) { g.fillStyle = "#d23a32"; g.beginPath(); g.moveTo(128, 18); g.lineTo(116, 40); g.lineTo(140, 40); g.closePath(); g.fill(); } // north mark (a triangle, no letter)
});
const needleTex = (key: string, compass: boolean) => ctex("needle" + key, 64, 256, (g) => {
  if (compass) {
    g.fillStyle = "#d23a32"; g.beginPath(); g.moveTo(32, 4); g.lineTo(52, 128); g.lineTo(12, 128); g.closePath(); g.fill();
    g.fillStyle = "#f4f1ea"; g.beginPath(); g.moveTo(32, 252); g.lineTo(52, 128); g.lineTo(12, 128); g.closePath(); g.fill();
    g.strokeStyle = "#241726"; g.lineWidth = 4; g.beginPath(); g.moveTo(32, 4); g.lineTo(52, 128); g.lineTo(32, 252); g.lineTo(12, 128); g.closePath(); g.stroke();
  } else { g.fillStyle = "#241726"; g.beginPath(); g.moveTo(32, 10); g.lineTo(42, 128); g.lineTo(22, 128); g.closePath(); g.fill(); }
  g.fillStyle = "#241726"; g.beginPath(); g.arc(32, 128, 12, 0, 6.3); g.fill();
});
const radioTex = () => ctex("radioFace", 256, 160, (g) => {
  g.fillStyle = "#4a5048"; g.fillRect(0, 0, 256, 160);
  g.fillStyle = "#e9d9a8"; g.fillRect(20, 20, 140, 50);
  g.strokeStyle = "#5a3a2a"; g.lineWidth = 3; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(30 + i * 11, 30); g.lineTo(30 + i * 11, i % 3 ? 45 : 55); g.stroke(); }
  g.fillStyle = "#d23a32"; g.fillRect(88, 22, 4, 46);
  for (const [x, y, r] of [[200, 45, 22], [60, 115, 18], [130, 115, 18], [200, 115, 18]]) { g.fillStyle = "#1b1c21"; g.beginPath(); g.arc(x, y, r, 0, 6.3); g.fill(); g.fillStyle = "#9aa0aa"; g.beginPath(); g.arc(x, y, r * 0.35, 0, 6.3); g.fill(); }
});
const fuselageTex = (lit: boolean) => ctex("fuselage" + (lit ? "Lit" : ""), 1024, 512, (g) => {
  // u = around the body (0 = bottom, .5 = top), v = along the body (0 = tail, 1 = nose)
  g.fillStyle = "#b9c0c8"; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = "#eef0f2"; g.fillRect(320, 0, 384, 512);
  for (const u0 of [250, 704]) { g.fillStyle = "#c8323a"; g.fillRect(u0, 40, 70, 400); g.fillStyle = "#24345a"; g.fillRect(u0 + (u0 < 512 ? -14 : 70), 40, 14, 400); }
  for (const u0 of [262, 716]) for (let i = 0; i < 9; i++) { // cabin windows on both sides
    const v = 120 + i * 30;
    g.fillStyle = lit ? "#ffd27a" : "#2a3446"; g.fillRect(u0, v, 46, 18);
  }
});
const globeTex = () => ctex("globe", 1024, 512, (g, r) => {
  g.fillStyle = "#2f7fc2"; g.fillRect(0, 0, 1024, 512);
  const blob = (cx: number, cy: number, rx: number, ry: number, col: string) => { g.fillStyle = col; g.beginPath(); for (let i = 0; i <= 24; i++) { const a = (i / 24) * 6.28, k = 0.8 + 0.4 * r(); g.lineTo(cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k); } g.fill(); };
  for (const [cx, cy, rx, ry] of [[200, 170, 110, 80], [260, 320, 60, 100], [520, 160, 90, 60], [560, 300, 70, 110], [760, 170, 150, 80], [860, 360, 60, 40]]) blob(cx, cy, rx, ry, "#6aab4f");
  g.fillStyle = "#f4f6fa"; g.fillRect(0, 0, 1024, 36); g.fillRect(0, 470, 1024, 42);
});
const radarTexCanvas = () => { const c = document.createElement("canvas"); c.width = c.height = 256; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return { c, t }; };

// ---------------- geometry helpers ----------------
/** ground of an elliptical island from ring s0 to s1 (y from groundY), uv in metres / k */
const islandRing = (c: { x: number; z: number; rx: number; rz: number }, rings: number[], k: number) => {
  const N = 160, pos: number[] = [], uv: number[] = [];
  const q = (s: number, a: number): [number, number, number] => { const x = c.x + Math.cos(a) * c.rx * s, z = c.z + Math.sin(a) * c.rz * s; return [x, groundY(x, z), z]; };
  for (let i = 0; i < N; i++) {
    const a0 = (i / N) * Math.PI * 2, a1 = ((i + 1) / N) * Math.PI * 2;
    for (let r = 0; r < rings.length - 1; r++) for (const p of [q(rings[r], a0), q(rings[r + 1], a1), q(rings[r + 1], a0), q(rings[r], a0), q(rings[r], a1), q(rings[r + 1], a1)]) { pos.push(...p); uv.push(p[0] / k, p[2] / k); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
};
const hullGeo = (len: number, beam: number, dep: number) => {
  const s = new THREE.Shape();
  s.moveTo(-len / 2, dep); s.lineTo(-len / 2 + 0.3, 0.1); s.quadraticCurveTo(0, -0.2, len / 2 - 1, 0.1); s.quadraticCurveTo(len / 2, 0.4, len / 2 + 0.4, dep + 0.2);
  s.lineTo(-len / 2, dep);
  const g = new THREE.ExtrudeGeometry(s, { depth: beam, bevelEnabled: true, bevelThickness: 0.2, bevelSize: 0.15, bevelSegments: 2, curveSegments: 10 });
  g.translate(0, 0, -beam / 2);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), t = Math.abs(x) / (len / 2 + 0.4), kk = 1 - 0.5 * t ** 2.2; p.setZ(i, p.getZ(i) * kk); }
  g.computeVertexNormals();
  return g;
};
/** a palm: curved segmented trunk + drooping fronds (smooth shapes, ink-friendly) */
const palm = (b: Batch, x: number, y: number, z: number, h: number, seed: number) => {
  const r = rng(seed), lean = (r() - 0.5) * 0.5, dir = r() * 6.28;
  const trunk = lam("palmTrunk", () => ({ color: "#9a7650" })), frond = lam("palmFrond", () => ({ color: "#4f9a46", side: THREE.DoubleSide }));
  let px = x, pz = z, py = y;
  for (let i = 0; i < 7; i++) {
    const t = i / 7, seg = h / 7, nx = px + Math.cos(dir) * lean * seg * (0.3 + t), nz = pz + Math.sin(dir) * lean * seg * (0.3 + t);
    const g = new THREE.CylinderGeometry(0.16 - 0.06 * t, 0.2 - 0.06 * t, seg * 1.05, 8);
    const m = new THREE.Matrix4().lookAt(V(px, py, pz), V(nx, py + seg, nz), V(0, 0, 1));
    const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), V(nx - px, seg, nz - pz).normalize());
    b.add(g, trunk, new THREE.Matrix4().compose(V((px + nx) / 2, py + seg / 2, (pz + nz) / 2), q, V(1, 1, 1)));
    void m; px = nx; pz = nz; py += seg;
  }
  for (let k = 0; k < 8; k++) {
    const a = (k / 8) * 6.28 + r() * 0.3, L = h * 0.42;
    const shape = new THREE.Shape(); shape.moveTo(0, 0); shape.quadraticCurveTo(L * 0.5, 0.45, L, 0); shape.quadraticCurveTo(L * 0.5, -0.45, 0, 0);
    const g = new THREE.ShapeGeometry(shape, 6);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) { const u = p.getX(i) / L; p.setZ(i, -p.getY(i)); p.setY(i, 0.5 * L * u - 0.9 * L * u * u); }
    g.computeVertexNormals();
    b.add(g, frond, new THREE.Matrix4().compose(V(px, py, pz), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), a), V(1, 1, 1)));
  }
};

// ---------------- the plane ----------------
export type PlaneParts = { g: THREE.Group; props: THREE.Group[]; blur: THREE.Mesh[]; door: THREE.Group; gear: THREE.Group; stairs: THREE.Group; body: THREE.Mesh; tex: [THREE.Texture, THREE.Texture]; doorGlow: THREE.Mesh; navR: THREE.Object3D; navG: THREE.Object3D; land: THREE.Object3D };
export const PLANE_L = 20;
const buildPlane = (small = false): PlaneParts => {
  const g = new THREE.Group();
  const texDay = fuselageTex(false), texLit = fuselageTex(true);
  const bodyMat = twoTone(new THREE.MeshLambertMaterial({ map: texDay }));
  // fuselage: lathe along y (tail -> nose), rotated so the nose points +x
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i <= 40; i++) {
    const t = i / 40, x = t * PLANE_L; // 0 = tail, 20 = nose
    let r = 1.3;
    if (t < 0.4) r = 1.3 * (0.18 + 0.82 * Math.sqrt(1 - ((0.4 - t) / 0.4) ** 2 * 0.98)) * (0.55 + 0.45 * (t / 0.4)) + 0.0;
    if (t > 0.88) r = 1.3 * Math.sqrt(Math.max(0.0001, 1 - ((t - 0.88) / 0.12) ** 2));
    pts.push(new THREE.Vector2(Math.max(0.02, r), x - PLANE_L / 2));
  }
  const lathe = new THREE.LatheGeometry(pts, 32).rotateZ(-Math.PI / 2);
  const body = new THREE.Mesh(lathe, bodyMat); body.castShadow = true; body.receiveShadow = true; g.add(body);
  const silver = lam("planeSilver", () => ({ color: "#c3c9d1" })), red = lam("planeRed", () => ({ color: "#c8323a" })), dark = lam("planeDark", () => ({ color: "#2a2b31" }));
  const glass = lam("planeGlass", () => ({ color: "#33405a" }));
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0, parent: THREE.Object3D = g) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; };
  // wings (tapered, low), tailplane, fin
  const wing = (span: number, c0: number, c1: number, th: number) => {
    const s = new THREE.Shape(); s.moveTo(-c0 / 2, 0); s.lineTo(c0 / 2, 0); s.lineTo(c1 / 2 - (c0 - c1) * 0.15, span); s.lineTo(-c1 / 2 - (c0 - c1) * 0.15, span); s.closePath();
    const geo = new THREE.ExtrudeGeometry(s, { depth: th, bevelEnabled: true, bevelThickness: th * 0.3, bevelSize: th * 0.4, bevelSegments: 2 });
    return geo.translate(0, 0, -th / 2).rotateX(Math.PI / 2); // span along +z after rotation? -> along -z; we mirror below
  };
  for (const s of [-1, 1]) {
    const wg = wing(14, 4.6, 1.6, 0.22); const m = add(wg, silver, 1.2, -0.75, 0); m.scale.z = -s; // span toward +-z
    const tg = wing(4.2, 2.2, 1.0, 0.12); const tm = add(tg, silver, -8.6, 0.25, 0); tm.scale.z = -s;
    // engine nacelle + prop
    const nac = new THREE.CylinderGeometry(0.62, 0.72, 4.2, 18).rotateZ(-Math.PI / 2);
    add(nac, silver, 2.6, -0.45, s * 4.6);
    add(new THREE.SphereGeometry(0.6, 16, 10).scale(0.8, 1, 1), dark, 4.75, -0.45, s * 4.6);
  }
  const fin = new THREE.Shape(); fin.moveTo(0, 0); fin.lineTo(3.2, 0); fin.lineTo(0.9, 3.6); fin.lineTo(-0.2, 3.6); fin.closePath();
  const fg = new THREE.ExtrudeGeometry(fin, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.06, bevelSegments: 2 }).translate(0, 0, -0.08);
  add(fg, red, -10.0, 0.6, 0);
  // cockpit windows
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.9, 0.35, 0.06), glass, 8.1, 0.65, s * 0.72).rotation.set(0, s * 0.5, 0);
  // props: three blades + a motion-blur disc
  const props: THREE.Group[] = [], blur: THREE.Mesh[] = [];
  const bladeM = lam("blade", () => ({ color: "#1f2026" }));
  const blurM = new THREE.MeshBasicMaterial({ color: "#c9ccd6", transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide });
  for (const s of [-1, 1]) {
    const p = new THREE.Group(); p.position.set(5.05, -0.45, s * 4.6); g.add(p); props.push(p);
    for (let k = 0; k < 3; k++) { const bl = add(new THREE.BoxGeometry(0.08, 1.55, 0.26).translate(0, 0.78, 0), bladeM, 0, 0, 0, p); bl.rotation.x = (k / 3) * Math.PI * 2; }
    const d = new THREE.Mesh(new THREE.CircleGeometry(1.6, 32).rotateY(Math.PI / 2), blurM); d.position.copy(p.position); d.position.x += 0.05; d.layers.set(NOINK); g.add(d); blur.push(d);
  }
  // landing gear
  const gear = new THREE.Group(); g.add(gear);
  const wheel = new THREE.CylinderGeometry(0.55, 0.55, 0.35, 18).rotateX(Math.PI / 2);
  for (const s of [-1, 1]) { add(new THREE.CylinderGeometry(0.1, 0.1, 1.6, 8), silver, 2.4, -1.3, s * 4.6, gear); add(wheel, dark, 2.4, -1.8, s * 4.6, gear); }
  add(new THREE.CylinderGeometry(0.08, 0.08, 1.4, 8), silver, 7.4, -1.5, 0, gear); add(new THREE.CylinderGeometry(0.4, 0.4, 0.25, 16).rotateX(Math.PI / 2), dark, 7.4, -1.95, 0, gear);
  // door (rear left, -z side), hinged at its front edge; a warm-lit doorway behind it
  const door = new THREE.Group(); door.position.set(-6.05, -0.15, -1.18); g.add(door);
  add(new THREE.BoxGeometry(0.85, 1.65, 0.07).translate(0.425, 0, 0), silver, 0, 0, 0, door);
  const doorGlow = new THREE.Mesh(new THREE.PlaneGeometry(0.82, 1.6), glowMat("doorGlow", 2.2, 1.6, 0.9)); doorGlow.position.set(-5.62, -0.15, -1.13); doorGlow.rotation.y = Math.PI; doorGlow.layers.set(NOINK); g.add(doorGlow);
  // rolling stairs (only when parked at the airport): from the door sill down to the ground toward -z
  const stairs = new THREE.Group(); g.add(stairs);
  const stepM = lam("stairs", () => ({ color: "#d9d6cc" })), railM = lam("stairRail", () => ({ color: "#8a8f99" }));
  for (let i = 0; i < 9; i++) add(new THREE.BoxGeometry(1.1, 0.08, 0.42), stepM, -5.62, -1.0 - i * 0.16, -1.55 - i * 0.38, stairs);
  add(new THREE.BoxGeometry(1.3, 0.12, 4.0).rotateX(-Math.atan2(1.44, 3.4)), railM, -5.62, -1.75, -3.1, stairs);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.06, 0.06, 4.0).rotateX(-Math.atan2(1.44, 3.4)), railM, -5.62 + s * 0.62, -0.95, -3.1, stairs);
  // nav lights (glows handled in world) and the landing light
  const navR = new THREE.Object3D(); navR.position.set(1.0, -0.7, -14.2); g.add(navR);
  const navG = new THREE.Object3D(); navG.position.set(1.0, -0.7, 14.2); g.add(navG);
  const land = new THREE.Object3D(); land.position.set(9.6, -0.6, 0); g.add(land);
  g.rotation.order = "YZX";
  if (small) { g.scale.setScalar(1); stairs.visible = false; }
  return { g, props, blur, door, gear, stairs, body, tex: [texDay, texLit], doorGlow, navR, navG, land };
};

export type Boat = { g: THREE.Group; x: number; z: number; ph: number };
export type SetParts = {
  plane: PlaneParts; searchPlanes: THREE.Group[]; boats: Boat[];
  needle: THREE.Mesh; fuelNeedle: THREE.Mesh; radar: { c: HTMLCanvasElement; t: THREE.CanvasTexture }; globe: THREE.Mesh;
  pile: THREE.Group; lid: THREE.Group; magnets: THREE.Group; sandNeedle: THREE.Mesh; sandCompass: THREE.Group;
  glows: { p: V3; r: number; col: [number, number, number]; tag: string }[];
};

export const buildSets = (root: THREE.Object3D, kit: Kit, rays: Ray[]): SetParts => {
  setSight(rays);
  const b = new Batch(), bi = new Batch(); // bi: interiors (cast no shadows: the "sun" is the room's lamp)
  const glows: SetParts["glows"] = [];
  const M = {
    grass: lam("grassHDolive", () => ({ map: grassHD(), color: "#a9bd84" })),
    sand: lam("beachSand2", () => ({ map: sandTex() })),
    runway: lam("runway", () => ({ map: runwayTex() })),
    apron: lam("apron", () => ({ color: "#6a6d75" })),
    cream: lam("creamWall", () => ({ color: "#e6d8b8" })),
    white: lam("whiteWall", () => ({ color: "#e9e6dc" })),
    roofG: lam("roofGrey", () => ({ color: "#7a8494" })),
    hangar: lam("hangar", () => ({ color: "#9aa3ad", side: THREE.DoubleSide })),
    darkWin: lam("darkWin", () => ({ color: "#2f3b52" })),
    wood: lam("woodPlain", () => ({ color: "#9a6c48" })),
    wreck: lam("wreckWood", () => ({ color: "#7a5a40" })),
    paintB: lam("boatBlue", () => ({ color: "#3f6fb5" })),
    paintR: lam("boatRed", () => ({ color: "#c8563a" })),
    paintW: lam("boatWhite", () => ({ color: "#efe9dc" })),
    rock: lam("rock", () => ({ color: "#7a6a5a" })),
    ash: lam("ash", () => ({ color: "#3a3436" })),
    log: lam("log", () => ({ color: "#6a4a32" })),
    leather: lam("leather", () => ({ color: "#8a5632" })),
    case2: lam("case2", () => ({ color: "#3f5f8a" })),
    case3: lam("case3", () => ({ color: "#a8423a" })),
    case4: lam("case4", () => ({ color: "#cfc2a0" })),
    magnet: lam("magnet", () => ({ color: "#d23a32" })),
    steel: lam("steel", () => ({ color: "#c9ccd2" })),
    // interiors
    wallIn: lam("wallIn", () => ({ color: "#d9cdb2" })),
    floorIn: lam("floorIn", () => ({ color: "#5a4a48" })),
    seat: lam("seatBlue", () => ({ color: "#3f5f8a" })),
    seatTop: lam("seatTop", () => ({ color: "#e9e6dc" })),
    panel: lam("panel", () => ({ map: panelTex() })),
    metal: lam("metalDark", () => ({ color: "#3a3d47" })),
    radio: lam("radio", () => ({ map: radioTex() })),
    console: lam("console", () => ({ color: "#6a7466" })),
    brass: lam("brass2", () => ({ color: "#c9a24e" })),
  };
  // ---------------- islands ----------------
  for (const c of [HOME, DEST]) {
    root.add(Object.assign(new THREE.Mesh(islandRing(c, [0, 0.5, 0.8, 0.93, 0.95], 6), M.grass), { receiveShadow: true }));
    root.add(Object.assign(new THREE.Mesh(islandRing(c, [0.95, 0.975, 1.0, 1.02, 1.04, 1.12], 5), M.sand), { receiveShadow: true }));
  }
  root.add(Object.assign(new THREE.Mesh(islandRing(ISLE, [0, 0.4, 0.65, 0.75], 6), M.grass), { receiveShadow: true }));
  root.add(Object.assign(new THREE.Mesh(islandRing(ISLE, [0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.04, 1.12], 5), M.sand), { receiveShadow: true }));
  // ---------------- airport ----------------
  const rw = new THREE.PlaneGeometry(RUNWAY.x1 - RUNWAY.x0, RUNWAY.hw * 2).rotateX(-Math.PI / 2).rotateY(Math.PI / 2);
  { // uv: v along the runway
    const uv = rw.attributes.uv as THREE.BufferAttribute; void uv;
    const g2 = new THREE.PlaneGeometry(RUNWAY.hw * 2, RUNWAY.x1 - RUNWAY.x0).rotateX(-Math.PI / 2).rotateY(Math.PI / 2);
    b.add(g2, M.runway, new THREE.Matrix4().makeTranslation(0, D0 + 0.03, 0));
  }
  b.add(boxGeo(V(-110, D0 - 0.05, -48), V(60, D0 + 0.025, -18)), M.apron); // apron + taxiway in front of the buildings
  // runway edge lights: little posts, glowing at night (white along the edges, green at the threshold)
  for (let x = RUNWAY.x0 + 4; x <= RUNWAY.x1 - 4; x += 12) for (const s of [-1, 1]) {
    b.add(boxGeo(V(x - 0.12, D0, s * (RUNWAY.hw + 1.2) - 0.12), V(x + 0.12, D0 + 0.35, s * (RUNWAY.hw + 1.2) + 0.12)), M.steel);
    glows.push({ p: [x, D0 + 0.42, s * (RUNWAY.hw + 1.2)], r: 0.9, col: [2.4, 2.0, 1.2], tag: "runway" });
  }
  // control tower: shaft, gallery, glass cab with warm windows
  const T = TOWER;
  b.add(boxGeo(V(T.x - 2.2, D0, T.z - 2.2), V(T.x + 2.2, D0 + 13, T.z + 2.2)), M.cream);
  b.add(boxGeo(V(T.x - 3.4, D0 + 13, T.z - 3.4), V(T.x + 3.4, D0 + 13.4, T.z + 3.4)), M.white);
  const cabWin = glowMat("towerWin", 2.0, 1.55, 0.85);
  b.add(boxGeo(V(T.x - 3.0, D0 + 13.4, T.z - 3.0), V(T.x + 3.0, D0 + 15.8, T.z + 3.0)), cabWin);
  b.add(boxGeo(V(T.x - 3.5, D0 + 15.8, T.z - 3.5), V(T.x + 3.5, D0 + 16.3, T.z + 3.5)), M.roofG);
  b.add(new THREE.CylinderGeometry(0.06, 0.06, 3, 6).translate(T.x + 2, D0 + 17.8, T.z), M.steel);
  glows.push({ p: [T.x + 2, D0 + 19.4, T.z], r: 1.6, col: [3.0, 0.6, 0.5], tag: "beacon" });
  glows.push({ p: [T.x, D0 + 14.6, T.z - 3.2], r: 5, col: [1.0, 0.75, 0.4], tag: "towerwin" });
  // terminal: long low building with a band of windows
  const E = TERMINAL;
  b.add(boxGeo(V(E.x - 22, D0, E.z - 7), V(E.x + 22, D0 + 6, E.z + 7)), M.cream);
  b.add(boxGeo(V(E.x - 23, D0 + 6, E.z - 8), V(E.x + 23, D0 + 6.5, E.z + 8)), M.roofG);
  const termWin = glowMat("termWin", 1.7, 1.35, 0.8);
  for (let i = 0; i < 10; i++) b.add(boxGeo(V(E.x - 19 + i * 4, D0 + 2.2, E.z + 7), V(E.x - 16.6 + i * 4, D0 + 4.2, E.z + 7.06)), termWin);
  // hangar: a barrel roof
  const hg = new THREE.CylinderGeometry(12, 12, 30, 24, 1, true, 0, Math.PI).rotateX(Math.PI / 2).rotateY(Math.PI / 2);
  b.add(hg, M.hangar, new THREE.Matrix4().makeTranslation(-110, D0, -62));
  // trees around the airport (kept off the runway and the sets)
  const tr = rng(11);
  for (let i = 0; i < 220; i++) {
    const a = tr() * Math.PI * 2, s = 0.35 + Math.sqrt(tr()) * 0.58, x = HOME.x + Math.cos(a) * HOME.rx * s, z = HOME.z + Math.sin(a) * HOME.rz * s;
    if (Math.abs(z) < 40 || Math.hypot(x - T.x, z - T.z) < 12 || Math.abs(x - E.x) < 30 && Math.abs(z - E.z) < 24 || Math.hypot(x + 110, z + 62) < 20 || Math.abs(x - STREET.x) < 40 && Math.abs(z - STREET.z) < 30) continue;
    if (tr() < 0.45) palm(b, x, D0, z, 7 + tr() * 4, i * 7 + 3);
    else prop(b, kit, ["tree_oak", "tree_default", "tree_fat"][Math.floor(tr() * 3)], x, D0, z, 5 + tr() * 3, tr() * 6);
  }
  // the analogy street: houses on both sides of a lane along +z
  b.add(boxGeo(V(STREET.x - 3, D0 - 0.05, STREET.z - 10), V(STREET.x + 3, D0 + 0.025, STREET.z + 70)), M.apron);
  for (let i = 0; i < 7; i++) {
    house(b, STREET.x - 9, STREET.z + 4 + i * 9.5, Math.PI / 2, 7, 6, 4.2, i % 8);
    house(b, STREET.x + 9, STREET.z + 8 + i * 9.5, -Math.PI / 2, 7, 6, 4.2, (i + 3) % 8);
  }
  // destination island: a few houses and palms
  for (let i = 0; i < 10; i++) { const a = i * 0.63, x = DEST.x + Math.cos(a) * 50, z = DEST.z + Math.sin(a) * 26; house(b, x, z, a, 7, 6, 4, i % 8); }
  for (let i = 0; i < 40; i++) { const a = i * 0.9, s = 0.2 + (i % 7) / 9, x = DEST.x + Math.cos(a) * DEST.rx * s, z = DEST.z + Math.sin(a) * DEST.rz * s; palm(b, x, D0, z, 7, i + 400); }
  // ---------------- the lost beach island ----------------
  const ir = rng(23);
  for (let i = 0; i < 70; i++) { // palms along the top of the beach
    const a = ir() * Math.PI * 2, e = 0.68 + ir() * 0.1, x = ISLE.x + Math.cos(a) * ISLE.rx * e, z = ISLE.z + Math.sin(a) * ISLE.rz * e;
    if (Math.hypot(x - FIRE.x, z - FIRE.z) < 6) continue;
    palm(b, x, groundY(x, z) - 0.1, z, 7 + ir() * 4, 900 + i);
  }
  for (let i = 0; i < 160; i++) { // jungle on the top
    const a = ir() * Math.PI * 2, s = Math.sqrt(ir()) * 0.66, x = ISLE.x + Math.cos(a) * ISLE.rx * s, z = ISLE.z + Math.sin(a) * ISLE.rz * s;
    addVeg(b, ir() < 0.5 ? "round" : "fat", x, D0, z, 6 + ir() * 5, i * 13 + 5, 1);
  }
  for (let i = 0; i < 18; i++) { const a = ir() * 6.28, e = 0.92 + ir() * 0.12, x = ISLE.x + Math.cos(a) * ISLE.rx * e, z = ISLE.z + Math.sin(a) * ISLE.rz * e; if (Math.abs(x - BEACH.x) < 60 && z < ISLE.z) continue; b.add(new THREE.DodecahedronGeometry(0.8 + ir() * 1.4, 1), M.rock, new THREE.Matrix4().compose(V(x, groundY(x, z), z), new THREE.Quaternion(), V(1, 0.6, 1))); }
  // the fisherman's wreck: a broken rowing boat on its side, a mast stump
  const fy = groundY(FIRE.x, FIRE.z);
  b.add(hullGeo(5, 1.6, 0.9), M.wreck, new THREE.Matrix4().compose(V(WRECK.x, groundY(WRECK.x, WRECK.z) + 0.2, WRECK.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.9, 0.5, 0.15)), V(1, 1, 1)));
  b.add(new THREE.CylinderGeometry(0.07, 0.09, 2.2, 8), M.wreck, new THREE.Matrix4().compose(V(WRECK.x - 1.2, groundY(WRECK.x, WRECK.z) + 0.9, WRECK.z + 0.6), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.3, 0, 0.7)), V(1, 1, 1)));
  // campfire: stone ring + crossed logs (flames are cards, the glow is a sprite)
  for (let k = 0; k < 9; k++) { const a = (k / 9) * 6.28; b.add(new THREE.DodecahedronGeometry(0.16, 0), M.rock, new THREE.Matrix4().makeTranslation(FIRE.x + Math.cos(a) * 0.55, fy + 0.08, FIRE.z + Math.sin(a) * 0.55)); }
  for (const a of [0.3, 1.9, 3.4]) b.add(new THREE.CylinderGeometry(0.07, 0.08, 0.9, 8).rotateZ(Math.PI / 2 - 0.25), M.log, new THREE.Matrix4().compose(V(FIRE.x, fy + 0.15, FIRE.z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), a), V(1, 1, 1)));
  b.add(new THREE.CylinderGeometry(0.5, 0.5, 0.03, 16), M.ash, new THREE.Matrix4().makeTranslation(FIRE.x, fy + 0.02, FIRE.z));
  glows.push({ p: [FIRE.x, fy + 0.6, FIRE.z], r: 1.2, col: [1.4, 0.7, 0.25], tag: "fire" });
  // a log seat for the fisherman, coconuts
  b.add(new THREE.CylinderGeometry(0.18, 0.2, 1.4, 10).rotateZ(Math.PI / 2), M.log, new THREE.Matrix4().makeTranslation(FIRE.x + 1.3, fy + 0.18, FIRE.z + 0.75));
  for (let k = 0; k < 5; k++) b.add(new THREE.SphereGeometry(0.13, 10, 8), M.log, new THREE.Matrix4().makeTranslation(FIRE.x + 2.2 + (k % 3) * 0.25, fy + 0.12, FIRE.z + 1.3 + Math.floor(k / 3) * 0.2));
  // ---------------- interiors (far west, no shadows) ----------------
  { // cockpit: floor, walls with side windows, ceiling, bulkhead, instrument panel, windshield frame, seats
    const x0 = CK.x - 1.5, x1 = CK.x + 1.65;
    bi.add(boxGeo(V(x0, -0.1, -1.3), V(x1, 0, 1.3)), M.floorIn);
    bi.add(boxGeo(V(x0, 2.0, -1.3), V(x1, 2.1, 1.3)), M.wallIn);
    bi.add(boxGeo(V(x0 - 0.1, 0, -1.3), V(x0, 2.0, 1.3)), M.wallIn);
    for (const s of [-1, 1]) { // side walls with a window opening x 0.3..1.4, y 1.1..1.7
      const z0 = s * 1.3, z1 = s * 1.38, lo = Math.min(z0, z1), hi = Math.max(z0, z1);
      bi.add(boxGeo(V(x0, 0, lo), V(x1, 1.1, hi)), M.wallIn);
      bi.add(boxGeo(V(x0, 1.7, lo), V(x1, 2.0, hi)), M.wallIn);
      bi.add(boxGeo(V(x0, 1.1, lo), V(CK.x + 0.3, 1.7, hi)), M.wallIn);
      bi.add(boxGeo(V(CK.x + 1.4, 1.1, lo), V(x1, 1.7, hi)), M.wallIn);
    }
    bi.add(boxGeo(V(CK.x + 1.15, 0, -1.3), V(CK.x + 1.65, 0.75, 1.3)), M.metal);            // under-panel
    bi.add(boxGeo(V(CK.x + 1.15, 0.75, -1.3), V(CK.x + 1.3, 1.32, 1.3)), M.panel);          // instrument panel face (faces -x)
    bi.add(boxGeo(V(CK.x + 1.15, 1.32, -1.3), V(CK.x + 1.45, 1.38, 1.3)), M.metal);         // glare shield
    for (const z of [-1.25, -0.05, 1.25]) bi.add(boxGeo(V(CK.x + 1.4, 1.38, z - 0.05), V(CK.x + 1.5, 2.0, z + 0.05)), M.metal); // windshield posts
    bi.add(boxGeo(V(CK.x + 1.45, 1.9, -1.3), V(CK.x + 1.65, 2.0, 1.3)), M.metal);
    bi.add(boxGeo(V(CK.x + 0.85, 0.0, -0.18), V(CK.x + 1.15, 1.0, 0.18)), M.metal);          // centre pedestal (throttles)
    for (const s of [-1, 1]) { // seats
      bi.add(boxGeo(V(CK.x - 0.15, 0.0, s * 0.55 - 0.28), V(CK.x + 0.35, 0.48, s * 0.55 + 0.28)), M.seat);
      bi.add(boxGeo(V(CK.x - 0.3, 0.48, s * 0.55 - 0.28), V(CK.x - 0.15, 1.35, s * 0.55 + 0.28)), M.seat);
    }
    // radio box on the pedestal-right of the panel
    bi.add(boxGeo(V(CK.x + 1.0, 0.86, -0.32), V(CK.x + 1.15, 1.1, 0.02)), M.radio);
  }
  { // cabin: tube with seat rows (2 + 2), round windows, a bulkhead with the cockpit door at the front
    const x0 = CB.x - 6, x1 = CB.x + 6;
    bi.add(boxGeo(V(x0, -0.1, CB.z - 1.4), V(x1, 0, CB.z + 1.4)), M.floorIn);
    bi.add(boxGeo(V(x0, 2.05, CB.z - 1.4), V(x1, 2.15, CB.z + 1.4)), M.wallIn);
    for (const s of [-1, 1]) bi.add(boxGeo(V(x0, 0, CB.z + s * 1.4 - 0.05), V(x1, 2.05, CB.z + s * 1.4 + 0.05)), M.wallIn);
    bi.add(boxGeo(V(x1, 0, CB.z - 1.4), V(x1 + 0.1, 2.05, CB.z - 0.45)), M.wallIn); // bulkhead left of the door
    bi.add(boxGeo(V(x1, 0, CB.z + 0.45), V(x1 + 0.1, 2.05, CB.z + 1.4)), M.wallIn);
    bi.add(boxGeo(V(x1, 1.85, CB.z - 0.45), V(x1 + 0.1, 2.05, CB.z + 0.45)), M.wallIn);
    bi.add(boxGeo(V(x1 + 0.05, 0, CB.z - 0.45), V(x1 + 0.1, 1.85, CB.z + 0.45)), M.metal); // the closed cockpit door
    bi.add(new THREE.SphereGeometry(0.04, 8, 6), M.brass, new THREE.Matrix4().makeTranslation(x1 + 0.03, 1.0, CB.z + 0.3));
    for (let r = 0; r < 6; r++) for (const zz of [-1.0, -0.5, 0.5, 1.0]) {
      const x = CB.x + 4.8 - r * 0.95, z = CB.z + zz;
      bi.add(boxGeo(V(x - 0.25, 0.0, z - 0.22), V(x + 0.15, 0.45, z + 0.22)), M.seat);
      bi.add(boxGeo(V(x - 0.4, 0.45, z - 0.22), V(x - 0.28, 1.15, z + 0.22)), M.seat);
      bi.add(boxGeo(V(x - 0.42, 1.05, z - 0.2), V(x - 0.26, 1.15, z + 0.2)), M.seatTop);
    }
    for (let r = 0; r < 7; r++) for (const s of [-1, 1]) bi.add(new THREE.CircleGeometry(0.16, 16).rotateY(s > 0 ? Math.PI : 0), M.darkWin, new THREE.Matrix4().makeTranslation(CB.x + 5.2 - r * 0.95, 1.35, CB.z + s * 1.34));
    for (let r = 0; r < 4; r++) { bi.add(boxGeo(V(CB.x + 4.5 - r * 2.6, 2.0, CB.z - 0.15), V(CB.x + 5.1 - r * 2.6, 2.05, CB.z + 0.15)), glowMat("cabinLamp", 2.2, 1.8, 1.2)); }
  }
  { // tower room: floor, low walls, windows all round (open), console with radar scope and radio set
    bi.add(boxGeo(V(TR.x - 2.5, -0.1, TR.z - 2.5), V(TR.x + 2.5, 0, TR.z + 2.5)), M.floorIn);
    bi.add(boxGeo(V(TR.x - 2.5, 2.6, TR.z - 2.5), V(TR.x + 2.5, 2.7, TR.z + 2.5)), M.wallIn);
    for (const [ax, az, bx, bz] of [[-2.5, -2.5, 2.5, -2.4], [-2.5, 2.4, 2.5, 2.5], [-2.5, -2.5, -2.4, 2.5], [2.4, -2.5, 2.5, 2.5]]) {
      bi.add(boxGeo(V(TR.x + ax, 0, TR.z + az), V(TR.x + bx, 1.0, TR.z + bz)), M.wallIn);
      bi.add(boxGeo(V(TR.x + ax, 2.4, TR.z + az), V(TR.x + bx, 2.6, TR.z + bz)), M.wallIn);
    }
    for (const [x, z] of [[-2.45, -2.45], [2.45, -2.45], [-2.45, 2.45], [2.45, 2.45]]) bi.add(boxGeo(V(TR.x + x - 0.06, 1.0, TR.z + z - 0.06), V(TR.x + x + 0.06, 2.4, TR.z + z + 0.06)), M.metal);
    bi.add(boxGeo(V(TR.x + 1.1, 0, TR.z - 1.6), V(TR.x + 1.8, 0.95, TR.z + 1.6)), M.console);           // console
    bi.add(boxGeo(V(TR.x + 1.3, 0.95, TR.z - 0.45), V(TR.x + 1.6, 1.35, TR.z + 0.45)), M.metal);        // scope housing
    bi.add(boxGeo(V(TR.x + 1.2, 0.95, TR.z + 0.7), V(TR.x + 1.5, 1.2, TR.z + 1.3)), M.radio);           // radio set
    bi.add(boxGeo(V(TR.x - 0.1, 0.0, TR.z + 0.1), V(TR.x + 0.3, 0.48, TR.z + 0.6)), M.seat);            // chair
  }
  { // globe set: a stand under the globe (globe itself is dynamic: it turns)
    bi.add(new THREE.CylinderGeometry(0.06, 0.06, 0.6, 8).translate(GL.x, 0.0, GL.z), M.brass);
  }
  b.build(root, true);
  bi.build(root, false);

  // ---------------- dynamic pieces ----------------
  const plane = buildPlane();
  root.add(plane.g);
  const searchPlanes: THREE.Group[] = [];
  for (let i = 0; i < 6; i++) { const p = buildPlane(true); p.g.scale.setScalar(0.55); p.g.visible = false; root.add(p.g); searchPlanes.push(p.g); p.gear.visible = false; }
  const boats: Boat[] = [];
  const br = rng(41);
  for (let i = 0; i < 12; i++) {
    const g = new THREE.Group();
    const big = i === 0, L = big ? 7 : 5 + br() * 2;
    const hm = [M.paintB, M.paintR, M.paintW][i % 3];
    const hull = new THREE.Mesh(hullGeo(L, big ? 2.4 : 1.8, 1.0), hm); hull.castShadow = true; hull.receiveShadow = true; g.add(hull);
    const cab = new THREE.Mesh(boxGeo(V(-1.4, 0.9, -0.7), V(0.2, 2.1, 0.7)), M.paintW); cab.castShadow = true; g.add(cab);
    const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 2.6, 6).translate(-0.6, 3.2, 0), M.wood); g.add(mast);
    if (big) { const deck = new THREE.Mesh(boxGeo(V(0.2, 0.95, -0.9), V(3.2, 1.05, 0.9)), M.wood); g.add(deck); }
    const x = i === 0 ? SEARCH.x : SEARCH.x - 60 + br() * 200, z = i === 0 ? SEARCH.z : SEARCH.z + 20 + br() * 260;
    g.position.set(x, 0, z); g.rotation.y = i === 0 ? Math.PI / 2 : br() * 6.28; g.visible = false;
    root.add(g); boats.push({ g, x, z, ph: br() * 6 });
  }
  // compass (cockpit): dial facing -x on the glare shield, the needle spins about the x axis
  const dial = new THREE.Mesh(new THREE.CircleGeometry(0.075, 32).rotateY(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: dialTex("compass", false), color: new THREE.Color(0.95, 0.9, 0.8) }));
  dial.position.set(CK.x + 1.13, 1.43, 0); root.add(dial);
  const housing = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.08, 24).rotateZ(Math.PI / 2), M.metal); housing.position.set(CK.x + 1.18, 1.43, 0); root.add(housing);
  const needle = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.12).rotateY(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: needleTex("compass", true), transparent: true, alphaTest: 0.5 }));
  needle.position.set(CK.x + 1.125, 1.43, 0); needle.layers.set(NOINK); root.add(needle);
  // fuel gauge on the panel face
  const fdial = new THREE.Mesh(new THREE.CircleGeometry(0.07, 32).rotateY(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: dialTex("fuel", true), color: new THREE.Color(0.95, 0.9, 0.8) }));
  fdial.position.set(CK.x + 1.148, 1.18, -0.42); root.add(fdial);
  const fuelNeedle = new THREE.Mesh(new THREE.PlaneGeometry(0.02, 0.1).rotateY(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: needleTex("fuel", false), transparent: true, alphaTest: 0.5 }));
  fuelNeedle.position.set(CK.x + 1.144, 1.18, -0.42); fuelNeedle.layers.set(NOINK); root.add(fuelNeedle);
  // radar scope: a canvas redrawn every frame (world.ts), glowing green
  const radar = radarTexCanvas();
  const scope = new THREE.Mesh(new THREE.CircleGeometry(0.3, 40).rotateY(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: radar.t, color: new THREE.Color(1.6, 1.6, 1.6) }));
  scope.position.set(TR.x + 1.28, 1.15, TR.z); scope.layers.set(NOINK); root.add(scope);
  // the globe
  const globe = new THREE.Mesh(new THREE.SphereGeometry(1.2, 48, 32), twoTone(new THREE.MeshLambertMaterial({ map: globeTex() })));
  globe.position.set(GL.x, 1.6, GL.z); globe.rotation.z = 0.0; root.add(globe);
  // luggage pile on the beach (part 2): suitcases and bags
  const pile = new THREE.Group(); pile.position.set(PILE.x, groundY(PILE.x, PILE.z), PILE.z); root.add(pile);
  const pr = rng(51);
  for (let i = 0; i < 22; i++) {
    const w2 = 0.5 + pr() * 0.35, h2 = 0.18 + pr() * 0.12, d2 = 0.35 + pr() * 0.15, x = (pr() - 0.5) * 2.4, z = (pr() - 0.5) * 1.4, y = Math.floor(i / 8) * 0.24;
    const m = new THREE.Mesh(boxGeo(V(-w2 / 2, 0, -d2 / 2), V(w2 / 2, h2, d2 / 2)), [M.leather, M.case2, M.case3, M.case4][i % 4]);
    m.position.set(x * (1 - y), y, z * (1 - y)); m.rotation.y = pr() * 3; m.castShadow = true; pile.add(m);
  }
  pile.visible = false;
  // the salesman's suitcase by the fire (part 2), its lid opens to show horseshoe magnets; a small compass on the sand
  const sc = new THREE.Group(); const scx = FIRE.x - 1.6, scz = FIRE.z + 0.55; sc.position.set(scx, groundY(scx, scz), scz); root.add(sc);
  sc.add(Object.assign(new THREE.Mesh(boxGeo(V(-0.32, 0, -0.2), V(0.32, 0.16, 0.2)), M.leather), { castShadow: true }));
  const lid = new THREE.Group(); lid.position.set(0, 0.16, 0.2); sc.add(lid);
  lid.add(new THREE.Mesh(boxGeo(V(-0.32, 0, -0.4), V(0.32, 0.05, 0)), M.leather));
  const magnets = new THREE.Group(); sc.add(magnets);
  for (let i = 0; i < 10; i++) {
    const hs = new THREE.TorusGeometry(0.045, 0.016, 8, 16, Math.PI).rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(hs, M.magnet); m.position.set(-0.24 + (i % 5) * 0.12, 0.17, -0.09 + Math.floor(i / 5) * 0.16); m.rotation.y = (i % 2) * Math.PI; magnets.add(m);
    for (const s of [-1, 1]) { const tip = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.03), M.steel); tip.position.set(m.position.x + s * 0.045, 0.17, m.position.z + (i % 2 ? -0.02 : 0.02)); magnets.add(tip); }
  }
  const sandCompass = new THREE.Group(); const ccx = FIRE.x - 1.05, ccz = FIRE.z + 0.35; sandCompass.position.set(ccx, groundY(ccx, ccz) + 0.03, ccz); root.add(sandCompass);
  sandCompass.add(new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.04, 24), M.brass));
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.078, 32).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ map: dialTex("compass", false) })); face.position.y = 0.021; sandCompass.add(face);
  const sandNeedle = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.13).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: needleTex("compass", true), transparent: true, alphaTest: 0.5 }));
  sandNeedle.position.y = 0.024; sandNeedle.layers.set(NOINK); sandCompass.add(sandNeedle);
  void PARK;
  return { plane, searchPlanes, boats, needle, fuelNeedle, radar, globe, pile, lid, magnets, sandNeedle, sandCompass, glows };
};

/** radar scope drawing: sweep angle a (rad), blip strength 0..1 at a fixed bearing */
export const drawRadar = (c: HTMLCanvasElement, a: number, blip: number) => {
  const g = c.getContext("2d")!, R = 128;
  g.fillStyle = "#06180c"; g.fillRect(0, 0, 256, 256);
  g.strokeStyle = "rgba(90,220,120,0.35)"; g.lineWidth = 2;
  for (const r of [40, 80, 120]) { g.beginPath(); g.arc(R, R, r, 0, 6.3); g.stroke(); }
  g.beginPath(); g.moveTo(R, 8); g.lineTo(R, 248); g.moveTo(8, R); g.lineTo(248, R); g.stroke();
  for (let i = 0; i < 30; i++) { const aa = a - i * 0.03; g.strokeStyle = `rgba(110,255,150,${0.5 * (1 - i / 30)})`; g.lineWidth = 4; g.beginPath(); g.moveTo(R, R); g.lineTo(R + Math.cos(aa) * 120, R + Math.sin(aa) * 120); g.stroke(); }
  // the home island echo near the centre
  g.fillStyle = "rgba(110,255,150,0.45)"; g.beginPath(); g.ellipse(R - 6, R + 4, 16, 9, 0, 0, 6.3); g.fill();
  if (blip > 0) { g.fillStyle = `rgba(200,255,210,${blip})`; g.beginPath(); g.arc(R + 62, R - 44, 7 + 3 * blip, 0, 6.3); g.fill(); }
};
