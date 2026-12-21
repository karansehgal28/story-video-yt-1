// Background detail for "The Flight That Disappeared" (rework after review: "the background has no detail").
// Airport: concrete apron with slab joints, taxi lines, a detailed terminal front (window grid, columns, canopy,
// roof sign board), tower gallery rail and antenna, ribbed hangars with doors, floodlight masts, a windsock, a fence
// by the families' field, runway edge signs, baggage carts, a fuel truck, cars, a parked light aircraft, grass tufts.
// Beach: rippled sand with shells and pebbles, driftwood, seaweed, coconuts, rock clusters, bushes and tufts at the
// tree line. Tower room: a proper interior (console racks, maps, mug, microphone, lamp) and a night view of lights.
import * as THREE from "three";
import { Batch, V, lam, boxGeo, addVeg } from "./build";
import { ctex, rng } from "./paint";
import { interiorMat } from "./shade";
import { rackTex, innerMetalTex, matTex, quiltTex } from "./detail";
import { D0, HOME, RUNWAY, TOWER, TERMINAL, PARK, ISLE, FIRE, BEACH, PILE, TR, groundY, V3 } from "./story";

type Glow = { p: V3; r: number; col: [number, number, number]; tag: string };
const T = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(x, y, z);
const TRS = (x: number, y: number, z: number, e: THREE.Euler, s = V(1, 1, 1)) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(e), s);
const rod = (b: Batch, m: THREE.Material, a: THREE.Vector3, c: THREE.Vector3, r: number, seg = 6) => {
  const L = a.distanceTo(c); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), c.clone().sub(a).normalize());
  b.add(new THREE.CylinderGeometry(r, r, L, seg), m, new THREE.Matrix4().compose(a.clone().add(c).multiplyScalar(0.5), q, V(1, 1, 1)));
};
const glowM = (key: string, r: number, g: number, b: number) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), fog: true }); m.name = key; return m; };

// ---------------- textures ----------------
const concreteTex = () => ctex("apronConcrete", 1024, 1024, (g, r) => {
  g.fillStyle = "#8a8d93"; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const k = Math.round(r() * 14 - 7); g.fillStyle = `rgb(${138 + k},${141 + k},${147 + k})`; g.fillRect(i * 256 + 2, j * 256 + 2, 252, 252); }
  for (let k = 0; k < 4000; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.07)"; g.fillRect(r() * 1024, r() * 1024, 2 + r() * 3, 2 + r() * 3); }
  for (let k = 0; k < 7; k++) { const x = r() * 1024, y = r() * 1024, gr = g.createRadialGradient(x, y, 2, x, y, 30 + r() * 60); gr.addColorStop(0, "rgba(40,36,34,0.35)"); gr.addColorStop(1, "rgba(40,36,34,0)"); g.fillStyle = gr; g.fillRect(x - 100, y - 100, 200, 200); } // oil stains
  g.strokeStyle = "rgba(40,40,46,0.6)"; g.lineWidth = 3; for (let p = 0; p <= 1024; p += 256) { g.beginPath(); g.moveTo(p, 0); g.lineTo(p, 1024); g.stroke(); g.beginPath(); g.moveTo(0, p); g.lineTo(1024, p); g.stroke(); }
  g.strokeStyle = "rgba(30,30,34,0.35)"; g.lineWidth = 1.5; for (let k = 0; k < 10; k++) { let x = r() * 1024, y = r() * 1024; g.beginPath(); g.moveTo(x, y); for (let s = 0; s < 6; s++) { x += (r() - 0.5) * 60; y += (r() - 0.5) * 60; g.lineTo(x, y); } g.stroke(); } // cracks
});
const terminalTex = () => ctex("terminalFront", 2048, 512, (g, r) => {
  // 44 m x 6 m front: cream plaster, a band of tall framed windows, columns, double doors at the centre, a dado
  g.fillStyle = "#e6d8b8"; g.fillRect(0, 0, 2048, 512);
  for (let k = 0; k < 3000; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(120,100,70,0.06)"; g.fillRect(r() * 2048, r() * 512, 3, 3); }
  g.fillStyle = "#b8a888"; g.fillRect(0, 440, 2048, 72); g.fillStyle = "#cfc0a0"; g.fillRect(0, 0, 2048, 34);
  const px = 2048 / 44;
  for (let i = 0; i < 22; i++) {
    const x0 = (1 + i * 2) * px;
    if (i === 10 || i === 11) { g.fillStyle = "#5a3f2c"; g.fillRect(x0, 190, px * 1.7, 250); g.fillStyle = "#ffd890"; g.fillRect(x0 + 10, 210, px * 1.7 / 2 - 15, 140); g.fillRect(x0 + px * 0.85 + 5, 210, px * 1.7 / 2 - 15, 140); continue; }
    g.fillStyle = "#f1ece0"; g.fillRect(x0 - 6, 104, px * 1.7 + 12, 262);
    const gr = g.createLinearGradient(0, 110, 0, 360); gr.addColorStop(0, "#ffe4a8"); gr.addColorStop(1, "#e8a85a");
    g.fillStyle = gr; g.fillRect(x0, 110, px * 1.7, 250);
    g.fillStyle = "#f1ece0"; g.fillRect(x0 + px * 0.85 - 3, 110, 6, 250); g.fillRect(x0, 220, px * 1.7, 6);
    g.fillStyle = "rgba(60,40,30,0.35)"; g.fillRect(x0 + 6, 300, px * 1.7 - 12, 60); // people/benches silhouettes band
    g.fillStyle = "#d9c9a6"; g.fillRect(x0 + px * 1.7 + 8, 34, 16, 406); // pilaster
  }
});
const corrugatedTex = () => ctex("corrugated", 512, 512, (g) => {
  for (let x = 0; x < 512; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, "#8f98a2"); gr.addColorStop(0.5, "#c2c9d1"); gr.addColorStop(1, "#7f8892"); g.fillStyle = gr; g.fillRect(x, 0, 16, 512); }
  for (let y = 0; y < 512; y += 128) { g.fillStyle = "rgba(40,40,46,0.35)"; g.fillRect(0, y, 512, 3); }
  for (let k = 0; k < 30; k++) { g.fillStyle = "rgba(140,90,60,0.15)"; g.fillRect(Math.random() * 512, Math.random() * 512, 6, 40); } // rust runs
});
const sockTex = () => ctex("windsock", 256, 64, (g) => { for (let i = 0; i < 5; i++) { g.fillStyle = i % 2 ? "#f4f1ea" : "#e0542e"; g.fillRect(i * 52, 0, 52, 64); } });
export const sandTex2 = () => ctex("beachSand3", 1024, 1024, (g, r) => {
  g.fillStyle = "#ead9a8"; g.fillRect(0, 0, 1024, 1024);
  for (let k = 0; k < 9; k++) { const x = r() * 1024, y = r() * 1024, gr = g.createRadialGradient(x, y, 10, x, y, 260); gr.addColorStop(0, r() < 0.5 ? "rgba(255,246,220,0.35)" : "rgba(200,170,120,0.25)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 1024, 1024); }
  g.lineWidth = 3; // wind ripples
  for (let k = 0; k < 260; k++) { // short, broken wind ripples in patches (not boards)
    const x0 = r() * 1024, y0 = r() * 1024, L = 40 + r() * 120, ph = r() * 6, a = (r() - 0.5) * 0.3;
    g.lineWidth = 2; g.strokeStyle = "rgba(185,155,105,0.18)"; g.beginPath();
    for (let t = 0; t <= L; t += 6) { const x = x0 + t * Math.cos(a), y = y0 + t * Math.sin(a) + Math.sin(t * 0.08 + ph) * 3; t ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    g.strokeStyle = "rgba(255,250,232,0.22)"; g.beginPath();
    for (let t = 0; t <= L; t += 6) { const x = x0 + t * Math.cos(a), y = y0 + 3 + t * Math.sin(a) + Math.sin(t * 0.08 + ph) * 3; t ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
  }
  for (let k = 0; k < 2500; k++) { g.fillStyle = r() < 0.5 ? "rgba(170,140,100,0.35)" : "rgba(255,250,235,0.5)"; g.beginPath(); g.arc(r() * 1024, r() * 1024, 0.8 + r() * 2.2, 0, 6.3); g.fill(); }
  for (let k = 0; k < 40; k++) { const x = r() * 1024, y = r() * 1024; g.fillStyle = ["#f6efe2", "#f2c9b8", "#e9dccb", "#9a8a7a"][k % 4]; g.beginPath(); g.ellipse(x, y, 5 + r() * 5, 4 + r() * 3, r() * 3, 0, 6.3); g.fill(); g.strokeStyle = "rgba(120,100,80,0.5)"; g.lineWidth = 1; g.stroke(); }
});

// ---------------- grass tufts ----------------
let tuftGeo: THREE.BufferGeometry | null = null;
const tuft = () => {
  if (tuftGeo) return tuftGeo;
  const pos: number[] = [];
  for (let k = 0; k < 7; k++) {
    const a = (k / 7) * Math.PI * 2 + k, lean = 0.25 + 0.15 * ((k * 37) % 5) / 5, h = 0.7 + 0.3 * ((k * 13) % 7) / 7, w = 0.06;
    const dx = Math.cos(a), dz = Math.sin(a), px = -dz * w, pz = dx * w;
    pos.push(-px, 0, -pz, px, 0, pz, dx * lean, h, dz * lean);
  }
  tuftGeo = new THREE.BufferGeometry(); tuftGeo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); tuftGeo.computeVertexNormals();
  return tuftGeo;
};
const tufts = (b: Batch, m: THREE.Material[], n: number, at: () => [number, number] | null, seed: number, hMin = 0.25, hMax = 0.6) => {
  const r = rng(seed);
  for (let i = 0; i < n; i++) { const p = at(); if (!p) continue; const s = hMin + (hMax - hMin) * r(); b.add(tuft(), m[i % m.length], TRS(p[0], groundY(p[0], p[1]) - 0.02, p[1], new THREE.Euler(0, r() * 6.3, 0), V(s * 1.2, s, s * 1.2))); }
};

export const buildAirportDetail = (b: Batch, glows: Glow[]) => {
  const r = rng(77);
  const M = {
    concrete: lam("apronConcrete", () => ({ map: concreteTex() })),
    yellow: lam("taxiYellow", () => ({ color: "#e8c23a" })),
    white: lam("paintWhite", () => ({ color: "#efece4" })),
    term: lam("terminalFront", () => ({ map: terminalTex() })),
    canopy: lam("canopy", () => ({ color: "#4a5a6e" })),
    pole: lam("polePaint", () => ({ color: "#9aa0aa" })),
    dark: lam("darkMetal", () => ({ color: "#2f3238" })),
    corr: lam("corrugated", () => ({ map: corrugatedTex() })),
    hdoor: lam("hangarDoor", () => ({ color: "#6f7a86" })),
    sock: lam("windsock", () => ({ map: sockTex(), side: THREE.DoubleSide })),
    sign: lam("signYellow", () => ({ color: "#e8c23a" })),
    signB: lam("signBlack", () => ({ color: "#1d1e22" })),
    red: lam("vehRed", () => ({ color: "#c8323a" })),
    cream: lam("vehCream", () => ({ color: "#efe3c4" })),
    blue: lam("vehBlue", () => ({ color: "#3f6fb5" })),
    green: lam("vehGreen", () => ({ color: "#4f7a5a" })),
    tyre: lam("vehTyre", () => ({ color: "#1e1f23" })),
    glass: lam("vehGlass", () => ({ color: "#2f3b52" })),
    tuft1: lam("tuftA", () => ({ color: "#9fd068", side: THREE.DoubleSide })),
    tuft2: lam("tuftB", () => ({ color: "#b4dc78", side: THREE.DoubleSide })),
    tuft3: lam("tuftC", () => ({ color: "#86c052", side: THREE.DoubleSide })),
    wood: lam("fenceWood", () => ({ color: "#8a6a4a" })),
    wire: lam("fenceWire", () => ({ color: "#6a6e76" })),
  };
  const box = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: THREE.Material, tile = 0) => b.add(boxGeo(V(x0, y0, z0), V(x1, y1, z1), tile), m);
  // apron re-surfaced with concrete slabs + taxi lines
  box(-110, D0 - 0.04, -48, 60, D0 + 0.03, -18, M.concrete, 5);
  for (let x = -100; x < 55; x += 0.1) { const z = -33 + 6 * Math.sin(x * 0.03); if (Math.floor(x * 10) % 2 === 0) continue; }
  box(-100, D0 + 0.031, -33.15, 58, D0 + 0.034, -32.85, M.yellow);
  for (const x of [-80, -40, 0, 40]) box(x - 0.15, D0 + 0.031, -48, x + 0.15, D0 + 0.034, -33, M.yellow);
  for (let x = -100; x < 58; x += 6) box(x, D0 + 0.031, -18.6, x + 3, D0 + 0.034, -18.4, M.white);
  // terminal: textured front, a canopy over the doors on posts, parapet, a blank sign board on the roof
  const E = TERMINAL;
  b.add(new THREE.PlaneGeometry(44, 6), M.term, T(E.x, D0 + 3, E.z + 7.08));
  box(E.x - 4, D0 + 4.4, E.z + 7, E.x + 4, D0 + 4.7, E.z + 10.5, M.canopy);
  for (const dx of [-3.7, 3.7]) rod(b, M.pole, V(E.x + dx, D0, E.z + 10.2), V(E.x + dx, D0 + 4.4, E.z + 10.2), 0.12, 10);
  box(E.x - 23, D0 + 6.5, E.z + 7.6, E.x + 23, D0 + 7.1, E.z + 8, M.white);
  box(E.x - 5, D0 + 7.1, E.z + 6.5, E.x + 5, D0 + 8.6, E.z + 6.8, M.white);
  for (const dx of [-4, 4]) rod(b, M.dark, V(E.x + dx, D0 + 6.5, E.z + 6.6), V(E.x + dx, D0 + 7.2, E.z + 6.6), 0.08);
  for (let i = 0; i < 6; i++) b.add(new THREE.CylinderGeometry(0.5, 0.5, 0.6, 12), M.dark, T(E.x - 18 + i * 2.2, D0 + 6.8, E.z - 2)); // roof vents
  // control tower: gallery rail, antenna mast, stair windows on the shaft
  const Tw = TOWER;
  for (let k = 0; k < 24; k++) { const a = (k / 24) * Math.PI * 2, x = Tw.x + Math.cos(a) * 3.35, z = Tw.z + Math.sin(a) * 3.35; rod(b, M.pole, V(x, D0 + 13.4, z), V(x, D0 + 14.4, z), 0.04); }
  b.add(new THREE.TorusGeometry(3.35, 0.05, 6, 48).rotateX(Math.PI / 2), M.pole, T(Tw.x, D0 + 14.4, Tw.z));
  for (let k = 0; k < 4; k++) box(Tw.x - 0.5, D0 + 2 + k * 3, Tw.z + 2.2, Tw.x + 0.5, D0 + 3.2 + k * 3, Tw.z + 2.25, M.glass);
  rod(b, M.dark, V(Tw.x - 2, D0 + 16.3, Tw.z - 2), V(Tw.x - 2, D0 + 19, Tw.z - 2), 0.05);
  for (let k = 0; k < 3; k++) rod(b, M.dark, V(Tw.x - 2.5, D0 + 17 + k * 0.6, Tw.z - 2), V(Tw.x - 1.5, D0 + 17 + k * 0.6, Tw.z - 2), 0.025);
  // hangars: corrugated barrel roofs with gable doors; a second one beside the first
  for (const [hx, hz] of [[-110, -62], [-150, -55]]) {
    b.add(new THREE.CylinderGeometry(12, 12, 30, 32, 1, true, 0, Math.PI).rotateX(Math.PI / 2).rotateY(Math.PI / 2), M.corr, T(hx, D0, hz));
    const gable = new THREE.CircleGeometry(12, 32, 0, Math.PI);
    b.add(gable, M.hdoor, T(hx, D0, hz + 15)); b.add(gable.clone().rotateY(Math.PI), M.corr, T(hx, D0, hz - 15));
    for (let k = -5; k <= 5; k++) box(hx + k * 2 - 0.05, D0, hz + 15.02, hx + k * 2 + 0.05, D0 + Math.sqrt(Math.max(0, 144 - (k * 2) ** 2)) - 0.2, hz + 15.12, M.dark);
    glows.push({ p: [hx, D0 + 10.5, hz + 15.6], r: 1.4, col: [2.2, 1.8, 1.1], tag: "hangarlamp" });
  }
  // parked light aircraft is added in sets.ts (dynamic group); fuel truck, baggage carts, cars
  const truck = (x: number, z: number, yaw: number) => {
    const m = (dx: number, dy: number, dz: number) => { const c = Math.cos(yaw), s = Math.sin(yaw); return [x + dx * c - dz * s, D0 + dy, z + dx * s + dz * c] as const; };
    const bx = (a: [number, number, number], s: [number, number, number], mat: THREE.Material) => { const [px, py, pz] = m(...a); b.add(new THREE.BoxGeometry(...s), mat, TRS(px, py, pz, new THREE.Euler(0, -yaw, 0))); };
    bx([2.6, 1.1, 0], [1.8, 1.6, 2.2], M.red); bx([3.0, 1.55, 0], [0.9, 0.6, 2.0], M.glass); bx([-0.6, 0.55, 0], [4.8, 0.3, 2.0], M.dark);
    const [tx, ty, tz] = m(-0.6, 1.45, 0); b.add(new THREE.CylinderGeometry(1.0, 1.0, 4.6, 20).rotateZ(Math.PI / 2), M.cream, TRS(tx, ty, tz, new THREE.Euler(0, -yaw, 0)));
    for (const [dx, dz] of [[2.6, 1.05], [2.6, -1.05], [-1.6, 1.05], [-1.6, -1.05]]) { const [wx, wy, wz] = m(dx, 0.45, dz); b.add(new THREE.CylinderGeometry(0.45, 0.45, 0.3, 14).rotateX(Math.PI / 2), M.tyre, TRS(wx, wy, wz, new THREE.Euler(0, -yaw, 0))); }
  };
  truck(30, -36, 0.4);
  for (let k = 0; k < 4; k++) { const x = -20 + k * 3.2, z = -44; box(x - 1.2, D0 + 0.5, z - 0.8, x + 1.2, D0 + 0.6, z + 0.8, M.dark); for (const s of [-1, 1]) box(x - 1.2, D0 + 0.6, z + s * 0.8 - 0.04, x + 1.2, D0 + 1.0, z + s * 0.8 + 0.04, M.pole); box(x - 0.9, D0 + 0.6, z - 0.6, x + 0.6, D0 + 1.0, z + 0.5, [M.blue, M.red, M.cream, M.green][k]); for (const dx of [-0.9, 0.9]) for (const s of [-1, 1]) b.add(new THREE.CylinderGeometry(0.22, 0.22, 0.12, 10).rotateX(Math.PI / 2), M.tyre, T(x + dx, D0 + 0.22, z + s * 0.75)); }
  for (let k = 0; k < 5; k++) { const x = -60 + k * 6, z = -82; box(x - 2.1, D0 + 0.35, z - 0.9, x + 2.1, D0 + 1.1, z + 0.9, [M.cream, M.blue, M.green, M.red, M.cream][k]); box(x - 1.1, D0 + 1.1, z - 0.8, x + 0.9, D0 + 1.7, z + 0.8, M.glass); for (const dx of [-1.4, 1.4]) for (const s of [-1, 1]) b.add(new THREE.CylinderGeometry(0.36, 0.36, 0.2, 12).rotateX(Math.PI / 2), M.tyre, T(x + dx, D0 + 0.36, z + s * 0.9)); }
  // floodlight masts along the apron
  for (const x of [-95, -55, -15, 25, 65, 105]) {
    rod(b, M.pole, V(x, D0, -49), V(x, D0 + 12, -49), 0.18, 8);
    box(x - 1.2, D0 + 12, -49.3, x + 1.2, D0 + 12.9, -48.8, M.dark);
    glows.push({ p: [x, D0 + 12.3, -48.5], r: 2.4, col: [2.4, 2.1, 1.5], tag: "flood" });
  }
  // windsock
  rod(b, M.pole, V(112, D0, -27), V(112, D0 + 6, -27), 0.07, 8);
  b.add(new THREE.CylinderGeometry(0.45, 0.2, 2.6, 16, 1, true).rotateZ(Math.PI / 2 - 0.25), M.sock, T(113.3, D0 + 5.75, -27));
  b.add(new THREE.TorusGeometry(0.45, 0.04, 6, 16).rotateY(Math.PI / 2), M.dark, T(112.05, D0 + 6.0, -27));
  // fence between the apron and the families' field (posts, three wires), runway edge signs
  for (let x = 95; x <= 170; x += 2.5) { rod(b, M.wood, V(x, D0 - 0.1, -31), V(x, D0 + 1.3, -31), 0.06, 6); }
  for (const h of [0.45, 0.85, 1.2]) rod(b, M.wire, V(95, D0 + h, -31), V(170, D0 + h, -31), 0.012, 4);
  for (let x = RUNWAY.x0 + 30; x < RUNWAY.x1; x += 60) for (const s of [-1, 1]) { const z = s * (RUNWAY.hw + 4); box(x - 0.8, D0 + 0.4, z - 0.1, x + 0.8, D0 + 1.1, z + 0.1, s > 0 ? M.sign : M.signB); for (const dx of [-0.6, 0.6]) rod(b, M.dark, V(x + dx, D0, z), V(x + dx, D0 + 0.4, z), 0.04); box(x - 0.5, D0 + 0.6, z - 0.12, x + 0.5, D0 + 0.9, z + 0.12, s > 0 ? M.signB : M.sign); }
  // grass tufts: dense in the families' field and along the runway shoulders, sparse elsewhere
  const field = () => [PARK.x - 40 + r() * 70, -46 + r() * 28] as [number, number];
  tufts(b, [M.tuft1, M.tuft2, M.tuft3], 1400, field, 5, 0.1, 0.22);
  tufts(b, [M.tuft1, M.tuft2, M.tuft3], 2600, () => { const x = RUNWAY.x0 + r() * (RUNWAY.x1 - RUNWAY.x0), s = r() < 0.5 ? -1 : 1; const z = s * (RUNWAY.hw + 1.6 + r() * 14); if (z < -17.5 && x > -112 && x < 62) return null; return [x, z]; }, 6, 0.1, 0.26);
  tufts(b, [M.tuft1, M.tuft2, M.tuft3], 2500, () => { const a = r() * 6.28, s = 0.2 + r() * 0.75, x = HOME.x + Math.cos(a) * HOME.rx * s, z = HOME.z + Math.sin(a) * HOME.rz * s; if (Math.abs(z) < 20 || (z < -17 && z > -50 && x > -112 && x < 162)) return null; return [x, z]; }, 7, 0.15, 0.35);
};

export const buildBeachDetail = (b: Batch) => {
  const r = rng(91);
  const M = {
    drift: lam("driftwood", () => ({ color: "#b8a68e" })),
    weed: lam("seaweed", () => ({ color: "#3f5a32", side: THREE.DoubleSide })),
    shell: lam("shellPink", () => ({ color: "#f2d0c2" })), shellW: lam("shellWhite", () => ({ color: "#f6efe2" })),
    coco: lam("coconut", () => ({ color: "#6a4a32" })), cocoG: lam("coconutG", () => ({ color: "#7a9a3a" })),
    rock: lam("rockB", () => ({ color: "#837364" })), rockD: lam("rockD", () => ({ color: "#5f5348" })),
    tuft1: lam("dune1", () => ({ color: "#8aa04a", side: THREE.DoubleSide })), tuft2: lam("dune2", () => ({ color: "#6a8a3a", side: THREE.DoubleSide })),
    rope: lam("rope", () => ({ color: "#c9a86a" })),
  };
  const nearBeach = () => { const x = BEACH.x - 40 + r() * 110, z = FIRE.z - 9 + r() * 18; return [x, z] as [number, number]; };
  for (let i = 0; i < 220; i++) { const [x, z] = nearBeach(), y = groundY(x, z); const s = 0.04 + r() * 0.05; b.add(new THREE.SphereGeometry(1, 8, 6), r() < 0.5 ? M.shell : M.shellW, TRS(x, y, z, new THREE.Euler(0, r() * 6, 0), V(s * 1.4, s * 0.4, s))); }
  for (let i = 0; i < 30; i++) { const [x, z] = nearBeach(), y = groundY(x, z); const L = 0.8 + r() * 2.2; b.add(new THREE.CylinderGeometry(0.06 + r() * 0.06, 0.09 + r() * 0.06, L, 7).rotateZ(Math.PI / 2), M.drift, TRS(x, y + 0.07, z, new THREE.Euler(0, r() * 6.3, (r() - 0.5) * 0.15))); if (r() < 0.5) b.add(new THREE.CylinderGeometry(0.03, 0.05, 0.5, 6).rotateZ(Math.PI / 2 - 0.6), M.drift, TRS(x + 0.3, y + 0.15, z, new THREE.Euler(0, r() * 6.3, 0))); }
  for (let i = 0; i < 40; i++) { const [x, z] = nearBeach(), y = groundY(x, z); b.add(new THREE.SphereGeometry(0.13, 10, 8), r() < 0.7 ? M.coco : M.cocoG, T(x, y + 0.1, z)); }
  // rock clusters at the ends of the beach and a few in the shallows
  for (let c = 0; c < 9; c++) {
    const cx = BEACH.x - 60 + r() * 140, cz = FIRE.z - 14 + r() * 30;
    if (Math.abs(cx - FIRE.x) < 8 && Math.abs(cz - FIRE.z) < 8) continue;
    if (Math.abs(cx - BEACH.x) < 12 && Math.abs(cz - BEACH.z) < 10) continue;
    for (let k = 0; k < 5; k++) { const x = cx + (r() - 0.5) * 3, z = cz + (r() - 0.5) * 2, s = 0.3 + r() * 0.9; b.add(new THREE.DodecahedronGeometry(1, 1), r() < 0.5 ? M.rock : M.rockD, TRS(x, groundY(x, z) + s * 0.25, z, new THREE.Euler(r(), r() * 6, r()), V(s * 1.3, s * 0.7, s))); }
  }
  // dune grass and bushes along the top of the beach
  const top = () => { const a = Math.PI * (0.35 + r() * 0.3) + Math.PI, e = 0.6 + r() * 0.14; const x = ISLE.x + Math.cos(a) * ISLE.rx * e, z = ISLE.z + Math.sin(a) * ISLE.rz * e; return [x, z] as [number, number]; };
  tufts(b, [M.tuft1, M.tuft2], 3000, top, 9, 0.35, 0.8);
  for (let i = 0; i < 60; i++) { const [x, z] = top(); addVeg(b, "bush", x, groundY(x, z) - 0.1, z, 1.2 + r() * 1.2, 7000 + i, 1); }
  // a coil of rope and a lost life ring by the wreck
  b.add(new THREE.TorusGeometry(0.28, 0.04, 6, 20).rotateX(Math.PI / 2), M.rope, T(FIRE.x + 4.2, groundY(FIRE.x + 4.2, FIRE.z + 5) + 0.04, FIRE.z + 5));
  b.add(new THREE.TorusGeometry(0.26, 0.04, 6, 20).rotateX(Math.PI / 2), M.rope, T(FIRE.x + 4.2, groundY(FIRE.x + 4.2, FIRE.z + 5) + 0.1, FIRE.z + 5));
  void PILE;
};

export const buildTowerRoom = (bi: Batch) => {
  const X = TR.x, Z = TR.z;
  const L = (key: string, p: THREE.MeshLambertMaterialParameters) => interiorMat(key, p);
  const M = {
    rack: L("trRack", { map: rackTex() }), metal: L("trMetal", { map: innerMetalTex("tr", "#7d8a84") }), floor: L("trFloor", { map: matTex() }),
    quilt: L("trQuilt", { map: quiltTex("tr", "#8a8070", "#5a5040") }), desk: L("trDesk", { color: "#6a4a32" }), paper: L("trPaper", { color: "#f1ecdc" }),
    map: L("trMap", { color: "#b9cfa0" }), mug: L("trMug", { color: "#e9e6dc" }), black: L("trBlack", { color: "#202226" }), chrome: L("trChrome", { color: "#cfd4da" }),
    seat: L("trSeat", { color: "#3f5f8a" }), shade: L("trShade", { color: "#2f6a4a" }),
  };
  const box = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: THREE.Material, tile = 0) => bi.add(boxGeo(V(x0, y0, z0), V(x1, y1, z1), tile), m);
  // console front with rack faces, a desk top with papers, a wall map on the low wall, the mug, a desk mic, a lamp
  box(X + 1.08, 0.02, Z - 1.6, X + 1.1, 0.93, Z + 1.6, M.rack);
  box(X + 1.0, 0.95, Z - 1.7, X + 1.9, 0.99, Z + 1.7, M.desk);
  for (let k = 0; k < 4; k++) bi.add(new THREE.BoxGeometry(0.21, 0.004, 0.3), M.paper, TRS(X + 1.2 + (k % 2) * 0.1, 1.0 + k * 0.002, Z - 1.3 + k * 0.18, new THREE.Euler(0, k * 0.3, 0)));
  bi.add(new THREE.CylinderGeometry(0.04, 0.035, 0.09, 14), M.mug, T(X + 1.15, 1.04, Z - 0.7));
  bi.add(new THREE.TorusGeometry(0.025, 0.007, 6, 12).rotateY(Math.PI / 2), M.mug, T(X + 1.15, 1.04, Z - 0.65));
  rod(bi, M.black, V(X + 1.3, 0.99, Z + 0.55), V(X + 1.25, 1.2, Z + 0.55), 0.01); bi.add(new THREE.SphereGeometry(0.035, 12, 8), M.chrome, T(X + 1.24, 1.23, Z + 0.55));
  rod(bi, M.black, V(X + 1.7, 0.99, Z - 1.2), V(X + 1.55, 1.4, Z - 1.2), 0.012); bi.add(new THREE.ConeGeometry(0.1, 0.12, 16, 1, true).rotateZ(0.8), M.shade, T(X + 1.5, 1.4, Z - 1.2));
  bi.add(new THREE.SphereGeometry(0.03, 8, 6), glowM("trBulb", 2.4, 2.0, 1.3), T(X + 1.47, 1.36, Z - 1.2));
  for (const [x0, z0, x1, z1] of [[-2.4, -2.42, 2.4, -2.4], [-2.4, 2.4, 2.4, 2.42], [-2.42, -2.4, -2.4, 2.4]]) box(X + x0, 0.0, Z + z0, X + x1, 1.0, Z + z1, M.quilt, 0.5);
  bi.add(new THREE.PlaneGeometry(1.2, 0.7), M.map, T(X - 0.6, 0.55, Z + 2.39 - 0.001).multiply(new THREE.Matrix4().makeRotationY(Math.PI)));
  box(X - 2.5, -0.1, Z - 2.5, X + 2.5, 0.0, Z + 2.5, M.floor, 0.5);
  // window mullions all round, a sill, the operator's chair (swivel, five legs)
  for (let k = -2; k <= 2; k++) for (const [x, z] of [[2.45, k], [-2.45, k], [k, 2.45], [k, -2.45]]) box(X + x - 0.03, 1.0, Z + z - 0.03, X + x + 0.03, 2.4, Z + z + 0.03, M.metal);
  for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; rod(bi, M.chrome, V(X + 0.1, 0.05, Z + 0.35), V(X + 0.1 + Math.cos(a) * 0.3, 0.03, Z + 0.35 + Math.sin(a) * 0.3), 0.015); }
  // the night outside: a dark field with two lines of runway lights and the terminal windows far off
  const out = glowM("trOutLights", 2.6, 2.2, 1.4), outG = glowM("trOutGreen", 0.6, 2.4, 0.9);
  for (let k = 0; k < 26; k++) for (const s of [-1, 1]) bi.add(new THREE.SphereGeometry(0.35, 8, 6), k === 0 ? outG : out, T(X + 40 + k * 9, -6, Z + 30 + s * 14));
  for (let k = 0; k < 10; k++) bi.add(new THREE.BoxGeometry(2.2, 1.4, 0.1), out, T(X - 20 + k * 4.2, -3, Z - 45));
};
