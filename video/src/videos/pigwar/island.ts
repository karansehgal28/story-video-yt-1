// Static scenery for "The War Over One Pig": San Juan Island (grass top + beach ring), distant shores, the farm
// (cabin, potato patch, fences), the stand-off meadow, the US landing beach, the redoubt and its cannons, the jetty,
// both camps (bell tents + flags), the hilltop flags, the hedged yard, the map easel and the grave. Flags, ships and
// the map board are dynamic and returned to world.ts.
import * as THREE from "three";
import { Batch, V, lam, boxGeo, prop, house, Kit, Ray, setSight, addVeg } from "./build";
import { ctex, rng, grassHD, beam, planksHD } from "./paint";
import { twoTone } from "./shade";
import { NOINK } from "./ink";
import { D0, ISLE, isleE, groundY, FARM, FACE, LAND, FORT, JETTY, EASEL, YARD, CAMP_UK, CAMP_US, PARTY, HILL, GRAVE, MOORED, V3 } from "./story";

// ---------------- painted textures ----------------
export const unionTex = () => ctex("flagUnion", 400, 200, (g) => {
  const W = 400, H = 200;
  g.fillStyle = "#24387a"; g.fillRect(0, 0, W, H);
  const diag = (w: number, col: string) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(0, 0); g.lineTo(W, H); g.moveTo(W, 0); g.lineTo(0, H); g.stroke(); };
  diag(40, "#f4f1ea"); diag(14, "#c8323a");
  g.fillStyle = "#f4f1ea"; g.fillRect(W / 2 - 34, 0, 68, H); g.fillRect(0, H / 2 - 34, W, 68);
  g.fillStyle = "#c8323a"; g.fillRect(W / 2 - 20, 0, 40, H); g.fillRect(0, H / 2 - 20, W, 40);
});
export const usTex = () => ctex("flagUS32", 380, 200, (g) => {
  const W = 380, H = 200, sh = H / 13;
  for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? "#f4f1ea" : "#c8323a"; g.fillRect(0, i * sh, W, sh + 0.5); }
  const cw = 0.4 * W, ch = 7 * sh;
  g.fillStyle = "#2a3a7a"; g.fillRect(0, 0, cw, ch);
  g.fillStyle = "#f4f1ea";
  for (let r = 0; r < 4; r++) for (let c = 0; c < 8; c++) { g.beginPath(); g.arc(12 + c * ((cw - 24) / 7), 14 + r * ((ch - 28) / 3), 4.2, 0, Math.PI * 2); g.fill(); }
});
const soilTex = () => ctex("soilRows", 512, 512, (g, r) => {
  g.fillStyle = "#7a5233"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) { g.fillStyle = "#5e3c25"; g.fillRect(0, i * 64 + 40, 512, 18); g.fillStyle = "#8d6440"; g.fillRect(0, i * 64 + 6, 512, 10); }
  for (let k = 0; k < 400; k++) { g.fillStyle = r() < 0.5 ? "rgba(60,35,20,0.35)" : "rgba(160,120,80,0.3)"; g.fillRect(r() * 512, r() * 512, 3 + r() * 5, 2 + r() * 3); }
});
const sandTex = () => ctex("beachSand", 512, 512, (g, r) => {
  g.fillStyle = "#e3cf9c"; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 900; k++) { g.fillStyle = r() < 0.5 ? "rgba(190,160,110,0.35)" : "rgba(250,240,210,0.4)"; g.beginPath(); g.arc(r() * 512, r() * 512, 1 + r() * 3, 0, 6.3); g.fill(); }
});
const canvasTex = () => ctex("tentCanvas", 256, 256, (g) => {
  g.fillStyle = "#efe6d2"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 8; i++) { g.fillStyle = "rgba(150,130,100,0.18)"; g.fillRect(i * 32, 0, 3, 256); }
});
const hullTex = () => ctex("hullBands", 512, 256, (g) => {
  g.fillStyle = "#2a2422"; g.fillRect(0, 0, 512, 256);
  g.fillStyle = "#e9dcc0"; g.fillRect(0, 84, 512, 44); // gun-deck band
  g.fillStyle = "#1a1514";
  for (let i = 0; i < 14; i++) g.fillRect(14 + i * 36, 94, 18, 22); // ports
  g.fillStyle = "#6a3a2a"; g.fillRect(0, 210, 512, 46); // copper-red bottom
  for (let i = 0; i < 6; i++) { g.fillStyle = "rgba(255,255,255,0.05)"; g.fillRect(0, i * 14 + 2, 512, 2); }
});
const dirtCol = "#9a7350";

/** the map board in five states (no words, only shapes): 0 plain + treaty scroll, 1 a line "down the middle",
 *  2 both channels lit, 3 the island ringed, 4 Haro chosen, island American */
export const mapTex = (state: number) => ctex("mapBoard" + state, 750, 1100, (g, r) => {
  const W = 750, H = 1100;
  g.fillStyle = "#ead9b0"; g.fillRect(0, 0, W, H);
  const gr = g.createRadialGradient(W / 2, H / 2, 200, W / 2, H / 2, 720); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(120,80,30,0.35)");
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  // sea
  g.fillStyle = "#9cc6d6"; g.fillRect(40, 210, W - 80, H - 260);
  const land = (pts: [number, number][], col: string) => {
    g.fillStyle = col; g.strokeStyle = "#5a4030"; g.lineWidth = 6; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill(); g.stroke();
  };
  // Vancouver Island (left), the mainland (right), San Juan in between
  land([[40, 210], [210, 210], [240, 330], [220, 470], [250, 620], [215, 780], [235, 930], [200, 1050], [40, 1050]], "#a9c98a");
  land([[710, 210], [560, 210], [520, 320], [545, 470], [505, 600], [540, 760], [515, 900], [545, 1050], [710, 1050]], "#a9c98a");
  const isle: [number, number][] = [[338, 520], [398, 498], [430, 560], [420, 640], [380, 690], [335, 660], [322, 590]];
  land(isle, state === 4 ? "#a9bfe8" : "#c7d98f");
  // little hills / trees on the lands
  for (let k = 0; k < 40; k++) { const x = r() < 0.5 ? 60 + r() * 130 : 570 + r() * 120, y = 240 + r() * 780; g.fillStyle = "#7fa865"; g.beginPath(); g.arc(x, y, 6 + r() * 6, 0, 6.3); g.fill(); }
  // channels: Haro (left, x ~275) and Rosario (right, x ~470)
  const chan = (x0: number, col: string, w: number) => { g.strokeStyle = col; g.lineWidth = w; g.lineCap = "round"; g.beginPath(); g.moveTo(x0, 240); g.bezierCurveTo(x0 + 20, 450, x0 - 20, 700, x0, 1020); g.stroke(); };
  if (state >= 2) { chan(276, state === 4 ? "rgba(255,210,80,0.95)" : "rgba(255,225,120,0.9)", 46); if (state < 4) chan(474, "rgba(255,225,120,0.9)", 46); }
  if (state === 1) { g.setLineDash([26, 18]); chan(375, "#c8323a", 10); g.setLineDash([]); }
  if (state >= 2) { g.setLineDash([26, 18]); chan(276, "#c8323a", 9); if (state < 4) chan(474, "#c8323a", 9); g.setLineDash([]); }
  if (state === 3) { g.strokeStyle = "#c8323a"; g.lineWidth = 9; g.beginPath(); g.ellipse(376, 594, 92, 130, 0.1, 0, Math.PI * 2); g.stroke(); }
  if (state === 4) { // a little US flag planted on the island
    g.fillStyle = "#5a4030"; g.fillRect(372, 520, 6, 110);
    const fw = 86, fh = 52, sh = fh / 7;
    for (let i = 0; i < 7; i++) { g.fillStyle = i % 2 ? "#f4f1ea" : "#c8323a"; g.fillRect(378, 520 + i * sh, fw, sh + 0.5); }
    g.fillStyle = "#2a3a7a"; g.fillRect(378, 520, 36, 4 * sh);
  }
  // compass rose
  g.strokeStyle = "#5a4030"; g.lineWidth = 4; g.beginPath(); g.arc(640, 980, 34, 0, 6.3); g.stroke();
  g.fillStyle = "#c8323a"; g.beginPath(); g.moveTo(640, 935); g.lineTo(652, 980); g.lineTo(628, 980); g.closePath(); g.fill();
  // treaty scroll pinned at the top (squiggles, no words)
  g.fillStyle = "#f6ecd2"; g.strokeStyle = "#5a4030"; g.lineWidth = 5;
  g.beginPath(); g.rect(150, 40, 450, 140); g.fill(); g.stroke();
  for (const x of [150, 600]) { g.beginPath(); g.ellipse(x, 110, 16, 74, 0, 0, 6.3); g.fillStyle = "#e2cfa4"; g.fill(); g.stroke(); }
  g.strokeStyle = "rgba(70,50,40,0.6)"; g.lineWidth = 5;
  for (let i = 0; i < 4; i++) { g.beginPath(); for (let x = 190; x < 560; x += 8) g.lineTo(x, 78 + i * 24 + 3 * Math.sin(x * 0.15 + i)); g.stroke(); }
  g.fillStyle = "#b8323a"; g.beginPath(); g.arc(560, 160, 18, 0, 6.3); g.fill(); // wax seal
});

// ---------------- geometry helpers ----------------
/** island top (grass) + beach ring as one radial mesh pair */
const islandGeo = () => {
  const N = 160, rings = [0, 0.5, 0.8, 0.93, 0.95];
  const top: number[] = [], beach: number[] = [], tuv: number[] = [], buv: number[] = [];
  const P = (s: number, a: number): [number, number] => [ISLE.x + Math.cos(a) * ISLE.rx * s, ISLE.z + Math.sin(a) * ISLE.rz * s];
  const tri = (out: number[], uv: number[], pts: [number, number, number][], uvs: (p: [number, number, number]) => [number, number]) => { for (const q of pts) { out.push(...q); uv.push(...uvs(q)); } };
  const tuvF = (q: [number, number, number]): [number, number] => [q[0] / 6, q[2] / 6];
  for (let i = 0; i < N; i++) {
    const a0 = (i / N) * Math.PI * 2, a1 = ((i + 1) / N) * Math.PI * 2;
    for (let r = 0; r < rings.length - 1; r++) {
      const [x00, z00] = P(rings[r], a0), [x01, z01] = P(rings[r], a1), [x10, z10] = P(rings[r + 1], a0), [x11, z11] = P(rings[r + 1], a1);
      tri(top, tuv, [[x00, D0, z00], [x11, D0, z11], [x10, D0, z10], [x00, D0, z00], [x01, D0, z01], [x11, D0, z11]], tuvF);
    }
    const bs = [0.95, 0.975, 1.0, 1.02, 1.04, 1.12];
    for (let r = 0; r < bs.length - 1; r++) {
      const q = (s: number, a: number): [number, number, number] => { const [x, z] = P(s, a); return [x, groundY(x, z), z]; };
      tri(beach, buv, [q(bs[r], a0), q(bs[r + 1], a1), q(bs[r + 1], a0), q(bs[r], a0), q(bs[r], a1), q(bs[r + 1], a1)], (p) => [p[0] / 5, p[2] / 5]);
    }
  }
  const mk = (pos: number[], uv: number[]) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.computeVertexNormals();
    return g;
  };
  return { top: mk(top, tuv), beach: mk(beach, buv) };
};
/** ship hull profile extruded across the beam; bow toward +x */
const hullGeo = (len: number, beam: number, dep: number) => {
  const s = new THREE.Shape();
  s.moveTo(-len / 2, dep); s.lineTo(-len / 2 + 0.6, 0.2); s.quadraticCurveTo(0, -0.3, len / 2 - 3, 0.1); s.quadraticCurveTo(len / 2, 0.6, len / 2 + 0.8, dep + 0.4);
  s.lineTo(-len / 2, dep);
  const g = new THREE.ExtrudeGeometry(s, { depth: beam, bevelEnabled: true, bevelThickness: 0.5, bevelSize: 0.4, bevelSegments: 3, curveSegments: 12 });
  g.translate(0, -1.2, -beam / 2);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { // taper the beam toward bow and stern
    const x = p.getX(i), t = Math.abs(x) / (len / 2 + 0.8), k = 1 - 0.55 * t ** 2.2;
    p.setZ(i, p.getZ(i) * k);
  }
  g.computeVertexNormals();
  // uv: x along, y up for the painted bands
  const uv = g.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + len / 2) / len, (p.getY(i) + 1.6) / (dep + 2.0));
  return g;
};
const sailGeo = (w: number, h: number) => {
  const g = new THREE.PlaneGeometry(w, h, 8, 6);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / (w / 2), y = p.getY(i) / (h / 2); p.setZ(i, 0.35 * w * 0.25 * (1 - x * x) * (0.6 + 0.4 * (1 - y * y))); }
  g.computeVertexNormals();
  return g;
};

export type Flag = { mesh: THREE.Mesh; w: number; h: number; ph: number };
export type Ship = { g: THREE.Group };
export type IslandParts = { flags: Flag[]; ships: Ship[]; moored: Ship; map: THREE.MeshBasicMaterial; angelRing?: THREE.Object3D };

/** waving flag plane on a pole top at (x, y, z), flying toward +x of the pole */
const addFlag = (root: THREE.Object3D, out: Flag[], tex: THREE.Texture, x: number, y: number, z: number, w: number, yaw = 0) => {
  const h = w * 0.52;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 12, 1), lam("flag" + tex.uuid, () => ({ map: tex, side: THREE.DoubleSide })));
  m.position.set(x, y, z); m.rotation.y = yaw; m.castShadow = true; m.frustumCulled = false;
  root.add(m); out.push({ mesh: m, w, h, ph: x * 0.37 + z });
};

export const buildIsland = (root: THREE.Object3D, kit: Kit, rays: Ray[]): IslandParts => {
  setSight(rays);
  const b = new Batch(), flags: Flag[] = [];
  const M = {
    grass: lam("grassHDolive", () => ({ map: grassHD(), color: "#b2bd8c" })),
    sand: lam("beachSand", () => ({ map: sandTex() })),
    soil: lam("soilRows", () => ({ map: soilTex() })),
    dirt: lam("dirt", () => ({ color: dirtCol })),
    wood: lam("wood", () => ({ map: beam() })),
    deck: lam("planksHD", () => ({ map: planksHD() })),
    post: lam("fencePost", () => ({ color: "#8a6242" })),
    iron: twoTone(new THREE.MeshPhongMaterial({ color: "#3d414c", specular: "#8a8a8a", shininess: 60 }), 0.15),
    canvas: lam("tentCanvas", () => ({ map: canvasTex() })),
    pole: lam("flagPole", () => ({ color: "#efe6d2" })),
    potato: lam("potato", () => ({ color: "#9a6c42" })),
    hull: lam("hullBands", () => ({ map: hullTex() })),
    sail: lam("sail", () => ({ color: "#f3ead6", side: THREE.DoubleSide })),
    gold: lam("brass", () => ({ color: "#c9a24e" })),
    far: lam("farLand", () => ({ color: "#6f9a63" })),
    farRock: lam("farRock", () => ({ color: "#8f8a96" })),
  };
  // ---- island + distant shores ----
  const ig = islandGeo();
  for (const [g, m] of [[ig.top, M.grass], [ig.beach, M.sand]] as const) { const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; root.add(mesh); }
  // Vancouver Island to the west, the mainland to the east, mountains to the north (hazed by the fog)
  for (const [x, z, sx, sy, sz, mat] of [[-620, 80, 260, 40, 900, M.far], [640, 60, 260, 48, 900, M.far], [0, 980, 900, 140, 160, M.farRock], [-380, 760, 300, 90, 120, M.far], [420, 820, 320, 110, 140, M.farRock]] as const) {
    const g = new THREE.SphereGeometry(1, 40, 16, 0, Math.PI * 2, 0, Math.PI / 2);
    b.add(g, mat, new THREE.Matrix4().compose(V(x, -2, z), new THREE.Quaternion(), V(sx, sy, sz)));
  }
  // ---- farm: cabin, potato patch, fence, trees ----
  house(b, -7.5, 33.5, Math.PI, 6.5, 5, 3.2, 3);
  b.add(boxGeo(V(-4.6, D0 - 0.02, 25.0), V(2.8, D0 + 0.03, 29.5), 4), M.soil);
  const r = rng(77);
  for (let row = 0; row < 6; row++) for (let k = 0; k < 9; k++) {
    const x = -4.2 + k * 0.85 + (r() - 0.5) * 0.2, z = 25.4 + row * 0.75;
    if (Math.hypot(x - FARM.pig[0], z - FARM.pig[1]) < 0.7) continue;
    addVeg(b, "bush", x, D0 + 0.02, z, 0.42, x * 31 + z * 7, 1);
  }
  for (let k = 0; k < 9; k++) { // dug-up potatoes around the pig
    const a = k * 0.7, d = 0.5 + r() * 0.5;
    b.add(new THREE.SphereGeometry(0.085, 10, 8), M.potato, new THREE.Matrix4().compose(V(FARM.pig[0] + Math.cos(a) * d, D0 + 0.08, FARM.pig[1] + Math.sin(a) * d * 0.6), new THREE.Quaternion(), V(1.3, 0.9, 1)));
  }
  const fence = (x0: number, z0: number, x1: number, z1: number) => {
    const n = Math.max(2, Math.round(Math.hypot(x1 - x0, z1 - z0) / 1.6));
    for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n, z = z0 + ((z1 - z0) * i) / n; b.add(boxGeo(V(x - 0.06, D0, z - 0.06), V(x + 0.06, D0 + 1.0, z + 0.06)), M.post); }
    const yaw = Math.atan2(z1 - z0, x1 - x0), L = Math.hypot(x1 - x0, z1 - z0);
    for (const h of [0.45, 0.85]) b.add(new THREE.BoxGeometry(L, 0.07, 0.05), M.post, new THREE.Matrix4().compose(V((x0 + x1) / 2, D0 + h, (z0 + z1) / 2), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -yaw), V(1, 1, 1)));
  };
  fence(-5.0, 30.2, 3.2, 30.2); fence(-5.0, 24.4, -5.0, 30.2); fence(3.2, 30.2, 3.2, 27.5);
  for (const [n, x, z, h] of [["tree_oak", -12, 38, 6.5], ["tree_fat", 9.5, 37, 5.5], ["tree_default", 13, 31, 6], ["tree_cone", -14, 29, 7], ["tree_oak", 4, 41, 7]] as const) prop(b, kit, n, x, D0, z, h);
  prop(b, kit, "cart", 5.0, D0, 29.8, 1.1, 0.6);
  // ---- trees scattered over the island (left out where they would block a camera) ----
  const tr = rng(5);
  for (let i = 0; i < 260; i++) {
    const a = tr() * Math.PI * 2, s = Math.sqrt(tr()) * 0.9, x = ISLE.x + Math.cos(a) * ISLE.rx * s, z = ISLE.z + Math.sin(a) * ISLE.rz * s;
    if (Math.hypot(x - 2, z - 27) < 14 || Math.hypot(x - 40, z - 14) < 14 || Math.hypot(x - FORT.x, z - FORT.z) < 16 || Math.hypot(x - EASEL.x, z - EASEL.z) < 8 ||
      Math.hypot(x - YARD.x, z - YARD.z) < 12 || Math.hypot(x - PARTY.x, z - PARTY.z) < 14 || Math.hypot(x - CAMP_UK.x, z - CAMP_UK.z) < 14 || Math.hypot(x - CAMP_US.x, z - CAMP_US.z) < 14 ||
      Math.hypot(x - HILL.x, z - HILL.z) < 8 || Math.hypot(x - GRAVE.x, z - GRAVE.z) < 6 || Math.abs(x - LAND.x) < 9 && z < 34 || isleE(x, z) > 0.9) continue;
    const k = ["tree_oak", "tree_cone", "tree_cone", "tree_default", "tree_fat", "tree-high-round"][Math.floor(tr() * 6)];
    prop(b, kit, k, x, D0, z, 5 + tr() * 4, tr() * 6);
  }
  // ---- stand-off meadow: a cannon behind each line, a flag on each side ----
  const cannon = (x: number, z: number, yaw: number) => {
    const m = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, D0, z);
    b.add(boxGeo(V(-0.35, 0.35, -0.7), V(0.35, 0.62, 0.7)), M.wood, m);
    for (const s of [-1, 1]) {
      const wh = new THREE.CylinderGeometry(0.45, 0.45, 0.1, 18).rotateZ(Math.PI / 2);
      b.add(wh, M.wood, m.clone().multiply(new THREE.Matrix4().makeTranslation(s * 0.42, 0.45, 0.25)));
    }
    const br = new THREE.CylinderGeometry(0.13, 0.2, 2.1, 16).rotateX(Math.PI / 2 - 0.08);
    b.add(br, M.iron, m.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0.82, -0.45)));
    b.add(new THREE.SphereGeometry(0.21, 14, 10), M.iron, m.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0.78, 0.6)));
  };
  cannon(FACE.red + 3.4, FACE.z + 2.5, Math.PI / 2); cannon(FACE.blue - 3.4, FACE.z + 2.5, -Math.PI / 2);
  for (const [x, tex] of [[FACE.red + 4.6, unionTex()], [FACE.blue - 4.6, usTex()]] as const) {
    b.add(new THREE.CylinderGeometry(0.05, 0.06, 6, 8).translate(x, D0 + 3, FACE.z + 4.5), M.pole);
    addFlag(root, flags, tex, x + 0.9, D0 + 5.4, FACE.z + 4.5, 1.8);
  }
  // ---- US landing: two rowboats at the waterline ----
  const boat = (x: number, z: number, yaw: number) => b.add(hullGeo(5, 1.6, 0.9).scale(1, 0.7, 1), M.wood, new THREE.Matrix4().makeRotationY(yaw).setPosition(x, 0.75, z));
  boat(LAND.x - 3.2, LAND.boatZ, 0.25); boat(LAND.x + 3.4, LAND.boatZ - 0.8, -0.3);
  // ---- the redoubt: an earth ring with a gap, cannons facing the bay, the US flag ----
  for (let i = 0; i < 26; i++) {
    const a = (i / 26) * Math.PI * 2;
    if (Math.abs(a - Math.PI / 2) < 0.5) continue; // gap toward the island
    const x = FORT.x + Math.cos(a) * 8, z = FORT.z + Math.sin(a) * 6;
    b.add(new THREE.SphereGeometry(1, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.dirt, new THREE.Matrix4().compose(V(x, D0 - 0.05, z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -a), V(1.3, 1.1, 1.6)));
  }
  for (const dx of [-4, 0, 4]) cannon(FORT.x + dx, FORT.z - 4.2, 0.537);
  b.add(new THREE.CylinderGeometry(0.06, 0.08, 9, 8).translate(FORT.x - 6, D0 + 4.5, FORT.z + 4), M.pole);
  addFlag(root, flags, usTex(), FORT.x - 6 + 1.1, D0 + 8.3, FORT.z + 4, 2.2);
  for (const [x, z] of [[FORT.x + 5, FORT.z + 3], [FORT.x - 3, FORT.z + 4.5], [FORT.x + 8, FORT.z + 9]]) // dirt piles + barrels
    b.add(new THREE.SphereGeometry(0.9, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), M.dirt, new THREE.Matrix4().makeTranslation(x, D0 - 0.05, z));
  // ---- jetty ----
  const J = JETTY;
  b.add(boxGeo(V(J.x - 1.4, J.deck - 0.2, -14), V(J.x + 1.4, J.deck, 5), 2), M.deck);
  for (let z = -13.5; z <= 4; z += 2.5) for (const s of [-1, 1]) b.add(new THREE.CylinderGeometry(0.14, 0.14, 2.2, 8).translate(J.x + s * 1.3, J.deck - 1.0, z), M.post);
  for (const s of [-1, 1]) for (let z = -13.5; z <= 4; z += 2.5) b.add(boxGeo(V(J.x + s * 1.3 - 0.05, J.deck, z - 0.05), V(J.x + s * 1.3 + 0.05, J.deck + 0.9, z + 0.05)), M.post);
  for (const s of [-1, 1]) b.add(boxGeo(V(J.x + s * 1.3 - 0.04, J.deck + 0.82, -13.5), V(J.x + s * 1.3 + 0.04, J.deck + 0.9, 4)), M.post);
  prop(b, kit, "lantern", J.x + 1.25, J.deck, -13.2, 1.6);
  // ---- camps: bell tents in rows, a tall flag in each ----
  for (const [c, tex] of [[CAMP_UK, unionTex()], [CAMP_US, usTex()]] as const) {
    for (let i = 0; i < 12; i++) {
      const x = c.x + ((i % 4) - 1.5) * 6, z = c.z + (Math.floor(i / 4) - 1) * 6;
      b.add(new THREE.ConeGeometry(2.1, 3.2, 20).translate(0, 1.6, 0), M.canvas, new THREE.Matrix4().makeTranslation(x, D0, z));
      b.add(new THREE.CylinderGeometry(0.04, 0.04, 0.6, 6).translate(x, D0 + 3.4, z), M.post);
    }
    b.add(new THREE.CylinderGeometry(0.07, 0.09, 12, 8).translate(c.x + 12, D0 + 6, c.z), M.pole);
    addFlag(root, flags, tex, c.x + 12 + 1.5, D0 + 11.1, c.z, 3.0);
  }
  // ---- party ground between the camps: bunting poles ----
  const bunts = ["#c8323a", "#f4f1ea", "#2a3a7a", "#f3d35a"].map((c) => lam("bunting" + c, () => ({ color: c, side: THREE.DoubleSide })));
  for (const [x0, x1, zz] of [[-6, 6, PARTY.z + 2.5], [-6, 6, PARTY.z + 6]] as const) {
    for (const x of [x0, x1]) b.add(new THREE.CylinderGeometry(0.06, 0.07, 4.2, 8).translate(PARTY.x + x, D0 + 2.1, zz), M.post);
    const n = 22, cols = ["#c8323a", "#f4f1ea", "#2a3a7a", "#f3d35a"].map((c) => new THREE.Color(c));
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, x = PARTY.x + x0 + (x1 - x0) * u, y = D0 + 4.0 - 0.9 * 4 * u * (1 - u);
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute([x - 0.2, y, zz, x + 0.2, y, zz, x, y - 0.42, zz], 3));
      void cols; g.computeVertexNormals(); b.add(g, bunts[i % 4]);
    }
  }
  prop(b, kit, "stall-red", PARTY.x + 9, D0, PARTY.z + 5, 2.4, Math.PI);
  prop(b, kit, "stall-green", PARTY.x - 9, D0, PARTY.z + 5, 2.4, Math.PI);
  // ---- hilltop flags (shot 3) ----
  for (const [dx, tex] of [[-0.9, unionTex()], [0.9, usTex()]] as const) {
    b.add(new THREE.CylinderGeometry(0.05, 0.06, 5, 8).translate(HILL.x + dx, D0 + 2.5, HILL.z), M.pole);
    addFlag(root, flags, tex, HILL.x + dx + (dx < 0 ? -0.75 : 0.75), D0 + 4.55, HILL.z, 1.4, dx < 0 ? Math.PI : 0);
  }
  // ---- the yard: two hedges with a gap between them (camera looks down the gap along -x) ----
  for (const zz of [YARD.z - 1.6, YARD.z + 1.6]) for (let k = 0; k < 4; k++) addVeg(b, "hedge", YARD.x - 4.95 + k * 3.3, D0, zz, 1.05, k * 13 + zz, 0);
  for (const [n, x, z, h] of [["tree_oak", YARD.x - 12, YARD.z + 7, 6.5], ["tree_default", YARD.x - 10, YARD.z - 8, 6], ["tree_fat", YARD.x - 16, YARD.z, 5.5]] as const) prop(b, kit, n, x, D0, z, h);
  house(b, YARD.x - 16, YARD.z + 12, Math.PI / 2, 6, 5, 3.4, 1);
  house(b, YARD.x - 16, YARD.z - 12, Math.PI / 2, 6, 5, 3.4, 4);
  // ---- map easel ----
  const E = EASEL, bot = E.cy - E.h / 2;
  for (const [tx, fxx, dz] of [[-0.82, -1.0, -0.3], [0.82, 1.0, -0.3], [0, 0, 0.75]] as const) {
    const top = V(E.x + tx, E.cy + E.h / 2 + 0.12, E.z + 0.0), foot = V(E.x + fxx, D0, E.z + dz);
    const g = new THREE.CylinderGeometry(0.035, 0.045, top.distanceTo(foot), 8);
    const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), top.clone().sub(foot).normalize());
    b.add(g, M.wood, new THREE.Matrix4().compose(top.clone().add(foot).multiplyScalar(0.5), q, V(1, 1, 1)));
  }
  b.add(boxGeo(V(E.x - E.w / 2 - 0.05, bot - 0.08, E.z - 0.32), V(E.x + E.w / 2 + 0.05, bot, E.z - 0.12)), M.wood);
  b.add(boxGeo(V(E.x - E.w / 2 - 0.04, bot, E.z - 0.1), V(E.x + E.w / 2 + 0.04, bot + E.h, E.z - 0.06)), M.wood);
  const mapM = new THREE.MeshBasicMaterial({ map: mapTex(0), color: 0xe8e8e8 });
  const board = new THREE.Mesh(new THREE.PlaneGeometry(E.w, E.h), mapM);
  board.position.set(E.x, bot + E.h / 2, E.z - 0.112); board.rotation.y = Math.PI; board.layers.set(NOINK);
  root.add(board);
  for (const [n, x, z, h] of [["tree_oak", E.x - 6, E.z + 7, 6], ["tree_default", E.x + 6, E.z + 9, 6.5], ["plant_bushLarge", E.x + 3, E.z + 3, 1.2]] as const) prop(b, kit, n, x, D0, z, h);
  // ---- the grave ----
  b.add(new THREE.SphereGeometry(1, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.dirt, new THREE.Matrix4().compose(V(GRAVE.x, D0 - 0.02, GRAVE.z), new THREE.Quaternion(), V(0.75, 0.32, 1.1)));
  b.add(boxGeo(V(GRAVE.x - 0.06, D0, GRAVE.z + 1.0), V(GRAVE.x + 0.06, D0 + 1.15, GRAVE.z + 1.12)), M.post);
  b.add(boxGeo(V(GRAVE.x - 0.36, D0 + 0.72, GRAVE.z + 0.99), V(GRAVE.x + 0.36, D0 + 0.84, GRAVE.z + 1.13)), M.post);
  for (const [n, dx, dz] of [["flower_redA", -0.5, -0.3], ["flower_purpleA", 0.55, 0.1], ["flower_yellowA", 0.2, -0.8], ["flower_redA", -0.3, 0.6]] as const) prop(b, kit, n, GRAVE.x + dx, D0, GRAVE.z + dz, 0.35);
  b.build(root);

  // ---- ships (dynamic groups) ----
  const mkShip = (scale: number) => {
    const g = new THREE.Group(), L = 26;
    const hull = new THREE.Mesh(hullGeo(L, 7, 4.2), M.hull); hull.castShadow = true; hull.receiveShadow = true; g.add(hull);
    const deck = new THREE.Mesh(boxGeo(V(-L / 2 + 0.6, 3.0, -2.6), V(L / 2 - 2.5, 3.1, 2.6)), M.deck); g.add(deck);
    const mast = (x: number, h: number) => {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.3, h, 10).translate(x, 3 + h / 2, 0), M.wood); m.castShadow = true; g.add(m);
      for (const [y, w] of [[0.38, 9], [0.64, 7.2], [0.86, 5]] as const) {
        const yard = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, w, 8).rotateX(Math.PI / 2).translate(x, 3 + h * y, 0), M.wood); g.add(yard);
        const sail = new THREE.Mesh(sailGeo(w * 0.92, h * 0.21), M.sail); sail.position.set(x + 0.2, 3 + h * y - h * 0.11, 0); sail.rotation.y = Math.PI / 2; sail.castShadow = true; g.add(sail);
      }
    };
    mast(-6.5, 17); mast(0.5, 20); mast(7, 15);
    const bow = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, 9, 8).rotateZ(-Math.PI / 2.6).translate(L / 2 + 3, 5.2, 0), M.wood); g.add(bow);
    const ens = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.6), lam("ensign", () => ({ map: unionTex(), side: THREE.DoubleSide })));
    ens.position.set(-L / 2 - 1.6, 7.2, 0); g.add(ens);
    g.add(new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 4.5, 6).translate(-L / 2 - 0.1, 6.0, 0), M.wood));
    g.scale.setScalar(scale);
    root.add(g);
    return { g };
  };
  const ships = [0, 1, 2].map(() => mkShip(1));
  const moored = mkShip(0.55);
  moored.g.position.set(MOORED[0], 0.25, MOORED[1]); moored.g.rotation.y = Math.PI / 2;
  return { flags, ships, moored, map: mapM };
};

/** wave every flag (t in seconds) */
export const waveFlags = (flags: Flag[], t: number) => {
  for (const f of flags) {
    const p = f.mesh.geometry.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const u = (i % 13) / 12, y = i < 13 ? f.h / 2 : -f.h / 2;
      p.setXYZ(i, (u - 0.5) * f.w, y + 0.04 * f.h * u * Math.sin(t * 4 - u * 3 + f.ph), 0.14 * f.w * u * Math.sin(t * 5.5 - u * 5 + f.ph));
    }
    p.needsUpdate = true;
  }
};
export type { V3 };
