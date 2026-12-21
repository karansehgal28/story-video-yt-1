// Cockpit and cabin of Flight 412, rebuilt in detail after review (the first versions were bare boxes).
// Cockpit: ribbed walls with quilted padding, framed side windows, a real instrument panel, glare shield, overhead
// switch panel, pedestal with throttle quadrant, ram-horn yokes, rudder pedals, leather pilot seats with headrests and
// belts, a rear bulkhead with a radio rack, circuit breakers, a fire extinguisher, a map case and the cabin door.
// Cabin: lined walls with a wood dado, framed windows with half-drawn shades, overhead hat racks with luggage,
// fabric seats with antimacassars and armrests, a carpet runner, reading lamps and air vents.
// Anchors kept from the first version: panel face x CK+1.15, glare shield top y 1.38, compass at (CK+1.13, 1.43, 0),
// fuel dial at (CK+1.148, 1.18, -0.42), radio box at x CK+1.0..1.15, y 0.86..1.1, z -0.32..0.02, pilots at x CK+0.15.
import * as THREE from "three";
import { Batch, V, boxGeo } from "./build";
import { interiorMat } from "./shade";
const lam = (key: string, make: () => THREE.MeshLambertMaterialParameters) => interiorMat(key, make());
import { CK, CB } from "./story";
import { panelTex2, overheadTex, breakerTex, rackTex, quiltTex, innerMetalTex, matTex, leatherTex, cabinWallTex, carpetTex, seatFabricTex } from "./detail";

const glow = (key: string, r: number, g: number, b: number) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), fog: true }); m.name = key; return m; };
const T = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(x, y, z);
const TR = (x: number, y: number, z: number, e: THREE.Euler) => new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(e), V(1, 1, 1));
/** a cylinder from a to b */
const rod = (b: Batch, m: THREE.Material, a: THREE.Vector3, c: THREE.Vector3, r: number, seg = 8) => {
  const L = a.distanceTo(c); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), c.clone().sub(a).normalize());
  b.add(new THREE.CylinderGeometry(r, r, L, seg), m, new THREE.Matrix4().compose(a.clone().add(c).multiplyScalar(0.5), q, V(1, 1, 1)));
};

export const buildCockpit = (bi: Batch, radioMat: THREE.Material) => {
  const X = CK.x;
  const M = {
    mat: lam("ckMat", () => ({ map: matTex() })),
    quilt: lam("ckQuilt", () => ({ map: quiltTex("ck", "#6f7d77", "#3f4a46") })),
    metal: lam("ckMetal", () => ({ map: innerMetalTex("ck", "#8a9590") })),
    metalD: lam("ckMetalD", () => ({ map: innerMetalTex("ckD", "#3d4147") })),
    rib: lam("ckRib", () => ({ color: "#7c8781" })),
    black: lam("ckBlack", () => ({ color: "#202226" })),
    panel: lam("ckPanel", () => ({ map: panelTex2() })),
    over: lam("ckOver", () => ({ map: overheadTex() })),
    breakers: lam("ckBreak", () => ({ map: breakerTex() })),
    rack: lam("ckRack", () => ({ map: rackTex() })),
    leather: lam("ckLeather", () => ({ map: quiltTex("leather", "#6e3e24", "#3a2012") })),
    leatherD: lam("ckLeatherD", () => ({ color: "#5a341e" })),
    belt: lam("ckBelt", () => ({ color: "#b59a62" })),
    chrome: lam("ckChrome", () => ({ color: "#cfd4da" })),
    red: lam("ckRed", () => ({ color: "#c8323a" })),
    blue: lam("ckBlue", () => ({ color: "#3a5fb0" })),
    door: lam("ckDoor", () => ({ map: innerMetalTex("ckDoor", "#6f7a74") })),
    glass: lam("ckGlass", () => ({ color: "#22304a" })),
    paper: lam("ckPaper", () => ({ color: "#f1ecdc" })),
    board: lam("ckBoard", () => ({ color: "#8a6a44" })),
  };
  const box = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: THREE.Material, tile = 0, bottom = false) =>
    bi.add(boxGeo(V(Math.min(x0, x1), Math.min(y0, y1), Math.min(z0, z1)), V(Math.max(x0, x1), Math.max(y0, y1), Math.max(z0, z1)), tile, bottom), m);
  const x0 = X - 1.5, x1 = X + 1.65;
  // ---- shell
  box(x0, -0.1, -1.3, x1, 0, 1.3, M.mat, 0.5);
  box(x0, 2.0, -1.3, x1, 2.1, 1.3, M.metal, 0.6, true);
  box(x0 - 0.1, 0, -1.3, x0, 2.0, 1.3, M.metal, 0.6);
  for (const s of [-1, 1]) {
    const zi = s * 1.3, zo = s * 1.38;
    box(x0, 0, zi, x1, 1.1, zo, M.quilt, 0.5);                  // padded lower wall
    box(x0, 1.7, zi, x1, 2.0, zo, M.metal, 0.6);                // above the window
    box(x0, 1.1, zi, X + 0.3, 1.7, zo, M.quilt, 0.5);
    box(X + 1.4, 1.1, zi, x1, 1.7, zo, M.metal, 0.6);
    // window frame + sliding-window rail + divider
    for (const [a, b2, c, d] of [[X + 0.28, 1.08, X + 1.42, 1.12], [X + 0.28, 1.68, X + 1.42, 1.72], [X + 0.27, 1.08, X + 0.31, 1.72], [X + 1.39, 1.08, X + 1.43, 1.72], [X + 0.83, 1.1, X + 0.87, 1.7]] as const) box(a, b2, zi - s * 0.035, c, d, zi, M.chrome);
    box(X + 0.3, 1.04, zi - s * 0.09, X + 1.4, 1.08, zi, M.metalD);                   // sill
    // ribs (frames) every 0.45 m, and their ceiling arcs
    for (let x = x0 + 0.2; x < x1; x += 0.45) { if (x > X + 0.25 && x < X + 1.45) continue; box(x - 0.025, 0, zi - s * 0.05, x + 0.025, 2.0, zi, M.rib); }
    // side console with a trim wheel and levers
    box(X - 0.7, 0.6, zi - s * 0.22, X + 1.15, 0.68, zi, M.metalD);
    box(X - 0.7, 0.0, zi - s * 0.05, X + 1.15, 0.6, zi, M.quilt, 0.5);
    for (let k = 0; k < 3; k++) { rod(bi, M.black, V(X + 0.2 + k * 0.18, 0.68, zi - s * 0.11), V(X + 0.24 + k * 0.18, 0.84, zi - s * 0.11), 0.008); bi.add(new THREE.SphereGeometry(0.022, 10, 8), [M.red, M.black, M.blue][k], T(X + 0.24 + k * 0.18, 0.85, zi - s * 0.11)); }
    bi.add(new THREE.BoxGeometry(0.22, 0.012, 0.16), M.board, T(X - 0.35, 0.69, zi - s * 0.12)); // clipboard
    bi.add(new THREE.BoxGeometry(0.18, 0.004, 0.13), M.paper, T(X - 0.35, 0.698, zi - s * 0.12));
    // cable bundles along the ceiling edge
    rod(bi, M.black, V(x0, 1.95, s * 1.18), V(x1, 1.95, s * 1.18), 0.018); rod(bi, M.black, V(x0, 1.92, s * 1.14), V(x1, 1.92, s * 1.14), 0.012);
  }
  for (let x = x0 + 0.2; x < x1; x += 0.45) box(x - 0.03, 1.94, -1.3, x + 0.03, 2.0, 1.3, M.rib);
  // ---- overhead panel and a dome light
  box(X + 0.15, 1.86, -0.38, X + 1.15, 1.94, 0.38, M.over, 0, true);
  bi.add(new THREE.CylinderGeometry(0.09, 0.11, 0.04, 20), glow("ckDome", 2.0, 1.75, 1.3), T(X - 0.4, 1.98, 0));
  // ---- instrument panel, glare shield, knee panel, windshield frame
  box(X + 1.15, 0.75, -1.3, X + 1.3, 1.32, 1.3, M.panel);
  box(X + 1.1, 1.32, -1.3, X + 1.48, 1.39, 1.3, M.black);
  rod(bi, M.black, V(X + 1.1, 1.355, -1.3), V(X + 1.1, 1.355, 1.3), 0.035, 12);   // padded coaming lip
  box(X + 1.15, 0, -1.3, X + 1.65, 0.75, 1.3, M.metalD, 0.6);
  for (const z of [-1.25, -0.05, 1.25]) box(X + 1.4, 1.38, z - 0.05, X + 1.5, 2.0, z + 0.05, M.metalD);
  for (const z of [-0.65, 0.6]) box(X + 1.42, 1.38, z - 0.025, X + 1.5, 2.0, z + 0.025, M.metalD);
  box(X + 1.45, 1.9, -1.3, X + 1.65, 2.0, 1.3, M.metalD);
  for (const z of [-0.35, 0.35]) rod(bi, M.black, V(X + 1.47, 1.42, z - 0.18), V(X + 1.5, 1.6, z), 0.008); // wipers
  // ---- pedestal + throttle quadrant
  box(X + 0.8, 0, -0.18, X + 1.15, 0.92, 0.18, M.metalD, 0.6);
  bi.add(new THREE.BoxGeometry(0.3, 0.06, 0.34), M.black, TR(X + 0.92, 0.95, 0, new THREE.Euler(0, 0, 0.25)));
  const knob = [M.black, M.black, M.blue, M.blue, M.red, M.red];
  for (let k = 0; k < 6; k++) { const z = -0.14 + k * 0.056, a = V(X + 0.94, 0.97, z), c = V(X + 0.84 + (k % 2) * 0.03, 1.12, z); rod(bi, M.chrome, a, c, 0.007); bi.add(new THREE.SphereGeometry(0.024, 12, 8), knob[k], T(c.x, c.y, c.z)); }
  bi.add(new THREE.CylinderGeometry(0.09, 0.09, 0.025, 24).rotateX(Math.PI / 2), M.black, T(X + 0.9, 0.62, 0.19)); // trim wheel
  // ---- yokes (ram horn) and rudder pedals
  for (const s of [-1, 1]) {
    const z = s * 0.55;
    rod(bi, M.black, V(X + 1.15, 0.5, z), V(X + 0.96, 0.78, z), 0.025, 10);
    const wheel = new THREE.TorusGeometry(0.13, 0.017, 8, 24, Math.PI).rotateY(Math.PI / 2).rotateX(Math.PI);
    bi.add(wheel, M.black, T(X + 0.95, 0.84, z));
    for (const d of [-1, 1]) rod(bi, M.black, V(X + 0.95, 0.84, z + d * 0.13), V(X + 0.95, 0.93, z + d * 0.15), 0.02, 8);
    bi.add(new THREE.BoxGeometry(0.05, 0.07, 0.1), M.chrome, T(X + 0.95, 0.82, z));
    bi.add(new THREE.CircleGeometry(0.022, 16).rotateY(-Math.PI / 2), M.red, T(X + 0.922, 0.82, z));
    for (const d of [-1, 1]) bi.add(new THREE.BoxGeometry(0.04, 0.16, 0.1), M.metalD, TR(X + 1.0, 0.12, z + d * 0.12, new THREE.Euler(0, 0, 0.5)));
    // pilot seat: base, cushion, backrest, headrest, armrests, belts
    box(X - 0.1, 0, z - 0.2, X + 0.3, 0.3, z + 0.2, M.metalD);
    box(X - 0.17, 0.3, z - 0.28, X + 0.37, 0.48, z + 0.28, M.leather, 0.35);
    box(X - 0.34, 0.48, z - 0.28, X - 0.15, 1.3, z + 0.28, M.leather, 0.35);
    box(X - 0.33, 1.32, z - 0.16, X - 0.17, 1.52, z + 0.16, M.leatherD);
    rod(bi, M.chrome, V(X - 0.25, 1.28, z - 0.1), V(X - 0.25, 1.34, z - 0.1), 0.01); rod(bi, M.chrome, V(X - 0.25, 1.28, z + 0.1), V(X - 0.25, 1.34, z + 0.1), 0.01);
    for (const d of [-1, 1]) { box(X - 0.15, 0.6, z + d * 0.3, X + 0.25, 0.66, z + d * 0.26, M.leatherD); rod(bi, M.chrome, V(X + 0.18, 0.48, z + d * 0.28), V(X + 0.18, 0.6, z + d * 0.28), 0.012); }
    for (const d of [-1, 1]) box(X - 0.36, 0.7, z + d * 0.18 - 0.03, X - 0.34, 1.31, z + d * 0.18 + 0.03, M.belt);
    box(X - 0.34, 0.5, z - 0.02, X - 0.36, 0.25, z + 0.02, M.belt);
  }
  // ---- rear bulkhead: door, radio rack, breakers, extinguisher, map case, headset
  box(x0, 0, -0.4, x0 + 0.04, 1.9, -0.36, M.chrome); box(x0, 0, 0.36, x0 + 0.04, 1.9, 0.4, M.chrome); box(x0, 1.86, -0.4, x0 + 0.04, 1.9, 0.4, M.chrome);
  box(x0, 0, -0.36, x0 + 0.02, 1.86, 0.36, M.door, 0.6);
  bi.add(new THREE.CircleGeometry(0.1, 20).rotateY(Math.PI / 2), glow("ckDoorPort", 1.3, 1.05, 0.7), T(x0 + 0.025, 1.5, 0));
  bi.add(new THREE.TorusGeometry(0.105, 0.012, 6, 20).rotateY(Math.PI / 2), M.chrome, T(x0 + 0.03, 1.5, 0));
  rod(bi, M.chrome, V(x0 + 0.06, 1.0, 0.22), V(x0 + 0.06, 1.0, 0.3), 0.012);
  box(x0, 0, -1.28, x0 + 0.42, 1.78, -0.45, M.rack);
  box(x0, 1.0, 0.45, x0 + 0.06, 1.72, 1.26, M.breakers);
  box(x0, 0.3, 0.5, x0 + 0.2, 0.8, 1.05, M.leatherD);
  bi.add(new THREE.CylinderGeometry(0.075, 0.075, 0.45, 16), M.red, T(x0 + 0.12, 0.42, 1.15)); bi.add(new THREE.CylinderGeometry(0.03, 0.04, 0.08, 10), M.black, T(x0 + 0.12, 0.69, 1.15));
  rod(bi, M.black, V(x0 + 0.12, 0.72, 1.15), V(x0 + 0.22, 0.6, 1.15), 0.012);
  bi.add(new THREE.TorusGeometry(0.09, 0.012, 6, 20, Math.PI).rotateY(Math.PI / 2), M.black, T(x0 + 0.46, 1.45, -0.6));
  for (const d of [-1, 1]) bi.add(new THREE.CylinderGeometry(0.045, 0.045, 0.04, 14).rotateZ(Math.PI / 2), M.black, T(x0 + 0.46, 1.42, -0.6 + d * 0.09));
  // radio box (face texture) on the pedestal side of the panel (shot 8 uses it)
  box(X + 1.0, 0.86, -0.32, X + 1.15, 1.1, 0.02, radioMat);
};

export const buildCabin = (bi: Batch) => {
  const Z = CB.z, x0 = CB.x - 6, x1 = CB.x + 6;
  const M = {
    wall: lam("cbWall", () => ({ map: cabinWallTex() })),
    dado: lam("cbDado", () => ({ color: "#6a4a32" })),
    ceil: lam("cbCeil", () => ({ map: innerMetalTex("cb", "#efe7d4") })),
    carpet: lam("cbCarpet", () => ({ map: carpetTex() })),
    floor: lam("cbFloor", () => ({ color: "#4a3d38" })),
    fabric: lam("cbFabric", () => ({ map: seatFabricTex() })),
    anti: lam("cbAnti", () => ({ color: "#f4f1ea" })),
    arm: lam("cbArm", () => ({ color: "#5a3f2c" })),
    chrome: lam("cbChrome", () => ({ color: "#cfd4da" })),
    frame: lam("cbFrame", () => ({ color: "#e9dfc6" })),
    night: lam("cbNight", () => ({ color: "#1d2840" })),
    shade: lam("cbShade", () => ({ color: "#d9c9a2" })),
    door: lam("cbDoor", () => ({ color: "#8a6a4c" })),
    curtain: lam("cbCurtain", () => ({ color: "#2f4f7a" })),
    c1: lam("cbCase2", () => ({ color: "#3f5f8a" })), c2: lam("cbCase3", () => ({ color: "#a8423a" })), c3: lam("cbCase4", () => ({ color: "#cfc2a0" })), c4: lam("cbLeather", () => ({ color: "#8a5632" })),
  };
  const box = (a: number, b: number, c: number, d: number, e: number, f: number, m: THREE.Material, tile = 0, bottom = false) =>
    bi.add(boxGeo(V(Math.min(a, d), Math.min(b, e), Math.min(c, f)), V(Math.max(a, d), Math.max(b, e), Math.max(c, f)), tile, bottom), m);
  box(x0, -0.1, Z - 1.4, x1, 0, Z + 1.4, M.floor);
  box(x0, 0, Z - 0.28, x1, 0.008, Z + 0.28, M.carpet, 0.56);
  box(x0, 2.05, Z - 1.4, x1, 2.15, Z + 1.4, M.ceil, 0.8, true);
  for (const s of [-1, 1]) {
    box(x0, 0, Z + s * 1.4 - 0.05, x1, 2.05, Z + s * 1.4 + 0.05, M.wall, 1.0);
    box(x0, 0, Z + s * 1.35, x1, 0.45, Z + s * 1.4, M.dado);
    box(x0, 0.44, Z + s * 1.33, x1, 0.47, Z + s * 1.4, M.chrome);
    // hat racks: shelf, front rail, brackets, luggage
    box(x0, 1.66, Z + s * 1.02, x1, 1.69, Z + s * 1.35, M.chrome);
    rod(bi, M.chrome, V(x0, 1.72, Z + s * 1.03), V(x1, 1.72, Z + s * 1.03), 0.012);
    for (let x = x0 + 0.5; x < x1; x += 1.0) rod(bi, M.chrome, V(x, 1.69, Z + s * 1.03), V(x, 1.72, Z + s * 1.03), 0.01);
    for (let k = 0; k < 9; k++) { const x = x0 + 0.6 + k * 1.25 + (s > 0 ? 0.4 : 0), w = 0.35 + (k % 3) * 0.1, h = 0.14 + (k % 2) * 0.08; box(x, 1.69, Z + s * 1.12, x + w, 1.69 + h, Z + s * 1.32, [M.c1, M.c2, M.c3, M.c4][(k + (s > 0 ? 2 : 0)) % 4]); }
    // windows: frame, night glass, a half-drawn shade
    for (let r = 0; r < 7; r++) {
      const x = CB.x + 5.2 - r * 0.95, zz = Z + s * 1.345, rot = s > 0 ? Math.PI : 0;
      bi.add(new THREE.RingGeometry(0.15, 0.2, 24).rotateY(rot), M.frame, T(x, 1.33, zz - s * 0.002));
      bi.add(new THREE.CircleGeometry(0.15, 24).rotateY(rot), M.night, T(x, 1.33, zz));
      if (r % 3 !== 1) bi.add(new THREE.PlaneGeometry(0.3, 0.13).rotateY(rot), M.shade, T(x, 1.41, zz - s * 0.004));
      bi.add(new THREE.CylinderGeometry(0.02, 0.025, 0.03, 10), glow("cbVent" + s, 0.9, 0.9, 0.85), T(x - 0.3, 1.63, Z + s * 0.95));
    }
  }
  // seat rows: frames, cushions, backs, antimacassars, armrests
  for (let r = 0; r < 6; r++) for (const zz of [-1.0, -0.5, 0.5, 1.0]) {
    const x = CB.x + 4.8 - r * 0.95, z = Z + zz;
    box(x - 0.2, 0, z - 0.2, x + 0.12, 0.25, z + 0.2, M.chrome);
    box(x - 0.27, 0.25, z - 0.22, x + 0.17, 0.45, z + 0.22, M.fabric, 0.3);
    box(x - 0.42, 0.42, z - 0.22, x - 0.26, 1.12, z + 0.22, M.fabric, 0.3);
    box(x - 0.44, 0.95, z - 0.18, x - 0.25, 1.13, z + 0.18, M.anti);
    for (const d of [-1, 1]) if (!(Math.abs(zz) === 0.5 && d === Math.sign(zz) * -1)) box(x - 0.26, 0.55, z + d * 0.24, x + 0.12, 0.6, z + d * 0.2, M.arm);
  }
  // cockpit-side bulkhead with the door, and a curtain at the back
  box(x1, 0, Z - 1.4, x1 + 0.1, 2.05, Z - 0.45, M.wall, 1.0); box(x1, 0, Z + 0.45, x1 + 0.1, 2.05, Z + 1.4, M.wall, 1.0); box(x1, 1.85, Z - 0.45, x1 + 0.1, 2.05, Z + 0.45, M.wall, 1.0);
  box(x1 + 0.05, 0, Z - 0.45, x1 + 0.1, 1.85, Z + 0.45, M.door);
  bi.add(new THREE.SphereGeometry(0.035, 10, 8), M.chrome, T(x1 + 0.03, 1.0, Z + 0.32));
  for (let k = 0; k < 9; k++) bi.add(new THREE.CylinderGeometry(0.06, 0.06, 1.9, 8), M.curtain, T(x0 + 0.08, 0.97, Z - 0.5 + k * 0.12));
  for (let r = 0; r < 4; r++) box(CB.x + 4.5 - r * 2.6, 2.0, Z - 0.15, CB.x + 5.1 - r * 2.6, 2.05, Z + 0.15, glow("cabinLamp", 2.2, 1.8, 1.2));
};
