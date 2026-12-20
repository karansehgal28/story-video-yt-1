// Light presets per time of day. The sun is CAMERA-RELATIVE and frozen per shot (world.ts update()):
// az = degrees from the shot camera's forward axis (0 = sun straight ahead = backlight, +90 = screen right,
// 180 = behind camera), el = elevation. lit/shade/lift are LINEAR RGB multipliers for shade.ts (may exceed 1).
// Field names follow lighting.md 9.1 exactly (the CHAR and POST agents read them); values are tuned on renders.
type C3 = [number, number, number];
export type LightPreset = {
  az: number; el: number;
  lit: C3; shade: C3; lift: C3; lambert: number; sideK: number; term: number;      // world two-tone (shade.ts)
  charTint: C3; charShade: number; charGrad: number; bodyGrad: number; sideTint: C3; // character cards (cast.ts)
  blob: C3; actorShadow: boolean;                                                    // contact blobs / card shadows
  top: string; hor: string; skyCurve: C3; fog: string; fogNear: number; fogFar: number; sunDisc: string; // depth.md 6.5
  sunCol: string; sunI: number; sky: string; ground: string; hemiI: number;         // three lights (unpatched mats only)
  bias: number; normalBias: number;
};
export type LightName = "day" | "golden" | "night" | "fog" | "lamp";
export const LIGHTS: Record<LightName, LightPreset> = {
  day: {
    az: 75, el: 48,
    lit: [1.58, 1.5, 1.33], shade: [0.3, 0.29, 0.36], lift: [0.05, 0.06, 0.11], lambert: 0.35, sideK: 0.84, term: 0.2,
    charTint: [1.0, 0.94, 0.92], charShade: 0.86, charGrad: 0.07, bodyGrad: 0.2, sideTint: [0.92, 0.90, 0.96],
    blob: [0.62, 0.58, 0.58], actorShadow: false,
    top: "#3e7fd2", hor: "#b8d0ec", skyCurve: [0.0, 0.5, 0.6], fog: "#b8d0ec", fogNear: 25, fogFar: 300, sunDisc: "#000000",
    sunCol: "#fff3e0", sunI: 2.8, sky: "#dcecff", ground: "#b49a78", hemiI: 0.55,
    bias: -0.00025, normalBias: 0.015,
  },
  golden: {
    az: 6, el: 7,
    lit: [1.5, 0.68, 0.24], shade: [0.15, 0.15, 0.3], lift: [0.04, 0.06, 0.17], lambert: 0.35, sideK: 0.82, term: 0.07,
    charTint: [1.0, 0.78, 0.56], charShade: 0.88, charGrad: 0.1, bodyGrad: 0.25, sideTint: [0.85, 0.80, 0.95],
    blob: [0.75, 0.74, 0.9], actorShadow: true,
    top: "#6a4f8c", hor: "#ffd08a", skyCurve: [0.05, 0.6, 1.0], fog: "#efb489", fogNear: 50, fogFar: 380, sunDisc: "#ffcf9e",
    sunCol: "#ffab5e", sunI: 5.5, sky: "#d8b0b8", ground: "#8a6a60", hemiI: 0.5,
    bias: -0.0006, normalBias: 0.03,
  },
  // moonlit storybook night: cool blue key from a high moon, deep navy shade, readable faces
  night: {
    az: 60, el: 38,
    lit: [0.62, 0.74, 1.12], shade: [0.13, 0.15, 0.27], lift: [0.03, 0.045, 0.1], lambert: 0.35, sideK: 0.84, term: 0.2,
    charTint: [0.74, 0.82, 1.0], charShade: 0.84, charGrad: 0.08, bodyGrad: 0.22, sideTint: [0.8, 0.84, 1.0],
    blob: [0.5, 0.5, 0.62], actorShadow: false,
    top: "#0a1230", hor: "#2b3c66", skyCurve: [0.0, 0.5, 0.6], fog: "#26365c", fogNear: 25, fogFar: 220, sunDisc: "#dfe8ff",
    sunCol: "#c8d6ff", sunI: 1.6, sky: "#3a4a7a", ground: "#20263a", hemiI: 0.4,
    bias: -0.00025, normalBias: 0.015,
  },
  // overcast morning at sea: soft grey-blue light, almost no shadow contrast
  fog: {
    az: 70, el: 40,
    lit: [1.18, 1.18, 1.2], shade: [0.55, 0.57, 0.66], lift: [0.06, 0.07, 0.1], lambert: 0.3, sideK: 0.88, term: 0.35,
    charTint: [0.95, 0.96, 1.0], charShade: 0.9, charGrad: 0.05, bodyGrad: 0.15, sideTint: [0.92, 0.93, 0.98],
    blob: [0.7, 0.7, 0.74], actorShadow: false,
    top: "#9aa8bc", hor: "#c9d1db", skyCurve: [0.0, 0.5, 0.6], fog: "#c3ccd8", fogNear: 25, fogFar: 220, sunDisc: "#000000",
    sunCol: "#eef2f8", sunI: 1.6, sky: "#dfe6ef", ground: "#8a8f99", hemiI: 0.6,
    bias: -0.00025, normalBias: 0.015,
  },
  // warm cabin / cockpit / tower lamps at night (interiors; the windows show the night sky)
  lamp: {
    az: 110, el: 55,
    lit: [1.42, 1.16, 0.84], shade: [0.3, 0.25, 0.36], lift: [0.05, 0.04, 0.09], lambert: 0.35, sideK: 0.84, term: 0.2,
    charTint: [1.0, 0.86, 0.72], charShade: 0.86, charGrad: 0.08, bodyGrad: 0.22, sideTint: [0.85, 0.8, 0.95],
    blob: [0.6, 0.55, 0.6], actorShadow: false,
    top: "#0a1230", hor: "#24345a", skyCurve: [0.0, 0.5, 0.6], fog: "#24345a", fogNear: 25, fogFar: 300, sunDisc: "#000000",
    sunCol: "#ffd6a0", sunI: 2.0, sky: "#ffe0b8", ground: "#4a3a3a", hemiI: 0.5,
    bias: -0.00025, normalBias: 0.015,
  },
};

/** world-only look per light (sky stops by elevation in degrees, river colours, cloud palette). All colours are
 *  ON-SCREEN targets under the current PBR-Neutral tone map; world.ts pre-inverts the tone map (shade.ts untone). */
export type WorldLook = {
  sky: { c: string[]; e: number[] };                         // 5 stops: c[i] at elevation e[i] (deg), smoothstep between
  water: { near: string; mid: string; far: string; crest: string; trough: string; glint: string; shade: C3 };
  bounce: C3;                                                 // shade.ts uBounce: albedo x bounce on shaded faces turned to the lens
  sat: number;                                                // shade.ts uSat: world albedo saturation (1 = as painted)
  cloud: { lit: string; mid: string; shade: string };
};
export const LOOK: Record<LightName, WorldLook> = {
  day: {
    // depth.md 2.2: horizon #9fb6e6 just above the skyline, upper sky #5e93d9 at ~20 deg (grade: frame top #5997e2)
    sky: { c: ["#b8d0ec", "#9cbfea", "#6a9fe0", "#4f8cdb", "#3373cc"], e: [0, 3, 8, 16, 40] },
    water: { near: "#22a7b6", mid: "#167fb2", far: "#1a5596", crest: "#7ddfe8", trough: "#0e4a80", glint: "#ffffff", shade: [0.5, 0.56, 0.72] },
    cloud: { lit: "#fbf8f1", mid: "#e1e5f3", shade: "#c3cbe9" },
    bounce: [0, 0, 0],
    sat: 0.96,
  },
  golden: {
    // sunset, not dusk: #ffd08a horizon, peach/orange through ~10 deg, warm rose at 20, muted warm mauve only near the top
    // (the golden grade adds ~+11/255 blue to shadows/mids, so these lean warm)
    sky: { c: ["#ffc47c", "#f7ae78", "#e8967c", "#c4848e", "#8a6f8a"], e: [0, 4, 10, 20, 40] },
    water: { near: "#1e3a6e", mid: "#355f96", far: "#d4a48e", crest: "#d9a088", trough: "#16294f", glint: "#ffe2b0", shade: [0.42, 0.46, 0.72] },
    cloud: { lit: "#ffd2a8", mid: "#f2a08f", shade: "#a98fc4" },
    bounce: [0.04, 0.02, 0.0],
    sat: 1.1,
  },
  night: {
    sky: { c: ["#2b3c66", "#22325a", "#18264c", "#111c3e", "#0a1230"], e: [0, 3, 8, 16, 40] },
    water: { near: "#13254a", mid: "#0f1f42", far: "#1e2f58", crest: "#4a6a9e", trough: "#0a1430", glint: "#c8d8ff", shade: [0.5, 0.56, 0.72] },
    cloud: { lit: "#56688f", mid: "#3e4e74", shade: "#2a3658" },
    bounce: [0, 0, 0],
    sat: 0.95,
  },
  fog: {
    sky: { c: ["#c9d1db", "#bfc8d4", "#b2bccb", "#a6b2c3", "#9aa8bc"], e: [0, 3, 8, 16, 40] },
    water: { near: "#5d7d8f", mid: "#6a8798", far: "#a9b7c4", crest: "#c9d6de", trough: "#3f5a6c", glint: "#eef2f6", shade: [0.7, 0.72, 0.8] },
    cloud: { lit: "#e8ecf1", mid: "#d3d9e2", shade: "#b9c2cf" },
    bounce: [0, 0, 0],
    sat: 0.9,
  },
  lamp: {
    sky: { c: ["#24345a", "#1d2c52", "#162448", "#101c3e", "#0a1230"], e: [0, 3, 8, 16, 40] },
    water: { near: "#13254a", mid: "#0f1f42", far: "#1e2f58", crest: "#4a6a9e", trough: "#0a1430", glint: "#c8d8ff", shade: [0.5, 0.56, 0.72] },
    cloud: { lit: "#56688f", mid: "#3e4e74", shade: "#2a3658" },
    bounce: [0.03, 0.02, 0.0],
    sat: 1.0,
  },
};
