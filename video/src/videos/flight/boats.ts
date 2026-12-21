// Search boats for "The Flight That Disappeared" (detail pass after review): painted plank hulls with antifouling,
// a boot stripe and a rubbing strake, plank decks, gunwale rails, a wheelhouse with framed windows and a door,
// an overhanging roof with a searchlight and horn, a mast with a crossbar and lamp, a life ring, fenders, crates,
// a coiled rope and a fish box. Local frame: bow toward +x, deck y = 1.17 (stern) .. 1.37 (bow), wheelhouse x -1.4..0.2.
import * as THREE from "three";
import { V, lam, boxGeo } from "./build";
import { ctex } from "./paint";

const HULL_COLS: Record<string, [string, string]> = { blue: ["#3f6fb5", "#2f548c"], red: ["#c8563a", "#9a3f2a"], white: ["#efe9dc", "#c9c1b0"] };

/** hull sides: uv = metres (x, y); 2 m x 1.6 m tile, canvas bottom = y -0.4 */
const hullTex = (key: string) => ctex("boatHull" + key, 512, 512, (g, r) => {
  const [c, d] = HULL_COLS[key];
  const Y = (y: number) => 512 - ((y + 0.4) / 1.6) * 512;
  g.fillStyle = c; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = d; g.lineWidth = 2; for (let y = 0.33; y < 0.86; y += 0.13) { g.beginPath(); g.moveTo(0, Y(y)); g.lineTo(512, Y(y)); g.stroke(); }   // planks
  g.fillStyle = "rgba(255,255,255,0.10)"; for (let y = 0.33; y < 0.86; y += 0.13) g.fillRect(0, Y(y) + 1, 512, 3);
  g.fillStyle = "#7a2e24"; g.fillRect(0, Y(0.24), 512, 512 - Y(0.24));            // antifouling below the waterline
  g.fillStyle = "#f4efe4"; g.fillRect(0, Y(0.32), 512, Y(0.24) - Y(0.32));         // boot stripe
  g.fillStyle = "#5a3a26"; g.fillRect(0, Y(1.0), 512, Y(0.86) - Y(1.0));           // rubbing strake
  g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(0, Y(1.0), 512, 4);
  for (let k = 0; k < 14; k++) {                                                    // rust / weather streaks from the strake
    const x = r() * 512, L = 30 + r() * 90, gr = g.createLinearGradient(0, Y(0.86), 0, Y(0.86) + L);
    gr.addColorStop(0, "rgba(110,60,30,0.45)"); gr.addColorStop(1, "rgba(110,60,30,0)"); g.fillStyle = gr; g.fillRect(x, Y(0.86), 2 + r() * 3, L);
  }
  for (let k = 0; k < 1500; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.06)"; g.fillRect(r() * 512, r() * Y(0.3), 2, 2); }
  g.fillStyle = "rgba(60,80,50,0.35)"; for (let k = 0; k < 40; k++) g.fillRect(r() * 512, Y(0.3) + r() * 6, 6 + r() * 20, 3);   // weed line
});
const deckTex = () => ctex("boatDeck", 512, 512, (g, r) => {
  g.fillStyle = "#b08a60"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) { const k = Math.round(r() * 20 - 10); g.fillStyle = `rgb(${176 + k},${138 + k},${96 + k})`; g.fillRect(0, i * 64 + 2, 512, 60); }
  g.fillStyle = "#4a3424"; for (let i = 0; i <= 8; i++) g.fillRect(0, i * 64 - 2, 512, 4);                         // caulking
  for (let k = 0; k < 400; k++) { g.strokeStyle = "rgba(90,60,35,0.25)"; g.lineWidth = 1; const y = r() * 512, x = r() * 512; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 30 + r() * 60, y + (r() - 0.5) * 3); g.stroke(); }
  for (let k = 0; k < 30; k++) { g.fillStyle = "#3a2a1e"; g.beginPath(); g.arc(r() * 512, Math.floor(r() * 8) * 64 + 32, 2.5, 0, 6.3); g.fill(); } // nail heads
});
/** wheelhouse wall: white planking, two framed windows (dark glass with a sky glint), a vent, rust under the sills */
const houseTex = (key: string, door: boolean) => ctex("boatHouse" + key, 512, 512, (g, r) => {
  g.fillStyle = "#f0ebe0"; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(120,110,95,0.45)"; g.lineWidth = 2; for (let y = 40; y < 512; y += 42) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); }
  g.fillStyle = "#2f548c"; g.fillRect(0, 0, 512, 26); g.fillRect(0, 486, 512, 26);
  const win = (x: number, y: number, w: number, h: number) => {
    g.fillStyle = "#5a3a26"; g.fillRect(x - 10, y - 10, w + 20, h + 20);
    const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, "#2a3a4c"); gr.addColorStop(0.5, "#40566e"); gr.addColorStop(1, "#1c2834");
    g.fillStyle = gr; g.fillRect(x, y, w, h);
    g.fillStyle = "rgba(220,235,255,0.35)"; g.beginPath(); g.moveTo(x + w * 0.15, y + h); g.lineTo(x + w * 0.45, y); g.lineTo(x + w * 0.6, y); g.lineTo(x + w * 0.3, y + h); g.fill();
    g.fillStyle = "#5a3a26"; g.fillRect(x + w / 2 - 3, y, 6, h);
    const gr2 = g.createLinearGradient(0, y + h + 10, 0, y + h + 70); gr2.addColorStop(0, "rgba(120,70,40,0.4)"); gr2.addColorStop(1, "rgba(120,70,40,0)");
    g.fillStyle = gr2; for (let k = 0; k < 4; k++) g.fillRect(x + r() * w, y + h + 10, 3, 60);
  };
  if (door) { win(300, 90, 160, 130); g.fillStyle = "#5a3a26"; g.fillRect(60, 80, 160, 406); g.fillStyle = "#8a5a38"; g.fillRect(72, 92, 136, 394); win(100, 120, 80, 90); g.fillStyle = "#d8b25a"; g.beginPath(); g.arc(190, 300, 9, 0, 6.3); g.fill(); }
  else { win(50, 90, 180, 140); win(282, 90, 180, 140); for (let i = 0; i < 6; i++) { g.fillStyle = "#8a8478"; g.fillRect(200 + i * 20, 380, 10, 50); } }
  for (let k = 0; k < 1200; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.05)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
});
const ringTex = () => ctex("lifeRing", 256, 32, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#f2eee6" : "#d8402e"; g.fillRect(i * 32, 0, 32, 32); } });
const crateTex = () => ctex("fishCrate", 256, 256, (g, r) => {
  g.fillStyle = "#a07a50"; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "#6a4a30"; for (let i = 0; i < 4; i++) g.fillRect(0, i * 64 + 58, 256, 6); g.fillRect(0, 0, 14, 256); g.fillRect(242, 0, 14, 256);
  for (let k = 0; k < 200; k++) { g.fillStyle = "rgba(60,40,20,0.2)"; g.fillRect(r() * 256, r() * 256, 20, 1); }
});

const T = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(x, y, z);
const mesh = (g: THREE.Group, geo: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], shadow = true) => { const o = new THREE.Mesh(geo, m); o.castShadow = shadow; o.receiveShadow = true; g.add(o); return o; };
const rod = (g: THREE.Group, m: THREE.Material, a: THREE.Vector3, c: THREE.Vector3, r: number) => {
  const L = a.distanceTo(c), q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), c.clone().sub(a).normalize());
  const geo = new THREE.CylinderGeometry(r, r, L, 6); geo.applyMatrix4(new THREE.Matrix4().compose(a.clone().add(c).multiplyScalar(0.5), q, V(1, 1, 1)));
  return mesh(g, geo, m, false);
};

/** same hull profile as before (bow +x), with hull-side and wall materials separated */
export const hullGeo2 = (len: number, beam: number, dep: number) => {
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

export const buildBoat = (big: boolean, col: "blue" | "red" | "white", L: number, r: () => number) => {
  const g = new THREE.Group();
  const beam = big ? 2.4 : 1.8, dep = 1.0, half = L / 2 + 0.4;
  const hullTx = hullTex(col).clone(); hullTx.needsUpdate = true; hullTx.repeat.set(0.5, 1 / 1.6); hullTx.offset.set(0, 0.25);
  const side = lam("boatHullTex" + col, () => ({ map: hullTx })), wall = lam("boatHullWall" + col, () => ({ color: HULL_COLS[col][1] }));
  mesh(g, hullGeo2(L, beam, dep), [side, wall]);
  const zE = (x: number) => (beam / 2 + 0.15) * (1 - 0.5 * (Math.abs(x) / half) ** 2.2) - 0.06;   // inside of the gunwale at x
  const yD = (x: number) => dep + 0.17 + 0.2 * ((x + L / 2) / (L + 0.4));                           // deck height at x (hull top incl. bevel + 0.02)
  // plank deck: a strip of quads following the gunwale
  { const pos: number[] = [], uv: number[] = [], n = 24;
    for (let i = 0; i < n; i++) {
      const x0 = -L / 2 + 0.1 + (i / n) * (L + 0.1), x1 = -L / 2 + 0.1 + ((i + 1) / n) * (L + 0.1);
      const q = [[x0, -zE(x0)], [x1, zE(x1)], [x1, -zE(x1)], [x0, -zE(x0)], [x0, zE(x0)], [x1, zE(x1)]];   // wound to face up
      for (const [x, z] of q) { pos.push(x, yD(x), z); uv.push(x / 1.6, z / 1.6); }
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.computeVertexNormals();
    mesh(g, geo, lam("boatDeck", () => ({ map: deckTex() })), false); }
  const trim = lam("boatTrim", () => ({ color: "#5a3a26" })), steel = lam("boatSteel", () => ({ color: "#9aa0a8" })), dark = lam("boatDark", () => ({ color: "#2a2c30" }));
  const white = lam("boatWhite2", () => ({ color: "#efe9dc" }));
  // gunwale rails: posts + a top rail each side, from the wheelhouse to the bow
  for (const s of [-1, 1]) {
    const xs: number[] = []; for (let x = -L / 2 + 0.3; x < L / 2 - 0.2; x += 0.6) xs.push(x);
    for (const x of xs) rod(g, steel, V(x, yD(x), s * zE(x)), V(x, yD(x) + 0.5, s * zE(x)), 0.022);
    for (let i = 0; i < xs.length - 1; i++) { const a = xs[i], b = xs[i + 1]; rod(g, steel, V(a, yD(a) + 0.5, s * zE(a)), V(b, yD(b) + 0.5, s * zE(b)), 0.025); rod(g, steel, V(a, yD(a) + 0.25, s * zE(a)), V(b, yD(b) + 0.25, s * zE(b)), 0.015); }
    for (const x of [-L / 4, 0.4, L / 4]) { const f = mesh(g, new THREE.CapsuleGeometry(0.1, 0.25, 4, 8), lam("fender", () => ({ color: "#e8e2d4" })), false); f.position.set(x, dep - 0.15, s * (zE(x) + 0.17)); }
  }
  // wheelhouse: four textured walls (front windows face the bow), an overhanging roof
  const hx0 = -1.4, hx1 = 0.2, hz = 0.7, hy0 = 0.95, hy1 = 2.1;
  const front = lam("boatHouseF", () => ({ map: houseTex("F", false) })), sideM = lam("boatHouseS", () => ({ map: houseTex("S", true) }));
  // boxGeo faces in order: +z, -z, -x, +x, +y (6 verts each): doors on the sides, windows fore and aft
  const wh = boxGeo(V(hx0, hy0, -hz), V(hx1, hy1, hz));
  [0, 1, 2, 3, 4].forEach((i) => wh.addGroup(i * 6, 6, i));
  mesh(g, wh, [sideM, sideM, front, front, white]);
  mesh(g, boxGeo(V(hx0 - 0.15, hy1, -hz - 0.15), V(hx1 + 0.2, hy1 + 0.1, hz + 0.15)), lam("boatRoof", () => ({ color: "#2f548c" })));
  mesh(g, boxGeo(V(hx0 - 0.12, hy1 + 0.1, -hz - 0.12), V(hx1 + 0.17, hy1 + 0.13, hz + 0.12)), white, false);
  { const sl = new THREE.Group(); sl.position.set(hx1 - 0.15, hy1 + 0.13, 0.35); g.add(sl);       // searchlight
    mesh(sl, new THREE.CylinderGeometry(0.03, 0.05, 0.2, 8).translate(0, 0.1, 0), dark, false);
    mesh(sl, new THREE.CylinderGeometry(0.12, 0.1, 0.22, 12).rotateZ(Math.PI / 2).translate(0, 0.3, 0), steel, false);
    mesh(sl, new THREE.CircleGeometry(0.1, 12).rotateY(Math.PI / 2).translate(0.112, 0.3, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.3, 1.25, 1.05) }), false); }
  mesh(g, new THREE.ConeGeometry(0.07, 0.25, 10, 1, true).rotateZ(-Math.PI / 2).translate(hx1 - 0.2, hy1 + 0.3, -0.35), steel, false);   // horn
  // mast with crossbar, lamp and a pennant line
  const mx = -0.6;
  rod(g, trim, V(mx, hy1 + 0.13, 0), V(mx, hy1 + 2.4, 0), 0.05);
  rod(g, trim, V(mx, hy1 + 1.6, -0.6), V(mx, hy1 + 1.6, 0.6), 0.03);
  mesh(g, new THREE.SphereGeometry(0.07, 10, 8).translate(mx, hy1 + 2.45, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.4, 1.3, 1.0) }), false);
  rod(g, dark, V(mx, hy1 + 2.35, 0), V(L / 2 + 0.2, yD(L / 2) + 0.5, 0), 0.008);
  rod(g, dark, V(mx, hy1 + 2.35, 0), V(-L / 2 + 0.1, yD(-L / 2) + 0.5, 0), 0.008);
  // life ring on the wheelhouse side, a coiled rope, crates and a fish box on the aft deck
  for (const s of [-1, 1]) { const ring = mesh(g, new THREE.TorusGeometry(0.22, 0.06, 8, 24), lam("lifeRing", () => ({ map: ringTex() })), false); ring.position.set(-0.6, 1.55, s * (hz + 0.07)); }
  { const rope = mesh(g, new THREE.TorusGeometry(0.22, 0.04, 6, 20).rotateX(Math.PI / 2), lam("ropeCoil", () => ({ color: "#c8b088" })), false); rope.position.set(L / 2 - 0.9, yD(L / 2 - 0.9) + 0.04, 0.2);
    const r2 = rope.clone(); r2.scale.setScalar(0.75); r2.position.y += 0.07; g.add(r2); }
  const crate = lam("fishCrate", () => ({ map: crateTex() }));
  for (let i = 0; i < (big ? 3 : 2); i++) { const c = mesh(g, boxGeo(V(-0.25, 0, -0.2), V(0.25, 0.32, 0.2)), crate); c.position.set(-L / 2 + 0.5 + r() * 0.4, yD(-L / 2 + 0.5), -0.25 + i * 0.32 * (r() < 0.5 ? 1 : -1)); c.rotation.y = (r() - 0.5) * 0.5; }
  mesh(g, boxGeo(V(-L / 2 + 0.35, yD(-L / 2) , 0.25), V(-L / 2 + 0.95, yD(-L / 2) + 0.25, 0.75)), lam("fishBox", () => ({ color: "#3f8fa0" })));
  // bow cleats and a stern flag pole
  for (const s of [-1, 1]) mesh(g, boxGeo(V(L / 2 - 0.5, 0, -0.03), V(L / 2 - 0.3, 0.08, 0.03)).applyMatrix4(T(0, yD(L / 2 - 0.4), s * 0.3)), steel, false);
  rod(g, trim, V(-L / 2 + 0.05, yD(-L / 2), 0), V(-L / 2 - 0.05, yD(-L / 2) + 1.2, 0), 0.02);
  { const fl = mesh(g, new THREE.PlaneGeometry(0.4, 0.26), lam("pennant", () => ({ color: "#d8402e", side: THREE.DoubleSide })), false); fl.position.set(-L / 2 - 0.27, yD(-L / 2) + 1.05, 0); }
  return g;
};
