// The whole place as one three.js scene: sky, river, banks, town, the chain bridge (deck, rails, hangers, chains,
// backstays, anchors, bunting, flags) deformed every frame from the story physics, the park swing, smoke, clouds
// and the cast. update(id, f, camera) poses everything for shot `id` at frame f (pure function of id + f).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { V, Kit, Ray, kitClone } from "./build";
import { ctex, waterNear, waterFar, cloudHD, rng } from "./paint";
import { Pen } from "./toon";
import { LIGHTS, LOOK, LightPreset, LightName } from "./lights";
import { TONE, CHAR, LFB, twoTone, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { FPS, SHOTS, camAt, V3, FOREGROUND, ShotDef, PART, planeAt, w, clamp01, smooth, SEARCH, FIRE, GEAR_Y, D0 } from "./story";
import { buildSets, SetParts, drawRadar } from "./sets";

// ---------------- assets ----------------
const KENNEY = ["tree_oak", "tree_default", "tree_detailed", "tree_fat", "tree_cone", "tree-high-round", "tree", "plant_bushLarge", "plant_bushDetailed",
  "plant_bush", "hedge", "flower_redA", "flower_yellowA", "flower_purpleA", "grass_large", "grass", "lily_large", "lantern", "cart", "stall-red",
  "stall-green", "stall-bench", "banner-red", "banner-green", "windmill", "canoe"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const loader = new GLTFLoader();
    kitP = Promise.all(KENNEY.map((n) => loader.loadAsync(staticFile(`bridge/kenney/${n}.glb`)).then((g) => [n, g.scene] as const).catch(() => [n, null] as const)))
      .then((list) => Object.fromEntries(list.filter((e) => e[1]).map(([n, s]) => [n, s!])) as Kit);
  }
  return kitP;
};

/** sun disc (solid, soft rim) and the flat golden halo (lighting.md 6 / depth.md 6.4: r50 13-26 % of the frame width) */
const discTex = () => ctex("sunDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 58, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const haloTex = () => ctex("sunHalo", 256, 256, (g) => {
  const im = g.createImageData(256, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
    const u = Math.hypot(x - 127.5, y - 127.5) / 128;
    const a = (0.55 * Math.exp(-((u / 0.25) ** 2)) + 0.35 * Math.exp(-((u / 0.6) ** 2))) * (1 - Math.min(1, Math.max(0, (u - 0.8) / 0.2)));
    const i = (y * 256 + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = Math.round(255 * Math.min(1, a));
  }
  g.putImageData(im, 0, 0);
});
/** per-shot sun override (lighting.md 9.1 notes: front-light the town wide); story.ts ShotDef sunAz/sunEl win if present */
// shot 12: the park is ringed by trees and houses, so a low sun ahead-right puts the whole lawn in their shadow
const SUN_SHOT: Record<number, { az?: number; el?: number }> = {};
const smokeTex = () => ctex("smoke", 256, 256, (g) => {
  const p = new Pen(g);
  for (const [x, y, r, c] of [[90, 150, 60, "#8f8d96"], [150, 120, 70, "#a3a1aa"], [170, 165, 55, "#8f8d96"], [120, 100, 50, "#b4b2ba"]] as const) p.ell(x, y, r, r * 0.85, c, 0);
});

/** every lens position of the film looking at its subject: centre, sides and top of frame (houses there are left out) */
const sightLines = (): Ray[] => {
  const out: Ray[] = [];
  for (const s of SHOTS) for (let f = s.a - 8; f < s.b + 8; f += 2) {
    const c = camAt(s.id, Math.max(0, f)), o = V(...c.pos), look = V(...c.look);
    const fw = look.clone().sub(o), len = fw.length();
    fw.normalize();
    const rt = fw.clone().cross(V(0, 1, 0)).normalize(), up = rt.clone().cross(fw);
    const ty = Math.tan((c.fov * Math.PI) / 360), tx = ty * (9 / 16);
    for (const [sx, sy] of [[0, 0], [-0.6, 0], [0.6, 0], [0, 0.6], [0, -0.4]])
      out.push({ o, d: fw.clone().addScaledVector(rt, sx * tx).addScaledVector(up, sy * ty), len, core: sx === 0 && sy === 0 });
  }
  return out;
};

/** soft round glow for lamps, candles, the fire, nav lights and the North Star (additive, HDR colour) */
const glowTex = () => ctex("glowDot", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.12, "rgba(255,255,255,0.85)"); gr.addColorStop(0.35, "rgba(255,255,255,0.25)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const LIGHT_NAMES: LightName[] = ["day", "golden", "night", "fog", "lamp"];
/** shots that show the parked plane with its rolling stairs at the airport */
const STAIRS: Record<number, number[]> = { 1: [18], 2: [1, 2, 15, 16] };

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight; private fill: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private WU: Record<string, THREE.IUniform>;
  private sunDisc: THREE.Sprite; private sunHalo: THREE.Sprite;
  private sunCache = new Map<number, THREE.Vector3>();
  private cloudMaps: Record<string, THREE.Texture[]>;
  private fgs: { o: THREE.Object3D; a: number; b: number }[] = [];
  private clouds: THREE.Mesh[] = [];
  private sets: SetParts;
  private stars: THREE.Points;
  private glows: THREE.Sprite[] = [];
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

  constructor(kit: Kit) {
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() },
        c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el));
          c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el));
          c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK);
    R.add(this.sky);
    // stars: a fixed dome of points (shown on clear nights), drawn just inside the sky sphere
    const sr = rng(99), sp: number[] = [], sc: number[] = [];
    for (let i = 0; i < 1400; i++) {
      const u = sr(), v = 0.04 + sr() * 0.96, a = u * Math.PI * 2, el = Math.asin(v), r = 1000;
      sp.push(Math.cos(a) * Math.cos(el) * r, Math.sin(el) * r, Math.sin(a) * Math.cos(el) * r);
      const k = 0.5 + sr() * 1.6; sc.push(k, k, k * (0.95 + sr() * 0.15));
    }
    const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.Float32BufferAttribute(sp, 3)); sg.setAttribute("color", new THREE.Float32BufferAttribute(sc, 3));
    this.stars = new THREE.Points(sg, new THREE.PointsMaterial({ size: 4, sizeAttenuation: false, vertexColors: true, fog: false, depthWrite: false, transparent: true }));
    this.stars.frustumCulled = false; this.stars.layers.set(NOINK); this.stars.renderOrder = -0.8; R.add(this.stars);
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(6.0, 4.4, 2.4), fog: false, depthWrite: false }));
    this.sunHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex(), color: new THREE.Color(1, 1, 1), fog: false, depthWrite: false, depthTest: true,
      transparent: true, blending: THREE.AdditiveBlending }));
    this.sunDisc.renderOrder = -0.5; this.sunHalo.renderOrder = 5;
    for (const m of [this.sunDisc, this.sunHalo]) { m.frustumCulled = false; m.layers.set(NOINK); R.add(m); }
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(4096, 4096);
    this.fill = new THREE.DirectionalLight("#9fb8ff", 0.35);
    R.add(this.hemi, this.sun, this.sun.target, this.fill, this.fill.target);
    this.cloudMaps = Object.fromEntries(LIGHT_NAMES.map((n) => [n, [0, 1, 2, 3].map((k) => cloudHD(k, LOOK[n].cloud))]));
    for (let i = 0; i < 11; i++) {
      const a = (i / 11) * Math.PI * 2 + 0.3, d = 620 + (i % 3) * 60;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const wd = 130 + (i % 4) * 30;
      m.position.set(Math.cos(a) * d, 120 + (i % 4) * 38, 400 + Math.sin(a) * d); m.scale.set(wd, wd / 2, 1);
      m.layers.set(NOINK);
      this.clouds.push(m); R.add(m);
    }
    this.sets = buildSets(R, kit, sightLines());
    const wNear = waterNear(), wFar = waterFar();
    for (const t of [wNear, wFar]) { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 16; t.needsUpdate = true; }
    this.WU = {
      wNearC: { value: new THREE.Color() }, wMidC: { value: new THREE.Color() }, wFarC: { value: new THREE.Color() },
      wCrest: { value: new THREE.Color() }, wTrough: { value: new THREE.Color() }, wGlint: { value: new THREE.Color() },
      wShade: { value: new THREE.Vector3(0.5, 0.56, 0.72) }, wNearTex: { value: wNear }, wFarTex: { value: wFar }, wTime: { value: 0 },
    };
    const waterM = new THREE.MeshLambertMaterial({ color: 0xffffff });
    waterM.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, this.WU);
      sh.vertexShader = sh.vertexShader
        .replace("#include <common>", "#include <common>\nvarying vec3 vWP;")
        .replace("#include <project_vertex>", "#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = sh.fragmentShader
        .replace("#include <common>", WATER_DECL)
        .replace("#include <map_fragment>", WATER_COL)
        .replace("#include <lights_fragment_begin>", "float sunVis = 1.0;\n" + LFB)
        .replace("#include <lights_fragment_end>", "#include <lights_fragment_end>\n  reflectedLight.directDiffuse = diffuseColor.rgb * mix(wShade, vec3(1.0), sunVis);\n  reflectedLight.indirectDiffuse = vec3(0.0);");
    };
    waterM.customProgramCacheKey = () => "sea1";
    const g = new THREE.PlaneGeometry(3000, 4200).rotateX(-Math.PI / 2).translate(0, 0, 600);
    const wm = new THREE.Mesh(g, waterM);
    wm.receiveShadow = true;
    R.add(wm);
    for (const fg of FOREGROUND) {
      const o = kitClone(kit, fg.kit, fg.s ?? 1);
      if (!o) continue;
      o.position.set(...fg.pos); o.rotation.y = fg.yaw ?? 0; o.visible = false;
      this.fgs.push({ o, a: fg.a, b: fg.b }); R.add(o);
    }
  }

  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) {
      const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1;
      fx += x / n; fz += z / n;
    }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const az = THREE.MathUtils.degToRad(SUN_SHOT[id]?.az ?? L.az), el = THREE.MathUtils.degToRad(SUN_SHOT[id]?.el ?? L.el);
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v);
    return v;
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }
  private glow(i: number) {
    while (this.glows.length <= i) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: new THREE.Color(1, 1, 1), fog: false, depthWrite: false, depthTest: true, transparent: true, blending: THREE.AdditiveBlending }));
      sp.layers.set(NOINK); sp.renderOrder = 6; sp.frustumCulled = false; this.root.add(sp); this.glows.push(sp);
    }
    return this.glows[i];
  }

  /** the plane, boats, search planes, gauges and props for this shot */
  private poseProps(id: number, t: number, night: boolean) {
    const S = this.sets, P = S.plane, pose = planeAt(id, t);
    P.g.visible = pose.on;
    if (pose.on) {
      P.g.position.set(pose.x, pose.y, pose.z);
      P.g.rotation.set(pose.roll, pose.yaw, pose.pitch);
      const spin = pose.prop !== 0;
      for (const p of P.props) { p.rotation.x = pose.prop * 1.0; p.visible = !spin || true; }
      for (const b of P.blur) b.visible = spin;
      P.door.rotation.y = 1.9 * pose.door; P.doorGlow.visible = pose.door > 0.05;
      P.gear.visible = pose.gear;
      P.stairs.visible = (STAIRS[PART] ?? []).includes(id);
      const tex = night && pose.lit ? P.tex[1] : P.tex[0];
      const bm = P.body.material as THREE.MeshLambertMaterial;
      if (bm.map !== tex) { bm.map = tex; bm.needsUpdate = true; }
    }
    // search boats and planes (part 1, shots 11-13)
    const search = PART === 1 && id >= 11 && id <= 13;
    S.boats.forEach((b, i) => {
      b.g.visible = search && (id !== 12 || i === 0 || i % 3 === 0);
      b.g.position.set(b.x, 0.25 + 0.12 * Math.sin(t * 1.1 + b.ph), b.z);
      b.g.rotation.x = 0.03 * Math.sin(t * 0.9 + b.ph); b.g.rotation.z = 0.02 * Math.sin(t * 1.3 + b.ph);
    });
    S.searchPlanes.forEach((g, i) => {
      g.visible = PART === 1 && id === 11;
      const a = i * 1.05 + t * 0.06;
      g.position.set(SEARCH.x + 40 + Math.cos(a) * 110, 34 + (i % 3) * 14, SEARCH.z + 140 + Math.sin(a) * 90);
      g.rotation.set(-0.25, -a - Math.PI / 2, 0);
    });
    // compass needle in the cockpit
    let ang = 0.04 * Math.sin(t * 2.3);
    if (PART === 1 && id >= 7) ang += id === 7 ? 0.95 * smooth((t - w(80)) / 2.2) : 1.0 + 0.1 * Math.sin(t * 0.7);
    if (PART === 2 && id === 3) ang += 0.3 + 1.0 * smooth((t - w(27)) / 1.4);
    S.needle.rotation.x = ang;
    S.fuelNeedle.rotation.x = PART === 2 ? 4.42 + 0.03 * Math.sin(t * 5) : 1.0;
    // radar (part 1, shot 10)
    if (PART === 1 && id === 10) {
      const t1 = w(115), blip = t < t1 ? 0.65 : t < t1 + 0.2 ? 0 : t < t1 + 0.5 ? 1 : 0;
      drawRadar(S.radar.c, t * 3.2, blip); S.radar.t.needsUpdate = true;
    }
    S.globe.rotation.set(0, t * 0.25, 0.41);
    // the beach suitcase, the sand compass, the luggage pile (part 2)
    const open = PART !== 2 ? 0 : (id === 10 ? clamp01((t - w(139)) / 0.7) : id > 10 ? 1 : 0);
    S.lid.rotation.x = 1.9 * open;
    const sdx = -0.55, sdz = 0.2, toCase = Math.atan2(-sdx, -sdz);
    let sa = toCase + 0.06 * Math.sin(t * 3);
    if (PART === 2 && id === 8) sa = 0.05 + (toCase - 0.05) * smooth((t - w(115)) / 0.6) + 0.04 * Math.sin(t * 3);
    if (PART === 2 && id === 10 && t > w(142)) sa = toCase + 0.12 * Math.sin((t - w(142)) * 25) * Math.max(0, 1 - (t - w(142)) * 1.5);
    S.sandNeedle.rotation.y = sa;
    S.pile.visible = PART === 2 && ((id === 13 && t > w(193) + 0.4) || id === 14);
    return pose;
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], L = LIGHTS[s.light];
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.05; cam.far = 2000; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    const K = LOOK[s.light], sunDir = this.shotSun(id, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    let Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 140);
    if (s.light === "golden") Rr = Math.max(Rr, 30);
    this.sun.position.copy(focus).addScaledVector(sunDir, 260); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 560; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    this.fill.intensity = 0;
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...LOOK[s.light].bounce); TONE.uSat.value = LOOK[s.light].sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    const thick = !!s.fog && s.fog[1] < 60;
    K.sky.c.forEach((h, i) => untone(thick ? L.fog : h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    this.stars.position.copy(cam.position);
    // fog: per-shot override; part 1 shot 13 rolls the fog in on "Unluckily"; part 2 shot 12 clears it on "cleared"
    let [fn, ff] = s.fog ?? [L.fogNear, L.fogFar * 1.4];
    if (PART === 1 && id === 13) { const k = smooth((t - w(147)) / 2.5); fn = fn + (6 - fn) * k; ff = ff + (45 - ff) * k; }
    if (PART === 2 && id === 12) { const k = smooth((t - w(171)) / 1.6); fn = 8 + (fn - 8) * k; ff = 50 + (ff - 50) * k; }
    untone(L.fog, this.fog.color); this.fog.near = fn; this.fog.far = ff;
    scene.fog = this.fog; scene.background = null;
    const night = s.light === "night" || s.light === "lamp";
    let starA = s.stars ? 1 : 0;
    if (PART === 2 && id === 12) starA = smooth((t - w(173)) / 1.4);
    this.stars.visible = starA > 0.01; (this.stars.material as THREE.PointsMaterial).opacity = starA;
    const showSun = s.light === "golden" || !!s.moon;
    this.sunDisc.visible = this.sunHalo.visible = showSun;
    if (showSun) {
      this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900);
      const moon = !!s.moon;
      this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(moon ? 2.2 : 1.7)));
      (this.sunDisc.material as THREE.SpriteMaterial).color.set(moon ? new THREE.Color(2.2, 2.3, 2.6) : new THREE.Color(6.0, 4.4, 2.4));
      this.sunHalo.position.copy(this.sunDisc.position); this.sunHalo.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(moon ? 10 : 24)));
      (this.sunHalo.material as THREE.SpriteMaterial).color.set(L.sunDisc).multiplyScalar(moon ? 0.5 : 1.3);
    }
    for (let i = 0; i < this.clouds.length; i++) {
      const m = this.clouds[i], mat = m.material as THREE.MeshBasicMaterial;
      m.lookAt(cam.position.x, m.position.y, cam.position.z);
      mat.map = this.cloudMaps[s.light][i % 4];
      m.visible = s.light !== "lamp" && !thick;
    }
    const Wu = this.WU, wc = K.water;
    untone(wc.near, Wu.wNearC.value); untone(wc.mid, Wu.wMidC.value); untone(wc.far, Wu.wFarC.value);
    untone(wc.crest, Wu.wCrest.value); untone(wc.trough, Wu.wTrough.value); untone(wc.glint, Wu.wGlint.value);
    Wu.wShade.value.set(...wc.shade); Wu.wTime.value = t * (PART === 1 && (id === 4 || id === 9) ? 12 : 1);
    for (const g of this.fgs) g.o.visible = f >= g.a && f < g.b && g.a < s.b && g.b > s.a;
    const pose = this.poseProps(id, t, night);
    // ---- cast + effects ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0;
    const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++);
      const [wd, h, k] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, wd, h, k, p.draw);
      a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2);
      a.mesh.castShadow = L.actorShadow;
      used.push(a);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    let fi = 0;
    const fused: Fx[] = [];
    for (const p of st.fx) {
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y, p.z), Math.max(p.w, p.h)))) continue;
      const e2 = this.fx(fi++);
      e2.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw);
      e2.use(!!p.soft);
      e2.mesh.visible = true;
      e2.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) e2.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0);
      else { e2.mesh.quaternion.copy(cam.quaternion); e2.mesh.rotateZ(p.rot ?? 0); }
      e2.mesh.scale.set(p.w, p.h, 1);
      fused.push(e2);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const e2 of fused) e2.bind();
    // ---- glows: static lamps at night, the plane's lights, and whatever the cast asked for ----
    const gl: { p: V3; r: number; col: [number, number, number] }[] = [];
    if (night) for (const g of this.sets.glows) if (g.tag !== "fire" || PART === 2) gl.push(g);
    if (pose.on && night) {
      const P = this.sets.plane, wp = new THREE.Vector3();
      P.g.updateMatrixWorld(true);
      const blink = Math.floor(t * 1.2) % 2 === 0;
      gl.push({ p: P.navR.getWorldPosition(wp).toArray() as V3, r: 1.4, col: [3, 0.4, 0.3] });
      gl.push({ p: P.navG.getWorldPosition(wp).toArray() as V3, r: 1.4, col: [0.4, 3, 0.8] });
      if (blink && pose.gear && pose.prop !== 0) gl.push({ p: P.land.getWorldPosition(wp).toArray() as V3, r: 4.5, col: [3, 2.9, 2.6] });
      if (pose.door > 0.05) gl.push({ p: P.doorGlow.getWorldPosition(wp).toArray() as V3, r: 2.6, col: [1.6, 1.15, 0.6] });
    }
    for (const g of st.glows) gl.push({ p: [g.x, g.y, g.z], r: g.r, col: g.col });
    let gi = 0;
    for (const g of gl) {
      this.v.set(...g.p);
      const d = cam.position.distanceTo(this.v);
      if (!this.frustum.intersectsSphere(this.sph.set(this.v, g.r))) continue;
      const fade = 1 - clamp01((d - this.fog.near) / Math.max(1, this.fog.far - this.fog.near)) * 0.92;
      if (fade < 0.03) continue;
      const sp = this.glow(gi++);
      sp.visible = true; sp.position.copy(this.v);
      const sz = g.r * Math.max(1, d / 60) ** 0.5; // far lamps keep a visible size
      sp.scale.set(sz, sz, 1);
      (sp.material as THREE.SpriteMaterial).color.setRGB(g.col[0] * fade, g.col[1] * fade, g.col[2] * fade);
    }
    for (let i = gi; i < this.glows.length; i++) this.glows[i].visible = false;
    void GEAR_Y; void D0; void FIRE;
    return focus;
  }
}

const WATER_DECL = `#include <common>
varying vec3 vWP;
uniform vec3 wNearC, wMidC, wFarC, wCrest, wTrough, wGlint, wShade;
uniform sampler2D wNearTex, wFarTex;
uniform float wTime;`;
const WATER_COL = `
  vec3 wV = vWP - cameraPosition;
  float wd = length(wV);
  float wDep = asin(clamp(-wV.y / wd, 0.0, 1.0));       // depression angle of the view ray
  float wf = 1.0 - smoothstep(0.0, 0.42, wDep);         // 1 at the horizon .. 0 at 24 deg down
  vec3 wc = mix(mix(wNearC, wMidC, smoothstep(0.0, 0.55, wf)), wFarC, smoothstep(0.55, 1.0, wf));
  vec2 wp = vWP.xz + vec2(0.35 * wTime, 0.0);           // slow river along +x
  vec4 mk = mix(texture2D(wNearTex, wp / 8.0), texture2D(wFarTex, wp / 40.0 + 0.37), smoothstep(25.0, 90.0, wd));
  wc = mix(wc, wTrough, mk.g * 0.6);
  wc = mix(wc, wCrest, mk.r * 0.7);
  wc = mix(wc, wGlint, mk.b * (0.3 + 0.5 * wf));
  diffuseColor.rgb = wc;`;

