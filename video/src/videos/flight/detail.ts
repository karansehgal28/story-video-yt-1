// Detail textures for "The Flight That Disappeared" (rework after review: the plane, the cockpit and the cabin read
// as flat boxes). Everything is painted on canvases: panel lines and rivets, a cheatline with framed windows, a real
// instrument panel (six-pack, engine stack, switches, warning lights), quilted cockpit padding, radio racks, a circuit
// breaker panel, tufted leather, a ribbed floor mat. No letters or numbers anywhere (the skill keeps words out of
// the picture): placards are blank plates, dial scales are ticks only.
import { ctex } from "./paint";

type G = CanvasRenderingContext2D;
const TAU = Math.PI * 2;
const rr = (g: G, x: number, y: number, w: number, h: number, r: number) => {
  g.beginPath(); g.moveTo(x + r, y); g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r); g.lineTo(x + w, y + h - r);
  g.quadraticCurveTo(x + w, y + h, x + w - r, y + h); g.lineTo(x + r, y + h); g.quadraticCurveTo(x, y + h, x, y + h - r); g.lineTo(x, y + r);
  g.quadraticCurveTo(x, y, x + r, y); g.closePath();
};
const disc = (g: G, x: number, y: number, r: number, c: string) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); };
const screw = (g: G, x: number, y: number, r = 4) => { disc(g, x, y, r, "#8d939c"); g.strokeStyle = "#3a3d44"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x - r * 0.7, y); g.lineTo(x + r * 0.7, y); g.stroke(); };
const rivetRow = (g: G, x0: number, y0: number, x1: number, y1: number, step: number, r: number, c = "rgba(60,64,72,0.55)", hi = "rgba(255,255,255,0.55)") => {
  const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.floor(L / step));
  for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n, y = y0 + ((y1 - y0) * i) / n; disc(g, x + 0.6, y + 0.6, r, c); disc(g, x - 0.4, y - 0.4, r * 0.55, hi); }
};

// ---------------------------------------------------------------- instruments
/** one instrument: bezel, face, tick scale, needle(s); kinds mimic a 1960s twin's panel (no numerals) */
export const gauge = (g: G, x: number, y: number, R: number, kind: "speed" | "horizon" | "alt" | "turn" | "heading" | "vsi" | "eng" | "small" | "clock", a = 0.3) => {
  disc(g, x + 2, y + 3, R * 1.16, "rgba(0,0,0,0.45)");
  disc(g, x, y, R * 1.14, "#15161a");
  const bz = g.createLinearGradient(x - R, y - R, x + R, y + R); bz.addColorStop(0, "#6b7078"); bz.addColorStop(0.5, "#2a2c31"); bz.addColorStop(1, "#4d5158");
  g.fillStyle = bz; g.beginPath(); g.arc(x, y, R * 1.1, 0, TAU); g.fill();
  disc(g, x, y, R, "#0f1013");
  if (kind === "horizon") {
    g.save(); g.beginPath(); g.arc(x, y, R * 0.94, 0, TAU); g.clip();
    g.translate(x, y); g.rotate(a * 0.4);
    g.fillStyle = "#3f7fc4"; g.fillRect(-R, -R, 2 * R, R + R * 0.08);
    g.fillStyle = "#8a5a32"; g.fillRect(-R, R * 0.08, 2 * R, R);
    g.strokeStyle = "#f4f1ea"; g.lineWidth = R * 0.04; g.beginPath(); g.moveTo(-R, R * 0.08); g.lineTo(R, R * 0.08); g.stroke();
    for (const k of [-0.3, -0.15, 0.3]) { g.beginPath(); g.moveTo(-R * 0.18, R * 0.08 + k * R); g.lineTo(R * 0.18, R * 0.08 + k * R); g.stroke(); }
    g.restore();
    g.strokeStyle = "#f2b33c"; g.lineWidth = R * 0.07; g.beginPath(); g.moveTo(x - R * 0.55, y); g.lineTo(x - R * 0.15, y); g.lineTo(x - R * 0.05, y + R * 0.1); g.moveTo(x + R * 0.55, y); g.lineTo(x + R * 0.15, y); g.lineTo(x + R * 0.05, y + R * 0.1); g.stroke();
    disc(g, x, y, R * 0.05, "#f2b33c");
    for (let k = -3; k <= 3; k++) { const an = -Math.PI / 2 + k * 0.26; g.strokeStyle = "#f4f1ea"; g.lineWidth = 2; g.beginPath(); g.moveTo(x + Math.cos(an) * R * 0.8, y + Math.sin(an) * R * 0.8); g.lineTo(x + Math.cos(an) * R * 0.93, y + Math.sin(an) * R * 0.93); g.stroke(); }
  } else {
    // scale arcs (airspeed gets white / green / yellow arcs and a red line)
    const s0 = kind === "vsi" ? Math.PI * 0.55 : Math.PI * 0.75, s1 = kind === "vsi" ? Math.PI * 2.45 : Math.PI * 2.25;
    if (kind === "speed") {
      for (const [c, f0, f1, r0] of [["#f4f1ea", 0.08, 0.35, 0.86], ["#3fae5a", 0.15, 0.62, 0.8], ["#f2c23c", 0.62, 0.8, 0.8]] as [string, number, number, number][]) {
        g.strokeStyle = c; g.lineWidth = R * 0.07; g.beginPath(); g.arc(x, y, R * r0, s0 + (s1 - s0) * f0, s0 + (s1 - s0) * f1); g.stroke();
      }
      g.strokeStyle = "#d23a32"; g.lineWidth = R * 0.06; const an = s0 + (s1 - s0) * 0.8; g.beginPath(); g.moveTo(x + Math.cos(an) * R * 0.7, y + Math.sin(an) * R * 0.7); g.lineTo(x + Math.cos(an) * R * 0.95, y + Math.sin(an) * R * 0.95); g.stroke();
    }
    if (kind === "eng") {
      for (const [c, f0, f1] of [["#3fae5a", 0.35, 0.75], ["#f2c23c", 0.15, 0.35], ["#d23a32", 0.75, 0.82]] as [string, number, number][]) { g.strokeStyle = c; g.lineWidth = R * 0.11; g.beginPath(); g.arc(x, y, R * 0.8, s0 + (s1 - s0) * f0, s0 + (s1 - s0) * f1); g.stroke(); }
    }
    const nT = kind === "small" || kind === "eng" ? 10 : kind === "heading" ? 36 : 25;
    const full = kind === "heading" || kind === "alt" || kind === "clock";
    for (let k = 0; k <= nT; k++) {
      const f = k / nT, an = full ? -Math.PI / 2 + f * TAU : s0 + (s1 - s0) * f, big = k % (kind === "heading" ? 3 : 5) === 0;
      g.strokeStyle = "#f4f1ea"; g.lineWidth = big ? R * 0.045 : R * 0.022;
      g.beginPath(); g.moveTo(x + Math.cos(an) * R * (big ? 0.7 : 0.8), y + Math.sin(an) * R * (big ? 0.7 : 0.8)); g.lineTo(x + Math.cos(an) * R * 0.93, y + Math.sin(an) * R * 0.93); g.stroke();
      if (big && R > 30 && kind !== "heading") disc(g, x + Math.cos(an) * R * 0.58, y + Math.sin(an) * R * 0.58, R * 0.035, "rgba(244,241,234,0.75)"); // numeral dots (no digits)
    }
    if (kind === "turn") {
      g.strokeStyle = "#f4f1ea"; g.lineWidth = R * 0.06; g.beginPath(); g.moveTo(x - R * 0.6, y + R * 0.05); g.lineTo(x + R * 0.6, y + R * 0.05); g.stroke();
      g.fillStyle = "#e8e2cf"; rr(g, x - R * 0.45, y + R * 0.4, R * 0.9, R * 0.22, R * 0.1); g.fill(); disc(g, x + R * 0.06, y + R * 0.51, R * 0.08, "#15161a");
    }
    if (kind === "heading") { g.fillStyle = "#f2b33c"; g.beginPath(); g.moveTo(x, y - R * 0.55); g.lineTo(x - R * 0.12, y - R * 0.2); g.lineTo(x + R * 0.12, y - R * 0.2); g.closePath(); g.fill(); g.fillRect(x - R * 0.03, y - R * 0.2, R * 0.06, R * 0.6); g.fillRect(x - R * 0.35, y - R * 0.02, R * 0.7, R * 0.06); }
    // needles
    const needle = (f: number, L: number, wd: number, c: string) => { const an = full ? -Math.PI / 2 + f * TAU : s0 + (s1 - s0) * f; g.strokeStyle = c; g.lineWidth = wd; g.lineCap = "round"; g.beginPath(); g.moveTo(x - Math.cos(an) * R * 0.15, y - Math.sin(an) * R * 0.15); g.lineTo(x + Math.cos(an) * R * L, y + Math.sin(an) * R * L); g.stroke(); g.lineCap = "butt"; };
    if (kind === "alt" || kind === "clock") { needle(a, 0.55, R * 0.09, "#f4f1ea"); needle((a * 7.3) % 1, 0.85, R * 0.05, "#f4f1ea"); }
    else if (kind !== "heading" && kind !== "turn") needle(a, 0.82, R * (kind === "small" || kind === "eng" ? 0.08 : 0.06), "#f4f1ea");
    disc(g, x, y, R * 0.09, "#2b2d33");
  }
  // glass: a soft highlight
  const gl = g.createLinearGradient(x - R, y - R, x + R * 0.3, y + R * 0.2); gl.addColorStop(0, "rgba(255,255,255,0.22)"); gl.addColorStop(0.45, "rgba(255,255,255,0.04)"); gl.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gl; g.beginPath(); g.arc(x, y, R * 0.97, 0, TAU); g.fill();
  for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) screw(g, x + dx * R * 1.08, y + dy * R * 1.08, R * 0.07);
};
const toggle = (g: G, x: number, y: number, s: number, up: boolean) => {
  disc(g, x, y, s * 0.55, "#3a3d44"); disc(g, x, y, s * 0.38, "#9aa0aa");
  g.strokeStyle = "#d9dde2"; g.lineWidth = s * 0.28; g.lineCap = "round"; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + (up ? -s : s)); g.stroke(); g.lineCap = "butt";
  disc(g, x, y + (up ? -s : s), s * 0.2, "#f4f6f8");
};
const lamp = (g: G, x: number, y: number, r: number, c: string, on: boolean) => {
  disc(g, x, y, r * 1.35, "#2b2d33"); disc(g, x, y, r, on ? c : "#3c2a2a");
  if (on) { const gr = g.createRadialGradient(x, y, 0, x, y, r * 2.2); gr.addColorStop(0, c); gr.addColorStop(1, "rgba(0,0,0,0)"); g.globalAlpha = 0.35; g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * 2.2, 0, TAU); g.fill(); g.globalAlpha = 1; }
  disc(g, x - r * 0.3, y - r * 0.3, r * 0.28, "rgba(255,255,255,0.6)");
};
const plate = (g: G, x: number, y: number, w: number, h: number) => { g.fillStyle = "#d9d6cc"; rr(g, x, y, w, h, 2); g.fill(); g.fillStyle = "rgba(40,40,46,0.55)"; g.fillRect(x + w * 0.15, y + h * 0.42, w * 0.7, h * 0.16); };
const subPanel = (g: G, x: number, y: number, w: number, h: number, col = "#2b2e34") => {
  g.fillStyle = "rgba(0,0,0,0.5)"; rr(g, x + 3, y + 4, w, h, 10); g.fill();
  const gr = g.createLinearGradient(x, y, x, y + h); gr.addColorStop(0, col); gr.addColorStop(1, "#1d1f24"); g.fillStyle = gr; rr(g, x, y, w, h, 10); g.fill();
  g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = 2; rr(g, x + 2, y + 2, w - 4, h - 4, 9); g.stroke();
  for (const [sx, sy] of [[x + 12, y + 12], [x + w - 12, y + 12], [x + 12, y + h - 12], [x + w - 12, y + h - 12]]) screw(g, sx, sy, 5);
};

/** instrument panel face: 2.6 m wide (z -1.3 .. 1.3, left to right seen from the seats) x 0.57 m tall (y 1.32 top .. 0.75) */
export const panelTex2 = () => ctex("cockpitPanel2", 2048, 512, (g, r) => {
  const pg = g.createLinearGradient(0, 0, 0, 512); pg.addColorStop(0, "#34373e"); pg.addColorStop(1, "#22242a");
  g.fillStyle = pg; g.fillRect(0, 0, 2048, 512);
  for (let k = 0; k < 2500; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.025)" : "rgba(0,0,0,0.05)"; g.fillRect(r() * 2048, r() * 512, 2, 2); } // crinkle paint
  const pz = (z: number) => ((z + 1.3) / 2.6) * 2048, py = (y: number) => ((1.32 - y) / 0.57) * 512;
  // captain (left) and first officer (right) flight clusters
  for (const side of [-1, 1]) {
    const cx = pz(side * 0.55), x0 = cx - 330;
    subPanel(g, x0, 18, 660, 400);
    const cols = [cx - 200, cx - 50, cx + 100, cx + 245];
    const top = side < 0 ? ["speed", "horizon", "alt", "none"] : ["speed", "horizon", "alt", "small"];
    const bot = ["turn", "heading", "vsi", "clock"];
    top.forEach((k, i) => { if (k !== "none") gauge(g, cols[i], 118, i === 3 ? 44 : 62, k as never, 0.2 + r() * 0.5); });
    bot.forEach((k, i) => gauge(g, cols[i], 292, i === 3 ? 44 : 62, k as never, 0.2 + r() * 0.5));
    if (side < 0) { const fx = pz(-0.42), fy = py(1.18); disc(g, fx, fy, 66, "#15161a"); disc(g, fx, fy, 60, "#4d5158"); } // bezel for the separate fuel dial
    for (let i = 0; i < 6; i++) toggle(g, x0 + 60 + i * 50, 390, 13, r() < 0.6);
    plate(g, x0 + 360, 372, 90, 22); plate(g, x0 + 470, 372, 90, 22);
  }
  // centre: engine stack + warning lights + switch row
  const c0 = pz(-0.17), c1 = pz(0.17);
  subPanel(g, c0 - 10, 18, c1 - c0 + 20, 470, "#30333a");
  for (let row = 0; row < 3; row++) for (let col = 0; col < 3; col++) gauge(g, c0 + 62 + col * 128, 80 + row * 112, 42, row === 2 && col === 1 ? "small" : "eng", 0.3 + r() * 0.4);
  const lc = ["#ff4a3a", "#ffb43a", "#4ae06a", "#ff4a3a", "#ffb43a", "#4ae06a", "#5ab0ff", "#ffb43a"];
  for (let i = 0; i < 8; i++) lamp(g, c0 + 40 + i * 42, 400, 11, lc[i], i === 2 || i === 5 || i === 6);
  for (let i = 0; i < 8; i++) toggle(g, c0 + 40 + i * 42, 455, 11, i % 3 !== 0);
  // far edges: radio heads, knobs, the clock
  for (const x of [70, 2048 - 230]) { subPanel(g, x, 60, 160, 300, "#2f3238"); for (let k = 0; k < 3; k++) { g.fillStyle = "#0e1a12"; rr(g, x + 22, 90 + k * 90, 116, 34, 4); g.fill(); g.fillStyle = "rgba(120,255,150,0.55)"; g.fillRect(x + 30, 102 + k * 90, 40 + r() * 60, 10); disc(g, x + 50, 150 + k * 90, 13, "#15161a"); disc(g, x + 110, 150 + k * 90, 13, "#15161a"); disc(g, x + 50, 150 + k * 90, 6, "#8d939c"); disc(g, x + 110, 150 + k * 90, 6, "#8d939c"); } }
  // edge trim + rivets
  g.strokeStyle = "#17181c"; g.lineWidth = 8; g.strokeRect(4, 4, 2040, 504);
  rivetRow(g, 12, 10, 2036, 10, 26, 2.4); rivetRow(g, 12, 502, 2036, 502, 26, 2.4);
});

/** overhead switch panel (ceiling, between the pilots) */
export const overheadTex = () => ctex("overheadPanel", 1024, 512, (g, r) => {
  g.fillStyle = "#2e3137"; g.fillRect(0, 0, 1024, 512);
  for (let b = 0; b < 4; b++) {
    const x = 20 + b * 250; subPanel(g, x, 20, 230, 472, "#33363d");
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) toggle(g, x + 40 + i * 50, 70 + j * 105, 12, r() < 0.5);
    for (let i = 0; i < 4; i++) lamp(g, x + 40 + i * 50, 450, 9, ["#ffb43a", "#4ae06a", "#ff4a3a", "#5ab0ff"][i], r() < 0.4);
    plate(g, x + 30, 112, 170, 14); plate(g, x + 30, 322, 170, 14);
  }
});

/** circuit-breaker panel: rows of black pull-buttons with white collars */
export const breakerTex = () => ctex("breakers", 512, 512, (g, r) => {
  g.fillStyle = "#2a2c31"; g.fillRect(0, 0, 512, 512);
  subPanel(g, 10, 10, 492, 492, "#30333a");
  for (let i = 0; i < 8; i++) for (let j = 0; j < 9; j++) { const x = 52 + i * 58, y = 50 + j * 50; disc(g, x, y, 15, "#e9e6dc"); disc(g, x, y, 11, r() < 0.06 ? "#c8323a" : "#111214"); disc(g, x - 3, y - 3, 3, "rgba(255,255,255,0.4)"); }
  for (let j = 0; j < 9; j++) g.fillStyle = "rgba(0,0,0,0)";
});

/** radio rack: stacked units with crinkle black faces, dials, windows, handles */
export const rackTex = () => ctex("radioRack", 1024, 1024, (g, r) => {
  g.fillStyle = "#1c1d21"; g.fillRect(0, 0, 1024, 1024);
  let y = 16;
  while (y < 1000) {
    const h = 120 + Math.floor(r() * 3) * 40; if (y + h > 1010) break;
    subPanel(g, 14, y, 996, h - 10, r() < 0.5 ? "#2c2f36" : "#3a3f3a");
    const n = 2 + Math.floor(r() * 3);
    for (let k = 0; k < n; k++) { const x = 90 + k * (820 / n); disc(g, x, y + h / 2 - 5, 26, "#111214"); disc(g, x, y + h / 2 - 5, 18, "#6b7078"); g.strokeStyle = "#111214"; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y + h / 2 - 5); g.lineTo(x + 14, y + h / 2 - 18); g.stroke(); }
    g.fillStyle = "#0b120d"; rr(g, 640, y + 24, 260, 44, 6); g.fill(); g.fillStyle = "rgba(255,200,110,0.7)"; for (let k = 0; k < 9; k++) g.fillRect(660 + k * 26, y + 36, 4, 20);
    g.fillStyle = "#8d939c"; for (const hx of [40, 970]) { rr(g, hx - 8, y + 20, 16, h - 50, 6); g.fill(); }
    lamp(g, 620, y + h - 34, 8, r() < 0.5 ? "#4ae06a" : "#ffb43a", true);
    y += h;
  }
});

/** quilted cockpit padding: diamond tufts with buttons */
export const quiltTex = (key: string, base: string, dark: string) => ctex("quilt" + key, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  const S = 64;
  for (let i = -1; i <= 512 / S + 1; i++) for (let j = -1; j <= 512 / S + 1; j++) {
    const cx = i * S + (j % 2 ? S / 2 : 0), cy = j * (S / 2);
    const gr = g.createRadialGradient(cx - 8, cy - 8, 2, cx, cy, S * 0.55); gr.addColorStop(0, "rgba(255,255,255,0.16)"); gr.addColorStop(1, "rgba(0,0,0,0.18)");
    g.fillStyle = gr; g.beginPath(); g.moveTo(cx, cy - S / 2); g.lineTo(cx + S / 2, cy); g.lineTo(cx, cy + S / 2); g.lineTo(cx - S / 2, cy); g.closePath(); g.fill();
  }
  g.strokeStyle = dark; g.lineWidth = 2.2; g.setLineDash([5, 4]);
  for (let k = -16; k <= 16; k++) { g.beginPath(); g.moveTo(k * S, 0); g.lineTo(k * S + 512, 512); g.stroke(); g.beginPath(); g.moveTo(k * S + 512, 0); g.lineTo(k * S, 512); g.stroke(); }
  g.setLineDash([]);
  for (let i = 0; i <= 512 / S; i++) for (let j = 0; j <= 512 / (S / 2); j++) { const cx = i * S + (j % 2 ? S / 2 : 0), cy = j * (S / 2); disc(g, cx, cy, 4.5, dark); disc(g, cx - 1, cy - 1, 1.8, "rgba(255,255,255,0.35)"); }
  for (let k = 0; k < 600; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.03)" : "rgba(0,0,0,0.04)"; g.fillRect(r() * 512, r() * 512, 3, 3); }
});

/** riveted interior metal (above the windows, the ceiling, ribs) */
export const innerMetalTex = (key: string, base: string) => ctex("innerMetal" + key, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 900; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.035)" : "rgba(0,0,0,0.05)"; g.fillRect(r() * 512, r() * 512, 3, 2); }
  g.strokeStyle = "rgba(0,0,0,0.28)"; g.lineWidth = 2;
  for (const p of [0, 256]) { g.beginPath(); g.moveTo(0, p + 1); g.lineTo(512, p + 1); g.stroke(); g.beginPath(); g.moveTo(p + 1, 0); g.lineTo(p + 1, 512); g.stroke(); }
  for (const p of [10, 266]) { rivetRow(g, 0, p, 512, p, 21, 2.6); rivetRow(g, p, 0, p, 512, 21, 2.6); }
});

/** ribbed rubber floor mat */
export const matTex = () => ctex("floorMat", 512, 512, (g, r) => {
  g.fillStyle = "#2a2a2e"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 16) { g.fillStyle = "#38383e"; g.fillRect(0, y, 512, 6); g.fillStyle = "rgba(255,255,255,0.06)"; g.fillRect(0, y, 512, 1.5); }
  for (let k = 0; k < 400; k++) { g.fillStyle = "rgba(120,110,90,0.08)"; g.fillRect(r() * 512, r() * 512, 4, 4); }
});

/** tufted leather (seats) */
export const leatherTex = (key: string, base: string) => ctex("leather" + key, 512, 512, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 1500; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.07)"; g.beginPath(); g.arc(r() * 512, r() * 512, 1 + r() * 3, 0, TAU); g.fill(); }
  for (let x = 0; x < 512; x += 128) {
    const gr = g.createLinearGradient(x, 0, x + 128, 0); gr.addColorStop(0, "rgba(0,0,0,0.25)"); gr.addColorStop(0.15, "rgba(255,255,255,0.10)"); gr.addColorStop(0.5, "rgba(255,255,255,0.14)"); gr.addColorStop(0.85, "rgba(255,255,255,0.05)"); gr.addColorStop(1, "rgba(0,0,0,0.25)");
    g.fillStyle = gr; g.fillRect(x, 0, 128, 512);
    g.strokeStyle = "rgba(0,0,0,0.45)"; g.lineWidth = 2; g.setLineDash([6, 5]); g.beginPath(); g.moveTo(x + 4, 0); g.lineTo(x + 4, 512); g.stroke(); g.setLineDash([]);
  }
});

/** cabin wall: cream lining with a woven texture and a dark-wood dado */
export const cabinWallTex = () => ctex("cabinWall", 512, 512, (g, r) => {
  g.fillStyle = "#e3d6b8"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 4) { g.fillStyle = `rgba(150,120,80,${0.04 + r() * 0.04})`; g.fillRect(0, y, 512, 1.5); }
  for (let x = 0; x < 512; x += 4) { g.fillStyle = `rgba(255,255,255,${0.03 + r() * 0.03})`; g.fillRect(x, 0, 1.5, 512); }
  g.fillStyle = "rgba(120,90,60,0.25)"; g.fillRect(0, 0, 512, 6); g.fillRect(0, 506, 512, 6);
});
export const carpetTex = () => ctex("carpet", 512, 512, (g, r) => {
  g.fillStyle = "#7a2f32"; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 6000; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,200,180,0.06)" : "rgba(0,0,0,0.1)"; g.fillRect(r() * 512, r() * 512, 2, 2); }
  g.strokeStyle = "#c9a24e"; g.lineWidth = 6; for (const x of [40, 472]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); }
  for (let y = 0; y < 512; y += 64) { g.fillStyle = "rgba(201,162,78,0.5)"; g.beginPath(); g.moveTo(256, y + 12); g.lineTo(276, y + 32); g.lineTo(256, y + 52); g.lineTo(236, y + 32); g.closePath(); g.fill(); }
});
export const seatFabricTex = () => ctex("seatFabric", 512, 512, (g, r) => {
  g.fillStyle = "#3f5f8a"; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 6) for (let x = (y / 6) % 2 ? 3 : 0; x < 512; x += 6) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.07)" : "rgba(0,0,0,0.09)"; g.fillRect(x, y, 3, 3); }
  for (let x = 0; x < 512; x += 170) { g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(x, 0, 4, 512); }
});

// ---------------------------------------------------------------- the airliner's skin
/** fuselage skin, u around (0 bottom, .25 left (-z), .5 top, .75 right (+z)), canvas y along (0 = nose x 10, 2048 = tail x -10) */
export const fuselageTex2 = (lit: boolean) => ctex("fuselage2" + (lit ? "Lit" : ""), 2048, 2048, (g, r) => {
  const W = 2048, H = 2048, Y = (x: number) => ((10 - x) / 20) * H;
  const hOf = (u: number) => -Math.cos(TAU * u); // -1 bottom, +1 top
  for (let px = 0; px < W; px++) {
    const h = hOf((px + 0.5) / W);
    let c: string;
    if (h > 0.44) { const k = Math.round(238 + 10 * (h - 0.44)); c = `rgb(${k},${k},${k + 2})`; }
    else if (h > 0.41) c = "#1f2f5a";
    else if (h > 0.14) c = "#b8262f";
    else if (h > 0.11) c = "#1f2f5a";
    else { const k = Math.round(196 + 26 * h); c = `rgb(${k - 6},${k},${k + 8})`; }
    g.fillStyle = c; g.fillRect(px, 0, 1, H);
  }
  // polished-metal streaks on the lower body
  for (let k = 0; k < 500; k++) { const px = r() * W; if (hOf(px / W) > 0.1) continue; g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.10)" : "rgba(60,70,80,0.08)"; g.fillRect(px, r() * H, 1 + r() * 2, 80 + r() * 600); }
  // skin panel rings + rivets
  for (let x = -9.4; x <= 9.4; x += 1.05) { const y = Y(x); g.fillStyle = "rgba(40,46,56,0.32)"; g.fillRect(0, y, W, 2); rivetRow(g, 0, y - 5, W, y - 5, 9, 1.5, "rgba(50,56,66,0.45)", "rgba(255,255,255,0.5)"); }
  const uOf = (h: number, side: number) => (side < 0 ? 0.25 + Math.asin(h) / TAU : 0.75 - Math.asin(h) / TAU);
  for (const h of [-0.7, -0.2, 0.75]) for (const side of [-1, 1]) { const px = uOf(h, side) * W; g.fillStyle = "rgba(40,46,56,0.3)"; g.fillRect(px, 0, 2, H); rivetRow(g, px + 5, 0, px + 5, H, 9, 1.5, "rgba(50,56,66,0.45)", "rgba(255,255,255,0.5)"); }
  // cabin windows in the red band, both sides
  const wH = (0.36 / 20) * H, wU = (0.33 / (TAU * 1.3)) * W;
  for (const side of [-1, 1]) for (let i = 0; i < 11; i++) {
    const x = -4.6 + i * 0.95, cy = Y(x), cx = uOf(0.27, side) * W;
    g.fillStyle = "#d9dee4"; rr(g, cx - wU / 2 - 6, cy - wH / 2 - 6, wU + 12, wH + 12, 16); g.fill();
    g.strokeStyle = "rgba(30,34,42,0.6)"; g.lineWidth = 2; rr(g, cx - wU / 2 - 6, cy - wH / 2 - 6, wU + 12, wH + 12, 16); g.stroke();
    const gg = g.createLinearGradient(cx - wU / 2, cy - wH / 2, cx + wU / 2, cy + wH / 2);
    if (lit) { gg.addColorStop(0, "#fff1c4"); gg.addColorStop(1, "#ffb64a"); } else { gg.addColorStop(0, "#5a6f8e"); gg.addColorStop(0.55, "#22304a"); gg.addColorStop(1, "#162036"); }
    g.fillStyle = gg; rr(g, cx - wU / 2, cy - wH / 2, wU, wH, 12); g.fill();
    if (!lit) { g.strokeStyle = "rgba(255,255,255,0.45)"; g.lineWidth = 5; g.beginPath(); g.moveTo(cx - wU * 0.25, cy - wH * 0.35); g.lineTo(cx + wU * 0.1, cy - wH * 0.05); g.stroke(); }
  }
  // cockpit windscreen and side windows (raked panes with metal frames)
  for (const side of [-1, 1]) {
    const pane = (h0: number, h1: number, xa0: number, xa1: number, xb0: number, xb1: number) => {
      const P = [[uOf(h0, side) * W, Y(xa1)], [uOf(h0, side) * W, Y(xa0)], [uOf(h1, side) * W, Y(xb0)], [uOf(h1, side) * W, Y(xb1)]];
      g.fillStyle = "#7d858f"; g.beginPath(); P.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.closePath(); g.lineWidth = 14; g.strokeStyle = "#7d858f"; g.stroke();
      const gg = g.createLinearGradient(P[0][0], P[0][1], P[2][0], P[2][1]); gg.addColorStop(0, "#4a6488"); gg.addColorStop(0.5, "#1c2840"); gg.addColorStop(1, "#2c3d5e");
      g.fillStyle = gg; g.beginPath(); P.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.closePath(); g.fill();
      g.strokeStyle = "rgba(255,255,255,0.5)"; g.lineWidth = 6; g.beginPath(); g.moveTo(P[0][0] * 0.7 + P[2][0] * 0.3, P[1][1] * 0.6 + P[3][1] * 0.4); g.lineTo(P[0][0] * 0.4 + P[2][0] * 0.6, P[1][1] * 0.3 + P[3][1] * 0.7); g.stroke();
    };
    pane(0.3, 0.62, 7.45, 8.2, 7.6, 8.4);     // side window
    pane(0.66, 0.93, 7.62, 8.42, 7.95, 8.62); // windscreen
  }
  // passenger door outline (left, -z) and a cargo hatch (right)
  const dx0 = Y(-5.2), dx1 = Y(-6.05), du0 = uOf(-0.62, -1) * W, du1 = uOf(0.52, -1) * W;
  g.strokeStyle = "rgba(30,34,42,0.75)"; g.lineWidth = 4; rr(g, Math.min(du0, du1), dx0, Math.abs(du1 - du0), dx1 - dx0, 14); g.stroke();
  const hx0 = Y(6.4), hx1 = Y(5.7), hu0 = uOf(-0.45, 1) * W, hu1 = uOf(0.05, 1) * W;
  rr(g, Math.min(hu0, hu1), hx0, Math.abs(hu1 - hu0), hx1 - hx0, 10); g.stroke();
  // belly access panels, a beacon base, the antenna base on top
  for (let k = 0; k < 8; k++) { const y = Y(-6 + k * 1.9), px = (0.98 + (k % 2) * 0.02) % 1 * W; g.strokeStyle = "rgba(40,46,56,0.45)"; g.lineWidth = 2; g.strokeRect(px - 30, y - 18, 60, 36); }
  // soft grime along the lower seams + exhaust staining aft of the wing on the sides
  for (const side of [-1, 1]) { const px = uOf(-0.35, side) * W; const gr = g.createLinearGradient(0, Y(1), 0, Y(-5)); gr.addColorStop(0, "rgba(60,55,50,0.0)"); gr.addColorStop(0.3, "rgba(60,55,50,0.10)"); gr.addColorStop(1, "rgba(60,55,50,0)"); g.fillStyle = gr; g.fillRect(px - 60, Y(1), 120, Y(-5) - Y(1)); }
});
/** wing / tail skin, tiled in metres (uv = shape coordinates): chordwise ribs every 0.5 m, spar lines, rivets */
export const wingTex = () => ctex("wingSkin", 1024, 1024, (g, r) => {
  g.fillStyle = "#c9cfd6"; g.fillRect(0, 0, 1024, 1024);
  for (let k = 0; k < 300; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.12)" : "rgba(70,80,90,0.06)"; g.fillRect(r() * 1024, r() * 1024, 200 + r() * 500, 1 + r() * 2); }
  // 1024 px = 2 m: ribs every 0.5 m along the span (y), spars every 0.66 m along the chord (x)
  for (let y = 0; y < 1024; y += 256) { g.fillStyle = "rgba(40,46,56,0.3)"; g.fillRect(0, y, 1024, 2); rivetRow(g, 0, y + 6, 1024, y + 6, 12, 1.8, "rgba(50,56,66,0.5)", "rgba(255,255,255,0.6)"); }
  for (let x = 0; x < 1024; x += 340) { g.fillStyle = "rgba(40,46,56,0.25)"; g.fillRect(x, 0, 2, 1024); rivetRow(g, x + 6, 0, x + 6, 1024, 12, 1.8, "rgba(50,56,66,0.5)", "rgba(255,255,255,0.6)"); }
  for (let k = 0; k < 6; k++) { const x = r() * 900, y = r() * 900; g.strokeStyle = "rgba(40,46,56,0.35)"; g.lineWidth = 2; g.strokeRect(x, y, 70, 46); for (const [a, b] of [[x, y], [x + 70, y], [x, y + 46], [x + 70, y + 46]]) disc(g, a, b, 3, "rgba(60,64,72,0.6)"); }
});
/** propeller blade: black with yellow tip (u across, v root -> tip) */
export const bladeTex = () => ctex("propBlade", 64, 512, (g) => {
  g.fillStyle = "#1c1d22"; g.fillRect(0, 0, 64, 512);
  g.fillStyle = "#f2c23c"; g.fillRect(0, 0, 64, 70);
  g.fillStyle = "rgba(255,255,255,0.12)"; g.fillRect(8, 70, 10, 442);
});
/** radial engine face behind the cowl lip: nine cylinder heads with cooling fins and pushrods */
export const engineFaceTex = () => ctex("engineFace", 512, 512, (g) => {
  g.fillStyle = "#121316"; g.fillRect(0, 0, 512, 512);
  const c = 256;
  for (let k = 0; k < 9; k++) {
    const a = (k / 9) * TAU, x = c + Math.cos(a) * 160, y = c + Math.sin(a) * 160;
    g.save(); g.translate(x, y); g.rotate(a + Math.PI / 2);
    g.fillStyle = "#4d525a"; rr(g, -38, -70, 76, 140, 14); g.fill();
    g.strokeStyle = "#2a2d33"; g.lineWidth = 3; for (let f = -60; f <= 60; f += 12) { g.beginPath(); g.moveTo(-36, f); g.lineTo(36, f); g.stroke(); }
    g.fillStyle = "#8d939c"; rr(g, -18, -70, 36, 30, 8); g.fill();
    g.restore();
    g.strokeStyle = "#6b7078"; g.lineWidth = 5; g.beginPath(); g.moveTo(c + Math.cos(a + 0.18) * 70, c + Math.sin(a + 0.18) * 70); g.lineTo(c + Math.cos(a + 0.12) * 120, c + Math.sin(a + 0.12) * 120); g.stroke();
  }
  disc(g, c, c, 78, "#3a3d44"); disc(g, c, c, 60, "#5a5f68");
});
/** fin: red with a white sweep and a navy pinstripe (no letters) */
export const finTex = () => ctex("finSkin", 512, 512, (g) => {
  g.fillStyle = "#b8262f"; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "#f2f3f4"; g.beginPath(); g.moveTo(0, 330); g.lineTo(512, 120); g.lineTo(512, 190); g.lineTo(0, 400); g.closePath(); g.fill();
  g.fillStyle = "#1f2f5a"; g.beginPath(); g.moveTo(0, 410); g.lineTo(512, 200); g.lineTo(512, 214); g.lineTo(0, 424); g.closePath(); g.fill();
  for (let y = 0; y < 512; y += 128) { g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(0, y, 512, 2); rivetRow(g, 0, y + 6, 512, y + 6, 12, 1.6, "rgba(40,20,20,0.45)", "rgba(255,255,255,0.35)"); }
});
