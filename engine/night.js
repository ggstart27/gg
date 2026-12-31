// Шаблон «страшная история»: классические блочные персонажи, пряди волос, ткань, тёплые лампы против чёрной ночи.
// Все модели и текстуры построены кодом, чужих ассетов нет.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { GTAOPass } from "three/examples/jsm/postprocessing/GTAOPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { clamp, smooth, lerp, hash, voiced, wordAt } from "./common.js";
const V = (x, y, z) => new THREE.Vector3(x, y, z), S = Math.sin, C = Math.cos, PI = Math.PI;
const W = 1080, H = 1920;

/* ---------- текстуры ---------- */
function tex(w, h, fn, rx = 1, ry = 1) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; fn(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t;
}
const shade = (c, k) => { const q = new THREE.Color(c); return "#" + (k > 1 ? q.lerp(new THREE.Color("#fff"), k - 1) : q.multiplyScalar(k)).getHexString(); };
let seed = 1; const rnd = () => hash(seed++);
// ткань: мягкие заломы и мелкое плетение
function cloth(g, w, h, c, folds = 9) {
  g.fillStyle = c; g.fillRect(0, 0, w, h);
  g.save(); g.filter = "blur(9px)";
  for (let i = 0; i < folds * 2; i++) { const x = rnd() * w, y = rnd() * h, l = w * (0.15 + rnd() * 0.3), a = (rnd() - 0.5) * 0.9; g.strokeStyle = i % 2 ? "rgba(0,0,0,.17)" : "rgba(255,255,255,.12)"; g.lineWidth = 6 + rnd() * 9; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y + a * l + 14, x + l, y + a * l); g.stroke(); }
  g.restore();
  for (let i = 0; i < 2600; i++) { g.fillStyle = i % 2 ? "rgba(0,0,0,.045)" : "rgba(255,255,255,.05)"; g.fillRect(rnd() * w, rnd() * h, 2, 5); }
  const e = g.createLinearGradient(0, 0, w, 0); e.addColorStop(0, "rgba(0,0,0,.2)"); e.addColorStop(0.09, "rgba(0,0,0,0)"); e.addColorStop(0.91, "rgba(0,0,0,0)"); e.addColorStop(1, "rgba(0,0,0,.2)"); g.fillStyle = e; g.fillRect(0, 0, w, h);
}
const std = (o) => new THREE.MeshStandardMaterial({ roughness: 0.82, metalness: 0, ...o });
const mats = {}, col = (c, r = 0.8, m = 0) => (mats[[c, r, m]] ??= std({ color: c, roughness: r, metalness: m }));
const glow = (c, i) => std({ color: c, emissive: c, emissiveIntensity: i });
const wood = (c, n = 6, vert = false, w = 512, h = 512) => tex(w, h, (g) => {
  const L = vert ? h : w, B = (vert ? w : h) / n; if (vert) { g.translate(w, 0); g.rotate(PI / 2); }
  for (let i = 0; i < n; i++) {
    g.fillStyle = shade(c, 0.84 + rnd() * 0.3); g.fillRect(0, i * B, L, B); g.save(); g.beginPath(); g.rect(0, i * B, L, B); g.clip();
    for (let j = 0; j < 16; j++) { g.strokeStyle = `rgba(${j % 3 ? "40,18,5" : "255,220,170"},${0.06 + rnd() * 0.12})`; g.lineWidth = 1 + rnd() * 2.5; const y = i * B + rnd() * B; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(L * 0.3, y + rnd() * 9 - 4, L * 0.7, y + rnd() * 9 - 4, L, y); g.stroke(); }
    g.restore(); g.fillStyle = "rgba(0,0,0,.45)"; g.fillRect(0, i * B, L, 3); g.fillStyle = "rgba(255,255,255,.08)"; g.fillRect(0, i * B + 3, L, 2); const q = rnd() * L; g.fillStyle = "rgba(0,0,0,.4)"; g.fillRect(q, i * B, 3, B);
  }
});

/* ---------- геометрия ---------- */
const geos = {};
const rb = (w, h, d, r = 0.05) => (geos[[w, h, d, r]] ??= new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.01, h / 2.01, d / 2.01)));
function add(p, g, m, x = 0, y = 0, z = 0) { const o = new THREE.Mesh(g, typeof m === "string" ? col(m) : m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; }
const box = (p, w, h, d, m, x, y, z, r) => add(p, rb(w, h, d, r), m, x, y, z);
const slab = (p, w, h, d, m, x, y, z) => add(p, (geos["b" + [w, h, d]] ??= new THREE.BoxGeometry(w, h, d)), m, x, y, z);
const cyl = (p, a, b, h, m, x, y, z, n = 24) => add(p, (geos["c" + [a, b, h, n]] ??= new THREE.CylinderGeometry(a, b, h, n)), m, x, y, z);
const sph = (p, r, m, x, y, z) => add(p, (geos["s" + r] ??= new THREE.SphereGeometry(r, 24, 16)), m, x, y, z);

/* ---------- голова: цилиндр со скруглением, лицо лежит на поверхности ---------- */
const HR = 0.64, HH = 1.22, HE = 0.3;
const headG = (() => { const p = []; for (let i = 0; i <= 8; i++) { const a = (i / 8) * PI / 2; p.push(new THREE.Vector2(HR - HE + S(a) * HE, HE - C(a) * HE)); } for (let i = 0; i <= 8; i++) { const a = (i / 8) * PI / 2; p.push(new THREE.Vector2(HR - HE + C(a) * HE, HH - HE + S(a) * HE)); } p.unshift(new THREE.Vector2(0.001, 0)); p.push(new THREE.Vector2(0.001, HH)); return new THREE.LatheGeometry(p, 40); })();
const faceG = (() => { // лист, обёрнутый вокруг передней стороны головы
  const g = new THREE.PlaneGeometry(1, 1, 30, 24), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const a = p.getX(i) * 2.05, y = HH / 2 + p.getY(i) * HH; let r = HR; const k = Math.max(0, HE - y, y - (HH - HE)); if (k > 0) r = HR - HE + Math.sqrt(Math.max(0, HE * HE - k * k)); p.setXYZ(i, S(a) * (r + 0.006), y, C(a) * (r + 0.006)); }
  g.computeVertexNormals(); return g;
})();
const FC = {
  calm: { m: "flat" }, smile: { m: "smile" }, uneasy: { m: "wob", br: -1, e: 1.05 }, scared: { m: "teeth", br: -1.3, e: 1.25, sweat: 1 }, horror: { m: "oh", br: -1.7, e: 1.5, small: 1, sweat: 1 },
  gulp: { m: "small", br: -1.2, e: 1.2, sweat: 1 }, blank: { m: "flat", e: 1 }, sleepy: { m: "small", lid: 1 }, determined: { m: "flat", br: 1.1 }, sadf: { m: "frown", br: -1.2 },
};
const faces = {};
const faceTex = (e, talk, blink, lash) => (faces[[e, talk, blink, lash]] ??= tex(512, 512, (g) => {
  const p = FC[e] || FC.calm, I = "#120d0b", Y = 238; g.lineCap = g.lineJoin = "round"; g.fillStyle = g.strokeStyle = I;
  for (const s of [-1, 1]) {
    const x = 256 + s * 74, k = p.e || 1;
    if (blink) { g.lineWidth = 11; g.beginPath(); g.moveTo(x - 24, Y + 4); g.quadraticCurveTo(x, Y + 18, x + 24, Y + 4); g.stroke(); }
    else if (p.small) { g.fillStyle = "#fff"; g.lineWidth = 9; g.beginPath(); g.ellipse(x, Y, 34, 42, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = I; g.beginPath(); g.arc(x, Y + 2, 11, 0, 7); g.fill(); }
    else {
      g.beginPath(); g.ellipse(x, Y, 21 * k, 29 * k, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(x + 6 * k, Y - 11 * k, 8 * k, 10 * k, 0.3, 0, 7); g.fill(); g.fillStyle = I;
      if (p.lid) { g.clearRect(x - 34, Y - 40, 68, 34); g.fillRect(x - 27, Y - 8, 54, 9); }
      if (lash) { g.lineWidth = 7; for (const q of [0, 1]) { g.beginPath(); g.moveTo(x + s * (16 * k + q * 4), Y - 20 * k + q * 13); g.lineTo(x + s * (34 * k + q * 4), Y - 32 * k + q * 14); g.stroke(); } }
    }
    if (p.br) { const b = p.br, y = Y - 62 - (p.small ? 10 : 0); g.lineWidth = 12; g.beginPath(); g.moveTo(x - s * 28, y + b * 11); g.lineTo(x + s * 30, y - b * 11); g.stroke(); }
  }
  const y = 346, m = talk ? "talk" : p.m; g.lineWidth = 11; g.beginPath();
  const hole = (w, h) => { g.beginPath(); g.moveTo(256 - w, y - h * 0.5); g.quadraticCurveTo(256, y - h * 0.62, 256 + w, y - h * 0.5); g.quadraticCurveTo(256 + w * 0.92, y + h * 0.6, 256, y + h * 0.62); g.quadraticCurveTo(256 - w * 0.92, y + h * 0.6, 256 - w, y - h * 0.5); g.closePath(); g.fillStyle = "#e2413b"; g.fill(); g.save(); g.clip(); g.fillStyle = "#7d1717"; g.fillRect(100, y - h, 320, h * 0.62); g.restore(); g.stroke(); };
  if (m === "smile") { g.moveTo(202, y - 14); g.quadraticCurveTo(256, y + 34, 310, y - 14); g.stroke(); }
  if (m === "flat") { g.moveTo(222, y); g.lineTo(290, y); g.stroke(); }
  if (m === "small") { g.moveTo(238, y + 5); g.quadraticCurveTo(256, y - 9, 274, y + 5); g.stroke(); }
  if (m === "frown") { g.moveTo(208, y + 16); g.quadraticCurveTo(256, y - 24, 304, y + 16); g.stroke(); }
  if (m === "wob") { g.moveTo(208, y + 4); g.bezierCurveTo(224, y - 14, 236, y + 16, 254, y); g.bezierCurveTo(270, y - 14, 286, y + 16, 304, y - 2); g.stroke(); }
  if (m === "teeth") { g.fillStyle = "#fff"; g.beginPath(); g.roundRect(206, y - 20, 100, 42, 16); g.fill(); g.stroke(); g.lineWidth = 6; for (const x of [231, 256, 281]) { g.beginPath(); g.moveTo(x, y - 18); g.lineTo(x, y + 20); g.stroke(); } g.beginPath(); g.moveTo(208, y); g.lineTo(304, y); g.stroke(); }
  if (m === "oh") { g.fillStyle = "#4a0f12"; g.beginPath(); g.ellipse(256, y + 16, 27, 40, 0, 0, 7); g.fill(); g.save(); g.clip(); g.fillStyle = "#c93a3a"; g.beginPath(); g.ellipse(256, y + 52, 24, 20, 0, 0, 7); g.fill(); g.restore(); g.beginPath(); g.ellipse(256, y + 16, 27, 40, 0, 0, 7); g.stroke(); } if (m === "talk") hole(36, 20 + talk * 46);
  if (p.sweat) { g.fillStyle = "#8fd3ff"; g.strokeStyle = "#3b86c4"; g.lineWidth = 4; g.beginPath(); g.moveTo(412, 150); g.quadraticCurveTo(436, 192, 412, 198); g.quadraticCurveTo(388, 192, 412, 150); g.fill(); g.stroke(); }
}));

/* ---------- волосы: изогнутые сужающиеся пряди ---------- */
const hairMat = (c) => (mats["h" + c] ??= std({ roughness: 0.55, map: tex(256, 256, (g) => { g.fillStyle = c; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 170; i++) { const x = rnd() * 256, k = rnd(); g.strokeStyle = k > 0.6 ? shade(c, 1.06 + rnd() * 0.14) : shade(c, 0.45 + rnd() * 0.4); g.globalAlpha = 0.42; g.lineWidth = 1 + rnd() * 3; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + rnd() * 14 - 7, 90, x + rnd() * 14 - 7, 170, x, 256); g.stroke(); } }) }));
function lock(a, b, c, w, th) { // a корень, b изгиб, c кончик
  const N = 9, M = 7, pos = [], uv = [], ix = [], cv = new THREE.QuadraticBezierCurve3(a, b, c), O = V(0, 0.55, 0);
  for (let i = 0; i <= N; i++) {
    const t = i / N, p = cv.getPoint(t), d = cv.getTangent(t), out = p.clone().sub(O).normalize(), side = d.clone().cross(out).normalize(), n = side.clone().cross(d).normalize(), k = Math.pow(1 - t, 0.62) * (0.72 + 0.5 * S(Math.min(1, t * 2.4) * PI / 2)) + 0.015;
    for (let j = 0; j <= M; j++) { const q = (j / M) * PI * 2, v = p.clone().addScaledVector(side, C(q) * w * k).addScaledVector(n, S(q) * th * k * (1 + 0.35 * C(q * 3))); pos.push(v.x, v.y, v.z); uv.push((j / M) * 0.4 + (w * 37) % 1, t); }
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const q = i * (M + 1) + j, r = q + M + 1; ix.push(q, r, q + 1, r, r + 1, q + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
function hair(style) {
  if (geos["hair" + style]) return geos["hair" + style]; seed = 77 + style.length; const L = [], T = V(0, HH + 0.05, 0);
  const cap = new THREE.SphereGeometry(HR + 0.09, 28, 14, 0, PI * 2, 0, PI * 0.5); cap.scale(1, 0.86, 1); cap.rotateX(-0.32); cap.translate(0, 0.74, -0.05); cap.deleteAttribute("normal"); cap.computeVertexNormals(); L.push(cap);
  const ring = (n, y0, len, r0, r1, w, flare, skip) => { for (let i = 0; i < n; i++) { const a = (i / n) * PI * 2 + (rnd() - 0.5) * 0.25, f = C(a), l = skip ? skip(f, a) : 1; if (l <= 0) continue; const R = HR + r1 + rnd() * 0.07; L.push(lock(V(S(a) * r0, y0 + rnd() * 0.06, C(a) * r0 - 0.03), V(S(a) * (R + 0.06), y0 + 0.02 - len * l * 0.2, C(a) * (R + 0.06) - 0.02), V(S(a + (rnd() - 0.5) * 0.3) * (R + flare), y0 - len * l * (0.85 + rnd() * 0.3), C(a) * (R + flare) - 0.02), w * (0.85 + rnd() * 0.4), 0.075)); } };
  if (style === "mop") { // лохматая копна с пробором
    ring(23, HH - 0.02, 0.95, 0.3, 0.12, 0.2, 0.14, (f) => (f > 0.72 ? 0.42 : f > 0.3 ? 0.78 : 1)); ring(14, HH + 0.1, 0.62, 0.16, 0.14, 0.2, 0.22, (f) => (f > 0.7 ? 0.45 : 1)); ring(9, HH + 0.17, 0.36, 0.05, 0.02, 0.18, 0.12);
  }
  if (style === "short") { ring(16, HH - 0.02, 0.62, 0.28, 0.09, 0.2, 0.03, (f) => (f > 0.6 ? 0.4 : 1)); ring(11, HH + 0.1, 0.4, 0.08, 0.06, 0.2, 0.06); }
  if (style === "long") {
    ring(18, HH - 0.02, 2.5, 0.28, 0.13, 0.2, 0.1, (f) => (f > 0.55 ? 0 : f > 0.2 ? 0.78 : 1)); ring(12, HH + 0.08, 1.7, 0.16, 0.13, 0.19, 0.12, (f) => (f > 0.62 ? 0 : 1));
    for (let i = 0; i < 9; i++) { const x = -0.48 + i * 0.12; L.push(lock(V(x * 0.6, HH + 0.02, 0.3), V(x * 1.02, HH - 0.02, HR + 0.16), V(x * 1.12, 0.86 + rnd() * 0.05, Math.sqrt(Math.max(0.05, 0.55 - x * x)) + 0.02), 0.105, 0.05)); } ring(8, HH + 0.14, 0.4, 0.05, 0.02, 0.17, 0.1);
  }
  if (style === "bun") { ring(18, HH - 0.02, 0.6, 0.2, 0.08, 0.2, 0, (f) => (f > 0.6 ? 0.4 : 1)); const b = new THREE.SphereGeometry(0.34, 18, 12); b.translate(0, HH + 0.27, -0.22); L.push(b); }
  const g = mergeGeometries(L.map((q) => { const r = q.index ? q.toNonIndexed() : q; return r; })); return (geos["hair" + style] = g);
}

/* ---------- персонаж ---------- */
const POSE = {
  idle: (t) => ({ al: [0.03, 0, -0.03 - S(t * 2) * 0.015], ar: [-0.03, 0, 0.03 + S(t * 2) * 0.015], h: [0, S(t * 0.8) * 0.06, 0] }),
  back: (t, k) => { const a = smooth(k * 3.2); return { b: [-0.2 * a, 0, 0], al: [0.25 * a, 0, -0.42 * a + S(t * 31) * 0.02], ar: [0.2 * a, 0, 0.5 * a + S(t * 33) * 0.02], h: [-0.05, S(t * 34) * 0.03, 0], ll: [0.35 * a, 0, 0], lr: [-0.4 * a, 0, 0], y: -0.06 * a }; },
  reach: (t, k) => ({ al: [-1.05 - 0.2 * smooth(k * 2), 0, 0.1], ar: [0.08, 0, 0.05], b: [0.05, 0, 0], h: [0.04, 0, 0] }),
  lockup: (t) => ({ al: [0.12, 0, -0.05], ar: [-1.62 + S(t * 13) * 0.14, 0, -0.1], b: [0.08, 0, 0], h: [-0.1, S(t * 2.6) * 0.12, 0] }),
  walk: (t) => { const a = S(t * 6.5) * 0.45; return { ll: [a, 0, 0], lr: [-a, 0, 0], al: [-a * 0.8, 0, -0.03], ar: [a * 0.8, 0, 0.03], y: Math.abs(S(t * 6.5)) * 0.06 }; },
  crowd: (t) => ({ ar: [-0.4, 0, -0.1], al: [-0.9, 0, 0.35], h: [0.22, S(t * 1.3) * 0.15, 0], b: [0.05, 0, 0] }),
  peek: (t, k) => ({ h: [0.02, S(t * 30) * 0.015, 0.06], al: [-0.5, 0, -0.1], ar: [-1.2, 0, 0.12], b: [0.1, 0, 0] }),
};
const J = ["al", "ar", "ll", "lr", "h", "b"];
class Char {
  constructor(L) {
    seed = 10 + (L.id || 1) * 31; const r = (this.root = new THREE.Group()), b = (this.bg = new THREE.Group()); b.position.y = 2; r.add(b); this.L = L;
    const J0 = (p, x, y) => { const g = new THREE.Group(); g.position.set(x, y, 0); p.add(g); return g; };
    const pants = std({ map: tex(256, 512, (g) => { cloth(g, 256, 512, L.pants, 8); g.strokeStyle = "rgba(0,0,0,.28)"; g.lineWidth = 4; g.beginPath(); g.moveTo(30, 0); g.lineTo(26, 512); g.stroke(); g.fillStyle = "rgba(0,0,0,.22)"; g.fillRect(0, 486, 256, 6); }) });
    this.ll = J0(r, -0.505, 2); this.lr = J0(r, 0.505, 2);
    for (const l of [this.ll, this.lr]) { if (L.bare) { box(l, 0.99, 1.98, 0.99, L.skin, 0, -1, 0, 0.05); } else box(l, 0.99, 1.66, 0.99, pants, 0, -0.83, 0, 0.05); if (L.slip) { box(l, 1.06, 0.3, 1.25, L.slip, 0, -1.85, 0.1, 0.12); } else { box(l, 1.0, 0.34, 1.0, L.shoes || "#e9e6df", 0, -1.83, 0, 0.05); slab(l, 1.02, 0.07, 1.02, "#2a2622", 0, -1.965, 0); } }
    const front = tex(512, 512, (g) => {
      cloth(g, 512, 512, L.shirt, 11); const D = shade(L.shirt, 0.62);
      if (L.kind === "hoodie") {
        g.fillStyle = shade(L.shirt, 0.78); g.beginPath(); g.ellipse(256, -8, 170, 112, 0, 0, PI); g.fill(); g.fillStyle = shade(L.shirt, 0.5); g.beginPath(); g.ellipse(256, -8, 118, 72, 0, 0, PI); g.fill(); g.fillStyle = L.skin; g.beginPath(); g.ellipse(256, -10, 86, 44, 0, 0, PI); g.fill();
        g.lineWidth = 9; g.strokeStyle = "#f3efe6"; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(256 + s * 62, 78); g.lineTo(256 + s * 66, 212); g.stroke(); g.fillStyle = "#8d8a86"; g.fillRect(256 + s * 66 - 6, 206, 12, 26); }
        g.strokeStyle = D; g.lineWidth = 6; g.beginPath(); g.moveTo(150, 330); g.lineTo(362, 330); g.lineTo(412, 468); g.lineTo(100, 468); g.closePath(); g.fillStyle = "rgba(0,0,0,.07)"; g.fill(); g.stroke();
      }
      if (L.kind === "dress") { g.fillStyle = L.skin; g.beginPath(); g.moveTo(176, 0); g.lineTo(336, 0); g.lineTo(256, 66); g.fill(); g.fillStyle = "#f4eef5"; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(256, 74); g.lineTo(256 + s * 96, 0); g.lineTo(256 + s * 122, 34); g.lineTo(256 + s * 46, 96); g.fill(); } g.fillStyle = "rgba(255,255,255,.55)"; for (let i = 0; i < 34; i++) { g.beginPath(); g.arc(30 + (i % 7) * 76 + (Math.floor(i / 7) % 2) * 38, 140 + Math.floor(i / 7) * 74, 7, 0, 7); g.fill(); } }
      if (L.kind === "robe") { g.fillStyle = L.skin; g.beginPath(); g.moveTo(170, 0); g.lineTo(342, 0); g.lineTo(256, 170); g.fill(); g.strokeStyle = shade(L.shirt, 1.25); g.lineWidth = 34; g.beginPath(); g.moveTo(160, -10); g.lineTo(262, 200); g.lineTo(262, 520); g.moveTo(352, -10); g.lineTo(262, 200); g.stroke(); g.fillStyle = shade(L.shirt, 0.6); g.fillRect(0, 372, 512, 46); }
      if (L.kind === "tee") { g.fillStyle = L.skin; g.beginPath(); g.ellipse(256, -14, 96, 56, 0, 0, PI); g.fill(); g.strokeStyle = D; g.lineWidth = 9; g.beginPath(); g.ellipse(256, -14, 104, 64, 0, 0, PI); g.stroke(); }
      if (L.stripe) { g.fillStyle = L.stripe; g.globalAlpha = 0.9; g.fillRect(0, 248, 512, 26); g.fillRect(0, 288, 512, 12); g.globalAlpha = 1; }
      g.fillStyle = "rgba(0,0,0,.2)"; g.fillRect(0, 488, 512, 5);
    });
    const plain = std({ map: tex(256, 256, (g) => { cloth(g, 256, 256, L.shirt, 6); if (L.stripe) { g.fillStyle = L.stripe; g.fillRect(0, 124, 256, 13); g.fillRect(0, 144, 256, 6); } }) }), fm = std({ map: front });
    this.torso = add(b, new THREE.BoxGeometry(2, 2, 1), [plain, plain, plain, plain, fm, plain], 0, 1, 0);
    const slT = std({ map: tex(256, 512, (g) => { cloth(g, 256, 512, L.shirt, 9); if (L.stripe) { g.fillStyle = L.stripe; g.fillRect(0, 124, 256, 13); g.fillRect(0, 144, 256, 6); } g.fillStyle = "rgba(0,0,0,.25)"; g.fillRect(0, 468, 256, 5); }) });
    const skin = std({ color: L.skin, roughness: 0.72 });
    if (L.skirt) { const sm = std({ side: 2, map: tex(512, 256, (g) => { cloth(g, 512, 256, L.skirt, 6); for (let i = 0; i < 16; i++) { const q = g.createLinearGradient(i * 32, 0, i * 32 + 32, 0); q.addColorStop(0, "rgba(0,0,0,.35)"); q.addColorStop(0.5, "rgba(255,255,255,.08)"); q.addColorStop(1, "rgba(0,0,0,.1)"); g.fillStyle = q; g.fillRect(i * 32, 0, 32, 256); } }) }); const k = add(b, new THREE.CylinderGeometry(1.12, 1.6, 1.25, 28, 1, true), sm, 0, -0.42, 0); k.scale.z = 0.66; }
    this.al = J0(b, -1.505, 1.8); this.ar = J0(b, 1.505, 1.8);
    for (const a of [this.al, this.ar]) { const s = L.short ? 0.85 : 1.5; box(a, 0.99, s, 0.99, slT, 0, 0.2 - s / 2, 0, 0.05); box(a, 0.95, 2 - s, 0.95, skin, 0, 0.2 - s - (2 - s) / 2 + 0.02, 0, 0.07); }
    const h = (this.h = J0(b, 0, 2)); add(h, headG, skin); this.fm = new THREE.MeshStandardMaterial({ transparent: true, depthWrite: false, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2 }); const f = new THREE.Mesh(faceG, this.fm); f.receiveShadow = true; h.add(f);
    if (L.hair) add(h, hair(L.hs), hairMat(L.hair)); if (L.must) { for (const s of [-1, 1]) { const m = add(h, lock(V(0, 0.45, 0.66), V(s * 0.2, 0.48, 0.72), V(s * 0.42, 0.3, 0.6), 0.075, 0.06), hairMat(L.must)); m.castShadow = false; } }
    if (L.scale) r.scale.setScalar(L.scale);
  }
  pose(n, t, k = 0) { const A = (POSE[n] || POSE.idle)(t, k); for (const j of J) { const o = j === "b" ? this.bg : this[j], a = A[j] || [0, 0, 0]; o.rotation.set(...a); } this.y = A.y || 0; }
  face(e, talk = 0, blink = false) { this.fm.map = faceTex(e, talk, blink, !!this.L.lash); if (!this.fm.ok) { this.fm.needsUpdate = true; this.fm.ok = 1; } }
}
const CAST = {
  hero: { id: 1, skin: "#f3cba4", shirt: "#2f7d6b", kind: "hoodie", stripe: "#e8dfc8", pants: "#3a4668", hair: "#8a3f1c", hs: "mop", shoes: "#d8d2c6" },
  sis: { id: 2, skin: "#f6d3b2", shirt: "#c9a3d6", kind: "dress", skirt: "#b48ac6", pants: "#6d5a80", bare: 1, slip: "#f2ecf4", hair: "#2a1c1c", hs: "long", lash: 1, scale: 0.92 },
  man: { id: 3, skin: "#e9b98e", shirt: "#8c2f35", kind: "robe", pants: "#4b4f5e", slip: "#4a6fa5", hair: "#3a2c24", hs: "short", must: "#3a2c24" },
  w1: { id: 4, skin: "#f1c9a6", shirt: "#b9774a", kind: "robe", pants: "#6a5548", hair: "#a9a39c", hs: "bun", lash: 1, scale: 0.95 }, w2: { id: 5, skin: "#c98f63", shirt: "#4d6fa8", kind: "tee", short: 1, pants: "#39404f", hair: "#1d1715", hs: "short" }, w3: { id: 6, skin: "#f3cba4", shirt: "#a8485c", kind: "hoodie", pants: "#2e3650", hair: "#c58a3a", hs: "long", lash: 1 }, w4: { id: 7, skin: "#e2b088", shirt: "#6b7a4a", kind: "tee", pants: "#4a4238", hair: "#5a3a22", hs: "mop" },
};

/* ---------- декорации ---------- */
const doorTex = () => tex(512, 1024, (g) => {
  g.drawImage(wood("#7c4826", 5, true, 512, 1024).image, 0, 0); const pan = (x, y, w, h) => { g.fillStyle = "rgba(0,0,0,.25)"; g.fillRect(x, y, w, h); g.strokeStyle = "rgba(0,0,0,.6)"; g.lineWidth = 9; g.strokeRect(x, y, w, h); g.strokeStyle = "rgba(255,210,160,.22)"; g.lineWidth = 5; g.strokeRect(x + 10, y + 10, w - 20, h - 20); };
  pan(62, 70, 170, 350); pan(280, 70, 170, 350); pan(62, 500, 170, 440); pan(280, 500, 170, 440);
});
function makeDoor(p, x, y, z, number) { // петля слева, ширина 3.4, высота 6.6
  const h = new THREE.Group(); h.position.set(x - 1.7, y, z); p.add(h); const D = (makeDoor.t ??= std({ map: doorTex(), roughness: 0.6 })); const d = slab(h, 3.4, 6.6, 0.26, D, 1.7, 3.3, 0);
  for (const s of [-1, 1]) { sph(h, 0.17, col("#d9a441", 0.28, 0.75), 3.05, 3.05, s * 0.27); cyl(h, 0.2, 0.2, 0.05, col("#d9a441", 0.28, 0.75), 3.05, 3.05, s * 0.14).rotation.x = PI / 2; }
  if (number) { const n = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.5), std({ transparent: true, map: tex(140, 100, (g) => { g.fillStyle = "#d9a441"; g.font = "900 84px Rubik"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(number, 70, 54); }) })); n.position.set(1.7, 5.7, 0.14); h.add(n); }
  return h;
}
function frame(p, x, y, z, c = "#e8dcc4") { for (const s of [-1, 1]) slab(p, 0.4, 7, 0.55, c, x + s * 1.92, y + 3.5, z); slab(p, 4.24, 0.42, 0.55, c, x, y + 6.83, z); }
function padlock(p, x, y, z, k) { const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(k); p.add(g); const c = ["#c9952f", "#9aa3ad", "#b0793a"][Math.round(x * 7 + y * 3) % 3 | 0] || "#c9952f"; box(g, 0.62, 0.52, 0.24, col(c, 0.32, 0.7), 0, 0, 0, 0.06); const t = add(g, new THREE.TorusGeometry(0.2, 0.055, 10, 20, PI), col("#c4cbd2", 0.25, 0.85), 0, 0.26, 0); cyl(g, 0.06, 0.06, 0.03, "#1a1512", 0, 0.03, 0.125).rotation.x = PI / 2; slab(g, 0.045, 0.14, 0.03, "#1a1512", 0, -0.06, 0.125); return g; }
function bolt(p, x, y, z) { const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); const m = col("#8f979f", 0.35, 0.8); box(g, 1.1, 0.34, 0.08, col("#5b6067", 0.5, 0.7), 0, 0, 0, 0.03); const r = new THREE.Group(); g.add(r); const q = cyl(r, 0.08, 0.08, 1.2, m, 0.1, 0, 0.11); q.rotation.z = PI / 2; cyl(r, 0.05, 0.05, 0.3, m, -0.1, 0, 0.24).rotation.x = PI / 2; sph(r, 0.08, m, -0.1, 0, 0.4); g.r = r; return g; }
function chain(p, x, y, z) { const m = col("#c9a24a", 0.3, 0.8); for (let i = 0; i < 9; i++) { const t = add(p, (geos.link ??= new THREE.TorusGeometry(0.095, 0.03, 8, 14)), m, x + i * 0.17, y - S((i / 8) * PI) * 0.26, z + 0.08); t.rotation.set(i % 2 ? PI / 2 : 0, 0, 0.3); t.scale.x = 1.35; } }

function hallway() {
  const s = new THREE.Group(); seed = 500;
  const wall = tex(512, 512, (g) => { g.fillStyle = "#7d8a6b"; g.fillRect(0, 0, 512, 512); for (let x = 0; x < 8; x++) { g.fillStyle = x % 2 ? "rgba(0,0,0,.08)" : "rgba(255,255,255,.04)"; g.fillRect(x * 64, 0, 64, 512); } for (let i = 0; i < 32; i++) { const x = (i % 4) * 128 + (Math.floor(i / 4) % 2) * 64 + 32, y = Math.floor(i / 4) * 64 + 32; g.fillStyle = "rgba(226,214,164,.5)"; for (let q = 0; q < 5; q++) { g.beginPath(); g.ellipse(x + C(q * 1.257) * 9, y + S(q * 1.257) * 9, 7, 5, q * 1.257, 0, 7); g.fill(); } g.fillStyle = "rgba(150,80,60,.7)"; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); } for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * 0.05})`; g.fillRect(rnd() * 512, rnd() * 512, 3, 3); } }, 1, 1);
  const wm = (w, h) => { const t = wall.clone(); t.repeat.set(w / 5, h / 5); return std({ map: t, roughness: 0.95 }); }, cream = "#d9cbb0", fl = wood("#8a5630", 7); fl.repeat.set(3, 5); const ex = wood("#6d4224", 8, true); ex.repeat.set(3, 1);
  const F = slab(s, 13, 0.3, 26, std({ map: fl, roughness: 0.5 }), 0, -0.15, 8); slab(s, 13, 0.3, 26, "#cfc4ae", 0, 10.15, 8);
  // торцевая стена с проёмом двери
  slab(s, 4.4, 10, 0.4, wm(4.4, 10), -4.3, 5, 0); slab(s, 4.4, 10, 0.4, wm(4.4, 10), 4.3, 5, 0); slab(s, 4.4, 3.2, 0.4, wm(4.4, 3.2), 0, 8.5, 0); frame(s, 0, 0, 0.08, cream);
  for (const x of [-1, 1]) { const w = slab(s, 0.4, 10, 26, wm(26, 10), x * 6.5, 5, 13 - 0.2); slab(s, 0.16, 2.6, 26, std({ map: ex }), x * 6.24, 1.3, 12.8); slab(s, 0.3, 0.16, 26, cream, x * 6.2, 2.66, 12.8); slab(s, 0.26, 0.4, 26, cream, x * 6.2, 0.2, 12.8); slab(s, 4.05, 2.6, 0.14, std({ map: ex }), x * 4.2, 1.3, 0.24); slab(s, 4.05, 0.16, 0.3, cream, x * 4.2, 2.66, 0.28); }
  slab(s, 13, 10, 0.4, wm(13, 10), 0, 5, 20.4); slab(s, 12.6, 0.16, 0.3, cream, 0, 2.66, 20.1);
  const rug = tex(512, 1024, (g) => { cloth(g, 512, 1024, "#7a2b2b", 5); g.strokeStyle = "#d8b46a"; g.lineWidth = 12; g.strokeRect(34, 34, 444, 956); g.lineWidth = 5; g.strokeRect(62, 62, 388, 900); for (let i = 0; i < 6; i++) { g.save(); g.translate(256, 150 + i * 145); g.rotate(PI / 4); g.fillStyle = "#264a5c"; g.fillRect(-62, -62, 124, 124); g.strokeRect(-62, -62, 124, 124); g.fillStyle = "#d8b46a"; g.fillRect(-22, -22, 44, 44); g.restore(); } });
  const r = slab(s, 4.6, 0.06, 12, std({ map: rug, roughness: 1 }), 0, 0.03, 8.2);
  // вешалка, картины, полка для обуви, зонты
  const rack = slab(s, 0.18, 0.5, 3.6, "#5a3820", -6.2, 6.1, 4.4); for (const [i, c] of ["#37506e", "#8d6b2f", "#5c2f46"].entries()) { cyl(s, 0.06, 0.06, 0.5, col("#c9952f", 0.3, 0.7), -5.95, 6.1, 3.2 + i * 1.2).rotation.z = PI / 2; const k = std({ map: tex(256, 512, (g) => cloth(g, 256, 512, c, 12)) }); box(s, 0.7, 2.9, 1.05, k, -5.75, 4.55, 3.2 + i * 1.2, 0.22); box(s, 0.5, 2.1, 0.34, k, -5.62, 4.4, 2.62 + i * 1.2, 0.14); }
  for (const [x, y, z, w, h, ry, c] of [[6.2, 6.2, 4.2, 1.9, 2.4, -PI / 2, "#4f7f9e"], [6.2, 5.4, 7.4, 1.4, 1.4, -PI / 2, "#b06a42"], [-4.3, 6.4, 0.3, 1.5, 1.9, 0, "#6d8f5a"]]) { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; s.add(g); slab(g, w + 0.3, h + 0.3, 0.14, "#4a2d18", 0, 0, 0); slab(g, w, h, 0.05, std({ map: tex(200, 240, (q) => { const k = q.createLinearGradient(0, 0, 0, 240); k.addColorStop(0, shade(c, 1.3)); k.addColorStop(1, shade(c, 0.6)); q.fillStyle = k; q.fillRect(0, 0, 200, 240); for (const [i, a] of [60, 100, 142].entries()) { q.fillStyle = ["#8a3f1c", "#2a1c1c", "#3a2c24"][i]; q.beginPath(); q.arc(a, 128, 22, 0, 7); q.fill(); q.fillStyle = "#f0c8a0"; q.beginPath(); q.arc(a, 134, 16, 0, 7); q.fill(); q.fillStyle = ["#2f7d6b", "#c9a3d6", "#8c2f35"][i]; q.fillRect(a - 22, 152, 44, 90); } }) }), 0, 0, 0.09); }
  slab(s, 1.3, 0.14, 3, "#6b4226", -5.5, 1.2, 9); slab(s, 1.3, 0.14, 3, "#6b4226", -5.5, 0.4, 9); for (const z of [7.6, 10.4]) slab(s, 1.2, 1.3, 0.14, "#6b4226", -5.5, 0.65, z); for (let i = 0; i < 4; i++) box(s, 0.95, 0.4, 0.5, ["#a33", "#345", "#ddd", "#653"][i], -5.4, 0.68 + (i % 2) * 0.8, 8.1 + i * 0.6, 0.12);
  // тумбочка с телефоном и ваза
  slab(s, 1.5, 0.16, 2.2, "#6b4226", 5.4, 2.9, 3); for (const a of [-1, 1]) for (const b of [-0.9, 0.9]) slab(s, 0.16, 2.8, 0.16, "#5a361d", 5.4 + a * 0.6, 1.4, 3 + b); box(s, 0.9, 0.4, 0.8, "#9b2b2b", 5.3, 3.2, 3.4, 0.12); box(s, 0.34, 0.22, 1.15, "#7d1f1f", 5.3, 3.55, 3.4, 0.1); cyl(s, 0.25, 0.32, 0.9, "#d8d0c0", 5.4, 3.43, 2.3);
  // бра
  s.bulbs = []; for (const x of [-1]) { }
  const lampG = new THREE.Group(); lampG.position.set(3.6, 6.2, 0.45); s.add(lampG); cyl(lampG, 0.06, 0.06, 0.5, col("#c9952f", 0.3, 0.7), 0, -0.2, 0); s.shade = add(lampG, new THREE.CylinderGeometry(0.32, 0.55, 0.75, 24, 1, true), std({ color: "#ffd9a0", emissive: "#ff9d3c", emissiveIntensity: 1.6, side: 2 }), 0, 0.15, 0); s.shade.castShadow = false;
  s.door = makeDoor(s, 0, 0, 0.1); s.locks = new THREE.Group(); s.door.add(s.locks);
  // десять замков: засовы, навесные и цепочки
  const K = s.locks; s.bolts = [bolt(K, 2.75, 6.15, 0.2), bolt(K, 2.75, 5.1, 0.2), bolt(K, 2.75, 4.0, 0.2), bolt(K, 2.75, 1.4, 0.2)]; for (const y of [5.65, 4.55, 2.2, 0.75]) { box(K, 1.5, 0.2, 0.1, col("#6a7078", 0.4, 0.8), 2.75, y + 0.26, 0.2, 0.03); padlock(K, 2.6 + (y % 1) * 0.3, y - 0.12, 0.34, 0.95); } chain(K, 1.9, 3.62, 0.2); chain(K, 1.9, 2.75, 0.2);
  return s;
}
const starsG = (() => { seed = 900; const p = [], c = []; for (let i = 0; i < 900; i++) { const a = rnd() * PI * 2, e = Math.pow(rnd(), 0.8) * 1.35 + 0.06, R = 190; p.push(S(a) * C(e) * R, S(e) * R, C(a) * C(e) * R); const k = 0.35 + rnd() * 1.6; c.push(k, k, k * 1.1); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); return g; })();
function house(p, x, z, c, rc, lit, i) {
  const g = new THREE.Group(); g.position.set(x, 0, z); p.add(g); const w = 11, d = 9, h = 8.6; seed = 40 + i * 9;
  const sd = tex(512, 512, (q) => { for (let k = 0; k < 14; k++) { q.fillStyle = shade(c, 0.88 + rnd() * 0.16); q.fillRect(0, k * 36.6, 512, 37); q.fillStyle = "rgba(0,0,0,.4)"; q.fillRect(0, k * 36.6, 512, 4); q.fillStyle = "rgba(255,255,255,.09)"; q.fillRect(0, k * 36.6 + 4, 512, 3); } for (let k = 0; k < 900; k++) { q.fillStyle = `rgba(0,0,0,${rnd() * 0.08})`; q.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 20, 2); } }), sm = std({ map: sd, roughness: 0.9 });
  slab(g, w, h, d, sm, 0, h / 2 + 0.8, -d / 2); slab(g, w + 0.3, 0.8, d + 0.3, "#6f6a66", 0, 0.4, -d / 2); for (const s of [-1, 1]) slab(g, 0.4, h, 0.4, "#e5ddcc", s * w / 2, h / 2 + 0.8, 0.02);
  const tri = new THREE.Shape(); tri.moveTo(-w / 2, 0); tri.lineTo(w / 2, 0); tri.lineTo(0, 4.6); const tg = new THREE.ExtrudeGeometry(tri, { depth: d, bevelEnabled: false }); tg.translate(0, 0, -d); const uv = tg.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) / 8, uv.getY(k) / 8); add(g, tg, sm, 0, h + 0.8, 0);
  const rt = tex(512, 512, (q) => { q.fillStyle = shade(rc, 0.5); q.fillRect(0, 0, 512, 512); for (let a = 0; a < 12; a++) for (let b = -1; b < 9; b++) { q.fillStyle = shade(rc, 0.75 + rnd() * 0.4); q.fillRect(a * 43 + 2, b * 64 + (a % 2) * 32 + 2, 39, 60); } }), A = Math.atan2(4.6, w / 2), L = Math.hypot(4.6, w / 2) + 1; for (const s of [-1, 1]) slab(g, L, 0.35, d + 1.6, std({ map: rt }), s * (w / 4 + 0.3), h + 2.95, -d / 2).rotation.z = -s * A;
  const wt = (on, k) => std({ emissive: "#fff", emissiveIntensity: on ? 1.5 : 0.03, color: "#000", emissiveMap: tex(200, 240, (q) => { const e = q.createLinearGradient(0, 0, 0, 240); e.addColorStop(0, on ? "#ffb552" : "#2b3a58"); e.addColorStop(1, on ? "#c96a1c" : "#121a2c"); q.fillStyle = e; q.fillRect(0, 0, 200, 240); if (on) { q.fillStyle = "rgba(120,50,20,.75)"; q.beginPath(); q.moveTo(0, 0); q.lineTo(58, 0); q.quadraticCurveTo(40, 130, 14, 240); q.lineTo(0, 240); q.moveTo(200, 0); q.lineTo(142, 0); q.quadraticCurveTo(160, 130, 186, 240); q.lineTo(200, 240); q.fill(); if (k) { q.fillStyle = "#1a0d08"; q.beginPath(); q.arc(100, 150, 27, 0, 7); q.fill(); q.fillRect(62, 178, 76, 70); } } q.fillStyle = "#efe6d2"; q.fillRect(95, 0, 10, 240); q.fillRect(0, 115, 200, 10); }) });
  for (const [a, y, on] of [[-3.6, 3.9, lit & 1], [3.6, 3.9, lit & 2], [-2.9, 7.7, lit & 4], [2.9, 7.7, lit & 8]]) { slab(g, 2.5, 2.9, 0.2, "#e5ddcc", a, y, 0.05); const m = add(g, new THREE.PlaneGeometry(2, 2.4), wt(!!on, on & 5), a, y, 0.17); m.castShadow = false; slab(g, 2.8, 0.16, 0.5, "#e5ddcc", a, y - 1.5, 0.2); }
  frame(g, 0, 0.8, 0.1, "#e5ddcc"); const hole = add(g, new THREE.PlaneGeometry(3.5, 6.7), new THREE.MeshBasicMaterial({ map: tex(128, 256, (q) => { q.fillStyle = "#07060a"; q.fillRect(0, 0, 128, 256); const e = q.createLinearGradient(0, 256, 0, 120); e.addColorStop(0, "#2a211c"); e.addColorStop(1, "rgba(7,6,10,0)"); q.fillStyle = e; q.fillRect(0, 120, 128, 136); }) }), 0, 4.15, 0.02); hole.castShadow = false; g.door = makeDoor(g, 0, 0.8, 0.15, String(3 + i * 2)); const pl = wood("#7a6a58", 6); slab(g, 6, 0.8, 3.4, std({ map: pl }), 0, 0.4, 1.8); slab(g, 3.6, 0.4, 1, std({ map: pl }), 0, 0.2, 3.9); for (const s of [-1, 1]) slab(g, 0.28, 6.7, 0.28, "#e5ddcc", s * 2.8, 4.1, 3.2); slab(g, 6.6, 0.3, 4, std({ map: rt }), 0, 7.6, 1.7).rotation.x = 0.1;
  g.lampM = std({ color: "#ffe0ac", emissive: "#ffab4a", emissiveIntensity: 2.2 }); box(g, 0.34, 0.5, 0.34, g.lampM, 2.35, 5.7, 0.55, 0.08).castShadow = false; slab(g, 0.5, 0.08, 0.5, "#2b2622", 2.35, 6, 0.55); return g;
}
function street() {
  const s = new THREE.Group(); seed = 300; const gr = tex(512, 512, (g) => { g.fillStyle = "#3c6a38"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 9000; i++) { g.fillStyle = shade("#3c6a38", 0.6 + rnd() * 0.65); g.fillRect(rnd() * 512, rnd() * 512, 2, 7); } }, 14, 14), as = tex(512, 512, (g) => { g.fillStyle = "#4a4c52"; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 12000; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? 255 : 0},${rnd() > 0.5 ? 255 : 0},255,.05)`; g.fillRect(rnd() * 512, rnd() * 512, 3, 3); } }, 12, 3), pv = tex(512, 512, (g) => { for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) { g.fillStyle = shade("#8d8a86", 0.8 + rnd() * 0.25); g.fillRect(a * 128, b * 128, 128, 128); g.strokeStyle = "rgba(0,0,0,.45)"; g.lineWidth = 5; g.strokeRect(a * 128, b * 128, 128, 128); } }, 22, 1);
  slab(s, 160, 0.2, 60, std({ map: gr, roughness: 1 }), 0, -0.1, -10); slab(s, 160, 0.3, 4, std({ map: pv }), 0, 0, 10); slab(s, 160, 0.12, 9, std({ map: as, roughness: 0.75 }), 0, 0, 16.6); slab(s, 160, 0.3, 4, std({ map: pv }), 0, 0, 23); for (let i = 0; i < 20; i++) slab(s, 2.4, 0.03, 0.25, "#c9b458", -76 + i * 8, 0.07, 16.6);
  const HC = [["#5f7d8c", "#4a3130"], ["#a9805a", "#32404e"], ["#8b5a55", "#3d3a36"], ["#7d8b66", "#5a3428"], ["#8a7a96", "#2f3a4a"]]; s.hs = HC.map(([c, r], i) => house(s, (i - 2) * 16, 0, c, r, [5, 2, 9, 6, 1][i], i)); s.porch = s.hs[2];
  for (let i = -2; i <= 2; i++) { slab(s, 3, 0.05, 5, std({ map: pv }), i * 16, 0.03, 6.4); }
  for (let i = 0; i < 74; i++) { const x = -74 + i * 2; if (Math.abs(((x + 80) % 16) - 0) < 2.2 || Math.abs(((x + 80) % 16) - 16) < 2.2) continue; slab(s, 0.42, 1.5, 0.12, "#d8d0c0", x, 0.75, 7.7); slab(s, 2, 0.14, 0.08, "#c4bba9", x, 1.05, 7.62); }
  const leaf = [std({ color: "#2c5a34", roughness: 1 }), std({ color: "#356b3a", roughness: 1 })]; for (const [x, z, k] of [[-24.4, 4.6, 1], [-8, 5, 1.1], [8, 4.4, 0.95], [24, 5, 1.15], [-40, 5, 1], [40, 5, 1]]) { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(k); s.add(g); cyl(g, 0.35, 0.5, 5, "#4d3421", 0, 2.5, 0, 12); for (let i = 0; i < 9; i++) add(g, (geos.leaf ??= new THREE.IcosahedronGeometry(1.7, 1)), leaf[i % 2], S(i * 2.4) * 1.5, 5.4 + (i % 4) * 0.95, C(i * 2.4) * 1.4); }
  s.lamps = []; for (const x of [-20, 4, 28, -44]) { const g = new THREE.Group(); g.position.set(x, 0, 8.6); s.add(g); cyl(g, 0.3, 0.4, 0.8, "#22252c", 0, 0.4, 0); cyl(g, 0.11, 0.15, 9, "#22252c", 0, 4.6, 0); const a = cyl(g, 0.09, 0.09, 2.2, "#22252c", 0, 9.1, 1); a.rotation.x = PI / 2; cyl(g, 0.16, 0.62, 0.5, "#22252c", 0, 9, 2.1); const m = std({ color: "#ffe2b0", emissive: "#ffb65c", emissiveIntensity: 7 }); sph(g, 0.3, m, 0, 8.75, 2.1).castShadow = false; s.lamps.push(m); const cone = add(g, new THREE.ConeGeometry(4.2, 8.7, 32, 1, true), coneMat(), 0, 4.4, 2.1); cone.castShadow = cone.receiveShadow = false; (s.cones ??= []).push(cone); }
  const mail = new THREE.Group(); mail.position.set(3.4, 0, 8.3); s.add(mail); slab(mail, 0.2, 2, 0.2, "#4d3421", 0, 1, 0); box(mail, 0.8, 0.7, 1.2, "#8f2f2f", 0, 2.2, 0, 0.14);
  // порог: коврик
  slab(s, 2.6, 0.08, 1.3, std({ map: tex(512, 256, (g) => { cloth(g, 512, 256, "#6b4a2c", 4); g.strokeStyle = "#2d1c10"; g.lineWidth = 12; g.strokeRect(16, 16, 480, 224); g.fillStyle = "#2d1c10"; g.font = "900 78px Rubik"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("НЕ СТУЧИ", 256, 134); }), roughness: 1 }), 0, 0.84, 1.35);
  return s;
}
function coneMat() { return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0.22 }, c: { value: new THREE.Color("#ffb45e") } }, vertexShader: "varying vec2 u;varying vec3 n,v;void main(){u=uv;vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}", fragmentShader: "uniform float k;uniform vec3 c;varying vec2 u;varying vec3 n,v;void main(){float e=pow(abs(dot(n,v)),1.6);gl_FragColor=vec4(c,k*e*pow(u.y,1.5));}" }); }
function slippers(p, x, y, z, c, r) { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = r; p.add(g); const m = std({ map: tex(128, 128, (q) => cloth(q, 128, 128, c, 5)) }); for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * 0.38, 0, s * 0.1); a.rotation.y = -s * 0.14 + (s > 0 ? 0.25 : 0); g.add(a); box(a, 0.58, 0.14, 1.25, shade(c, 0.55), 0, 0.07, 0, 0.07); box(a, 0.48, 0.05, 0.95, "#cdb48e", 0, 0.14, -0.04, 0.02); const t = add(a, new THREE.SphereGeometry(0.33, 22, 12, 0, PI, 0, PI / 2), m, 0, 0.1, 0.02); t.scale.set(1, 0.98, 1.95); add(a, new THREE.TorusGeometry(0.3, 0.05, 10, 22, PI), "#efe6d6", 0, 0.1, 0.02); const hl = add(a, new THREE.TorusGeometry(0.27, 0.05, 10, 22, PI), "#efe6d6", 0, 0.16, -0.36); hl.rotation.x = -PI / 2; hl.scale.y = 0.9; } return g; }

/* ---------- кадры ---------- */
export default function night(proj, tl, shots) {
  const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" }); R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping;
  const sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, W / H, 0.1, 400); const env = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), 0.04).texture; sc.environment = env;
  const hall = hallway(), st = street(); sc.add(hall, st);
  const stars = new THREE.Points(starsG, new THREE.PointsMaterial({ size: 2.6, sizeAttenuation: false, vertexColors: true, fog: false })); sc.add(stars);
  const void_ = add(sc, new THREE.PlaneGeometry(14, 14), new THREE.MeshBasicMaterial({ color: "#000", fog: false }), 0, 5, -3); void_.castShadow = void_.receiveShadow = false;
  const ch = {}; for (const k in CAST) { ch[k] = new Char(CAST[k]); sc.add(ch[k].root); }
  const slip = slippers(st, 0.1, 0.88, 1.35, "#4a6fa5", 0.25);
  // свет: заполняющий, луна/утро, две тёплые лампы с тенями
  const hemi = new THREE.HemisphereLight("#6f86c4", "#1c1410", 0.4), sun = new THREE.DirectionalLight("#8fb0ff", 0.6), A = new THREE.SpotLight("#ffa552", 0, 60, 1.1, 0.7, 1.6), B = new THREE.SpotLight("#ffa552", 0, 60, 0.9, 0.8, 1.6), P1 = new THREE.PointLight("#ff9a45", 0, 26, 1.7), P2 = new THREE.PointLight("#ff9a45", 0, 26, 1.7);
  for (const [l, n] of [[sun, 2048], [A, 1536], [B, 1024]]) { l.castShadow = true; l.shadow.mapSize.set(n, n); l.shadow.radius = 5; l.shadow.bias = -0.0006; l.shadow.normalBias = 0.03; sc.add(l, l.target); } sc.add(hemi, P1, P2);
  Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -16, near: 1, far: 110 }); A.shadow.camera.near = B.shadow.camera.near = 0.3;
  // пылинки
  const dn = 160, dg = new THREE.BufferGeometry(), dp = new Float32Array(dn * 3); dg.setAttribute("position", new THREE.BufferAttribute(dp, 3)); const dust = new THREE.Points(dg, new THREE.PointsMaterial({ color: "#ffcf94", size: 0.06, map: tex(32, 32, (g) => { const e = g.createRadialGradient(16, 16, 0, 16, 16, 15); e.addColorStop(0, "#fff"); e.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = e; g.fillRect(0, 0, 32, 32); }), transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false })); sc.add(dust); dust.frustumCulled = false;
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }), comp = new EffectComposer(R, rt); comp.addPass(new RenderPass(sc, cam));
  const ao = new GTAOPass(sc, cam, W, H); ao.updateGtaoMaterial({ radius: 0.7, distanceExponent: 1.4, thickness: 1.2, scale: 1.25, samples: 8 }); ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 8 }); comp.addPass(ao); if (window.noAO) ao.enabled = false;
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.42, 0.75, 0.92); comp.addPass(bloom); comp.addPass(new OutputPass());
  const look = (t, k, a, b, ez = "inout") => { const e = ez === "lin" ? k : ez === "out" ? 1 - (1 - k) ** 3 : smooth(k), q = a.map((v, i) => lerp(v, (b || a)[i], e)); const n = 0.028; cam.position.set(q[0] + S(t * 1.7) * n, q[1] + S(t * 2.3 + 1) * n, q[2]); cam.up.set(S((q[7] || 0)), C(q[7] || 0), 0); cam.lookAt(q[3] + S(t * 1.3) * n, q[4], q[5]); cam.fov = q[6]; cam.updateProjectionMatrix(); };
  const spot = (l, p, to, c, i, ang = 1.0, pen = 0.7, dist = 60) => { l.position.set(...p); l.target.position.set(...to); l.color.set(c); l.intensity = i; l.angle = ang; l.penumbra = pen; l.distance = dist; };
  const pt = (l, p, c, i, d = 26) => { l.position.set(...p); l.color.set(c); l.intensity = i; l.distance = d; };
  const put = (n, x, y, z, ry, pose, face, t, k, talk = 0, bl = false) => { const c = ch[n]; c.root.visible = true; c.pose(pose, t, k); c.root.position.set(x, y + c.y * (c.L.scale || 1), z); c.root.rotation.y = ry; c.face(face, talk, bl); return c; };
  const mode = (m) => { // night | hall | dawn
    hall.visible = m === "hall"; st.visible = m !== "hall"; stars.visible = m === "night"; void_.visible = false; st.lamps.forEach((l) => (l.emissiveIntensity = m === "dawn" ? 0.15 : 7)); (st.cones || []).forEach((c) => (c.visible = m === "night")); st.hs.forEach((h) => (h.lampM.emissiveIntensity = m === "dawn" ? 0.1 : 2.2));
    if (m === "night") { sc.background = new THREE.Color("#050817"); sc.fog = new THREE.Fog("#0a1024", 26, 95); hemi.color.set("#5b74c0"); hemi.groundColor.set("#0d0c14"); hemi.intensity = 0.55; sc.environmentIntensity = 0.07; sun.color.set("#7f9dff"); sun.intensity = 0.7; sun.position.set(-22, 40, 30); sun.target.position.set(0, 0, 4); R.toneMappingExposure = 1.15; bloom.strength = 0.5; }
    if (m === "hall") { sc.background = new THREE.Color("#020205"); sc.fog = null; hemi.color.set("#7f86b8"); hemi.groundColor.set("#2a1a10"); hemi.intensity = 0.38; sc.environmentIntensity = 0.13; sun.intensity = 0; R.toneMappingExposure = 1.15; bloom.strength = 0.38; }
    if (m === "dawn") { sc.background = new THREE.Color("#b9c6d6"); sc.fog = new THREE.Fog("#b9c6d6", 12, 62); hemi.color.set("#c6d6ee"); hemi.groundColor.set("#5b554e"); hemi.intensity = 1.5; sc.environmentIntensity = 0.35; sun.color.set("#ffd9b8"); sun.intensity = 1.7; sun.position.set(26, 20, 34); sun.target.position.set(0, 0, 4); R.toneMappingExposure = 1.0; bloom.strength = 0.16; }
  };
  const SC = {
    street(t, k, s) { mode("night"); look(t, k, [-21, 2.6, 30, 0, 5.8, 0, 47, -0.04], [-10, 3.2, 24.5, 0.4, 5.6, 0, 44, 0], "lin"); st.porch.door.rotation.y = 0; spot(A, [4, 8.6, 10.7], [2, 0, 9], "#ffae5c", 260, 1.05, 0.8); spot(B, [-20, 8.6, 10.7], [-19, 0, 9], "#ffae5c", 240, 1.05, 0.8); pt(P1, [2.0, 5.6, 2.6], "#ff9d48", 34); pt(P2, [-14, 6.2, 1.6], "#ff9d48", 50); return { dust: [0, 5, 12, 10], v: 0.5 }; },
    porch(t, k, s) { mode("night"); look(t, k, [1.6, 3.2, 17, 0.3, 4.6, 0, 42, 0.05], [0.3, 3.9, 10.2, 0.2, 4.5, 0, 42, 0], "inout"); const f = 1 - 0.55 * (hash(Math.floor(t * 17)) > 0.72); st.porch.lampM.emissiveIntensity = 2.4 * f; spot(A, [2.3, 6.6, 2.6], [-0.4, 1.4, 0.6], "#ffa24c", 60 * f, 1.25, 0.9); pt(P1, [2.0, 5.2, 2.4], "#ff9d48", 15 * f); pt(P2, [0, 9, 14], "#5f7fe0", 60, 40); B.intensity = 0; return { dust: [0, 4, 4, 4], v: 0.7 }; },
    knock(t, k, s) {
      mode("hall"); let q = 0; const K = proj.lines[s.line].sfx.filter((x) => x.n === "knock"); for (const w of K) { const d = t - wordAt(tl, s.line, w.w) - w.dt; if (d > -0.02) q = Math.max(q, Math.exp(-Math.max(0, d) * 13)); } const j = q * S(t * 95);
      look(t, k, [1.2, 3.9, 11.2, -0.15, 4.2, 2, 44, -0.05], [0.9, 4.1, 10, -0.2, 4.35, 2, 41, -0.02]); cam.position.x += j * 0.07; cam.position.y += j * 0.05; hall.door.rotation.y = -0.028 * q; hall.door.position.z = 0.1 + 0.05 * q; hall.locks.visible = false;
      { const h = t > wordAt(tl, s.line, 2) + K[0].dt, kk = h ? (t - wordAt(tl, s.line, 2) - K[0].dt) / 1.4 : 0; put("hero", -0.45, 0, 2.9 + 0.8 * smooth(kk * 2), 0.26 - 0.1 * kk, h ? "back" : "idle", q > 0.3 ? "horror" : h ? "scared" : "uneasy", t, kk); }; hallLight(t, 1 - 0.35 * q); return { dust: [0, 4, 4, 5], v: 0.75, puff: q };
    },
    open(t, k, s) {
      mode("hall"); hall.locks.visible = false; const o = smooth(k * 1.15); hall.door.rotation.y = -1.55 * o; hall.door.position.z = 0.1; void_.visible = true; void_.position.z = -2.2; // створка уходит наружу, в черноту
      look(t, k, [1.5, 5.1, 9.6, 0, 3.9, 0, 45], [0.9, 4.9, 7.4, 0.05, 4.0, 0, 42], "lin"); put("man", 0.35, 0, 2.9, PI, "reach", "calm", t, k); hallLight(t, 1 - 0.5 * o); return { dust: [0, 4, 3, 4], v: 0.85 };
    },
    gone(t, k) { mode("dawn"); look(t, k, [1.6, 6.6, 27, 0, 3.5, 0, 40], [0.6, 6.0, 22.5, 0, 3.2, 0, 38], "lin"); st.porch.door.rotation.y = 1.45; dawn(); neigh(t); return { dust: [0, 3, 6, 6], v: 0.35 }; },
    slippers(t, k) { mode("dawn"); look(t, k, [-2.6, 4.5, 7.0, 0, 1.5, 0.9, 40, -0.05], [-1.7, 3.5, 5.6, 0.05, 1.05, 1.1, 38, 0], "lin"); st.porch.door.rotation.y = 1.45; dawn(); return { dust: [0, 2, 3, 2], few: 1, v: 0.45 }; },
    locks(t, k, s) { mode("hall"); hall.locks.visible = true; hall.door.rotation.y = 0; hall.door.position.z = 0.1; look(t, k, [2.6, 6.6, 4.4, 0.85, 6.0, 0.2, 42, 0.05], [2.0, 1.9, 4.3, 0.85, 2.2, 0.2, 42, 0], "inout"); hallLight(t, 1); boltsAt(t, s); spot(B, [3.4, 8.2, 5.4], [0.9, 3.4, 0.2], "#ffc58a", 95, 0.8, 0.9); return { dust: [1, 4, 2, 2], v: 0.55 }; },
    lockboy(t, k, s) { mode("hall"); hall.locks.visible = true; hall.door.rotation.y = 0; hall.door.position.z = 0.1; look(t, k, [5.3, 4.6, 6.4, -0.1, 4.2, 1.2, 47, -0.03], [4.7, 4.6, 5.7, 0, 4.4, 1.2, 43, 0.02], "lin"); boltsAt(t, s); put("hero", -0.75, 0, 1.95, 1.95 - 0.7 * smooth((k - 0.45) * 4), "lockup", k > 0.5 ? "gulp" : "determined", t, k); hallLight(t, 0.42); return { dust: [1, 4, 3, 3], v: 0.6 }; },
    sister(t, k, s) { mode("hall"); hall.locks.visible = false; hall.door.position.z = 0.1; hall.door.rotation.y = -0.05 * smooth(k * 1.3 - 0.2); void_.visible = true; void_.position.z = -2.2; look(t, k, [-1.3, 5.6, 15.4, 0.1, 3.9, 0, 40], [-0.5, 5.0, 11.4, 0.1, 3.8, 0, 38], "lin"); put("sis", 0.25, 0, 2.75, PI + 0.12, "reach", "calm", t, k); hallLight(t, 0.7); P2.intensity = 0; return { dust: [0, 4, 5, 5], v: 0.9 }; },
    face(t, k, s) { // свет из щели ползёт по лицу и гаснет
      mode("hall"); hall.locks.visible = false; const a = smooth(k * 2.6), off = smooth((k - 0.86) * 9); look(t, k, [0.5, 4.5, 6.2, 0, 4.5, 13, 36], [0.15, 4.6, 7.9, 0, 4.62, 13, 34], "out"); put("hero", 0, 0, 13, PI, "peek", "horror", t, k); hemi.intensity = 0.26 * (1 - off * 0.8); sc.environmentIntensity = 0.06; spot(A, [2.6, 5.6, 7.2], [lerp(3.4, 0, a), 4.7, 13], "#9fc0ff", 62 * (1 - off), lerp(0.05, 0.2, a), 0.5); B.intensity = 0; pt(P1, [-3.6, 5.2, 11.5], "#ff8a3a", 24 * (1 - off)); P2.intensity = 0; return { dust: [0, 4.7, 11.5, 2], v: 0.95, dark: off };
    },
  };
  const hallLight = (t, f) => { const n = 0.94 + 0.06 * S(t * 11) * S(t * 3.1); f *= n; hall.shade.material.emissiveIntensity = 1.7 * f; spot(A, [3.5, 6.7, 1.9], [-0.6, 2.2, 4.4], "#ffa656", 125 * f, 1.25, 0.85); pt(P1, [3.5, 6.2, 1.5], "#ff9a45", 38 * f); pt(P2, [-1, 8.4, 11], "#ffb070", 34 * f, 22); B.intensity = 0; };
  const dawn = () => { A.intensity = B.intensity = P1.intensity = P2.intensity = 0; };
  const neigh = (t) => { put("w1", -2.9, 0, 10.2, 2.75, "crowd", "sadf", t, 0); put("w2", 2.9, 0, 9.8, -2.2, "crowd", "uneasy", t + 1, 0); put("w3", 3.15, 0, 12.4, -2.9, "crowd", "scared", t + 2, 0); put("w4", -4.4, 0, 7.0, 1.9, "crowd", "uneasy", t + 3, 0); };
  const boltsAt = (t, s) => { const ws = tl.lines[s.line].words, T = [1, 4, 6, 7].map((i) => ws[Math.min(i, ws.length - 1)].s); hall.bolts.forEach((b, i) => { b.r.position.x = -0.32 + 0.42 * smooth((t - T[i]) * 11); }); };
  const cv = R.domElement, vig = document.createElement("canvas"); vig.width = 270; vig.height = 480; const vg = vig.getContext("2d"), vr = vg.createRadialGradient(135, 225, 90, 135, 240, 300); vr.addColorStop(0, "rgba(0,0,0,0)"); vr.addColorStop(1, "rgba(3,2,8,.95)"); vg.fillStyle = vr; vg.fillRect(0, 0, 270, 480);
  return (g, t, s) => {
    const k = clamp((t - s.s) / (s.e - s.s)); for (const c in ch) ch[c].root.visible = false; hall.locks.visible = true; hall.door.rotation.y = 0; slip.visible = s.scene === "slippers" || s.scene === "gone";
    const o = SC[s.scene](t, k, s), d = o.dust; for (let i = 0; i < dn; i++) { dp[i * 3] = d[0] + (hash(i) - 0.5) * 2 * d[3] + S(t * 0.6 + i) * 0.25; dp[i * 3 + 1] = d[1] + (hash(i + 500) - 0.5) * 2 * d[3] * 0.8 - ((t * 0.12 + hash(i + 7)) % 1) * 0.6; dp[i * 3 + 2] = d[2] + (hash(i + 900) - 0.5) * 2 * d[3]; } dg.attributes.position.needsUpdate = true; dust.material.opacity = o.few ? 0.08 : 0.35 + 0.4 * (o.puff || 0);
    comp.render(); g.drawImage(cv, 0, 0, W, H); g.globalAlpha = o.v; g.drawImage(vig, 0, 0, W, H); g.globalAlpha = 1;
    if (o.dark) { g.fillStyle = `rgba(0,0,0,${o.dark * 0.96})`; g.fillRect(0, 0, W, H); }
  };
}
