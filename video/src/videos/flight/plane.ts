// Flight 412: a 1960s twin-engine piston airliner, rebuilt in detail after review (the first version was a lathe
// with boxes). Smooth fuselage with a painted skin (panel lines, rivets, cheatline, framed windows, raked windscreen),
// tapered wings with dihedral, separate flaps and ailerons, radial engines in cowlings with visible cylinders,
// spinners and yellow-tipped blades, exhaust stubs, long nacelles, fin with rudder, tailplane with elevators, dorsal
// fillet, antennas and wire, pitot, oleo gear with hubs, wingtip lights. Same layout and anchors as before
// (nose +x, length 20 m, door at x -6.05 on the -z side, props at x 5.05, z +-4.6), so staging and cameras still fit.
import * as THREE from "three";
import { lam } from "./build";
import { rep } from "./paint";
import { twoTone } from "./shade";
import { NOINK } from "./ink";
import { fuselageTex2, wingTex, bladeTex, engineFaceTex, finTex } from "./detail";

export type PlaneParts = { g: THREE.Group; props: THREE.Group[]; blur: THREE.Mesh[]; door: THREE.Group; gear: THREE.Group; stairs: THREE.Group; body: THREE.Mesh; tex: [THREE.Texture, THREE.Texture]; doorGlow: THREE.Mesh; navR: THREE.Object3D; navG: THREE.Object3D; land: THREE.Object3D };
export const PLANE_L = 20;
const glowM = (key: string, r: number, g: number, b: number) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), fog: true }); m.name = key; return m; };
const DIH = 0.035; // wing dihedral (rad)

/** fuselage radius along x (-10 tail .. 10 nose) */
export const fusR = (x: number) => {
  const t = (x + 10) / 20;
  if (t > 0.86) return 1.3 * Math.sqrt(Math.max(0.0004, 1 - ((t - 0.86) / 0.14) ** 2)) * (1 - 0.06 * (t - 0.86) / 0.14);
  if (t < 0.42) { const s = t / 0.42; return 1.3 * (0.16 + 0.84 * Math.sin((s * Math.PI) / 2) ** 0.9); }
  return 1.3;
};

export const buildPlane = (small = false): PlaneParts => {
  const g = new THREE.Group();
  const texDay = fuselageTex2(false), texLit = fuselageTex2(true);
  texDay.wrapS = texLit.wrapS = THREE.ClampToEdgeWrapping; texDay.wrapT = texLit.wrapT = THREE.ClampToEdgeWrapping;
  const bodyMat = twoTone(new THREE.MeshLambertMaterial({ map: texDay }));
  // fuselage: lathe along y (tail -> nose), seam at the belly (phiStart), rotated so the nose points +x
  const pts: THREE.Vector2[] = [];
  const NP = small ? 40 : 90;
  for (let i = 0; i <= NP; i++) { const x = -10 + (i / NP) * 20; pts.push(new THREE.Vector2(Math.max(0.02, fusR(x)), x)); }
  const lathe = new THREE.LatheGeometry(pts, small ? 24 : 64, Math.PI / 2).rotateZ(-Math.PI / 2);
  // a slight upsweep of the tail cone (belly rises toward the tail), like the real thing
  { const p = lathe.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = p.getX(i); if (x < -2) p.setY(i, p.getY(i) + 0.55 * ((-2 - x) / 8) ** 1.6); } lathe.computeVertexNormals(); }
  const body = new THREE.Mesh(lathe, bodyMat); body.castShadow = true; body.receiveShadow = true; g.add(body);
  const wingSkin = rep(wingTex(), 0.5, 0.5);
  const silver = lam("planeSilver2", () => ({ color: "#d3d8de", map: wingSkin }));
  const plain = lam("planeSilverPlain", () => ({ color: "#c3c9d1" }));
  const ctrl = lam("planeCtrl", () => ({ color: "#aab1ba", map: wingSkin }));
  const red = lam("planeRed2", () => ({ color: "#b8262f" }));
  const fin = lam("planeFin", () => ({ map: finTex() }));
  const dark = lam("planeDark", () => ({ color: "#2a2b31" }));
  const tyre = lam("planeTyre", () => ({ color: "#1e1f23" }));
  const hub = lam("planeHub", () => ({ color: "#e4e7eb" }));
  const engM = new THREE.MeshBasicMaterial({ map: engineFaceTex(), fog: true });
  const bladeM = lam("blade2", () => ({ map: bladeTex() }));
  const exhaust = lam("exhaust", () => ({ color: "#5a4a42" }));
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0, parent: THREE.Object3D = g) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; };
  /** planform as an extruded airfoil-ish slab: x chord (nose +), y span; returns geometry spanning toward -z (mirror with scale.z) */
  const slab = (pts2: [number, number][], th: number) => {
    const s = new THREE.Shape(); pts2.forEach(([a, b], i) => (i ? s.lineTo(a, b) : s.moveTo(a, b))); s.closePath();
    const geo = new THREE.ExtrudeGeometry(s, { depth: th, bevelEnabled: true, bevelThickness: th * 0.35, bevelSize: th * 0.45, bevelSegments: 3, curveSegments: 8 });
    return geo.translate(0, 0, -th / 2).rotateX(Math.PI / 2);
  };
  // ---- wings: main planform with a cut-out trailing edge for the flaps and ailerons
  const SPAN = 14, C0 = 4.6, C1 = 1.5, SW = 0.5; // root chord, tip chord, leading-edge sweep back at the tip
  const le = (s: number) => C0 / 2 - (SW * s) / SPAN, te = (s: number) => le(s) - (C0 + (C1 - C0) * (s / SPAN));
  const CUT = 0.55; // control-surface chord
  for (const s of [-1, 1]) {
    const wing = new THREE.Group(); wing.position.set(1.2, -0.78, 0); wing.rotation.x = -s * DIH; g.add(wing);
    const main: [number, number][] = [];
    for (let k = 0; k <= 8; k++) { const sp = (k / 8) * SPAN; main.push([le(sp), sp]); }
    main.push([le(SPAN) - 0.35, SPAN + 0.12]); // rounded tip
    for (let k = 8; k >= 0; k--) { const sp = (k / 8) * SPAN; main.push([te(sp) + (sp > 1.4 && sp < SPAN - 0.4 ? CUT : 0), sp]); }
    const wm = add(slab(main, 0.24), silver, 0, 0, 0, wing); wm.scale.z = s;
    // flaps (inboard) and ailerons (outboard): separate slabs, a hair thinner and darker
    for (const [a, b] of [[1.5, 7.6], [7.8, SPAN - 0.45]]) {
      const P: [number, number][] = [[te(a) + CUT - 0.03, a], [te(b) + CUT - 0.03, b], [te(b) + 0.02, b], [te(a) + 0.02, a]];
      const cm = add(slab(P, 0.16), ctrl, 0, -0.02, 0, wing); cm.scale.z = s;
    }
    // landing light in the leading edge, wingtip nav light
    add(new THREE.SphereGeometry(0.16, 12, 8).scale(0.6, 1, 1), glowM("landLight" + s, 1.6, 1.5, 1.3), le(6.2) + 0.08, 0, s * 6.2, wing);
    // engine: long nacelle (lathe), cowl with a red lip, the radial engine face, spinner, exhaust stubs
    const ez = s * 4.6;
    const nac: THREE.Vector2[] = [];
    for (let i = 0; i <= 24; i++) { const t = i / 24, x = -2.0 + t * 6.75; const r = t < 0.55 ? 0.02 + 0.76 * Math.sin((t / 0.55) * Math.PI / 2) ** 0.7 : 0.78 - 0.04 * (t - 0.55) / 0.45; nac.push(new THREE.Vector2(r, x)); }
    add(new THREE.LatheGeometry(nac, 28).rotateZ(-Math.PI / 2), silver, 0, -0.45, ez);
    add(new THREE.TorusGeometry(0.76, 0.07, 10, 36).rotateY(Math.PI / 2), red, 4.8, -0.45, ez);
    add(new THREE.CylinderGeometry(0.8, 0.79, 0.5, 36, 1, true).rotateZ(-Math.PI / 2), red, 4.55, -0.45, ez);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.72, 40).rotateY(Math.PI / 2), engM); face.position.set(4.74, -0.45, ez); g.add(face);
    const sp: THREE.Vector2[] = []; for (let i = 0; i <= 12; i++) { const t = i / 12; sp.push(new THREE.Vector2(0.34 * Math.sqrt(Math.max(0.0001, 1 - t * t)), t * 0.75)); }
    add(new THREE.LatheGeometry(sp, 24).rotateZ(-Math.PI / 2), hub, 4.85, -0.45, ez);
    for (const k of [-1, 1]) add(new THREE.CylinderGeometry(0.07, 0.09, 0.7, 10).rotateZ(Math.PI / 2 - 0.1), exhaust, 3.4, -0.62 + k * 0.08, ez + s * 0.74);
    // cowl-flap lines: thin ring just behind the cowl
    add(new THREE.TorusGeometry(0.79, 0.02, 6, 36).rotateY(Math.PI / 2), dark, 4.25, -0.45, ez);
  }
  // wing root fairing
  for (const s of [-1, 1]) add(new THREE.SphereGeometry(1, 24, 12).scale(3.0, 0.5, 0.55), plain, 1.0, -0.85, s * 0.95);
  // ---- tail: tailplane + elevators, fin + rudder, dorsal fillet
  for (const s of [-1, 1]) {
    const tg = new THREE.Group(); tg.position.set(-8.6, 0.55, 0); tg.rotation.x = -s * 0.03; g.add(tg);
    const tp: [number, number][] = [[1.1, 0.3], [0.55, 4.4], [0.1, 4.6], [-0.35, 4.4], [-0.35, 0.3]];
    const m = add(slab(tp, 0.13), silver, 0, 0, 0, tg); m.scale.z = s;
    const el: [number, number][] = [[-0.37, 0.4], [-0.37, 4.3], [-0.95, 4.0], [-1.05, 0.4]];
    const e = add(slab(el, 0.09), ctrl, 0, 0, 0, tg); e.scale.z = s;
  }
  const finS = new THREE.Shape(); finS.moveTo(0, 0); finS.lineTo(3.4, 0); finS.lineTo(1.35, 3.5); finS.quadraticCurveTo(0.9, 3.85, 0.25, 3.75); finS.lineTo(0.05, 1.0); finS.closePath();
  const fg = new THREE.ExtrudeGeometry(finS, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.06, bevelSegments: 2, curveSegments: 8 }).translate(0, 0, -0.08);
  { const uv = fg.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 3.5, uv.getY(i) / 3.9); }
  add(fg, fin, -10.15, 0.85, 0);
  const rud = new THREE.Shape(); rud.moveTo(0, 0); rud.lineTo(0.6, 0); rud.lineTo(0.82, 3.55); rud.quadraticCurveTo(0.5, 3.8, 0.24, 3.5); rud.closePath();
  add(new THREE.ExtrudeGeometry(rud, { depth: 0.12, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2 }).translate(0, 0, -0.06), red, -10.72, 0.85, 0);
  const dor = new THREE.Shape(); dor.moveTo(0, 0); dor.lineTo(4.2, 0); dor.quadraticCurveTo(1.0, 0.12, 0, 0.95); dor.closePath();
  add(new THREE.ExtrudeGeometry(dor, { depth: 0.1, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2 }).translate(0, 0, -0.05), red, -7.6, 1.0, 0);
  // ---- antennas, pitot, beacon base
  add(new THREE.CylinderGeometry(0.025, 0.05, 0.8, 8).rotateZ(-0.35), plain, 5.4, 1.62, 0);
  add(new THREE.CylinderGeometry(0.025, 0.05, 0.7, 8).rotateZ(-0.35), plain, -3.6, 1.6, 0);
  { const a = new THREE.Vector3(5.55, 1.98, 0), b = new THREE.Vector3(-8.85, 4.3, 0); const L = a.distanceTo(b); const wire = add(new THREE.CylinderGeometry(0.008, 0.008, L, 4), dark, (a.x + b.x) / 2, (a.y + b.y) / 2, 0); wire.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); wire.layers.set(NOINK); }
  add(new THREE.CylinderGeometry(0.02, 0.02, 0.6, 6).rotateZ(Math.PI / 2), plain, 8.6, -0.7, 0.55);
  add(new THREE.SphereGeometry(0.1, 10, 8), glowM("beaconBase", 1.6, 0.25, 0.2), 0.5, -1.32, 0);
  // ---- props: three tapered blades (yellow tips) + a motion-blur disc
  const props: THREE.Group[] = [], blur: THREE.Mesh[] = [];
  const bl = new THREE.Shape(); bl.moveTo(-0.06, 0); bl.quadraticCurveTo(-0.16, 0.5, -0.13, 1.2); bl.quadraticCurveTo(-0.06, 1.62, 0.02, 1.6); bl.quadraticCurveTo(0.14, 1.2, 0.1, 0.5); bl.lineTo(0.06, 0); bl.closePath();
  const bladeG = new THREE.ExtrudeGeometry(bl, { depth: 0.035, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 1 });
  { const uv = bladeG.attributes.uv as THREE.BufferAttribute, p = bladeG.attributes.position as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, 0.5, 1 - p.getY(i) / 1.62); }
  bladeG.rotateY(Math.PI / 2).rotateX(0.3);
  const blurM = new THREE.MeshBasicMaterial({ color: "#c9ccd6", transparent: true, opacity: 0.2, depthWrite: false, side: THREE.DoubleSide });
  for (const s of [-1, 1]) {
    const p = new THREE.Group(); p.position.set(5.05, -0.45, s * 4.6); g.add(p); props.push(p);
    for (let k = 0; k < 3; k++) { const b2 = new THREE.Group(); b2.rotation.x = (k / 3) * Math.PI * 2; p.add(b2); add(bladeG, bladeM, 0, 0.18, 0, b2); }
    const d = new THREE.Mesh(new THREE.RingGeometry(0.3, 1.78, 48).rotateY(Math.PI / 2), blurM); d.position.copy(p.position); d.position.x += 0.05; d.layers.set(NOINK); g.add(d); blur.push(d);
  }
  // ---- landing gear: oleo struts, drag braces, tyres with hubs
  const gear = new THREE.Group(); g.add(gear);
  const tyreG = new THREE.TorusGeometry(0.42, 0.17, 12, 28), hubG = new THREE.CylinderGeometry(0.26, 0.26, 0.3, 20).rotateX(Math.PI / 2);
  for (const s of [-1, 1]) for (const dz of [-0.28, 0.28]) {
    const z = s * 4.6 + dz;
    add(new THREE.CylinderGeometry(0.09, 0.09, 1.5, 10), plain, 2.4, -1.25, z, gear);
    add(new THREE.CylinderGeometry(0.06, 0.06, 0.7, 8), hub, 2.4, -1.6, z, gear);
    add(tyreG, tyre, 2.4, -1.76, z, gear); add(hubG, hub, 2.4, -1.76, z, gear);
  }
  for (const s of [-1, 1]) add(new THREE.CylinderGeometry(0.045, 0.045, 1.4, 6).rotateZ(0.7), plain, 1.95, -1.25, s * 4.6, gear);
  add(new THREE.CylinderGeometry(0.08, 0.08, 1.2, 8), plain, 7.4, -1.45, 0, gear);
  add(new THREE.CylinderGeometry(0.055, 0.055, 0.5, 8), hub, 7.4, -1.8, 0, gear);
  add(new THREE.TorusGeometry(0.3, 0.12, 10, 24), tyre, 7.4, -1.93, 0, gear); add(new THREE.CylinderGeometry(0.18, 0.18, 0.22, 16).rotateX(Math.PI / 2), hub, 7.4, -1.93, 0, gear);
  // ---- door (rear left, -z side), hinged at its rear edge; a warm-lit doorway behind it
  const door = new THREE.Group(); door.position.set(-6.05, -0.15, -1.18); g.add(door);
  add(new THREE.BoxGeometry(0.85, 1.65, 0.07).translate(0.425, 0, 0), plain, 0, 0, 0, door);
  add(new THREE.BoxGeometry(0.16, 0.05, 0.05), dark, 0.68, -0.05, -0.05, door);
  add(new THREE.CircleGeometry(0.13, 20).rotateY(Math.PI), lam("doorPort", () => ({ color: "#22304a" })), 0.42, 0.42, -0.04, door);
  const doorGlow = new THREE.Mesh(new THREE.PlaneGeometry(0.82, 1.6), glowM("doorGlow", 2.2, 1.6, 0.9)); doorGlow.position.set(-5.62, -0.15, -1.13); doorGlow.rotation.y = Math.PI; doorGlow.layers.set(NOINK); g.add(doorGlow);
  // ---- rolling stairs: treads, stringers, hand rails with posts, a platform, wheels
  const stairs = new THREE.Group(); g.add(stairs);
  const stepM = lam("stairs2", () => ({ color: "#e4e0d4" })), railM = lam("stairRail2", () => ({ color: "#8a8f99" })), stairRed = lam("stairRed", () => ({ color: "#c8563a" }));
  const ang = Math.atan2(1.44, 3.4);
  for (let i = 0; i < 9; i++) add(new THREE.BoxGeometry(1.1, 0.06, 0.4), stepM, -5.62, -1.0 - i * 0.16, -1.55 - i * 0.38, stairs);
  add(new THREE.BoxGeometry(1.25, 0.08, 0.8), stepM, -5.62, -0.98, -1.4, stairs);
  for (const s of [-1, 1]) {
    add(new THREE.BoxGeometry(0.08, 0.3, 4.0).rotateX(-ang), stairRed, -5.62 + s * 0.6, -1.7, -3.1, stairs);
    add(new THREE.CylinderGeometry(0.03, 0.03, 4.1, 6).rotateX(Math.PI / 2 - ang), railM, -5.62 + s * 0.62, -0.85, -3.1, stairs);
    for (let k = 0; k < 4; k++) add(new THREE.CylinderGeometry(0.02, 0.02, 0.85, 6), railM, -5.62 + s * 0.62, -0.85 - k * 0.43 - 0.38, -1.6 - k * 1.02, stairs);
    add(new THREE.CylinderGeometry(0.12, 0.12, 0.08, 12).rotateZ(Math.PI / 2), tyre, -5.62 + s * 0.6, -2.3, -4.8, stairs);
  }
  // ---- nav lights (glows handled in world) and the landing light anchor
  const tipY = -0.78 + Math.sin(DIH) * 14.1;
  const navR = new THREE.Object3D(); navR.position.set(1.2 + le(14) - 0.35, tipY, -14.2); g.add(navR);
  const navG = new THREE.Object3D(); navG.position.set(1.2 + le(14) - 0.35, tipY, 14.2); g.add(navG);
  add(new THREE.SphereGeometry(0.09, 10, 8), glowM("navRedBulb", 2.4, 0.3, 0.25), navR.position.x, tipY, -14.2);
  add(new THREE.SphereGeometry(0.09, 10, 8), glowM("navGreenBulb", 0.3, 2.2, 0.6), navG.position.x, tipY, 14.2);
  const land = new THREE.Object3D(); land.position.set(9.6, -0.6, 0); g.add(land);
  g.rotation.order = "YZX";
  if (small) stairs.visible = false;
  return { g, props, blur, door, gear, stairs, body, tex: [texDay, texLit], doorGlow, navR, navG, land };
};
