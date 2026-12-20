// Timeline of "The War Over One Pig": shots timed to the voice words (~/pig-war-short/voice/words.json), the island
// layout, and the camera grammar from the bridge short (smootherstep glides 18-40 f, cuts on big reframes, every hold
// pushes in, flip kicks on impacts, no hand-held float).
export const FPS = 30;
export const TOTAL = 1982; // 66.06 s of voice
export const D0 = 2.0; // island top above the sea (m)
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

// ---------------- the island ----------------
// San Juan Island as one ellipse (centre ISLE, radii RX x RZ), flat grass top at D0 inside e < 0.95, a beach that
// drops to below the sea (y 0) by e = 1.04. The bay and the ships lie to the south (-z); cameras mostly look north.
export const ISLE = { x: 0, z: 70, rx: 180, rz: 70 };
export const isleE = (x: number, z: number) => Math.hypot((x - ISLE.x) / ISLE.rx, (z - ISLE.z) / ISLE.rz);
export const groundY = (x: number, z: number) => {
  const e = isleE(x, z);
  return e < 0.95 ? D0 : D0 + (-0.6 - D0) * clamp01((e - 0.95) / 0.09);
};

// places (x, z) on the island; y from groundY
export const FARM = { farmer: [0.9, 24] as const, pig: [-1.0, 25.6] as const, owner: [-0.55, 24.6] as const, deadPig: [-1.5, 26.5] as const };
export const FACE = { red: 40.75, blue: 39.25, z: 14.2 }; // the stand-off line on the beach meadow
export const LAND = { x: 80, boatZ: 2.2 }; // US landing beach
export const FORT = { x: 120, z: 34 }; // the American redoubt over the bay
export const JETTY = { x: -40, deck: 1.0, gov: [-40.75, -8.0] as const, adm: [-39.15, -8.6] as const };
export const EASEL = { x: -80, z: 40, w: 1.5, h: 2.2, cy: D0 + 1.7 };
export const YARD = { x: -120, z: 40 };
export const CAMP_UK = { x: 0, z: 95 }, CAMP_US = { x: 0, z: 127 }, PARTY = { x: 0, z: 111 };
export const HILL = { x: -20, z: 60 };
export const GRAVE = { x: 6, z: 18 };
export const KAISER_AT: [number, number] = [-78.75, 39.6];

// ships: [x, z] at rest; shot 7 glides them in from the west
export const SHIPS: [number, number][] = [[52, -58], [64, -74], [77, -63]];
export const shipX = (i: number, t: number) => SHIPS[i][0] - 60 * (1 - smooth((t - 21.3 + i * 0.25) / 2.6));
export const MOORED: [number, number] = [-47.5, -12];

// ---------------- shots ----------------
export type Light = "day" | "golden";
export type ShotDef = { id: number; a: number; b: number; light: Light };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 115, light: "day" },      // hook: stand-off -> farmer shoots the pig
  { id: 2, a: 115, b: 278, light: "day" },    // island aerial, 1859
  { id: 3, a: 278, b: 328, light: "day" },    // two flags on one hill
  { id: 4, a: 328, b: 449, light: "day" },    // the farm: potatoes, pig, bang
  { id: 5, a: 449, b: 532, light: "day" },    // ten dollars / a hundred
  { id: 6, a: 532, b: 656, light: "day" },    // arrest threat -> 64 soldiers land
  { id: 7, a: 656, b: 706, light: "day" },    // warships
  { id: 8, a: 706, b: 873, light: "day" },    // redoubt fills, cannons aimed at the bay
  { id: 9, a: 873, b: 950, light: "day" },    // governor on the jetty
  { id: 10, a: 950, b: 1115, light: "day" },  // admiral refuses
  { id: 11, a: 1115, b: 1171, light: "day" }, // luckily: nobody fired
  { id: 12, a: 1171, b: 1234, light: "golden" }, // unluckily: nobody went home
  { id: 13, a: 1234, b: 1414, light: "golden" }, // the treaty map: two channels
  { id: 14, a: 1414, b: 1571, light: "day" },  // two hedges, one pig
  { id: 15, a: 1571, b: 1771, light: "golden" }, // two camps, twelve years, holidays
  { id: 16, a: 1771, b: 1894, light: "day" },  // the Kaiser picks a channel
  { id: 17, a: 1894, b: TOTAL, light: "golden" }, // the only casualty
];
export const XFADE: Record<number, number> = { 4: 6, 9: 8, 11: 8, 12: 8, 13: 8, 14: 8, 15: 8, 16: 8, 17: 8 };
export const FLASH_AT = 115;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- story beats (seconds, from words.json; reactions land 0-3 f before the word) ----------------
export const BEAT = {
  because: 2.12, bang1: 3.02, pig1: 3.48,
  catches: 11.88, eating: 12.9, so: 14.02, bang2: 14.38,
  offers: 15.15, hundred: 16.51, threaten: 18.24, landing: 19.38, sixtyfour: 20.6,
  warships: 22.84, more: 23.55, fourHundred: 25.15, cannons: 27.9,
  governor: 29.12, thrown: 30.54, refuses: 32.45, nations: 34.09, squabble: 35.94,
  luckily: 37.17, unluckily: 39.03,
  middle: 43.14, channel1: 43.65, two: 44.69, island: 45.68,
  hedge: 49.33, twoHedges: 50.21, pigBetween: 51.14,
  stayed: 53.83, twelve: 54.63, visiting: 57.17,
  kaiser: 60.54, pick: 61.03, gave: 62.15, america: 63.07, casualty: 64.03, lastPig: 65.55,
};
/** map board state: 0 plain map + treaty, 1 one line "down the middle", 2 both channels lit, 3 island pulses, 4 Haro chosen + island American */
export const mapState = (t: number) => (t >= BEAT.gave - 0.07 ? 4 : t >= BEAT.island - 0.07 ? 3 : t >= BEAT.two - 0.07 ? 2 : t >= BEAT.channel1 - 0.07 ? 1 : 0);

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
const T = (f: number) => f / FPS;
const F = (s: number) => Math.round(s * FPS);
/** push-in factor since f0 (subject grows ~rate per frame); punch raises it for the first n frames with soft edges */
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
const rolled = (s: (f: number) => Shot, roll: number) => (f: number): Shot => ({ ...s(f), roll });

const G = D0;
const [fx, fz] = FARM.farmer, [px, pz] = FARM.pig, [ox, oz] = FARM.owner;
// 1: hook
const S1a = (f: number) => dolly([40, G + 1.6, 8.2], [40, G + 1.5, FACE.z], pushK(f, 0, 0.003), { fov: 40 });
const S1b = (f: number) => dolly([0.25, G + 0.85, 17.5], [0.2, G + 0.9, 25], pushK(f, F(BEAT.because), 0.0025, 0.006, 30), { fov: 42, roll: -0.04 });
// 2: aerial
const S2a = (f: number) => zoom([40, 230, -270], [0, 0, 66], 40, pushK(f, 115, 0.0018));
const S2b = (f: number) => zoom([40, 230, -270], [-5, 0, 66], 40, pushK(f, F(6.51), 0.0018, 0.005, 30) * 0.8);
// 3: two flags on one hill
const S3a = (f: number) => dolly([HILL.x + 0.2, G + 1.0, HILL.z - 6.6], [HILL.x, G + 2.7, HILL.z], pushK(f, 278, 0.0025, 0.006, 30), { fov: 46 });
// 4: farm
const S4a = (f: number) => dolly([fx + 0.3, G + 1.55, fz - 4.4], [fx - 0.35, G + 1.4, fz + 0.4], pushK(f, 328, 0.0025), { fov: 40 });
const S4b = (f: number) => dolly([px + 1.2, G + 0.75, pz - 2.6], [px, G + 0.5, pz], pushK(f, F(BEAT.eating) - 1, 0.003), { fov: 36 });
const S4c = (f: number) => dolly([-0.45, G + 1.3, 17.6], [-0.15, G + 1.05, 25], pushK(f, F(BEAT.so), 0.0025), { fov: 42, roll: 0.04 });
// 5: offers
const S5a = (f: number) => dolly([0.05, G + 1.6, 17.7], [0.05, G + 1.4, 24.3], pushK(f, 449, 0.0025), { fov: 42 });
const S5b = (f: number) => dolly([ox - 0.4, G + 1.7, oz - 3.3], [ox, G + 1.55, oz], pushK(f, F(BEAT.hundred) - 1, 0.0015, 0.006, 30), { fov: 36, roll: -0.04 });
// 6: magistrate, then the landing
const S6a = (f: number) => dolly([0.2, G + 1.6, 17.8], [0.15, G + 1.45, 24.3], pushK(f, 532, 0.0025, 0.005, 25), { fov: 42 });
const S6b = (f: number) => dolly([LAND.x + 2.4, G + 1.6, 20.5], [LAND.x, G + 0.9, 8.5], pushK(f, F(BEAT.landing), 0.002, 0.006, 30), { fov: 44 });
// 7: warships from the beach
const S7a = (f: number) => zoom([63, G + 1.3, 9], [64, 5, -64], 38, pushK(f, 656, 0.002, 0.006, 30));
// 8: redoubt
const S8a = (f: number) => dolly([FORT.x + 6, G + 9.5, FORT.z + 19], [FORT.x - 2, G, FORT.z - 5], pushK(f, 706, 0.0018), { fov: 44, roll: -0.03 });
const S8b = (f: number) => zoom([FORT.x + 1.13, G + 1.45, FORT.z - 2.31], [64, -5, -64], 40, pushK(f, F(BEAT.cannons) - 1, 0.002, 0.005, 30), { roll: 0.035 });
// 9-10: jetty
const [gx, gz] = JETTY.gov, [ax, az] = JETTY.adm, JD = JETTY.deck;
const S9a = (f: number) => dolly([gx + 2.3, JD + 1.55, gz + 5.0], [gx + 0.3, JD + 1.3, gz], pushK(f, 873, 0.0025, 0.006, 30), { fov: 38 });
const S10a = (f: number) => dolly([ax + 1.0, JD + 1.6, az + 3.5], [ax, JD + 1.45, az], pushK(f, 950, 0.0025), { fov: 36 });
const S10b = (f: number) => dolly([gx + 7.5, JD + 3.2, gz + 10.5], [gx - 1.5, JD + 0.8, gz - 3], pushK(f, F(BEAT.nations) - 1, 0.002), { fov: 44 });
const S10c = (f: number) => dolly([ax + 0.8, JD + 1.5, az + 2.9], [ax, JD + 1.45, az], pushK(f, F(BEAT.squabble) - 1, 0.002, 0.006, 30), { fov: 34, roll: 0.05 });
// 11-12: the stand-off, then the long wait
const S11a = (f: number) => dolly([40, G + 1.8, 3.6], [40, G + 1.2, FACE.z], pushK(f, 1115, 0.002), { fov: 44 });
const S12a = (f: number) => dolly([40.3, G + 1.3, 6.2], [40, G + 0.8, FACE.z], pushK(f, 1171, 0.0022, 0.005, 25), { fov: 42, roll: -0.03 });
// 13: map
const E = EASEL;
const S13a = (f: number) => dolly([E.x + 0.25, E.cy, E.z - 4.5], [E.x, E.cy, E.z], pushK(f, 1234, 0.002), { fov: 40 });
const S13b = (f: number) => dolly([E.x + 0.15, E.cy + 0.05, E.z - 3.0], [E.x, E.cy + 0.05, E.z], pushK(f, F(BEAT.two) - 1, 0.0025), { fov: 40 });
const S13c = (f: number) => dolly([E.x, E.cy - 0.05, E.z - 1.6], [E.x, E.cy - 0.05, E.z], pushK(f, F(BEAT.island) - 1, 0.002, 0.005, 25), { fov: 38 });
// 14: hedges (camera looks along -x down the gap between the two hedges)
const Y = YARD;
const S14a = (f: number) => dolly([Y.x + 0.3, G + 4.6, Y.z - 8.6], [Y.x, G + 0.7, Y.z + 0.2], pushK(f, 1414, 0.002), { fov: 42 });
const S14b = (f: number) => dolly([Y.x - 2.2, G + 1.5, Y.z - 5.6], [Y.x - 1.0, G + 0.75, Y.z - 1.8], pushK(f, F(BEAT.hedge) - 1, 0.0025), { fov: 40, roll: 0.035 });
const S14c = (f: number) => dolly([Y.x, G + 8.2, Y.z - 7.4], [Y.x, G + 0.2, Y.z + 0.4], pushK(f, F(BEAT.twoHedges) - 1, 0.002, 0.005, 25), { fov: 44 });
const S14d = (f: number) => dolly([Y.x + 0.4, G + 1.95, Y.z - 3.0], [Y.x, G + 0.45, Y.z], pushK(f, F(BEAT.pigBetween) - 1, 0.003), { fov: 38, roll: -0.04 });
// 15: camps
const S15a = (f: number) => zoom([0, 30, 62], [0, G, 99], 44, pushK(f, 1571, 0.0015));
const S15b = (f: number) => zoom([0, 30, 62], [0, G, 99], 44, pushK(f, F(BEAT.twelve) - 1, 0.0015, 0.004, 30) * pushK(F(BEAT.twelve) - 1, 1571, 0.0015));
const S15c = (f: number) => dolly([PARTY.x + 0.4, G + 1.8, PARTY.z - 6.6], [PARTY.x + 0.1, G + 2.2, PARTY.z], pushK(f, F(BEAT.visiting) - 1, 0.0025), { fov: 44 });
// 16: the Kaiser at the map
const S16a = (f: number) => dolly([E.x + 0.5, E.cy + 0.1, E.z - 6.2], [E.x + 0.5, E.cy - 0.1, E.z], pushK(f, 1771, 0.002), { fov: 40 });
const S16b = (f: number) => dolly([E.x + 0.1, E.cy, E.z - 3.6], [E.x + 0.1, E.cy - 0.1, E.z], pushK(f, F(BEAT.gave) - 1, 0.0025, 0.006, 30), { fov: 40, roll: 0.035 });
// 17: the grave
const S17a = (f: number) => dolly([GRAVE.x + 0.6, G + 1.4, GRAVE.z - 4.6], [GRAVE.x, G + 1.5, GRAVE.z], pushK(f, 1894, 0.0022, 0.005, 25), { fov: 40 });
const S17b = (f: number) => dolly([GRAVE.x + 0.3, G + 1.9, GRAVE.z - 3.0], [GRAVE.x, G + 2.2, GRAVE.z], pushK(f, F(BEAT.lastPig) - 1, 0.0025, 0.006, 25), { fov: 40, roll: 0.03 });

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: S1a }, { f: F(BEAT.because), cut: true, s: S1b }],
  2: [{ f: 111, s: S2a }, { f: F(6.51) - 10, dur: 22, s: S2b }],
  3: [{ f: 274, s: S3a }],
  4: [{ f: 324, s: S4a }, { f: F(BEAT.eating) - 1, cut: true, s: S4b }, { f: F(BEAT.so), cut: true, s: S4c }],
  5: [{ f: 445, s: S5a }, { f: F(BEAT.hundred) - 1, cut: true, s: S5b }],
  6: [{ f: 528, s: S6a }, { f: F(BEAT.landing), cut: true, s: S6b }],
  7: [{ f: 652, s: S7a }],
  8: [{ f: 702, s: S8a }, { f: F(BEAT.cannons) - 1, cut: true, s: S8b }],
  9: [{ f: 869, s: S9a }],
  10: [{ f: 946, s: S10a }, { f: 990, dur: 20, s: rolled(S10a, -0.035) }, { f: F(BEAT.nations) - 1, cut: true, s: S10b }, { f: F(BEAT.squabble) - 1, cut: true, s: S10c }],
  11: [{ f: 1111, s: S11a }],
  12: [{ f: 1167, s: S12a }],
  13: [{ f: 1230, s: S13a }, { f: F(BEAT.two) - 13, dur: 26, s: S13b }, { f: F(BEAT.island) - 1, cut: true, s: S13c }],
  14: [{ f: 1410, s: S14a }, { f: F(BEAT.hedge) - 1, cut: true, s: S14b }, { f: F(BEAT.twoHedges) - 1, cut: true, s: S14c }, { f: F(BEAT.pigBetween) - 1, cut: true, s: S14d }],
  15: [{ f: 1567, s: S15a }, { f: F(BEAT.twelve) - 1, s: S15b }, { f: F(BEAT.visiting) - 1, cut: true, s: S15c }],
  16: [{ f: 1767, s: S16a }, { f: F(BEAT.gave) - 1, cut: true, s: S16b }],
  17: [{ f: 1890, s: S17a }, { f: F(BEAT.lastPig) - 12, dur: 24, s: S17b }],
};

// impact kicks: image offset flips sign every frame, decays over 7 f
const KICKS: [number, number][] = [[BEAT.bang1, 1.2], [BEAT.bang2, 1.2], [BEAT.warships + 0.05, 0.5], [BEAT.cannons, 0.4], [BEAT.gave, 0.5]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
export const camAt = (id: number, f: number): Cam => {
  const c = run(CAMS[id], f), a = kickAt(T(f));
  if (!a) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a;
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};

// ---------------- lens ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
const eye = (x: number, z: number, y = G + 1.6): (() => V3) => () => [x, y, z];
export const DOF: Dof[] = [
  { f: 0, cInf: 13, focus: eye(40, FACE.z) },              // stand-off MS
  { f: F(BEAT.because), cInf: 12, focus: eye(px, pz, G + 0.6) }, // farmer + pig low
  { f: 115, cInf: 0 },                                      // aerial
  { f: 278, cInf: 8, focus: eye(HILL.x, HILL.z, G + 2.2) },
  { f: 328, cInf: 11, focus: eye(fx, fz) },
  { f: F(BEAT.eating) - 1, cInf: 15, focus: eye(px, pz, G + 0.5) },
  { f: F(BEAT.so), cInf: 10, focus: eye(-0.1, 25, G + 1.0) },
  { f: 449, cInf: 11, focus: eye(-0.2, 24.4) },
  { f: F(BEAT.hundred) - 1, cInf: 14, focus: eye(ox, oz) },
  { f: 532, cInf: 11, focus: eye(-0.3, 24.4) },
  { f: F(BEAT.landing), cInf: 0 },                          // landing, ships, redoubt: readable
  { f: F(BEAT.cannons) - 1, cInf: 6 },
  { f: 873, cInf: 12, focus: eye(gx, gz, JD + 1.6) },
  { f: 950, cInf: 14, focus: eye(ax, az, JD + 1.6) },
  { f: F(BEAT.nations) - 1, cInf: 0 },
  { f: F(BEAT.squabble) - 1, cInf: 14, focus: eye(ax, az, JD + 1.6) },
  { f: 1115, cInf: 0 },
  { f: 1171, cInf: 7, focus: eye(40, FACE.z, G + 0.9) },
  { f: 1234, cInf: 8 },                                     // map: focus = look (board)
  { f: 1414, cInf: 0 },
  { f: F(BEAT.hedge) - 1, cInf: 10 },
  { f: F(BEAT.twoHedges) - 1, cInf: 0 },
  { f: F(BEAT.pigBetween) - 1, cInf: 13 },
  { f: 1571, cInf: 0 },
  { f: F(BEAT.visiting) - 1, cInf: 10, focus: eye(PARTY.x, PARTY.z) },
  { f: 1771, cInf: 6 },
  { f: 1894, cInf: 9 },
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
export const focusAt = (id: number, f: number): V3 => {
  const d = dofAt(f);
  return d.focus ? d.focus(f) : camAt(id, f).look;
};

/** near framing objects (Kenney names accepted by kitClone), visible a <= f < b inside their own shot */
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [
  { a: 328, b: F(BEAT.eating) - 1, kit: "plant_bushDetailed", pos: [fx + 2.3, G, fz - 2.4], s: 0.9, yaw: 0.4 }, // farm MS
  { a: 1894, b: TOTAL, kit: "flower_yellowA", pos: [GRAVE.x + 1.25, G, GRAVE.z - 2.6], s: 0.5 },
  { a: F(BEAT.visiting) - 1, b: 1771, kit: "stall-bench", pos: [PARTY.x - 1.9, G, PARTY.z - 3.2], s: 0.75, yaw: 0.3 },
];
