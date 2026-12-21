// Timeline of "The Flight That Disappeared", parts 1 and 2: one world (airport island, a destination island, the
// lost beach island, open sea, and interior sets far to the west), two shot lists timed to the two narrations
// (words.ts). setPart(1 | 2) picks the part before the world is built; every export below follows it (live bindings).
// Camera grammar from the Pig War short: smootherstep glides, cuts on big reframes, every hold pushes in, flip kicks.
import { W1, W2, END1, END2 } from "./words";

export const FPS = 30;
export const D0 = 2.0; // land top above the sea (m)
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
export const lin = (pts: [number, number][], x: number) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
  }
  return pts[pts.length - 1][1];
};

// ---------------- places ----------------
export const HOME = { x: 0, z: 0, rx: 330, rz: 170 };          // the airport island
export const DEST = { x: 640, z: -260, rx: 140, rz: 80 };       // the island Flight 412 never reached
export const ISLE = { x: 0, z: 1700, rx: 220, rz: 90 };         // the lost beach island (part 2)
export const RUNWAY = { x0: -170, x1: 170, hw: 14 };            // along x, centred on z = 0
export const PARK = { x: 140, z: 0 };                            // where the plane stops after landing
export const TOWER = { x: 20, z: -58 };
export const TERMINAL = { x: -45, z: -66 };
export const STREET = { x: -205, z: 62 };                        // the analogy street (houses along x)
export const SEARCH = { x: 420, z: 320 };                        // search boats on the open sea
export const FLY = { x: 300, y: 90, z: -700 };                   // the plane in the fog (static; the fog streams past)
export const BEACH = { x: 0, z: 1620 };                          // the plane on the beach
export const FIRE = { x: 52, z: 1623 };                          // the fisherman's campfire
export const WRECK = { x: 58, z: 1631 };
export const PILE = { x: -14, z: 1616 };
// interior sets, far west (outside the sea quad; windows show only sky/fog)
export const CK = { x: -3000, z: 0 };    // cockpit: nose toward +x, floor y = 0
export const CB = { x: -3000, z: 30 };   // cabin: nose toward +x, front bulkhead at CB.x + 6
export const TR = { x: -3100, z: 0 };    // tower room
export const GL = { x: -3200, z: 0 };    // explainer: the globe and the compass

export const ell = (c: { x: number; z: number; rx: number; rz: number }, x: number, z: number) => Math.hypot((x - c.x) / c.rx, (z - c.z) / c.rz);
export const groundY = (x: number, z: number) => {
  const eh = ell(HOME, x, z), ed = ell(DEST, x, z), ei = ell(ISLE, x, z);
  if (ei < 1.12) { // beach island: flat jungle top, then a wide gentle beach, then wet sand under the sea
    if (ei < 0.75) return D0;
    if (ei < 1.0) return D0 + (0.35 - D0) * ((ei - 0.75) / 0.25);
    return 0.35 + (-0.8 - 0.35) * clamp01((ei - 1.0) / 0.1);
  }
  const e = Math.min(eh, ed);
  return e < 0.95 ? D0 : D0 + (-0.6 - D0) * clamp01((e - 0.95) / 0.09);
};

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night" | "fog" | "lamp";
export type ShotDef = { id: number; a: number; b: number; light: Light; fog?: [number, number]; stars?: boolean; moon?: boolean };

type PartData = { total: number; W: number[]; shots: ShotDef[]; xfade: Record<number, number>; flash: number; flashCol: string };
const F = (s: number) => Math.round(s * FPS);
const P1W = W1, P2W = W2;
const f1 = (i: number) => F(P1W[i]), f2 = (i: number) => F(P2W[i]);

const P1: PartData = {
  total: Math.ceil(END1 * FPS + 0.35 * FPS + 1), W: W1, flash: f1(14), flashCol: "#ffffff",
  xfade: { 2: 6, 3: 6, 11: 10, 15: 10 },
  shots: [
    { id: 1, a: 0, b: f1(14), light: "night", fog: [15, 115] },          // takeoff into the fog -> vanished
    { id: 2, a: f1(14), b: f1(22), light: "golden", fog: [200, 1500] },                       // two islands, the route
    { id: 3, a: f1(22), b: f1(31), light: "golden" },                       // Captain Calloway in the cockpit
    { id: 4, a: f1(31), b: f1(49), light: "night", fog: [1, 10] },         // fog past the wingtip -> the compass
    { id: 5, a: f1(49), b: f1(64), light: "lamp" },                         // the salesman hugs his suitcase
    { id: 6, a: f1(64), b: f1(77), light: "lamp" },                         // slides it under the seat, behind the cockpit
    { id: 7, a: f1(77), b: f1(87), light: "lamp" },                         // the needle creeps
    { id: 8, a: f1(87), b: f1(95), light: "lamp" },                         // the radio: static
    { id: 9, a: f1(95), b: f1(109), light: "night", fog: [30, 420] },      // airport should be below: black water
    { id: 10, a: f1(109), b: f1(120), light: "lamp" },                      // the radar blip blinks and is gone
    { id: 11, a: f1(120), b: f1(131), light: "golden", fog: [60, 520] },   // sunrise: boats and planes search
    { id: 12, a: f1(131), b: f1(142), light: "fog", fog: [20, 200] },      // nothing: binoculars, a shrug
    { id: 13, a: f1(142), b: f1(154), light: "fog", fog: [30, 260] },      // calm sea / the fog never lifts
    { id: 14, a: f1(154), b: f1(165), light: "fog", fog: [25, 220] },      // the newspaper
    { id: 15, a: f1(165), b: f1(180), light: "night", fog: [25, 200] },    // the families light candles
    { id: 16, a: f1(180), b: f1(200), light: "night", fog: [25, 220] },    // 2 a.m., the tower radio crackles
    { id: 17, a: f1(200), b: f1(211), light: "night", fog: [30, 240] },    // touchdown between the candles, the door
    { id: 18, a: f1(211), b: 0, light: "night", fog: [25, 200] },          // 31 boarded, 32 walk off
  ],
};
P1.shots[17].b = P1.total;

const P2: PartData = {
  total: Math.ceil(END2 * FPS + 0.35 * FPS + 1), W: W2, flash: -100, flashCol: "#ffffff",
  xfade: { 3: 12, 5: 8, 6: 8, 9: 8, 11: 8, 12: 8, 15: 10 },
  shots: [
    { id: 1, a: 0, b: f2(8), light: "night", fog: [25, 200] },              // the stranger steps down
    { id: 2, a: f2(8), b: f2(18), light: "night", fog: [25, 200] },         // who? where?
    { id: 3, a: f2(18), b: f2(34), light: "night", fog: [3, 40] },          // flashback: following the compass out to sea
    { id: 4, a: f2(34), b: f2(55), light: "night", fog: [12, 160], moon: true }, // fuel low, the beach, landing
    { id: 5, a: f2(55), b: f2(70), light: "golden", fog: [40, 400] },       // luckily / the radio smashed
    { id: 6, a: f2(70), b: f2(80), light: "night", fog: [20, 180] },        // a campfire down the beach
    { id: 7, a: f2(80), b: f2(107), light: "night", fog: [20, 180] },       // the fisherman
    { id: 8, a: f2(107), b: f2(118), light: "night", fog: [20, 180] },      // he notices the compass is lying
    { id: 9, a: f2(118), b: f2(134), light: "night", stars: true },         // a compass points at the Earth
    { id: 10, a: f2(134), b: f2(147), light: "night", fog: [20, 180] },     // the suitcase full of magnets
    { id: 11, a: f2(147), b: f2(167), light: "day" },                       // mum across town / someone in your ear
    { id: 12, a: f2(167), b: f2(182), light: "night", fog: [40, 900], stars: true, moon: true }, // stars, the North Star
    { id: 13, a: f2(182), b: f2(200), light: "night", fog: [40, 600], stars: true }, // radio rebuilt, luggage left
    { id: 14, a: f2(200), b: f2(216), light: "night", fog: [60, 900], stars: true, moon: true }, // takeoff from the sand
    { id: 15, a: f2(216), b: f2(235), light: "night", fog: [25, 200] },     // the woman with a candle
    { id: 16, a: f2(235), b: 0, light: "night", fog: [25, 200] },           // her sister, and her husband
  ],
};
P2.shots[15].b = P2.total;

const PARTS: Record<number, PartData> = { 1: P1, 2: P2 };
export let PART = 1;
export let TOTAL = P1.total;
export let SHOTS: ShotDef[] = P1.shots;
export let XFADE: Record<number, number> = P1.xfade;
export let FLASH_AT = P1.flash;
export let W: number[] = W1;
export const TOTAL1 = P1.total, TOTAL2 = P2.total;
export const setPart = (p: number) => {
  if (p === PART && SHOTS === PARTS[p].shots) return;
  PART = p; const d = PARTS[p];
  TOTAL = d.total; SHOTS = d.shots; XFADE = d.xfade; FLASH_AT = d.flash; W = d.W;
  CAMS = p === 1 ? CAMS1 : CAMS2; DOF = p === 1 ? DOF1 : DOF2; KICKS = p === 1 ? KICKS1 : KICKS2;
};

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};
/** word start (s) of the current part */
export const w = (i: number) => W[i];

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mixC = (a: Cam, b: Cam, k: number): Cam => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: a.fov + (b.fov - a.fov) * k, roll: a.roll + (b.roll - a.roll) * k,
});
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mixC(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
const zoom = (pos: V3, look: V3, fov: number, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos, look, fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k), ...rest });

// ---------------- the plane ----------------
/** pose of Flight 412 in shot id at time t (world units; nose toward +x at yaw 0) */
export type PlanePose = { on: boolean; x: number; y: number; z: number; yaw: number; pitch: number; roll: number; gear: boolean; prop: number; door: number; lit: boolean };
const off: PlanePose = { on: false, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, gear: true, prop: 0, door: 0, lit: true };
export const GEAR_Y = 2.35; // fuselage centre above the ground when parked
/** takeoff roll along the runway (part 1, shot 1): starts x = -150, lifts off at t1, climbs into the fog */
const takeoff = (t: number, t0: number, t1: number) => {
  const u = Math.max(0, t - t0), v = 9 + 6 * u; // speed m/s, accelerating
  const x = -150 + 9 * u + 3 * u * u, air = Math.max(0, t - t1);
  return { x, y: D0 + GEAR_Y + 7 * air * air + 4 * air, pitch: Math.min(0.16, air * 0.25), v };
};
export const planeAt = (id: number, t: number): PlanePose => {
  if (PART === 1) switch (id) {
    case 1: { const k = takeoff(t, 0, w(4) - 0.1); return { ...off, on: true, x: k.x, y: k.y, z: 0, pitch: k.pitch, gear: true, prop: t * 40 }; }
    case 2: { const u = (t - w(14)) / (w(22) - w(14)); return { ...off, on: true, x: 150 + 330 * u, y: 120, z: -60 - 120 * u, yaw: Math.atan2(120, 330), gear: false, prop: t * 40, lit: false }; }
    case 4: case 9: return { ...off, on: true, x: FLY.x, y: FLY.y, z: FLY.z, roll: 0.03 * Math.sin(t * 0.8), pitch: 0.01 * Math.sin(t * 1.1), gear: false, prop: t * 40 };
    case 17: { // landing: touchdown ~w(201) at x 60, rolls to PARK
      const td = w(201) + 0.25, u = t - td;
      if (u < 0) return { ...off, on: true, x: 60 + 55 * u, y: D0 + GEAR_Y - 6 * u, z: 0, pitch: 0.05, gear: true, prop: t * 40 };
      const uu = Math.min(u, 55 / 18.9), x = 60 + 55 * uu - 9.45 * uu * uu;
      return { ...off, on: true, x, y: D0 + GEAR_Y, z: 0, pitch: 0.05 * Math.max(0, 1 - u * 2), gear: true, prop: t * (40 - Math.min(30, u * 8)), door: id === 17 ? clamp01((t - w(208) + 0.1) / 0.9) : 1 };
    }
    case 18: return { ...off, on: true, x: PARK.x, y: D0 + GEAR_Y, z: 0, gear: true, prop: 0, door: 1 };
  }
  if (PART === 2) switch (id) {
    case 1: case 2: case 15: case 16: return { ...off, on: true, x: PARK.x, y: D0 + GEAR_Y, z: 0, gear: true, prop: 0, door: 1 };
    case 3: { const u = (t - w(18)) / (w(34) - w(18)); return { ...off, on: true, x: FLY.x, y: FLY.y, z: FLY.z, yaw: -0.12 * smooth(u), roll: -0.12 * smooth(u * 2) * (1 - smooth((u - 0.6) * 3)), gear: false, prop: t * 40 }; }
    case 4: { // approach above the sea toward the beach, then the touchdown on the sand
      const td = w(48) + 0.5, u = t - td;
      const x = BEACH.x - 30 + 38 * u, y = u < 0 ? groundY(BEACH.x, BEACH.z) + GEAR_Y - 9 * u : groundY(BEACH.x, BEACH.z) + GEAR_Y;
      return { ...off, on: true, x, y, z: BEACH.z, pitch: u < 0 ? 0.06 : 0.04, gear: true, prop: t * 40 };
    }
    case 5: case 6: case 7: case 8: case 10: case 13: return { ...off, on: true, x: BEACH.x + 20, y: groundY(BEACH.x + 20, BEACH.z) + GEAR_Y, z: BEACH.z, gear: true, prop: 0, door: 1, lit: id !== 5 };
    case 14: { const t0 = w(203), t1 = w(210), k = takeoff(t, t0 - 0.5, t1); return { ...off, on: true, x: BEACH.x + 20 + (k.x + 150) * 1.0 - 0, y: groundY(BEACH.x, BEACH.z) + GEAR_Y + (k.y - D0 - GEAR_Y), z: BEACH.z, pitch: k.pitch, gear: true, prop: t * 40 }; }
  }
  return off;
};

// ---------------- part 1 cameras ----------------
const G = D0;
const K = (i: number) => F(P1W[i]);
// 1: takeoff, wide from the south edge of the runway
const P1S1a = (f: number) => zoom([-98, G + 3.3, -16], [-121, G + 2.0, 0], 50, pushK(f, 0, 0.0015));
const P1S1b = (f: number) => { const t = f / FPS, p = takeoff(t, 0, P1W[4] - 0.1); return zoom([-70, G + 1.5, -42], [p.x, p.y + 1, 0], 46, pushK(f, K(5), 0.0012)); };
// 2: aerial of both islands at sunset, the plane small between
const P1S2a = (f: number) => zoom([120, 170, 170], [400, 70, -160], 44, pushK(f, K(14), 0.0016));
// 3: Captain Calloway at the controls (cockpit, camera by the windshield looking back at her)
const capt: V3 = [CK.x + 0.15, 1.08, -0.55];
const P1S3a = (f: number) => dolly([CK.x + 1.05, 1.66, 0.28], [CK.x - 0.4, 0.95, -0.72], pushK(f, K(22), 0.0025), { fov: 64 });
const P1S3b = (f: number) => dolly([CK.x + 1.0, 1.3, -0.2], capt, pushK(f, K(29) - 2, 0.0025, 0.006, 30), { fov: 50, roll: 0.035 });
// 4: fog past the wing (plane at FLY), then the compass close-up
const P1S4a = (f: number) => dolly([FLY.x - 4.5, FLY.y + 2.6, FLY.z + 1.2], [FLY.x + 1.5, FLY.y - 0.6, FLY.z + 11], pushK(f, K(31), 0.0012), { fov: 58 });
const comp: V3 = [CK.x + 1.13, 1.43, 0];
const P1S4b = (f: number) => dolly([CK.x + 0.45, 1.5, 0.05], comp, pushK(f, K(43), 0.004, 0.008, 30), { fov: 34 });
// 5-6: the cabin: salesman in the front row (left aisle seat), camera at the front looking back
const sales: V3 = [CB.x + 4.72, 1.0, CB.z - 0.5];
const P1S5a = (f: number) => dolly([CB.x + 5.9, 1.5, CB.z + 0.45], [CB.x + 3.6, 0.95, CB.z - 0.3], pushK(f, K(49), 0.002), { fov: 56 });
const P1S5b = (f: number) => dolly([CB.x + 5.9, 1.25, CB.z + 0.2], sales, pushK(f, K(55) - 2, 0.0025, 0.006, 30), { fov: 48 });
const P1S6a = (f: number) => dolly([CB.x + 5.9, 1.15, CB.z + 0.35], [CB.x + 4.75, 0.7, CB.z - 0.5], pushK(f, K(64), 0.0028), { fov: 52, roll: -0.035 });
const P1S6b = (f: number) => dolly([CB.x + 2.4, 1.6, CB.z + 0.75], [CB.x + 5.3, 1.0, CB.z - 0.3], pushK(f, K(73) - 2, 0.002, 0.005, 25), { fov: 50 });
// 7: the needle creeps (extreme close-up, slow push)
const P1S7a = (f: number) => dolly([CK.x + 0.7, 1.46, 0.02], comp, pushK(f, K(77), 0.004), { fov: 30 });
const P1S7b = (f: number) => dolly([CK.x + 0.7, 1.46, 0.02], comp, pushK(f, K(80) - 2, 0.0035, 0.009, 30) * pushK(K(80) - 2, K(77), 0.004), { fov: 30, roll: 0.03 });
// 8: the radio, captain taps it
const radio: V3 = [CK.x + 1.1, 1.0, -0.15];
const P1S8a = (f: number) => dolly([CK.x + 0.11, 1.35, 0.78], [CK.x + 0.63, 1.0, -0.35], pushK(f, K(87), 0.0025), { fov: 60 });
const P1S8b = (f: number) => dolly([CK.x + 0.45, 1.2, 0.35], [CK.x + 0.85, 0.98, -0.2], pushK(f, K(92) - 2, 0.003, 0.007, 30), { fov: 46, roll: -0.03 });
// 9: she looks down out of the side window; then high above the plane: only black water
const P1S9a = (f: number) => dolly([CK.x + 0.95, 1.3, 0.2], [CK.x + 0.1, 1.05, -0.75], pushK(f, K(95), 0.0025), { fov: 52 });
const P1S9b = (f: number) => zoom([FLY.x - 14, FLY.y + 30, FLY.z - 10], [FLY.x + 6, 0, FLY.z + 30], 50, pushK(f, K(105), 0.0018));
// 10: tower room radar
const scope: V3 = [TR.x + 1.25, 1.12, 0];
const P1S10a = (f: number) => dolly([TR.x - 0.6, 1.7, 0.9], [TR.x + 0.8, 1.15, 0.05], pushK(f, K(109), 0.0022), { fov: 46 });
const P1S10b = (f: number) => dolly([TR.x + 0.45, 1.25, 0.05], scope, pushK(f, K(115) - 3, 0.003, 0.007, 30), { fov: 36 });
const P1S10c = (f: number) => dolly([TR.x + 1.25 - 1.6, 1.55, -0.8], [TR.x + 0.35, 1.35, 0.35], pushK(f, K(119) - 2, 0.003, 0.008, 25), { fov: 40, roll: 0.04 });
// 11: sunrise search, wide over the sea
const P1S11a = (f: number) => zoom([SEARCH.x - 50, 22, SEARCH.z - 80], [SEARCH.x + 10, 6, SEARCH.z + 40], 46, pushK(f, K(120), 0.0016));
const P1S11b = (f: number) => zoom([SEARCH.x - 60, 14, SEARCH.z - 60], [SEARCH.x + 30, 28, SEARCH.z + 60], 46, pushK(f, K(125) - 2, 0.0016, 0.004, 25));
// 12: searcher with binoculars on the boat
const boat0: V3 = [SEARCH.x, 1.2, SEARCH.z];
const P1S12a = (f: number) => dolly([SEARCH.x + 0.6, 2.75, SEARCH.z - 5.0], [SEARCH.x, 2.5, SEARCH.z - 1.0], pushK(f, K(131), 0.0025), { fov: 40 });
const P1S12b = (f: number) => dolly([SEARCH.x - 1.6, 2.4, SEARCH.z - 4.4], [SEARCH.x + 0.2, 2.2, SEARCH.z - 1.0], pushK(f, K(140) - 2, 0.0025, 0.006, 30), { fov: 42, roll: -0.03 });
// 13: the calm sea, the fog rolls in
const P1S13a = (f: number) => zoom([SEARCH.x + 16, 3.2, SEARCH.z - 28], [SEARCH.x, 1.5, SEARCH.z], 44, pushK(f, K(142), 0.0016));
const P1S13b = (f: number) => zoom([SEARCH.x + 16, 3.4, SEARCH.z - 28], [SEARCH.x, 1.8, SEARCH.z], 44, pushK(f, K(147) - 2, 0.002, 0.005, 25));
// 14: the newspaper (newsboy in front of the terminal)
const boy: V3 = [TERMINAL.x, G, TERMINAL.z + 14];
const P1S14a = (f: number) => dolly([boy[0] + 0.3, G + 1.1, boy[2] + 3.0], [boy[0], G + 0.95, boy[2]], pushK(f, K(154), 0.0025), { fov: 42 });
const P1S14b = (f: number) => dolly([boy[0] + 0.1, G + 1.0, boy[2] + 1.35], [boy[0], G + 0.92, boy[2]], pushK(f, K(161) - 2, 0.003, 0.007, 30), { fov: 40, roll: 0.03 });
// 15: families at the runway edge light candles (south edge, near PARK)
const FAM = { x: PARK.x - 4, z: -24 };
const P1S15a = (f: number) => dolly([FAM.x - 9, G + 2.6, FAM.z - 9], [FAM.x, G + 1.1, FAM.z + 3], pushK(f, K(165), 0.0018), { fov: 46 });
const P1S15b = (f: number) => dolly([FAM.x + 0.4, G + 1.15, FAM.z - 2.4], [FAM.x, G + 0.95, FAM.z], pushK(f, K(175) - 2, 0.003, 0.007, 30), { fov: 40 });
// 16: the tower at night, then the radio crackles
const P1S16a = (f: number) => zoom([TOWER.x - 30, G + 3, TOWER.z - 38], [TOWER.x, G + 12, TOWER.z], 42, pushK(f, K(180), 0.002));
const P1S16b = (f: number) => dolly([TR.x - 0.9, 1.4, TR.z - 0.6], [TR.x + 0.4, 1.1, TR.z + 0.6], pushK(f, K(191) - 2, 0.003, 0.009, 25), { fov: 50, roll: -0.04 });
const P1S16c = (f: number) => dolly([TR.x - 0.6, 1.3, TR.z - 0.2], [TR.x + 0.2, 1.05, TR.z + 0.4], pushK(f, K(197) - 2, 0.003, 0.007, 30), { fov: 44 });
// 17: touchdown between the candles (low, from behind the families), then the door opens
const P1S17a = (f: number) => zoom([PARK.x + 8, G + 1.7, -31], [62, G + 3.5, 0], 44, pushK(f, K(200), 0.0018));
const door: V3 = [PARK.x - 5.62, G + 2.2, -1.3];
const P1S17b = (f: number) => dolly([door[0] + 3.5, G + 1.6, -11], [door[0], G + 2.2, -1.2], pushK(f, K(208) - 2, 0.0025, 0.006, 30), { fov: 40 });
// 18: passengers walk down the stairs; the 32nd in the doorway
const P1S18a = (f: number) => dolly([door[0] + 3.5, G + 1.7, -13], [door[0], G + 1.6, -2.5], pushK(f, K(211), 0.0018), { fov: 46 });
const P1S18b = (f: number) => dolly([door[0] + 4.2, G + 1.9, -4.8], [door[0], G + 2.15, -1.4], pushK(f, K(216) - 2, 0.003, 0.009, 40), { fov: 40 });

const CAMS1: Record<number, Key[]> = {
  1: [{ f: 0, s: P1S1a }, { f: K(5), cut: true, s: P1S1b }],
  2: [{ f: K(14) - 4, s: P1S2a }],
  3: [{ f: K(22) - 4, s: P1S3a }, { f: K(29) - 2, cut: true, s: P1S3b }],
  4: [{ f: K(31) - 4, s: P1S4a }, { f: K(43), cut: true, s: P1S4b }],
  5: [{ f: K(49), s: P1S5a }, { f: K(55) - 2, cut: true, s: P1S5b }],
  6: [{ f: K(64), s: P1S6a }, { f: K(73) - 2, cut: true, s: P1S6b }],
  7: [{ f: K(77), s: P1S7a }, { f: K(80) - 2, s: P1S7b }],
  8: [{ f: K(87), s: P1S8a }, { f: K(92) - 2, cut: true, s: P1S8b }],
  9: [{ f: K(95), s: P1S9a }, { f: K(105), cut: true, s: P1S9b }],
  10: [{ f: K(109), s: P1S10a }, { f: K(115) - 3, cut: true, s: P1S10b }, { f: K(119) - 2, cut: true, s: P1S10c }],
  11: [{ f: K(120) - 6, s: P1S11a }, { f: K(125) - 2, cut: true, s: P1S11b }],
  12: [{ f: K(131), s: P1S12a }, { f: K(140) - 2, cut: true, s: P1S12b }],
  13: [{ f: K(142), s: P1S13a }, { f: K(147) - 2, dur: 30, s: P1S13b }],
  14: [{ f: K(154), s: P1S14a }, { f: K(161) - 2, cut: true, s: P1S14b }],
  15: [{ f: K(165) - 6, s: P1S15a }, { f: K(175) - 2, cut: true, s: P1S15b }],
  16: [{ f: K(180), s: P1S16a }, { f: K(191) - 2, cut: true, s: P1S16b }, { f: K(197) - 2, cut: true, s: P1S16c }],
  17: [{ f: K(200), s: P1S17a }, { f: K(208) - 2, cut: true, s: P1S17b }],
  18: [{ f: K(211), s: P1S18a }, { f: K(216) - 2, cut: true, s: P1S18b }],
};

// ---------------- part 2 cameras ----------------
const J = (i: number) => F(P2W[i]);
const P2S1a = (f: number) => dolly([door[0] + 3.9, G + 1.9, -4.8], [door[0], G + 2.05, -1.6], pushK(f, 0, 0.0018), { fov: 42 });
const P2S1b = (f: number) => dolly([door[0] + 3.2, G + 1.6, -12], [door[0] + 0.5, G + 1.8, -3.2], pushK(f, J(5) - 2, 0.002, 0.005, 25), { fov: 42 });
const P2S2a = (f: number) => dolly([FAM.x + 0.3, G + 1.6, FAM.z - 7.5], [FAM.x - 0.3, G + 1.2, FAM.z], pushK(f, J(8), 0.0025), { fov: 50 });
const P2S2b = (f: number) => dolly([FAM.x - 1.0, G + 1.4, FAM.z - 4.6], [FAM.x - 0.6, G + 1.3, FAM.z], pushK(f, J(13) - 2, 0.003, 0.007, 30), { fov: 44, roll: -0.035 });
const P2S3a = (f: number) => dolly([FLY.x - 24, FLY.y + 6, FLY.z - 14], [FLY.x, FLY.y, FLY.z], pushK(f, J(18), 0.0018), { fov: 40 });
const P2S3b = (f: number) => dolly([CK.x + 0.7, 1.46, 0.02], comp, pushK(f, J(27) - 2, 0.0035, 0.008, 30), { fov: 30, roll: -0.03 });
const fuel: V3 = [CK.x + 1.16, 1.18, -0.42];
const P2S4a = (f: number) => dolly([CK.x + 0.62, 1.22, -0.36], fuel, pushK(f, J(34), 0.0035, 0.008, 30), { fov: 32 });
const P2S4b = (f: number) => { const t = f / FPS, p = planeAt(4, t); return dolly([p.x - 26, p.y + 9, p.z - 16], [p.x + 26, groundY(BEACH.x, BEACH.z) + 1, p.z + 4], pushK(f, J(41) - 2, 0.0015), { fov: 46 }); };
const P2S4c = (f: number) => zoom([BEACH.x + 30, groundY(BEACH.x + 30, BEACH.z - 22) + 1.4, BEACH.z - 22], [BEACH.x + 5, groundY(BEACH.x, BEACH.z) + 2.5, BEACH.z], 44, pushK(f, J(48) - 2, 0.0018));
const bz = BEACH.z, gyb = (x: number, z: number) => groundY(x, z);
const P2S5a = (f: number) => zoom([BEACH.x + 6, gyb(BEACH.x + 6, bz - 30) + 2.2, bz - 30], [BEACH.x + 18, gyb(BEACH.x + 18, bz) + 2.5, bz], 44, pushK(f, J(55), 0.0018));
const cop: V3 = [BEACH.x + 10, 0, bz - 6];
const P2S5b = (f: number) => dolly([cop[0] + 0.4, gyb(cop[0], cop[2]) + 1.55, cop[2] - 3.2], [cop[0], gyb(cop[0], cop[2]) + 1.35, cop[2]], pushK(f, J(62) - 2, 0.0025, 0.006, 30), { fov: 40 });
const P2S6a = (f: number) => zoom([BEACH.x - 8, gyb(BEACH.x - 8, bz - 12) + 1.7, bz - 12], [FIRE.x, gyb(FIRE.x, FIRE.z) + 1.2, FIRE.z], 40, pushK(f, J(70), 0.0016));
const P2S6b = (f: number) => zoom([BEACH.x - 8, gyb(BEACH.x - 8, bz - 12) + 1.7, bz - 12], [FIRE.x, gyb(FIRE.x, FIRE.z) + 1.2, FIRE.z], 40, pushK(f, J(75) - 2, 0.0018, 0.008, 30) * 0.55);
const fy = groundY(FIRE.x, FIRE.z);
const P2S7a = (f: number) => dolly([FIRE.x - 2.0, fy + 1.5, FIRE.z - 6.0], [FIRE.x + 0.7, fy + 0.8, FIRE.z + 0.6], pushK(f, J(80), 0.0022), { fov: 48 });
const P2S7b = (f: number) => dolly([FIRE.x + 0.6, fy + 1.7, FIRE.z - 6.0], [FIRE.x + 4.0, fy + 0.9, FIRE.z + 5], pushK(f, J(88) - 2, 0.0022, 0.005, 25), { fov: 50 });
const P2S7c = (f: number) => dolly([FIRE.x + 1.7, fy + 1.4, FIRE.z - 3.6], [FIRE.x + 1.3, fy + 1.1, FIRE.z + 0.75], pushK(f, J(96) - 2, 0.0028, 0.007, 30), { fov: 44, roll: 0.035 });
const P2S7d = (f: number) => dolly([FIRE.x + 2.6, fy + 1.2, FIRE.z - 3.4], [FIRE.x + 1.5, fy + 0.8, FIRE.z + 0.6], pushK(f, J(102) - 2, 0.0025), { fov: 48 });
const P2S8a = (f: number) => dolly([FIRE.x - 0.5, fy + 1.4, FIRE.z - 3.6], [FIRE.x - 0.5, fy + 1.0, FIRE.z + 0.7], pushK(f, J(107), 0.0028, 0.006, 30), { fov: 46 });
const P2S8b = (f: number) => dolly([FIRE.x - 1.0, fy + 1.1, FIRE.z - 0.75], [FIRE.x - 1.3, fy + 0.1, FIRE.z + 0.45], pushK(f, J(113) - 2, 0.0035, 0.008, 30), { fov: 44, roll: -0.03 });
const P2S9a = (f: number) => dolly([GL.x - 6.5, 1.8, -1.2], [GL.x - 0.6, 1.5, 0.2], pushK(f, J(118), 0.002), { fov: 42 });
const P2S9b = (f: number) => dolly([GL.x - 4.4, 1.7, -0.9], [GL.x - 0.4, 1.7, 0.3], pushK(f, J(130) - 2, 0.0025, 0.006, 30), { fov: 42, roll: 0.03 });
const P2S10a = (f: number) => dolly([FIRE.x - 1.3, fy + 1.5, FIRE.z - 3.4], [FIRE.x - 1.3, fy + 0.7, FIRE.z + 0.8], pushK(f, J(134), 0.0028), { fov: 50 });
const P2S10b = (f: number) => dolly([FIRE.x - 1.2, fy + 1.0, FIRE.z - 0.75], [FIRE.x - 1.35, fy + 0.1, FIRE.z + 0.45], pushK(f, J(142) - 2, 0.003, 0.008, 30), { fov: 44, roll: 0.035 });
const st = STREET;
const P2S11a = (f: number) => dolly([st.x - 0.6, G + 1.3, st.z - 4.0], [st.x + 1.5, G + 1.15, st.z + 6], pushK(f, J(147), 0.002), { fov: 44 });
const P2S11b = (f: number) => zoom([st.x - 0.6, G + 1.3, st.z - 4.0], [st.x + 6.5, G + 2.0, st.z + 52], 44, pushK(f, J(153) - 2, 0.002, 0.006, 30) * 0.3);
const P2S11c = (f: number) => dolly([st.x - 0.2, G + 1.15, st.z - 2.6], [st.x + 0.35, G + 1.05, st.z], pushK(f, J(159) - 2, 0.003, 0.009, 30), { fov: 42, roll: -0.04 });
const P2S12a = (f: number) => zoom([FIRE.x - 4, fy + 1.2, FIRE.z - 6], [FIRE.x + 6, fy + 18, FIRE.z + 30], 50, pushK(f, J(167), 0.0018));
const P2S12b = (f: number) => dolly([FIRE.x + 1.0, fy + 0.9, FIRE.z - 3.0], [FIRE.x + 1.2, fy + 1.6, FIRE.z + 0.5], pushK(f, J(176) - 2, 0.0025, 0.006, 30), { fov: 46 });
const P2S13a = (f: number) => dolly([cop[0] - 0.4, gyb(cop[0], cop[2]) + 1.4, cop[2] - 3.0], [cop[0], gyb(cop[0], cop[2]) + 1.2, cop[2]], pushK(f, J(182), 0.0025), { fov: 42 });
const py = groundY(PILE.x, PILE.z);
const P2S13b = (f: number) => dolly([PILE.x + 5, py + 2.6, PILE.z - 9], [PILE.x, py + 0.8, PILE.z], pushK(f, J(193) - 2, 0.0022, 0.005, 25), { fov: 44 });
const P2S14a = (f: number) => zoom([BEACH.x + 40, gyb(BEACH.x + 40, bz - 34) + 1.5, bz - 34], [BEACH.x + 30, gyb(BEACH.x, bz) + 3, bz], 46, pushK(f, J(200), 0.0015));
const P2S14b = (f: number) => { const p = planeAt(14, f / FPS); return zoom([BEACH.x + 120, gyb(BEACH.x + 120, bz - 50) + 1.6, bz - 50], [Math.min(p.x, BEACH.x + 200), p.y + 6, bz], 46, pushK(f, J(210) - 2, 0.0015)); };
const P2S15a = (f: number) => dolly([FAM.x - 2.4, G + 1.6, FAM.z - 6.8], [FAM.x - 0.2, G + 1.2, FAM.z], pushK(f, J(216), 0.0022), { fov: 46 });
const P2S15b = (f: number) => dolly([FAM.x - 0.4, G + 1.4, FAM.z - 3.6], [FAM.x, G + 1.3, FAM.z], pushK(f, J(229) - 2, 0.003, 0.006, 30), { fov: 42, roll: 0.03 });
const P2S16a = (f: number) => dolly([FAM.x + 0.3, G + 1.6, FAM.z - 6.8], [FAM.x + 0.1, G + 1.2, FAM.z], pushK(f, J(235), 0.0022), { fov: 46 });
const P2S16b = (f: number) => dolly([FAM.x + 0.7, G + 1.5, FAM.z - 5.2], [FAM.x + 0.7, G + 1.25, FAM.z], pushK(f, J(243) - 2, 0.003, 0.008, 40), { fov: 44, roll: -0.03 });

const CAMS2: Record<number, Key[]> = {
  1: [{ f: 0, s: P2S1a }, { f: J(5) - 2, cut: true, s: P2S1b }],
  2: [{ f: J(8), s: P2S2a }, { f: J(13) - 2, cut: true, s: P2S2b }],
  3: [{ f: J(18) - 6, s: P2S3a }, { f: J(27) - 2, cut: true, s: P2S3b }],
  4: [{ f: J(34), s: P2S4a }, { f: J(41) - 2, cut: true, s: P2S4b }, { f: J(48) - 2, cut: true, s: P2S4c }],
  5: [{ f: J(55) - 4, s: P2S5a }, { f: J(62) - 2, cut: true, s: P2S5b }],
  6: [{ f: J(70) - 4, s: P2S6a }, { f: J(75) - 2, s: P2S6b }],
  7: [{ f: J(80), s: P2S7a }, { f: J(88) - 2, cut: true, s: P2S7b }, { f: J(96) - 2, cut: true, s: P2S7c }, { f: J(102) - 2, cut: true, s: P2S7d }],
  8: [{ f: J(107), s: P2S8a }, { f: J(113) - 2, cut: true, s: P2S8b }],
  9: [{ f: J(118) - 4, s: P2S9a }, { f: J(130) - 2, cut: true, s: P2S9b }],
  10: [{ f: J(134) - 4, s: P2S10a }, { f: J(142) - 2, cut: true, s: P2S10b }],
  11: [{ f: J(147) - 4, s: P2S11a }, { f: J(153) - 2, cut: true, s: P2S11b }, { f: J(159) - 2, cut: true, s: P2S11c }],
  12: [{ f: J(167) - 4, s: P2S12a }, { f: J(176) - 2, cut: true, s: P2S12b }],
  13: [{ f: J(182), s: P2S13a }, { f: J(193) - 2, cut: true, s: P2S13b }],
  14: [{ f: J(200), s: P2S14a }, { f: J(210) - 2, cut: true, s: P2S14b }],
  15: [{ f: J(216) - 5, s: P2S15a }, { f: J(229) - 2, cut: true, s: P2S15b }],
  16: [{ f: J(235), s: P2S16a }, { f: J(243) - 2, cut: true, s: P2S16b }],
};
let CAMS = CAMS1;

// impact kicks: image offset flips sign every frame, decays over 7 f
const KICKS1: [number, number][] = [[P1W[115], 0.5], [P1W[191], 0.8], [P1W[201] + 0.25, 0.6], [P1W[216], 0.5]];
const KICKS2: [number, number][] = [[P2W[48] + 0.5, 1.0], [P2W[65], 0.8], [P2W[142], 0.6], [P2W[160], 1.0], [P2W[243], 0.5]];
let KICKS = KICKS1;
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
export const camAt = (id: number, f: number): Cam => {
  const c = run(CAMS[id], f), a = kickAt(f / FPS);
  if (!a) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a;
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};

// ---------------- lens ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
const at = (p: V3): (() => V3) => () => p;
const DOF1: Dof[] = [
  { f: 0, cInf: 0 }, { f: K(14), cInf: 0 },
  { f: K(22), cInf: 12, focus: at(capt) },
  { f: K(31), cInf: 0 }, { f: K(43), cInf: 14, focus: at(comp) },
  { f: K(49), cInf: 10, focus: at(sales) }, { f: K(55) - 2, cInf: 13, focus: at(sales) },
  { f: K(64), cInf: 13, focus: at([CB.x + 4.8, 0.6, CB.z - 0.5]) }, { f: K(73) - 2, cInf: 8, focus: at(sales) },
  { f: K(77), cInf: 15, focus: at(comp) },
  { f: K(87), cInf: 12, focus: at([CK.x + 0.7, 1.15, -0.4]) }, { f: K(92) - 2, cInf: 14, focus: at(radio) },
  { f: K(95), cInf: 12, focus: at([CK.x + 0.2, 1.25, -0.55]) }, { f: K(105), cInf: 0 },
  { f: K(109), cInf: 11, focus: at([TR.x + 0.4, 1.3, 0.3]) }, { f: K(115) - 3, cInf: 14, focus: at(scope) }, { f: K(119) - 2, cInf: 12, focus: at([TR.x + 0.4, 1.35, 0.35]) },
  { f: K(120), cInf: 0 },
  { f: K(131), cInf: 12, focus: at([SEARCH.x, 2.5, SEARCH.z - 1.0]) },
  { f: K(142), cInf: 0 },
  { f: K(154), cInf: 12, focus: at([boy[0], G + 1.0, boy[2]]) },
  { f: K(165), cInf: 8, focus: at([FAM.x, G + 1.4, FAM.z]) }, { f: K(175) - 2, cInf: 13, focus: at([FAM.x, G + 1.0, FAM.z]) },
  { f: K(180), cInf: 0 }, { f: K(191) - 2, cInf: 12, focus: at([TR.x + 0.4, 1.35, 0.35]) },
  { f: K(200), cInf: 0 }, { f: K(208) - 2, cInf: 9, focus: at(door) },
  { f: K(211), cInf: 6, focus: at([door[0], G + 1.6, -2.5]) }, { f: K(216) - 2, cInf: 10, focus: at([door[0], G + 2.2, -1.5]) },
];
const DOF2: Dof[] = [
  { f: 0, cInf: 10, focus: at([door[0], G + 2.0, -1.8]) }, { f: J(5) - 2, cInf: 6, focus: at([door[0] + 0.5, G + 1.8, -3.2]) },
  { f: J(8), cInf: 12, focus: at([FAM.x, G + 1.5, FAM.z]) },
  { f: J(18), cInf: 0 }, { f: J(27) - 2, cInf: 15, focus: at(comp) },
  { f: J(34), cInf: 15, focus: at(fuel) }, { f: J(41) - 2, cInf: 0 },
  { f: J(55), cInf: 0 }, { f: J(62) - 2, cInf: 12, focus: at([cop[0], gyb(cop[0], cop[2]) + 1.4, cop[2]]) },
  { f: J(70), cInf: 0 },
  { f: J(80), cInf: 9, focus: at([FIRE.x + 1.2, fy + 1.0, FIRE.z + 0.8]) }, { f: J(88) - 2, cInf: 4, focus: at([FIRE.x + 2, fy + 1.0, FIRE.z + 2]) },
  { f: J(96) - 2, cInf: 13, focus: at([FIRE.x + 1.3, fy + 0.9, FIRE.z + 0.8]) }, { f: J(102) - 2, cInf: 12, focus: at([FIRE.x + 1.3, fy + 0.8, FIRE.z + 0.8]) },
  { f: J(107), cInf: 12, focus: at([FIRE.x - 0.9, fy + 0.85, FIRE.z + 0.4]) }, { f: J(113) - 2, cInf: 15, focus: at([FIRE.x - 1.3, fy + 0.6, FIRE.z + 0.5]) },
  { f: J(118), cInf: 6, focus: at([GL.x - 0.6, 1.5, 0.2]) },
  { f: J(134), cInf: 12, focus: at([FIRE.x - 1.4, fy + 0.55, FIRE.z + 0.6]) }, { f: J(142) - 2, cInf: 14, focus: at([FIRE.x - 1.6, fy + 0.4, FIRE.z + 0.55]) },
  { f: J(147), cInf: 10, focus: at([st.x, G + 1.0, st.z]) }, { f: J(153) - 2, cInf: 0 }, { f: J(159) - 2, cInf: 13, focus: at([st.x + 0.2, G + 1.0, st.z]) },
  { f: J(167), cInf: 0 }, { f: J(176) - 2, cInf: 11, focus: at([FIRE.x + 1.2, fy + 1.4, FIRE.z + 0.6]) },
  { f: J(182), cInf: 12, focus: at([cop[0], gyb(cop[0], cop[2]) + 1.2, cop[2]]) }, { f: J(193) - 2, cInf: 5 },
  { f: J(200), cInf: 0 },
  { f: J(216), cInf: 11, focus: at([FAM.x - 0.4, G + 1.4, FAM.z]) }, { f: J(229) - 2, cInf: 14, focus: at([FAM.x - 0.3, G + 1.4, FAM.z]) },
  { f: J(235), cInf: 11, focus: at([FAM.x, G + 1.4, FAM.z]) }, { f: J(243) - 2, cInf: 12, focus: at([FAM.x + 0.6, G + 1.4, FAM.z]) },
];
let DOF = DOF1;
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};

/** near framing objects (Kenney names accepted by kitClone), visible a <= f < b inside their own shot */
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
export { FAM, sales, comp, radio, fuel, scope, door, boy, cop, capt };
