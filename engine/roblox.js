// Шаблон «Roblox-история»: город из блоков и блочные герои на three.js. Герои и сцена нарисованы с нуля.
import * as THREE from "three";
import { INK, clamp, smooth, lerp, hash, pop, drawFace, voiced, wordAt } from "./common.js";
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const ramp = new THREE.DataTexture(new Uint8Array([120, 120, 130, 255, 205, 205, 210, 255, 255, 255, 255, 255]), 3, 1, THREE.RGBAFormat);
ramp.minFilter = ramp.magFilter = THREE.NearestFilter; ramp.needsUpdate = true;
const mats = {}, geos = {};
const toon = (c) => (mats[c] ??= new THREE.MeshToonMaterial({ color: c, gradientMap: ramp }));
const inkM = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
const unit = new THREE.BoxGeometry(1, 1, 1);
function box(p, w, h, d, c, x = 0, y = 0, z = 0, o = 0.05) {
  const g = (geos[[w, h, d]] ??= new THREE.BoxGeometry(w, h, d)), m = new THREE.Mesh(g, typeof c === "string" ? toon(c) : c);
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; p.add(m);
  if (o) { const k = new THREE.Mesh(g, inkM); k.scale.set(1 + 2 * o / w, 1 + 2 * o / h, 1 + 2 * o / d); m.add(k); }
  return m;
}
function tex(w, h, fn) { const c = document.createElement("canvas"); c.width = w; c.height = h; fn(c.getContext("2d")); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }

const faces = {};
const face = (skin, e, talk, blink) => (faces[[skin, e, talk, blink]] ??= tex(256, 256, (g) => { g.fillStyle = skin; g.fillRect(0, 0, 256, 256); drawFace(g, e, talk, blink); }));
const nums = {};
const fmt = (n) => (typeof n === "number" ? String(n).replace(/\B(?=(\d{3})+$)/g, " ") : n);
const numTex = (n) => (nums[n] ??= tex(640, 224, (g) => {
  const v = typeof n === "number" ? n : 1, col = n === 0 || n === "?" ? ["#eafff0", "#31d06a"] : v < 100 ? ["#fff6c9", "#ffc21f"] : v < 1000 ? ["#ffe3bd", "#ff8a1f"] : ["#ffd3d3", "#ff3040"];
  let fs = 176; g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.font = `900 ${fs}px Rubik`;
  const w = g.measureText(fmt(n)).width; if (w > 560) g.font = `900 ${fs * 560 / w}px Rubik`;
  g.shadowColor = col[1]; g.shadowBlur = 34; g.strokeStyle = INK; g.lineWidth = 34; g.strokeText(fmt(n), 320, 118); g.shadowBlur = 0;
  const q = g.createLinearGradient(0, 50, 0, 180); q.addColorStop(0, col[0]); q.addColorStop(0.6, col[1]); g.fillStyle = q; g.fillText(fmt(n), 320, 118);
}));

class Char {
  constructor(L) {
    this.L = L; const r = (this.root = new THREE.Group()), b = (this.body = new THREE.Group()); r.add(b); const W = L.wide || 1;
    const limb = (x, y) => { const g = new THREE.Group(); g.position.set(x, y, 0); b.add(g); return g; };
    this.ll = limb(-0.5 * W, 2); this.lr = limb(0.5 * W, 2);
    for (const l of [this.ll, this.lr]) { box(l, 0.97 * W, 2, 1, L.pants, 0, -1, 0); box(l, 1.02 * W, 0.42, 1.25, "#2a2530", 0, -1.8, 0.12, 0.03); }
    box(b, 2 * W, 2, 1, L.shirt, 0, 3, 0);
    if (L.letter) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2), new THREE.MeshBasicMaterial({ transparent: true, map: tex(128, 128, (g) => { g.font = "900 112px Rubik"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#fff"; g.strokeStyle = INK; g.lineWidth = 14; g.lineJoin = "round"; g.strokeText(L.letter, 64, 70); g.fillText(L.letter, 64, 70); }) })); m.position.set(0, 3.05, 0.57); b.add(m); }
    if (L.tie) { box(b, 0.9, 1.2, 0.06, "#ffffff", 0, 3.35, 0.53, 0); box(b, 0.3, 1.25, 0.1, L.tie, 0, 3.2, 0.58, 0.025); }
    if (L.chef) box(b, 1.5, 1.5, 0.08, "#e9574a", 0, 2.75, 0.55, 0.03);
    if (L.bag) { box(b, 0.35, 2.7, 1.12, L.bag, 0, 3, 0, 0.02).rotation.z = 0.7; box(b, 0.5, 1.1, 1.2, L.bag, -1.25, 1.9, 0); }
    this.al = limb(-1.5 * W, 3.8); this.ar = limb(1.5 * W, 3.8);
    for (const a of [this.al, this.ar]) { box(a, 0.96, 1.5, 0.98, L.shirt, 0, -0.55, 0); box(a, 0.94, 0.62, 0.96, L.skin, 0, -1.55, 0); }
    const h = (this.head = new THREE.Group()); h.position.y = 4; b.add(h);
    const sk = toon(L.skin); this.fm = new THREE.MeshBasicMaterial({ color: "#f4f0ee" });
    const hm = box(h, 1.5, 1.4, 1.4, [sk, sk, sk, sk, this.fm, sk], 0, 0.72, 0);
    hm.material = [sk, sk, sk, sk, this.fm, sk];
    if (L.hair) {
      box(h, 1.6, 0.34, 1.5, L.hair, 0, 1.46, -0.02, 0.04); box(h, 1.6, 1.05, 0.24, L.hair, 0, 0.95, -0.72, 0.04);
      for (const s of [-1, 1]) box(h, 0.14, 0.5, 0.9, L.hair, s * 0.8, 1.12, -0.25, 0.03);
      if (!L.cap && !L.chef && !L.tophat && !L.bun && !L.beard) for (let i = 0; i < 4; i++) box(h, 0.4, 0.42, 0.5, L.hair, -0.55 + i * 0.37, 1.7, 0.25 - (i % 2) * 0.3, 0.03).rotation.z = 0.3 - i * 0.2;
    }
    if (L.bun) { box(h, 0.8, 0.7, 0.7, L.hair, 0, 1.95, -0.35); box(h, 1.55, 0.3, 0.12, L.hair, 0, 1.24, 0.72, 0.02); }
    if (L.cap) { box(h, 1.66, 0.5, 1.56, L.cap, 0, 1.58, -0.02); box(h, 1.3, 0.14, 0.75, L.cap, 0, 1.4, 1.02, 0.04); }
    if (L.chef) { box(h, 1.55, 0.5, 1.45, "#ffffff", 0, 1.7, 0); box(h, 1.95, 0.75, 1.8, "#ffffff", 0, 2.25, 0); }
    if (L.tophat) { box(h, 2.1, 0.16, 2, L.tophat, 0, 1.55, 0); box(h, 1.4, 1.2, 1.3, L.tophat, 0, 2.2, 0); box(h, 1.44, 0.26, 1.34, L.tie, 0, 1.8, 0, 0); }
    if (L.beard) { box(h, 1.3, 0.55, 0.25, L.beard, 0, 0.02, 0.68, 0.03); box(h, 0.8, 0.5, 0.22, L.beard, 0, -0.45, 0.66, 0.03); }
    this.top = L.chef ? 2.9 : L.tophat ? 3.1 : L.bun ? 2.5 : 2.1;
    this.num = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false })); r.add(this.num);
  }
  pose(name, t, st, sh, tl, seed) {
    const { al, ar, ll, lr, head, body } = this; for (const o of [al, ar, ll, lr, head, body]) o.rotation.set(0, 0, 0);
    body.position.set(0, 0, 0); const w = t * 9 + seed, br = Math.sin(t * 2.4 + seed);
    al.rotation.z = -0.07 - br * 0.02; ar.rotation.z = 0.07 + br * 0.02; head.rotation.z = br * 0.02; const S = Math.sin;
    const walk = (k, a) => { ll.rotation.x = S(t * k) * a; lr.rotation.x = -S(t * k) * a; al.rotation.x = -S(t * k) * a; ar.rotation.x = S(t * k) * a; body.position.y = Math.abs(S(t * k)) * 0.16; };
    switch (name) {
      case "walk": walk(9, 0.65); break;
      case "run": walk(15, 1.05); body.rotation.x = 0.2; break;
      case "step": walk(6, 1.1); body.position.y = 0.5 + Math.abs(S(t * 6)) * 0.4; break;
      case "wave": ar.rotation.z = 2.7 + S(w) * 0.28; head.rotation.z = -0.08; break;
      case "hips": al.rotation.set(0.35, 0, -0.75); ar.rotation.set(0.35, 0, 0.75); break;
      case "sad": head.rotation.x = 0.2; al.rotation.x = ar.rotation.x = -0.12; break;
      case "point": ar.rotation.x = -1.5 + S(w) * 0.07; break;
      case "stop": ar.rotation.x = -1.6; al.rotation.set(0.35, 0, -0.75); break;
      case "cheer": al.rotation.z = -2.7 + S(w * 1.3) * 0.2; ar.rotation.z = 2.7 - S(w * 1.3) * 0.2; body.position.y = Math.abs(S(w * 0.8)) * 0.45; break;
      case "clap": al.rotation.set(-1.35, 0, 0.45 + S(w * 2) * 0.22); ar.rotation.set(-1.35, 0, -0.45 - S(w * 2) * 0.22); break;
      case "shrug": al.rotation.set(-0.5, 0, -0.8); ar.rotation.set(-0.5, 0, 0.8); body.position.y = S(w * 0.5) * 0.05; break;
      case "carry": walk(9, 0.55); al.rotation.set(0, 0, -0.12); ar.rotation.set(0, 0, 0.12); break;
      case "reach": al.rotation.x = ar.rotation.x = -2.6 + S(w) * 0.1; head.rotation.x = -0.35; break;
      case "hold": al.rotation.set(-1.25, 0, 0.3); ar.rotation.set(-1.25, 0, -0.3); break;
      case "holdup": ar.rotation.x = -2.5; break;
      case "cross": al.rotation.set(-1.1, 0, 0.75); ar.rotation.set(-1.1, 0, -0.75); head.rotation.y = 0.6; break;
      case "cover": al.rotation.set(-2.6, 0, 0.35); ar.rotation.set(-2.6, 0, -0.35); body.position.x = S(t * 40) * 0.03; break;
      case "lie": case "fall": {
        const k = name === "lie" ? 1 : smooth((t - wordAt(tl, sh.line, st.fallw || 0)) / 0.35);
        body.rotation.z = -1.52 * k; body.position.set(-2.4 * k, 0.6 * k, 0); al.rotation.z = -1.3 * k; ar.rotation.z = 1.2 * k; break;
      }
    }
  }
}

function world(scene) {
  scene.background = tex(8, 512, (g) => { const q = g.createLinearGradient(0, 0, 0, 512); q.addColorStop(0, "#2f9bff"); q.addColorStop(0.55, "#9fdcff"); q.addColorStop(1, "#e8f8ff"); g.fillStyle = q; g.fillRect(0, 0, 8, 512); });
  scene.fog = new THREE.Fog("#bfe6ff", 45, 110);
  const gr = box(scene, 160, 1, 160, "#6fce4f", 0, -0.56, 0, 0); gr.castShadow = false;
  const tile = tex(256, 256, (g) => { g.fillStyle = "#e9d9b8"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#dcc79e"; g.fillRect(0, 0, 128, 128); g.fillRect(128, 128, 128, 128); }); tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.repeat.set(9, 8);
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(38, 34), new THREE.MeshToonMaterial({ map: tile, gradientMap: ramp })); pl.rotation.x = -Math.PI / 2; pl.position.set(0, -0.03, 4); pl.receiveShadow = true; scene.add(pl);
  const house = (x, z, ry, w, h, c, roof, sign) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
    box(g, w, h, 6, c, 0, h / 2, 0, 0.09); box(g, w + 0.9, 0.7, 6.9, roof, 0, h + 0.3, 0, 0.09); box(g, w * 0.7, 0.9, 5, roof, 0, h + 1.1, 0, 0.09);
    box(g, 2, 3.4, 0.3, "#6b4226", 0, 1.7, 3.05); box(g, 0.25, 0.25, 0.2, "#ffd54a", 0.65, 1.7, 3.3, 0);
    for (let fy = 0; fy < (h > 9 ? 2 : 1); fy++) for (const s of [-1, 1]) { const y = 3 + fy * 5.4; box(g, 1.9, 2, 0.2, "#ffffff", s * w * 0.32, y, 3.02); box(g, 1.5, 1.6, 0.1, "#7fd4ff", s * w * 0.32, y, 3.15, 0); box(g, 0.14, 1.6, 0.06, "#ffffff", s * w * 0.32, y, 3.23, 0); }
    if (sign) { const m = new THREE.Mesh(new THREE.BoxGeometry(w * 0.86, 1.6, 0.3), new THREE.MeshBasicMaterial({ map: tex(768, 160, (q) => { q.fillStyle = "#fffbe9"; q.fillRect(0, 0, 768, 160); q.strokeStyle = INK; q.lineWidth = 14; q.strokeRect(7, 7, 754, 146); q.fillStyle = "#d6343f"; q.font = "900 112px Rubik"; q.textAlign = "center"; q.textBaseline = "middle"; q.fillText(sign, 384, 86); }) })); m.position.set(0, 5.2, 3.3); g.add(m); }
    if (sign === "ПЕКАРНЯ") for (let i = 0; i < 6; i++) box(g, w / 6, 0.25, 1.7, i % 2 ? "#ffffff" : "#ff5a5a", -w / 2 + w / 12 + i * w / 6, 4.1, 3.8, 0.03).rotation.x = 0.35;
  };
  house(-11.5, -13, 0.12, 9.5, 8, "#ffb35c", "#c2503a", "ПЕКАРНЯ"); house(11.5, -13, -0.12, 9.5, 8, "#79c3ff", "#345a9e", "ПОЧТА"); house(0, -17, 0, 12, 11.5, "#f7efe0", "#b8485a", "МЭРИЯ");
  house(-23, -5, 0.9, 9, 10.5, "#c79bff", "#69429c"); house(23, -5, -0.9, 9, 10.5, "#ff9fb8", "#a83c62"); house(-27, -24, 0.4, 9, 13, "#8fe0b0", "#2f7d5a"); house(27, -24, -0.4, 9, 14, "#ffe07a", "#b5762a");
  const tree = (x, z, s) => { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); scene.add(g); box(g, 0.9, 4, 0.9, "#8a5a34", 0, 2, 0); box(g, 4, 2.6, 4, "#3fae4a", 0, 5, 0, 0.07); box(g, 2.7, 2, 2.7, "#5fce5a", 0.1, 7, 0, 0.07); };
  tree(8.8, -5, 1); tree(-17, 1, 1.1); tree(17, 1.5, 1.2); tree(-6, -15, 0.9); tree(6.4, -15.5, 0.9); tree(-15, -19, 1.3); tree(16, -20, 1.3);
  for (const x of [-6.6, 6.2]) { box(scene, 0.3, 6.5, 0.3, "#3b3f52", x, 3.25, -9); box(scene, 1, 1, 1, "#fff2ad", x, 6.9, -9); }
  for (const s of [-1, 1]) { box(scene, 3.2, 0.3, 1, "#a8683a", s * 14, 1.1, -3); box(scene, 3.2, 0.9, 0.2, "#a8683a", s * 14, 1.9, -3.5); box(scene, 0.3, 1, 0.8, "#3b3f52", s * 14 - 1.1, 0.5, -3); box(scene, 0.3, 1, 0.8, "#3b3f52", s * 14 + 1.1, 0.5, -3); }
  const clouds = []; for (let i = 0; i < 9; i++) { const g = new THREE.Group(); g.position.set(-55 + i * 14, 19 + hash(i) * 12, -46 - hash(i + 9) * 14); for (let j = 0; j < 4; j++) { const m = new THREE.Mesh(unit, new THREE.MeshBasicMaterial({ color: "#ffffff", fog: false })); m.scale.set(5 + hash(i * 5 + j) * 4, 2 + hash(i + j) * 2, 3); m.position.set(j * 3.4 - 5, hash(i * 3 + j) * 1.6, 0); g.add(m); } scene.add(g); clouds.push(g); }
  return (t) => clouds.forEach((c, i) => (c.position.x = -55 + ((i * 14 + t * 0.7) % 126)));
}

export default function (proj, tl, shots) {
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(1080, 1920, false);
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1080 / 1920, 0.1, 260), tick = world(scene);
  scene.add(new THREE.HemisphereLight("#ffffff", "#c8d8a8", 1.7)); const sun = new THREE.DirectionalLight("#fff3dc", 2.3); sun.position.set(14, 26, 20); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, far: 80 }); sun.shadow.bias = -0.002; scene.add(sun);
  const cast = {}; Object.entries(proj.cast).forEach(([k, L]) => { cast[k] = new Char(L); scene.add(cast[k].root); });
  // реквизит
  const cat = new THREE.Group(); box(cat, 0.7, 0.6, 1.1, "#ff9a3d"); box(cat, 0.7, 0.6, 0.6, "#ff9a3d", 0, 0.45, 0.65); for (const s of [-1, 1]) { box(cat, 0.18, 0.25, 0.15, "#ff9a3d", s * 0.24, 0.85, 0.65, 0.02); box(cat, 0.1, 0.14, 0.05, INK, s * 0.17, 0.5, 0.97, 0); } box(cat, 0.16, 0.8, 0.16, "#ff9a3d", 0, 0.6, -0.6, 0.03); scene.add(cat);
  const bags = [-1, 1].map((s) => { const g = new THREE.Group(); box(g, 0.9, 1.1, 0.8, s > 0 ? "#e8574f" : "#4aa3e0", 0, -2.5, 0); cast.tim?.[s < 0 ? "al" : "ar"].add(g); return g; });
  const umb = new THREE.Group(); box(umb, 0.14, 4, 0.14, "#3b3f52", 0, 1.5, 0, 0.02); const uc = new THREE.Mesh(new THREE.ConeGeometry(2.7, 1.5, 8), toon("#ff4f6d")); uc.position.y = 3.7; umb.add(uc); const uk = new THREE.Mesh(uc.geometry, inkM); uk.scale.setScalar(1.05); uc.add(uk); scene.add(umb);
  const bread = new THREE.Group(); for (let i = 0; i < 3; i++) box(bread, 0.8, 0.6, 0.8, "#d98a3a", -0.75 + i * 0.75, 0, 0); scene.add(bread);

  // состояние героев накапливается от кадра к кадру
  let st = {}; Object.keys(cast).forEach((k) => (st[k] = { at: [40, -60], rot: 0, pose: "idle", face: "neutral", num: 0, show: true }));
  const states = shots.map((s) => {
    const n = {}; for (const k in st) { const o = { ...st[k] }; if (o.to) { o.at = o.to; delete o.to; if (o.pose === "walk") o.pose = "idle"; } if (s.line !== o.nl && o.numTo) { o.num = o.numTo.v; delete o.numTo; } n[k] = o; }
    (s.hide || []).forEach((k) => (n[k].show = false));
    for (const k in s.set || {}) { const c = s.set[k]; if (c.at) { delete n[k].to; n[k].rot = c.rot ?? 0; } Object.assign(n[k], c); if (c.numTo) n[k].nl = s.line; if (c.numTo === null) delete n[k].numTo; if (c.to === null) delete n[k].to; if (c.pose || c.face) n[k].talk = c.talk ?? false; }
    return (st = n);
  });
  const rig = (sh, S) => {
    const c = sh.cam, P = (k) => V(S[k].at[0], 0, S[k].at[1]);
    if (c.pos) return [V(...c.pos), V(...c.look), c.fov || 50];
    if (c.c === "two") { const a = P(c.on[0]), b = P(c.on[1]), m = a.clone().add(b).multiplyScalar(0.5); return [m.clone().add(V(0.6, 5.2, 13.5)), m.clone().add(V(0, 4.5, 0)), 40]; }
    const a = P(c.on), ry = (S[c.on].rot || 0) * 0.6 + (c.ry || 0), hi = cast[c.on].top;
    const [d, cy, ly, f] = { close: [9.4, 5.6, 4.5 + hi * 0.22, 46], face: [6.6, 5, 4.5, 40], mid: [13, 5.6, 4.2 + hi * 0.15, 44], low: [9.6, 1.3, 4.7 + hi * 0.1, 56] }[c.c];
    return [a.clone().add(V(Math.sin(ry) * d, cy, Math.cos(ry) * d)), a.clone().add(V(0, ly, 0)), f];
  };

  return (g, t, sh) => {
    const S = states[sh.i], k = clamp((t - sh.s) / (sh.e - sh.s)); tick(t);
    Object.entries(cast).forEach(([id, c], i) => {
      const s = S[id], x = s.to ? lerp(s.at[0], s.to[0], k) : s.at[0], z = s.to ? lerp(s.at[1], s.to[1], k) : s.at[1];
      const c1 = sh.cam.on && [sh.cam.on].flat(), extra = c1 && !c1.includes(id) && !sh.set?.[id]; // в портретах убираем лишних
      c.root.visible = s.show && !extra && (!c1 || sh.cam.c !== "two" || c1.includes(id)); c.root.position.set(x, 0, z); c.root.rotation.y = s.rot || 0; c.pose(s.pose, t, s, sh, tl, i * 2.1);
      const bl = (t * 0.9 + i * 0.37) % 2.9 < 0.1, talk = s.talk && voiced(tl, sh.line, t) ? [0.25, 1, 0.55, 0.85][Math.floor(t * 11) % 4] : 0;
      c.fm.map = face(c.L.skin, s.face, talk, bl); c.fm.needsUpdate = true;
      let v = s.num, p = 1; if (s.numTo && s.nl === sh.line) { const nt = wordAt(tl, sh.line, s.numTo.w); if (t >= nt) { v = s.numTo.v; p = 1 + 0.7 * Math.exp(-(t - nt) * 7); } }
      const lying = s.pose === "lie" || s.pose === "fall"; c.num.visible = !lying && v !== null; c.num.material.map = numTex(v);
      c.num.position.set(0, 4.9 + c.top + Math.sin(t * 2.5 + i) * 0.08, 0); c.num.scale.set(3.7 * p, 1.3 * p, 1);
    });
    const tm = cast.tim?.root.position;
    cat.visible = !!sh.cat; if (sh.cat === "tree") { cat.position.set(8.5, 6.75, -2.7); cat.rotation.y = Math.sin(t * 5) * 0.2; } else if (sh.cat === "tim") { cat.position.set(tm.x, 3.1, tm.z + 1.7); cat.rotation.y = 0.5; }
    bags.forEach((b) => (b.visible = S.tim?.pose === "carry"));
    umb.visible = !!sh.umbrella; if (umb.visible) { const p = cast[sh.umbrella].root.position; umb.position.set(p.x + 0.2, 4.4, p.z + 1.2); }
    bread.visible = !!sh.bread; if (bread.visible) { const p = cast[sh.bread].root, r = p.rotation.y; bread.position.set(p.position.x + Math.sin(r) * 1.8, 3.1, p.position.z + Math.cos(r) * 1.8); bread.rotation.y = r; }
    const [p, l, f] = rig(sh, S); p.lerp(l, 0.075 * smooth(k)); // медленный наезд
    const sk = sh.shake ? Math.exp(-Math.max(0, t - wordAt(tl, sh.line, sh.shake)) * 6) * (t > wordAt(tl, sh.line, sh.shake) ? 0.35 : 0) : 0;
    p.x += Math.sin(t * 71) * sk; p.y += Math.cos(t * 83) * sk; cam.position.copy(p); cam.lookAt(l); if (cam.fov !== f) { cam.fov = f; } cam.updateProjectionMatrix();
    R.render(scene, cam); g.drawImage(R.domElement, 0, 0);
    if (sh.fx === "rain") { g.fillStyle = "rgba(30,50,90,.38)"; g.fillRect(0, 0, 1080, 1920); g.strokeStyle = "rgba(200,230,255,.75)"; g.lineWidth = 4; g.beginPath(); for (let i = 0; i < 150; i++) { const x = hash(i) * 1250 - 60, y = (hash(i + 500) * 2100 + t * (2300 + hash(i) * 700)) % 2100 - 120; g.moveTo(x, y); g.lineTo(x - 14, y + 80); } g.stroke(); }
    if (sh.fx === "confetti") for (let i = 0; i < 110; i++) { const y = (hash(i + 70) * 2000 + t * (330 + hash(i) * 260)) % 2050 - 60, x = hash(i) * 1080 + Math.sin(t * 3 + i) * 40; g.save(); g.translate(x, y); g.rotate(t * 5 + i); g.scale(1, Math.sin(t * 8 + i)); g.fillStyle = ["#ffd21f", "#ff4f6d", "#3fb8ff", "#46d66a", "#b36bff"][i % 5]; g.fillRect(-12, -9, 24, 18); g.restore(); }
  };
}
