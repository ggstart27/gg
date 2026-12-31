// Шаблон «В этом городе»: гладкий пластик, улица с домами и машинами, мягкие тени, день/закат/ночь.
// Все модели, лица и текстуры построены кодом, чужих ассетов нет.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { clamp, smooth, lerp, hash, voiced, wordAt } from "./common.js";
const V = (x, y, z) => new THREE.Vector3(x, y, z), S = Math.sin, PI = Math.PI;
const mats = {}, geos = {};
const pl = (c, r = 0.42) => (mats[c + r] ??= new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0 }));
const rb = (w, h, d, r = 0.1) => (geos[[w, h, d, r]] ??= new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.01, h / 2.01, d / 2.01)));
function add(p, g, m, x = 0, y = 0, z = 0) { const o = new THREE.Mesh(g, typeof m === "string" ? pl(m) : m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; }
const box = (p, w, h, d, m, x, y, z, r) => add(p, rb(w, h, d, r), m, x, y, z);
const cyl = (p, r1, r2, h, m, x, y, z, n = 20) => add(p, (geos["c" + [r1, r2, h, n]] ??= new THREE.CylinderGeometry(r1, r2, h, n)), m, x, y, z);
const sph = (p, r, m, x, y, z) => add(p, (geos["s" + r] ??= new THREE.SphereGeometry(r, 24, 16)), m, x, y, z);
function tex(w, h, fn, srgb = true) { const c = document.createElement("canvas"); c.width = w; c.height = h; fn(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const label = (txt, bg, fg, w = 768, h = 160) => tex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); let f = h * 0.72; g.font = `900 ${f}px Rubik`; const m = g.measureText(txt).width; if (m > w * 0.9) f *= w * 0.9 / m; g.font = `900 ${f}px Rubik`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = fg; g.fillText(txt, w / 2, h * 0.54); });

/* ---------- лица ---------- */
const FC = {
  smile: {}, happy: { m: "open" }, grin: { m: "grin", br: -6 }, shout: { eye: "x", m: "shout", br: 14 }, neutral: { m: "flat" }, bored: { m: "flat", eye: "half" },
  sad: { m: "frown", br: -13, sl: -1 }, cry: { m: "frown", br: -13, sl: -1, tear: 1 }, scared: { eye: "big", m: "o", br: -15, sl: -1 }, shocked: { eye: "big", m: "o", br: -20 },
  angry: { m: "frown", br: 9, sl: 1 }, yell: { m: "shout", br: 9, sl: 1 }, smug: { m: "smirk", eye: "half" }, sigh: { eye: "shut", m: "o2" }, love: { eye: "shine", m: "open", br: -9 }, worn: { eye: "half", m: "o2", br: -11, sl: -1 }, zip: { eye: "big", m: "zip", br: -11, sl: -1 },
};
const faces = {};
const faceTex = (e, talk, blink, L) => (faces[[e, talk, blink, L.mus || "", L.lash || ""]] ??= tex(512, 512, (g) => {
  const p = FC[e] || FC.smile, I = "#17120f"; g.lineCap = g.lineJoin = "round"; g.fillStyle = g.strokeStyle = I;
  for (const s of [-1, 1]) {
    const x = 256 + s * 92, y = 212, ey = blink ? "shut" : p.eye;
    if (ey === "x") { g.lineWidth = 20; g.beginPath(); g.moveTo(x + s * 36, y - 30); g.lineTo(x - s * 28, y); g.lineTo(x + s * 36, y + 30); g.stroke(); }
    else if (ey === "shut") { g.lineWidth = 15; g.beginPath(); g.moveTo(x - 30, y); g.quadraticCurveTo(x, y + 20, x + 30, y); g.stroke(); }
    else {
      const k = ey === "big" ? 1.28 : ey === "shine" ? 1.4 : 1; g.beginPath(); g.ellipse(x, y, 25 * k, 34 * k, 0, 0, 7); g.fill();
      g.fillStyle = "#fff"; g.beginPath(); g.arc(x - 8 * k, y - 13 * k, 9 * k, 0, 7); g.fill(); if (ey === "shine") { g.beginPath(); g.arc(x + 11, y + 16, 7, 0, 7); g.fill(); } g.fillStyle = I;
      if (ey === "half") { g.clearRect(x - 40, y - 44, 80, 36); g.fillRect(x - 32, y - 12, 64, 11); }
      if (L.lash) { g.lineWidth = 9; for (const q of [0, 1]) { g.beginPath(); g.moveTo(x + s * (18 + q * 8), y - 24 + q * 14); g.lineTo(x + s * (38 + q * 8), y - 38 + q * 16); g.stroke(); } }
    }
    if (p.br !== undefined) { const b = 142 + Math.min(0, p.br) * 1.1, d = (p.sl || 0) * 20; g.lineWidth = 17; g.beginPath(); g.moveTo(x - s * 38, b + d); g.lineTo(x + s * 36, b - d); g.stroke(); }
    if (p.tear) { g.fillStyle = "#59b9ff"; g.beginPath(); g.ellipse(x + s * 14, y + 74, 15, 26, 0, 0, 7); g.fill(); g.fillStyle = I; }
  }
  const y = 338, m = talk ? "talk" : p.m || "smile"; g.lineWidth = 14; g.beginPath();
  const mouth = (w, h, up) => { g.beginPath(); g.moveTo(256 - w, y - up); g.quadraticCurveTo(256, y - up - 8, 256 + w, y - up); g.bezierCurveTo(256 + w, y + h, 256 - w, y + h, 256 - w, y - up); g.fill(); g.save(); g.clip(); g.fillStyle = "#e8566a"; g.beginPath(); g.ellipse(256, y + h * 0.78, w * 0.62, h * 0.34, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.fillRect(256 - w, y - up - 12, w * 2, Math.max(16, h * 0.22)); g.restore(); };
  if (m === "smile") { g.moveTo(186, y - 14); g.quadraticCurveTo(256, y + 46, 326, y - 14); g.stroke(); }
  if (m === "flat") { g.moveTo(214, y + 4); g.lineTo(298, y + 4); g.stroke(); }
  if (m === "frown") { g.moveTo(204, y + 24); g.quadraticCurveTo(256, y - 24, 308, y + 24); g.stroke(); }
  if (m === "smirk") { g.moveTo(206, y + 8); g.quadraticCurveTo(278, y + 26, 316, y - 18); g.stroke(); }
  if (m === "o") { g.ellipse(256, y + 10, 30, 40, 0, 0, 7); g.fill(); } if (m === "o2") { g.ellipse(256, y + 8, 17, 14, 0, 0, 7); g.fill(); }
  if (m === "zip") { g.moveTo(190, y + 4); g.lineTo(322, y + 4); g.stroke(); g.lineWidth = 9; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(202 + i * 22, y - 12); g.lineTo(202 + i * 22, y + 20); g.stroke(); } }
  if (m === "open") mouth(66, 78, 22); if (m === "grin") mouth(80, 52, 20); if (m === "shout") mouth(84, 118, 34); if (m === "talk") mouth(48, 14 + 62 * talk, 8);
  if (L.mus) { g.fillStyle = L.mus; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(256, 280); g.quadraticCurveTo(256 + s * 66, 258, 256 + s * 104, 304); g.quadraticCurveTo(256 + s * 50, 318, 256, 302); g.fill(); } }
}));

/* ---------- герой из 6 блоков ---------- */
const POSE = {
  idle: (t) => ({ al: [0, 0, -0.06 - S(t * 2.2) * 0.03], ar: [0, 0, 0.06 + S(t * 2.2) * 0.03], h: [0, S(t * 0.9) * 0.08, 0], y: S(t * 2.2) * 0.025 }),
  walk: (t) => { const a = S(t * 8.5) * 0.62; return { ll: [a, 0, 0], lr: [-a, 0, 0], al: [-a, 0, -0.05], ar: [a, 0, 0.05], y: Math.abs(S(t * 8.5)) * 0.14 }; },
  run: (t) => { const a = S(t * 17) * 1.05; return { ll: [a, 0, 0], lr: [-a, 0, 0], al: [-a * 1.2, 0, -0.1], ar: [a * 1.2, 0, 0.1], b: [0.18, 0, 0], y: Math.abs(S(t * 17)) * 0.35 }; },
  flee: (t) => { const a = S(t * 19) * 1.1; return { ll: [a, 0, 0], lr: [-a, 0, 0], al: [-0.3, 0, -2.7 + S(t * 23) * 0.35], ar: [-0.3, 0, 2.7 + S(t * 21) * 0.35], b: [0.12, 0, 0], y: Math.abs(S(t * 19)) * 0.4 }; },
  hi: (t) => ({ ar: [-0.1, 0, 2.72 + S(t * 17) * 0.36], al: [0.2, 0, -0.35], h: [-0.08, 0, 0.1 + S(t * 8) * 0.05], b: [0, 0, -0.05], y: Math.abs(S(t * 8.5)) * 0.32 }),
  hi2: (t) => ({ ar: [-0.1, 0, 2.6 + S(t * 19) * 0.4], al: [-0.1, 0, -2.6 + S(t * 19) * 0.4], h: [-0.14, 0, S(t * 9) * 0.08], y: Math.abs(S(t * 9.5)) * 0.6 }),
  lean: (t) => ({ ar: [-1.5, 0, 0.35 + S(t * 16) * 0.35], al: [0.5, 0, -0.25], b: [0.25, 0, 0], h: [-0.15, S(t * 3) * 0.1, 0] }),
  shout: (t) => ({ ar: [0, 0, 2.5], al: [0, 0, -2.5], b: [-0.16, 0, 0], h: [-0.2, 0, S(t * 45) * 0.025], ll: [0, 0, -0.16], lr: [0, 0, 0.16] }),
  throwing: (t, k) => ({ ar: [k < 0.35 ? lerp(0, -3.3, k / 0.35) : lerp(-3.3, -0.7, clamp((k - 0.35) / 0.15)), 0, 0.1], al: [0.3, 0, -0.2], b: [k < 0.35 ? -0.1 : 0.16, 0, 0] }),
  give: (t) => ({ ar: [-1.62, 0, -0.1], al: [0.15, 0, -0.1], b: [0.1, 0, 0] }),
  point: (t) => ({ ar: [-1.55 + S(t * 22) * 0.12, 0, 0.05], al: [0.4, 0, -0.75], b: [0.12, 0, 0], h: [0.02, 0, S(t * 20) * 0.03] }),
  hips: (t) => ({ al: [0.45, 0, -0.72], ar: [0.45, 0, 0.72], h: [-0.05, S(t * 1.5) * 0.12, 0] }),
  sad: (t) => ({ h: [0.34, S(t) * 0.05, 0], al: [-0.12, 0, -0.03], ar: [-0.12, 0, 0.03], b: [0.07, 0, 0] }),
  hold: (t) => ({ al: [-0.9, 0, 0.35], ar: [-0.9, 0, -0.35], h: [0.05, S(t * 1.3) * 0.12, 0] }),
  hush: (t) => ({ ar: [-1.72, 0, -0.5], al: [-1.72, 0, 0.5], h: [0, S(t * 30) * 0.04, 0] }),
  cower: (t) => ({ ar: [-2.7, 0, -0.35], al: [-2.7, 0, 0.35], ll: [-0.5, 0, 0], lr: [0.45, 0, 0], y: -0.25, b: [0.25, 0, 0], h: [-0.55, S(t * 38) * 0.05, 0] }),
  brave: (t) => ({ al: [0.1, 0, -0.32], ar: [0.1, 0, 0.32], h: [-0.32, 0, 0], ll: [0, 0, -0.13], lr: [0, 0, 0.13] }),
  sit: () => ({ ll: [-1.5, 0, -0.08], lr: [-1.5, 0, 0.08], y: -1.35, al: [-0.45, 0, 0.1], ar: [-0.45, 0, -0.1], h: [0.28, 0, 0] }),
  stomp: (t) => ({ lr: [-1.25 + S(t * 2) * 0.05, 0, 0.05], ll: [0.05, 0, 0], al: [0.3, 0, -0.55], ar: [-0.3, 0, 0.55], h: [0.35, 0, 0] }),
  bow: (t) => ({ b: [0.62, 0, 0], h: [0.25, S(t * 1.4) * 0.05, 0], al: [-0.7, 0, -0.1], ar: [-0.7, 0, 0.1] }),
  gwave: (t) => ({ b: [0.3, 0, 0], h: [0.2, 0, 0.08], ar: [-0.3, 0, 2.5 + S(t * 6) * 0.3], al: [0, 0, -0.1] }),
};
const J = ["al", "ar", "ll", "lr", "h", "b"];
const handG = (() => { const s = new THREE.Shape(), a0 = -PI / 2 + 0.62, a1 = PI * 1.5 - 0.62; s.absarc(0, 0, 0.4, a0, a1, false); s.absarc(0, 0, 0.2, a1, a0, true); s.closePath(); const g = new THREE.ExtrudeGeometry(s, { depth: 0.5, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.06, bevelSegments: 3, curveSegments: 18 }); g.translate(0, 0, -0.25); return g; })();
class Char {
  constructor(L) {
    this.L = L; const r = (this.root = new THREE.Group()), b = (this.bg = new THREE.Group()); b.position.y = 2; r.add(b);
    const J0 = (p, x, y) => { const g = new THREE.Group(); g.position.set(x, y, 0); p.add(g); return g; };
    this.ll = J0(r, -0.51, 2); this.lr = J0(r, 0.51, 2);
    for (const l of [this.ll, this.lr]) { box(l, 0.98, 1.62, 0.98, L.pants, 0, -0.78, 0, 0.09); if (L.shorts) box(l, 0.95, 0.9, 0.95, L.skin, 0, -1.15, 0, 0.09); box(l, 1.02, 0.42, 1.3, L.shoes || "#f4f4f4", 0, -1.79, 0.13, 0.15); box(l, 1.04, 0.12, 1.34, L.sole || "#cfd3d8", 0, -1.95, 0.13, 0.05); }
    box(b, 2, 2, 1, L.shirt, 0, 1, 0, 0.12);
    this.al = J0(b, -1.5, 1.78); this.ar = J0(b, 1.5, 1.78);
    for (const a of [this.al, this.ar]) { box(a, 0.98, L.short ? 0.9 : 1.72, 0.98, L.shirt, 0, L.short ? -0.24 : -0.64, 0, 0.12); if (L.short) box(a, 0.92, 1.2, 0.92, L.skin, 0, -0.9, 0, 0.12); else box(a, 1.02, 0.2, 1.02, L.cuff || L.shirt, 0, -1.44, 0, 0.08); const h = add(a, handG, L.glove || L.skin, 0, -1.86, 0); }
    const h = (this.h = J0(b, 0, 2)); cyl(h, 0.42, 0.42, 0.2, L.skin, 0, 0.04, 0);
    box(h, 1.32, 1.24, 1.24, L.skin, 0, 0.7, 0, 0.24);
    this.fm = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }); this.fm.toneMapped = false;
    const f = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2), this.fm); f.position.set(0, 0.69, 0.632); h.add(f);
    // одежда и детали, по которым читается роль
    if (L.hood) { const t = add(b, new THREE.TorusGeometry(0.62, 0.2, 10, 24), L.hood, 0, 1.98, -0.06); t.rotation.x = PI / 2 + 0.12; t.scale.set(1.12, 0.92, 1); box(b, 1.1, 0.55, 0.12, L.hood, 0, 0.5, 0.5, 0.05); for (const s of [-1, 1]) { cyl(b, 0.045, 0.045, 0.62, "#ffffff", s * 0.24, 1.5, 0.54); sph(b, 0.08, "#ffffff", s * 0.24, 1.18, 0.55); } }
    if (L.logo) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.95), new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.5, map: tex(256, 256, (g) => { g.font = "900 230px Rubik"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#fff"; g.fillText(L.logo, 128, 142); }) })); m.position.set(0, 1.1, 0.512); b.add(m); }
    if (L.apron) { box(b, 1.5, 1.75, 0.08, L.apron, 0, 0.75, 0.51, 0.03); box(b, 2.06, 0.18, 1.06, L.apron, 0, 0.62, 0, 0.05); }
    if (L.suit) { box(b, 0.8, 1.55, 0.05, "#ffffff", 0, 1.2, 0.5, 0.02); for (const s of [-1, 1]) { const q = box(b, 0.42, 1.6, 0.09, L.shirt, s * 0.42, 1.2, 0.52, 0.03); q.rotation.z = s * 0.2; } box(b, 0.95, 0.35, 0.09, "#c22535", 0, 0.42, 0.52, 0.04); for (const s of [-1, 1]) { const q = box(b, 0.28, 0.24, 0.12, "#c22535", s * 0.16, 1.82, 0.56, 0.05); q.rotation.z = s * 0.25; } const ch = add(b, new THREE.TorusGeometry(0.72, 0.075, 8, 28, PI), pl("#ffc93a", 0.25), 0, 1.72, 0.58); ch.rotation.z = PI; cyl(b, 0.27, 0.27, 0.09, pl("#ffc93a", 0.25), 0, 0.98, 0.62).rotation.x = PI / 2; }
    if (L.belt) { box(b, 2.05, 0.22, 1.05, "#20232c", 0, 0.12, 0, 0.05); box(b, 0.4, 0.3, 0.1, "#ffc93a", 0, 0.12, 0.53, 0.03); for (let i = 0; i < 3; i++) sph(b, 0.07, "#ffc93a", 0, 0.6 + i * 0.42, 0.51); }
    if (L.bag) { const q = box(b, 0.26, 2.75, 1.1, L.bag, 0, 1, 0, 0.05); q.rotation.z = 0.72; box(b, 0.55, 1.1, 1.25, L.bag, -1.12, -0.1, 0.1, 0.12); box(b, 0.62, 0.55, 1.3, "#7a4a22", -1.13, 0.16, 0.1, 0.1); }
    if (L.pack) { box(b, 1.45, 1.6, 0.65, L.pack, 0, 1.05, -0.8, 0.22); box(b, 1.05, 0.7, 0.3, L.pack, 0, 0.72, -1.18, 0.12); for (const s of [-1, 1]) box(b, 0.24, 1.7, 1.08, L.pack, s * 0.72, 1.15, 0, 0.08); }
    const H = L.hair;
    if (H) {
      if (!L.chef && !L.police && !L.tophat) box(h, 1.42, 0.42, 1.36, H, 0, 1.28, -0.02, 0.18); box(h, 1.42, 1.0, 0.34, H, 0, 0.9, -0.55, 0.14); for (const s of [-1, 1]) box(h, 0.16, 0.5, 0.75, H, s * 0.68, 1.02, -0.18, 0.07);
      if (L.hs === "mess") [[-0.5, 1.5, 0.4, 0.5], [0, 1.58, 0.46, 0.2], [0.48, 1.5, 0.42, -0.4], [-0.3, 1.62, -0.1, 0.3], [0.3, 1.64, -0.12, -0.25], [0, 1.6, -0.42, 0.1], [-0.55, 1.42, -0.4, 0.6], [0.55, 1.42, -0.42, -0.6]].forEach(([x, y, z, a], i) => { const q = box(h, 0.52, 0.42, 0.52, H, x, y, z, 0.16); q.rotation.set(i % 2 ? 0.35 : -0.25, a, a); });
      if (L.hs === "long") { box(h, 1.5, 2.1, 0.42, H, 0, 0.35, -0.62, 0.18); for (const s of [-1, 1]) box(h, 0.24, 1.5, 0.6, H, s * 0.72, 0.55, -0.25, 0.1); const q = box(h, 1.36, 0.28, 0.22, H, 0, 1.2, 0.6, 0.1); q.rotation.z = 0.08; }
      if (L.hs === "bun") { sph(h, 0.48, H, 0, 1.75, -0.25); box(h, 1.36, 0.22, 0.2, H, 0, 1.24, 0.6, 0.09); }
      if (L.hs === "side") { const q = box(h, 1.4, 0.4, 0.42, H, 0.04, 1.38, 0.5, 0.17); q.rotation.z = -0.14; }
    }
    if (L.cap) { box(h, 1.5, 0.52, 1.44, L.cap, 0, 1.42, -0.02, 0.24); box(h, 1.25, 0.12, 0.75, L.cap, 0, 1.22, 0.9, 0.06); }
    if (L.police) { cyl(h, 0.92, 0.76, 0.36, L.police, 0, 1.5, 0, 28); cyl(h, 0.78, 0.78, 0.22, "#1a1d29", 0, 1.27, 0, 28); box(h, 1.15, 0.1, 0.55, "#1a1d29", 0, 1.2, 0.78, 0.05); box(h, 0.3, 0.3, 0.08, "#ffc93a", 0, 1.52, 0.86, 0.05); }
    if (L.chef) { cyl(h, 0.76, 0.72, 0.55, "#ffffff", 0, 1.55, 0, 28); for (let i = 0; i < 7; i++) sph(h, 0.46, "#ffffff", Math.cos(i * 0.9) * 0.5, 2.05, S(i * 0.9) * 0.5); sph(h, 0.6, "#ffffff", 0, 2.2, 0); }
    if (L.tophat) { cyl(h, 1.12, 1.12, 0.1, "#16161d", 0, 1.34, 0, 32); cyl(h, 0.76, 0.7, 1.15, "#16161d", 0, 1.9, 0, 32); cyl(h, 0.74, 0.73, 0.25, "#c22535", 0, 1.5, 0, 32); }
    if (L.beanie) { const q = add(h, new THREE.SphereGeometry(0.86, 28, 14, 0, PI * 2, 0, PI / 2), L.beanie, 0, 1.22, 0); q.scale.y = 0.85; const bd = add(h, new THREE.TorusGeometry(0.82, 0.15, 12, 32), L.beanie, 0, 1.22, 0); bd.rotation.x = PI / 2; sph(h, 0.2, "#ffffff", 0, 1.9, 0); }
    if (L.glasses) for (const s of [-1, 1]) add(h, new THREE.TorusGeometry(0.21, 0.035, 8, 24), "#33261d", s * 0.22, 0.79, 0.68);
    this.prev = null;
  }
  pose(name, t, k, from, bl = 1) {
    const get = (n) => (POSE[n] || POSE.idle)(t, k), A = get(name), B = bl < 1 && from && from !== name ? get(from) : null, m = smooth(bl);
    for (const j of J) { const o = j === "b" ? this.bg : this[j], a = A[j] || [0, 0, 0], b = B ? B[j] || [0, 0, 0] : a; o.rotation.set(lerp(b[0], a[0], m), lerp(b[1], a[1], m), lerp(b[2], a[2], m)); }
    this.y = B ? lerp(B.y || 0, A.y || 0, m) : A.y || 0;
  }
}

/* ---------- город ---------- */
function studTex(c, rep) {
  const col = new THREE.Color(c), sh = (k) => "#" + col.clone().multiplyScalar(k).getHexString();
  const map = tex(128, 128, (g) => { g.fillStyle = c; g.fillRect(0, 0, 128, 128); g.fillStyle = sh(0.72); g.beginPath(); g.arc(70, 71, 37, 0, 7); g.fill(); const q = g.createLinearGradient(30, 30, 98, 98); q.addColorStop(0, sh(1.32)); q.addColorStop(1, sh(0.98)); g.fillStyle = q; g.beginPath(); g.arc(64, 64, 36, 0, 7); g.fill(); g.strokeStyle = sh(1.5); g.lineWidth = 3; g.beginPath(); g.arc(64, 64, 34, 2.7, 5.2); g.stroke(); });
  map.wrapS = map.wrapT = THREE.RepeatWrapping; map.repeat.set(rep, rep); map.minFilter = THREE.LinearMipmapLinearFilter; return new THREE.MeshStandardMaterial({ map, roughness: 0.6 });
}
const lines = (c, n, vert) => { const col = new THREE.Color(c), d = "#" + col.clone().multiplyScalar(0.7).getHexString(), l = "#" + col.clone().multiplyScalar(1.12).getHexString(); return new THREE.MeshStandardMaterial({ roughness: 0.7, map: tex(256, 256, (g) => { g.fillStyle = c; g.fillRect(0, 0, 256, 256); for (let i = 0; i < n; i++) { const p = (i * 256) / n; g.fillStyle = d; vert ? g.fillRect(p, 0, 5, 256) : g.fillRect(0, p, 256, 6); g.fillStyle = l; vert ? g.fillRect(p + 5, 0, 3, 256) : g.fillRect(0, p + 6, 256, 4); } }) }); };
const wm = {}, WL = (c) => (wm["w" + c] ??= lines(c, 9)), RF = (c) => (wm["r" + c] ??= lines(c, 6));
const glass = new THREE.MeshStandardMaterial({ color: "#8fd6ff", roughness: 0.08, metalness: 0.1, emissive: "#ffc56a", emissiveIntensity: 0 }), bulb = new THREE.MeshStandardMaterial({ color: "#fff6d8", emissive: "#ffe2a0", emissiveIntensity: 0.2 });
const slab = (p, w, h, d, m, x, y, z) => add(p, (geos["b" + [w, h, d]] ??= new THREE.BoxGeometry(w, h, d)), m, x, y, z);
function win(p, x, y, z, w = 1.7, h = 1.9) { box(p, w + 0.4, h + 0.4, 0.22, "#ffffff", x, y, z, 0.06); slab(p, w, h, 0.1, glass, x, y, z + 0.1); slab(p, 0.12, h, 0.08, "#ffffff", x, y, z + 0.17); slab(p, w, 0.12, 0.08, "#ffffff", x, y, z + 0.17); box(p, w + 0.7, 0.18, 0.5, "#ffffff", x, y - h / 2 - 0.25, z + 0.12, 0.05); }
function house(sc, x, z, ry, c, rc, i) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; sc.add(g); const w = 9, d = 9, h = i % 3 === 1 ? 9.5 : 6.2;
  slab(g, w + 0.5, 0.7, d + 0.5, "#a9adb5", 0, 0.35, 0); slab(g, w, h, d, WL(c), 0, h / 2 + 0.6, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(g, 0.45, h, 0.45, "#ffffff", sx * w / 2, h / 2 + 0.6, sz * d / 2, 0.08);
  const tri = new THREE.Shape(); tri.moveTo(-w / 2, 0); tri.lineTo(w / 2, 0); tri.lineTo(0, 3.7); const tg = new THREE.ExtrudeGeometry(tri, { depth: d, bevelEnabled: false }); tg.translate(0, 0, -d / 2); add(g, tg, pl(c, 0.7), 0, h + 0.6, 0);
  const a = Math.atan2(3.7, w / 2), L = Math.hypot(3.7, w / 2) + 1.1; for (const s of [-1, 1]) { const r = slab(g, L, 0.5, d + 1.8, RF(rc), s * (w / 4 + 0.32), h + 2.4, 0); r.rotation.z = -s * a; }
  box(g, 1, 2.4, 1, "#b5583f", 2.4, h + 3.6, -1.8, 0.05); box(g, 1.3, 0.3, 1.3, "#8d4331", 2.4, h + 4.8, -1.8, 0.05);
  box(g, 2.1, 3.7, 0.25, "#ffffff", 0, 2.4, d / 2, 0.06); box(g, 1.7, 3.4, 0.25, rc, 0, 2.3, d / 2 + 0.1, 0.06); sph(g, 0.13, "#ffd24a", 0.6, 2.3, d / 2 + 0.3); box(g, 3, 0.4, 1.6, "#c9ccd2", 0, 0.2, d / 2 + 1, 0.05); box(g, 3, 0.25, 1.7, rc, 0, 4.7, d / 2 + 0.7, 0.06).rotation.x = 0.14;
  for (const s of [-1, 1]) { win(g, s * 2.9, 3, d / 2 + 0.05); if (h > 7) win(g, s * 2.4, 7.6, d / 2 + 0.05); box(g, 1.9, 0.5, 0.6, "#8a5631", s * 2.9, 1.65, d / 2 + 0.4, 0.06); for (let q = 0; q < 4; q++) sph(g, 0.24, ["#ff5d73", "#ffd33d", "#ffffff"][(q + i) % 3], s * 2.9 - 0.65 + q * 0.43, 2.0, d / 2 + 0.45); box(g, 2.2, 1.5, 1.5, "#2f9e3f", s * 3.3, 0.75, d / 2 + 1.5, 0.35); }
  if (h > 7) win(g, 0, 7.6, d / 2 + 0.05);
}
function tree(p, x, z, s, i) { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); g.rotation.y = i; p.add(g); box(g, 0.95, 4.4, 0.95, "#8a5631", 0, 2.2, 0, 0.12); const G = ["#2fae3e", "#38bb46", "#279a37"]; box(g, 4.4, 2.5, 4.4, G[i % 3], 0, 5.2, 0, 0.35); box(g, 3.5, 1.9, 3.5, G[(i + 1) % 3], 0.2, 7, 0.1, 0.35); box(g, 2.1, 1.5, 2.1, G[i % 3], 0, 8.4, 0, 0.3); box(g, 1.7, 1.5, 1.7, G[(i + 1) % 3], 2, 4.6, 1, 0.3); }
function lamp(p, x, z, s) { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.x = s; p.add(g); cyl(g, 0.32, 0.42, 0.8, "#3d4350", 0, 0.4, 0); cyl(g, 0.14, 0.18, 9, "#3d4350", 0, 4.6, 0); const a = cyl(g, 0.12, 0.12, 2.4, "#3d4350", 1.05, 9.25, 0); a.rotation.z = -1.35; box(g, 1.5, 0.35, 0.8, "#3d4350", 2.4, 9.45, 0, 0.12); box(g, 1.15, 0.14, 0.6, bulb, 2.4, 9.24, 0, 0.05); }
function car(sc, c) {
  const g = new THREE.Group(); sc.add(g); g.ws = []; box(g, 3.6, 1.15, 7.4, c, 0, 1.25, 0, 0.32); box(g, 3.2, 1.35, 3.9, c, 0, 2.35, -0.3, 0.38); slab(g, 2.75, 0.95, 0.1, glass, 0, 2.42, 1.66); slab(g, 2.75, 0.95, 0.1, glass, 0, 2.42, -2.26); for (const s of [-1, 1]) { slab(g, 0.1, 0.9, 3.1, glass, s * 1.6, 2.42, -0.3); slab(g, 0.12, 0.92, 0.2, c, s * 1.62, 2.42, -0.3); box(g, 0.75, 0.42, 0.14, "#fff6cf", s * 1.2, 1.42, 3.68, 0.06); box(g, 0.7, 0.34, 0.14, "#e23b3b", s * 1.25, 1.42, -3.68, 0.06); for (const z of [-2.2, 2.2]) { const w = cyl(g, 0.72, 0.72, 0.6, pl("#23252b", 0.8), s * 1.6, 0.72, z, 24); w.rotation.z = PI / 2; const q = cyl(g, 0.36, 0.36, 0.64, "#d9dde3", s * 1.61, 0.72, z, 12); q.rotation.z = PI / 2; } }
  box(g, 3.7, 0.35, 0.4, "#dfe3e8", 0, 0.85, 3.65, 0.1); box(g, 3.7, 0.35, 0.4, "#dfe3e8", 0, 0.85, -3.65, 0.1); box(g, 1.5, 0.4, 0.1, "#33363e", 0, 1.35, 3.7, 0.04); return g;
}
function shop(sc, x, z, ry, c, name, sc2, goods) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; sc.add(g); slab(g, 12, 8.4, 9, WL(c), 0, 4.2, 0); box(g, 12.8, 0.8, 9.8, "#ffffff", 0, 8.6, 0, 0.12); box(g, 11.4, 0.7, 8.4, sc2, 0, 9.2, 0, 0.1);
  const m = new THREE.MeshStandardMaterial({ map: label(name, sc2, "#ffffff"), roughness: 0.5 }); box(g, 9.2, 1.95, 0.3, "#ffffff", 0, 7, 4.6, 0.1); slab(g, 8.8, 1.6, 0.1, m, 0, 7, 4.78);
  for (let i = 0; i < 10; i++) { const q = box(g, 1.2, 0.18, 2.6, i % 2 ? "#ffffff" : sc2, -5.4 + i * 1.2, 5.15, 5.7, 0.04); q.rotation.x = 0.36; const e = cyl(g, 0.6, 0.6, 0.16, i % 2 ? "#ffffff" : sc2, -5.4 + i * 1.2, 4.7, 6.92, 16); e.rotation.x = PI / 2; }
  box(g, 4.7, 3.2, 0.25, "#ffffff", -3, 2.8, 4.5, 0.06); slab(g, 4.3, 2.8, 0.12, glass, -3, 2.8, 4.62); box(g, 4.9, 0.7, 1.3, "#8a5631", -3, 0.95, 4.9, 0.06); box(g, 2.3, 4, 0.25, "#ffffff", 2.4, 2.1, 4.5, 0.06); box(g, 1.9, 3.7, 0.25, sc2, 2.4, 2, 4.62, 0.06); slab(g, 1.3, 1.7, 0.1, glass, 2.4, 2.8, 4.8);
  for (let i = 0; i < 7; i++) goods(g, -4.9 + i * 0.63, 1.55, 5);
}
function hall(sc) {
  const g = new THREE.Group(); g.position.set(0, 0, -58); sc.add(g); const br = wm.brick ??= lines("#b9553d", 14); slab(g, 28, 11, 11, br, 0, 5.5, 0); for (let i = 0; i < 4; i++) slab(g, 17 - i * 0.8, 0.45, 5 - i * 1.1, "#e6e3dc", 0, 0.22 + i * 0.45, 7.6 - i * 0.55); slab(g, 29, 0.9, 12, "#f4f1ea", 0, 11.3, 0);
  for (const x of [-6, -3, 3, 6]) { cyl(g, 0.6, 0.68, 8, "#f8f5ee", x, 5.6, 7); box(g, 1.7, 0.5, 1.7, "#f8f5ee", x, 9.6, 7, 0.08); box(g, 1.7, 0.4, 1.7, "#f8f5ee", x, 1.9, 7, 0.08); } slab(g, 16, 1.6, 3.4, "#f4f1ea", 0, 10.6, 6.6);
  const m = new THREE.MeshStandardMaterial({ map: label("МЭРИЯ", "#f4f1ea", "#2c3350", 768, 128), roughness: 0.6 }); slab(g, 8.4, 1.4, 0.1, m, 0, 10.6, 8.36);
  const tri = new THREE.Shape(); tri.moveTo(-8.5, 0); tri.lineTo(8.5, 0); tri.lineTo(0, 4); const tg = new THREE.ExtrudeGeometry(tri, { depth: 3.4, bevelEnabled: false }); add(g, tg, "#f4f1ea", 0, 11.4, 4.9);
  slab(g, 5.4, 6, 5.4, br, 0, 15.5, 0); box(g, 6.2, 0.6, 6.2, "#f4f1ea", 0, 18.6, 0, 0.1); const r = cyl(g, 0.1, 4.2, 4, "#33507d", 0, 20.9, 0, 4); r.rotation.y = PI / 4;
  const clock = new THREE.MeshStandardMaterial({ map: tex(256, 256, (q) => { q.fillStyle = "#fffdf4"; q.fillRect(0, 0, 256, 256); q.translate(128, 128); q.strokeStyle = "#2a2d38"; q.lineCap = "round"; q.lineWidth = 12; for (let i = 0; i < 12; i++) { q.beginPath(); q.moveTo(0, -112); q.lineTo(0, -94); q.stroke(); q.rotate(PI / 6); } q.beginPath(); q.moveTo(0, 0); q.lineTo(0, -80); q.moveTo(0, 0); q.lineTo(46, 26); q.stroke(); }), roughness: 0.5 }); const cg = new THREE.CylinderGeometry(1.9, 1.9, 0.2, 32); cg.rotateX(PI / 2); add(g, cg, "#2a2d38", 0, 15.9, 2.75); const cf = new THREE.Mesh(new THREE.CircleGeometry(1.7, 32), clock); cf.position.set(0, 15.9, 2.87); g.add(cf);
  box(g, 3.6, 5.2, 0.3, "#6d4326", 0, 4.4, 5.6, 0.08); for (const x of [-11.5, -8.8, 8.8, 11.5]) for (const y of [3.4, 8]) win(g, x, y, 5.55);
}
function merge(root) { // весь неподвижный город склеиваем по материалам: в десятки раз меньше вызовов отрисовки
  root.updateMatrixWorld(true); const by = new Map(); root.traverse((o) => { if (!o.isMesh) return; let g = o.geometry.clone().applyMatrix4(o.matrixWorld); if (o.matrixWorld.determinant() < 0) { const q = g.index ? g.toNonIndexed() : g, a = q.attributes; for (const n in a) { const s = a[n].itemSize, r = a[n].array; for (let i = 0; i < a[n].count; i += 3) for (let k = 0; k < s; k++) { const u = (i + 1) * s + k, v = (i + 2) * s + k, z = r[u]; r[u] = r[v]; r[v] = z; } } g = q; } if (g.index) g = g.toNonIndexed(); g.clearGroups(); if (!by.has(o.material)) by.set(o.material, []); by.get(o.material).push(g); });
  const out = new THREE.Group(); for (const [m, l] of by) { const o = new THREE.Mesh(mergeGeometries(l), m); o.castShadow = o.receiveShadow = true; out.add(o); } return out;
}
const HC = [["#ffd257", "#b4433a"], ["#e2574c", "#7a5548"], ["#7fb2f0", "#3b57a8"], ["#b58be8", "#5c4596"], ["#8fd694", "#2f7a55"], ["#ff9f68", "#8c4632"], ["#f3e9d4", "#3f6fb5"]];
function town(scene) {
  const g = new THREE.Group(), flat = (w, d, m, x, y, z) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); q.rotation.x = -PI / 2; q.position.set(x, y, z); q.receiveShadow = true; scene.add(q); };
  flat(320, 320, studTex("#41b84a", 260), 0, 0, 0); flat(12, 130, pl("#6a7079", 0.9), 0, 0.03, 31);
  const pav = tex(256, 256, (q) => { q.fillStyle = "#cfd2d6"; q.fillRect(0, 0, 256, 256); q.fillStyle = "#c2c6cb"; q.fillRect(0, 0, 128, 128); q.fillRect(128, 128, 128, 128); q.strokeStyle = "#aeb3ba"; q.lineWidth = 4; q.strokeRect(0, 0, 128, 128); q.strokeRect(128, 128, 128, 128); }); pav.wrapS = pav.wrapT = THREE.RepeatWrapping; const p2 = pav.clone(); pav.repeat.set(9, 5); p2.repeat.set(1, 26);
  flat(46, 25, new THREE.MeshStandardMaterial({ map: pav, roughness: 0.85 }), 0, 0.05, -40); for (const s of [-1, 1]) { slab(g, 4, 0.36, 122, new THREE.MeshStandardMaterial({ map: p2, roughness: 0.85 }), s * 8.2, 0.12, 33); slab(g, 0.35, 0.42, 122, "#eef0f2", s * 6.15, 0.15, 33); }
  for (let i = 0; i < 16; i++) slab(g, 0.35, 0.02, 3, "#ffffff", 0, 0.05, -22 + i * 7); for (let i = 0; i < 6; i++) slab(g, 1.05, 0.02, 4, "#ffffff", -4.9 + i * 1.96, 0.055, -24.5);
  for (let i = 0; i < 7; i++) for (const s of [-1, 1]) { const k = (i * 2 + (s > 0 ? 1 : 0)) % 7; house(g, s * 18.5, -2 + i * 14, s > 0 ? -PI / 2 : PI / 2, ...HC[k], i + (s > 0 ? 1 : 0)); tree(g, s * 12.4, 5 + i * 14, 0.8 + hash(i + s) * 0.25, i); if (i % 2 === 0) lamp(g, s * 7, 1 + i * 14, -s); }
  shop(g, -20, -26, 0.95, "#ffe0a8", "ПЕКАРНЯ", "#d9483b", (p, x, y, z) => { const q = add(p, (geos.loaf ??= new THREE.CapsuleGeometry(0.24, 0.35, 6, 12)), "#d98d3c", x, y, z); q.rotation.z = PI / 2; q.rotation.y = 0.4; }); shop(g, 20, -26, -0.95, "#cfe4ff", "ПОЧТА", "#2f62c4", (p, x, y, z) => box(p, 0.5, 0.42, 0.4, "#c99257", x, y, z, 0.04));
  hall(g); for (const s of [-1, 1]) { tree(g, s * 19, -46, 1.15, s + 2); tree(g, s * 25, -60, 1.3, 3); tree(g, s * 32, -40, 1.2, 1); lamp(g, s * 9, -34, -s); const b = new THREE.Group(); b.position.set(s * 14, 0, -36.5); b.rotation.y = -s * 0.5; g.add(b); for (const y of [0, 1]) for (let i = 0; i < 2; i++) box(b, 4, 0.2, 0.55, "#b8733d", 0, y ? 1.95 + i * 0.6 : 1.35, y ? -0.62 : -0.25 + i * 0.6, 0.05).rotation.x = y ? 1.4 : 0; for (const x of [-1.6, 1.6]) box(b, 0.25, 1.3, 1.2, "#3d4350", x, 0.65, 0, 0.05); }
  for (let i = 0; i < 26; i++) { const s = i % 2 ? 1 : -1; tree(g, s * (31 + hash(i) * 34), -70 + i * 6.5, 1 + hash(i + 40) * 0.6, i); } for (let i = 0; i < 9; i++) house(g, -64 + i * 16, -88, 0, ...HC[i % 7], i);
  scene.add(merge(g));
}

export default function (proj, tl, shots) {
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NeutralToneMapping;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1080 / 1920, 0.2, 420); scene.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), 0.04).texture; town(scene);
  const hemi = new THREE.HemisphereLight("#cfe9ff", "#7fb36a", 1), sun = new THREE.DirectionalLight("#fff1d6", 3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.05; sun.shadow.radius = 5; scene.add(hemi, sun, sun.target);
  const spot = new THREE.SpotLight("#ffc774", 0, 40, 0.62, 0.55, 1.1); spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); spot.shadow.bias = -0.002; spot.position.set(-4.6, 9.2, 1); spot.target.position.set(-3.6, 0, 2.4); scene.add(spot, spot.target); const fill = new THREE.PointLight("#9fc0ff", 0, 60, 0.8); scene.add(fill);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(5.2, 9.2, 40, 1, true), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, map: tex(8, 256, (g) => { const q = g.createLinearGradient(0, 0, 0, 256); q.addColorStop(0, "rgba(255,196,110,.5)"); q.addColorStop(1, "rgba(255,180,90,0)"); g.fillStyle = q; g.fillRect(0, 0, 8, 256); }) })); cone.position.set(-4.2, 4.7, 1.4); scene.add(cone);
  const sky = (a, b, c) => tex(8, 512, (g) => { const q = g.createLinearGradient(0, 0, 0, 512); q.addColorStop(0, a); q.addColorStop(0.5, b); q.addColorStop(0.75, c); g.fillStyle = q; g.fillRect(0, 0, 8, 512); });
  const LT = {
    day: { bg: sky("#1f8df0", "#74c8fb", "#d4f1ff"), hemi: 0.85, sun: 3.1, sc: "#fff0d2", dir: [22, 40, 26], env: 0.42, win: 0, bulb: 0.1, fog: "#bfe8ff", cl: "#ffffff", spot: 0, fill: 0 },
    dusk: { bg: sky("#3b4fa8", "#f08a6a", "#ffd9a0"), hemi: 0.6, sun: 2.7, sc: "#ff9d55", dir: [30, 15, 30], env: 0.3, win: 0.9, bulb: 1.4, fog: "#f7b98c", cl: "#ffc7a8", spot: 0, fill: 0 },
    night: { bg: sky("#050817", "#101a3a", "#1f2c55"), hemi: 0.22, sun: 0.35, sc: "#8fb0ff", dir: [-20, 40, 20], env: 0.07, win: 1.5, bulb: 3, fog: "#141d3c", cl: "#2b3763", spot: 260, fill: 16 },
    shade: { bg: sky("#3f6b9c", "#7fa3bf", "#c4d3d8"), hemi: 0.75, sun: 0.7, sc: "#dbe6ff", dir: [14, 40, 26], env: 0.32, win: 0.25, bulb: 0.4, fog: "#a9bfcc", cl: "#c9d5de", spot: 0, fill: 0 },
  };
  const clm = new THREE.MeshStandardMaterial({ color: "#fff", emissive: "#fff", emissiveIntensity: 0.62, roughness: 1, fog: false }), clouds = []; for (let i = 0; i < 12; i++) { const c = new THREE.Group(); for (let j = 0; j < 6; j++) { const m = new THREE.Mesh((geos.cs ??= new THREE.SphereGeometry(1, 16, 12)), clm); const r = 4 + hash(i * 7 + j) * 3.6; m.scale.set(r * 1.25, r * 0.8, r * 0.7); m.position.set((j - 2.5) * 4.6, hash(i + j * 3) * 3 - Math.abs(j - 2.5), 0); c.add(m); } c.position.set(-150 + i * 27, 52 + hash(i) * 40, -170 - hash(i + 5) * 30); scene.add(c); clouds.push(c); }
  scene.fog = new THREE.Fog("#fff", 90, 330);

  const cast = {}; for (const k in proj.cast) { cast[k] = new Char(proj.cast[k]); scene.add(cast[k].root); }
  const SK = ["#f7cfa4", "#e8b184", "#c98c5b", "#8f5a38", "#fbdcb8"], SH = ["#e6463f", "#3aa655", "#8a5bd6", "#2fb4c4", "#f2b93b", "#ec6fa3", "#5676d8", "#7d8791", "#d9762f", "#4a9f8b", "#c9536b", "#6b8e3d"], HR = ["#3b2417", "#6e4426", "#d9a441", "#1d1a1f", "#a5432a", "#8b8f98"];
  const extra = [...Array(12).keys()].map((i) => { const c = new Char({ skin: SK[i % 5], shirt: SH[i], pants: ["#2c3550", "#4b3a2f", "#1f2228", "#5d6b86"][i % 4], hair: HR[i % 6], hs: ["side", "long", "mess", "bun", "side", "long"][i % 6], lash: [1, 3, 5].includes(i % 6) ? 1 : 0, cap: i % 6 === 4 ? SH[(i + 5) % 12] : 0, short: i % 3 === 0 }); scene.add(c.root); return c; });
  const dog = new THREE.Group(); { const b = box(dog, 1.1, 1, 2, "#c98a4b", 0, 1.15, 0, 0.22); dog.hd = new THREE.Group(); dog.hd.position.set(0, 1.75, 1); dog.add(dog.hd); box(dog.hd, 1.15, 1.05, 1, "#c98a4b", 0, 0.2, 0.1, 0.24); box(dog.hd, 0.62, 0.48, 0.55, "#f3dcb8", 0, 0, 0.72, 0.16); sph(dog.hd, 0.13, "#1b1512", 0, 0.2, 1); for (const s of [-1, 1]) { box(dog.hd, 0.3, 0.75, 0.45, "#7f4f28", s * 0.66, 0.2, 0, 0.12); dog["e" + s] = sph(dog.hd, 0.1, "#1b1512", s * 0.27, 0.42, 0.6); box(dog.hd, 0.34, 0.16, 0.1, "#a86f38", s * 0.27, 0.52, 0.62, 0.05).rotation.z = s * -0.22; for (const z of [-0.7, 0.7]) box(dog, 0.36, 0.8, 0.4, "#c98a4b", s * 0.34, 0.4, z, 0.1); } dog.tail = box(dog, 0.24, 0.9, 0.24, "#7f4f28", 0, 1.8, -1.05, 0.1); cyl(dog, 0.5, 0.5, 0.16, "#e23b3b", 0, 1.62, 0.72).rotation.x = 1.2; scene.add(dog); }
  const cars = ["#2e8fe6", "#ffcc2f", "#e5483d", "#48b06a"].map((c) => car(scene, c));
  const mk = (fn) => { const g = new THREE.Group(); fn(g); scene.add(g); g.visible = false; return g; };
  const loafs = [...Array(9)].map(() => mk((g) => { add(g, new THREE.CapsuleGeometry(0.36, 0.75, 8, 14), "#d98d3c").rotation.z = PI / 2; for (const x of [-0.35, 0, 0.35]) { const q = box(g, 0.1, 0.12, 0.62, "#f6cf8c", x, 0.3, 0, 0.04); q.rotation.y = 0.5; } }));
  const mails = [...Array(9)].map(() => mk((g) => { box(g, 1.25, 0.85, 0.08, "#fffdf5", 0, 0, 0, 0.03); for (const s of [-1, 1]) { const q = box(g, 0.75, 0.05, 0.03, "#b9b2a2", s * 0.3, 0.14, 0.05, 0.01); q.rotation.z = s * 0.6; } add(g, new THREE.CylinderGeometry(0.13, 0.13, 0.05, 16), "#d63b3b", 0, -0.02, 0.07).rotation.x = PI / 2; }));
  const cases = mk((g) => { box(g, 2, 1.5, 0.8, "#a5603a", 0, 0.8, 0, 0.14); for (const x of [-0.6, 0.6]) box(g, 0.2, 1.54, 0.84, "#6e3b20", x, 0.8, 0, 0.05); const h = add(g, new THREE.TorusGeometry(0.3, 0.08, 8, 16, PI), "#6e3b20", 0, 1.55, 0); });

  // эффекты поверх кадра
  const speed = (g, t, a = 1, col = "255,255,255") => { const q = Math.floor(t * 15); g.save(); g.translate(540, 860); for (let i = 0; i < 46; i++) { const an = hash(i + q * 3.1) * 6.283, r0 = 560 + hash(i * 2.3 + q) * 330, w = 5 + hash(i + q) * 11; g.save(); g.rotate(an); g.fillStyle = `rgba(${col},${a * 0.85})`; g.beginPath(); g.moveTo(r0, 0); g.lineTo(1500, -w); g.lineTo(1500, w); g.fill(); g.restore(); } g.restore(); };
  const sticker = (g, t, s) => { const k = t < 0 ? 0 : t < 0.1 ? lerp(0.4, 1.2, t / 0.1) : t < 0.18 ? lerp(1.2, 1, (t - 0.1) / 0.08) : 1; if (!k) return; g.save(); g.translate(s.x, s.y); g.rotate((s.r || 0) + S(t * 9) * 0.02); g.scale(k, k); g.font = `900 ${s.f || 120}px Rubik`; g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.strokeStyle = "#14101a"; g.lineWidth = (s.f || 120) * 0.22; g.strokeText(s.t, 0, 6); g.strokeText(s.t, 0, 0); g.fillStyle = s.c || "#ffe22e"; g.fillText(s.t, 0, 0); g.restore(); };
  const blur = document.createElement("canvas"); blur.width = 270; blur.height = 480; const bg = blur.getContext("2d");
  const prevOf = (sh, id) => { for (let i = sh.i - 1; i >= 0 && shots[i].s > sh.s - 6; i--) if (shots[i].on?.[id]) return shots[i].on[id][3]; return null; };

  return (g, t, sh) => {
    const d = sh.e - sh.s, k = clamp((t - sh.s) / d), T0 = t - sh.s, L = LT[sh.light || "day"];
    scene.background = L.bg; scene.fog.color.set(L.fog); hemi.intensity = L.hemi; sun.intensity = L.sun; sun.color.set(L.sc); scene.environmentIntensity = L.env; glass.emissiveIntensity = L.win; bulb.emissiveIntensity = L.bulb; clm.color.set(L.cl); clm.emissive.set(L.cl); spot.intensity = L.spot; cone.visible = L.spot > 0; fill.intensity = L.fill;
    clouds.forEach((c, i) => (c.position.x = -150 + ((i * 27 + t * 1.6) % 324)));
    // камера: [x,y,z, смотрим x,y,z, fov] -> c2
    const e = sh.ease === "in" ? k * k : sh.ease === "out" ? 1 - (1 - k) ** 3 : k, A = sh.c, B = sh.c2 || [A[0] + (A[3] - A[0]) * 0.07, A[1] + (A[4] - A[1]) * 0.07, A[2] + (A[5] - A[2]) * 0.07, A[3], A[4], A[5], A[6]], C = A.map((v, i) => lerp(v, B[i], e));
    let sk = 0; if (sh.shake) sk = sh.shake * Math.exp(-Math.max(0, T0) * 5); if (sh.rumble) sk += sh.rumble * (0.5 + 0.5 * S(t * 7));
    cam.position.set(C[0] + S(t * 61) * sk, C[1] + S(t * 73 + 1) * sk, C[2]); cam.fov = C[6]; cam.lookAt(C[3], C[4], C[5]); cam.rotateZ((sh.roll || 0) + S(t * 47) * sk * 0.02); cam.updateProjectionMatrix(); fill.position.copy(cam.position);
    const span = sh.span || 34, f = V(C[3], 0, C[5]); sun.target.position.copy(f); sun.position.copy(f).add(V(...L.dir).multiplyScalar(span > 60 ? 2.4 : 1.3)); const sc = sun.shadow.camera; sc.left = sc.bottom = -span; sc.right = sc.top = span; sc.far = 260; sc.updateProjectionMatrix();
    // герои: on: { id: [x, z, поворот, поза, лицо, {to:[x,z], s:масштаб, talk, y, k}] }
    for (const id in cast) {
      const c = cast[id], o = sh.on?.[id]; c.root.visible = !!o; if (!o) continue; const [x, z, r, p, fc, q = {}] = o, pr = prevOf(sh, id), j = Object.keys(cast).indexOf(id), ts = q.slow ? t * q.slow : t;
      c.pose(p, ts + j * 0.7, k, pr, clamp(T0 / 0.14)); const m = q.to ? k : 0, s = q.s || 1; c.root.scale.setScalar(s); c.root.rotation.y = r;
      c.root.position.set(q.to ? lerp(x, q.to[0], m) : x, (c.y + (q.y || 0)) * s + (q.jump ? S(clamp(T0 / 0.45) * PI) * q.jump : 0), q.to ? lerp(z, q.to[1], m) : z);
      const talk = q.talk && voiced(tl, sh.line, t) ? [0.25, 1, 0.5, 0.85, 0.1][Math.floor(t * 12) % 5] : 0, bl = (t * 0.8 + j * 0.37) % 2.7 < 0.1; c.fm.map = faceTex(q.f2 && T0 > d * (q.at || 0.5) ? q.f2 : fc, talk, bl, c.L);
    }
    extra.forEach((c, i) => {
      const m = sh.ex || "walk", s = i % 2 ? 1 : -1; let x, z, r, p, fc; const lane = 7.4 + (i % 3) * 0.9;
      if (m === "walk") { const dir = i % 4 < 2 ? 1 : -1; z = ((i * 11 + t * 3 * dir + 400) % 84) - 22; x = s * lane; r = dir > 0 ? 0 : PI; p = "walk"; fc = i % 3 ? "bored" : "neutral"; }
      if (m === "flee") { z = ((i * 7.5 + t * 17 + 200) % 76) - 24; x = s * (1.2 + (i % 5) * 1.25); r = S(i) * 0.15; p = "flee"; fc = i % 2 ? "scared" : "shocked"; }
      if (m === "look" || m === "hi" || m === "dull" || m === "peek") { const row = Math.floor(i / 2); x = s * (3.4 + (row % 3) * 1.9); z = (sh.exz ?? -4) - row * 2.4; r = -s * 0.25 + (m === "look" ? PI : 0); p = m === "hi" ? (i % 3 ? "hi" : "hi2") : m === "peek" ? "cower" : "idle"; fc = m === "hi" ? (i % 2 ? "happy" : "grin") : m === "peek" ? "scared" : i % 2 ? "bored" : "neutral"; }
      c.root.visible = m !== "none" && !(m === "flee" && z > 17); if (!c.root.visible) return; c.pose(p, t + i * 1.3, k); c.root.position.set(x, c.y + (Math.abs(x) > 6 ? 0.3 : 0), z); c.root.rotation.y = r; c.fm.map = faceTex(fc, 0, (t * 0.8 + i * 0.31) % 3 < 0.1, c.L);
    });
    cars.forEach((c, i) => { c.visible = sh.cars !== 0; if (sh.cars === "park" || sh.light === "night") { c.position.set(i % 2 ? 4.4 : -4.4, 0, 22 + i * 13); c.rotation.y = i % 2 ? PI : 0; } else { const dir = i % 2 ? -1 : 1; c.position.set(dir * -3.1, Math.abs(S(t * 9 + i)) * 0.04, ((i * 23 + dir * t * 11 + 900) % 96) - 12); c.rotation.y = dir > 0 ? 0 : PI; } });
    if (sh.car) { const c = cars[sh.car[0]]; c.visible = true; c.position.set(sh.car[1], 0, sh.car[2]); c.rotation.y = sh.car[3]; }
    dog.visible = !!sh.dog; if (sh.dog) { const [x, z, r, a] = sh.dog; dog.position.set(x, 0, z); dog.rotation.y = r; const sg = a ? S(clamp((T0 - 0.15) / 0.9) * PI) : 0; dog.hd.rotation.x = sg * -0.25 + (a && T0 > 1 ? 0.35 * smooth((T0 - 1) / 0.3) : 0); dog.scale.set(1 + sg * 0.08, 1 + sg * 0.1, 1); dog.tail.rotation.set(-0.5, 0, a ? 0 : S(t * 14) * 0.6); for (const s of [-1, 1]) dog["e" + s].scale.y = a && T0 > 0.4 ? 0.25 : 1; }
    // летящие предметы: fly: [тип, откуда xyz, куда xyz, штук, начало 0..1]
    [...loafs, ...mails].forEach((o) => (o.visible = false)); let li = 0, mi = 0;
    for (const F of sh.fly || []) for (let n = 0; n < (F[7 + 0] || 1); n++) { const o = F[0] === "loaf" ? loafs[li++] : mails[mi++]; if (!o) continue; const st = (F[8] || 0) + n * (F[9] || 0.1), q = clamp((k - st) / (F[10] || 0.45)); if (k < st) continue; o.visible = true; const j = n ? hash(n * 3) * 2 - 1 : 0; o.position.set(lerp(F[1], F[4], q) + j * 1.6 * (n > 0) + 0, lerp(F[2], F[5], q) + S(q * PI) * 1.6 + j, lerp(F[3], F[6], q)); if (q >= 1) { const u = (k - st) * d - (F[10] || 0.45) * d; o.position.y += 3 * u - 16 * u * u; o.position.z += (F[3] > F[6] ? 1 : -1) * u * 5; } o.rotation.set(t * 9 + n, n, t * 7); }
    for (const H of sh.held || []) { const o = H[0] === "mail" ? mails[mi++] : loafs[li++]; o.visible = true; o.position.set(H[1], H[2], H[3]); o.rotation.set(H[4] || 0, H[5] || 0, H[6] || 0); o.scale.setScalar(H[7] || 1); } if (!sh.held) [...loafs, ...mails].forEach((o) => o.scale.setScalar(sh.fs || 1));
    cases.visible = !!sh.case; if (sh.case) { cases.position.set(sh.case[0], 0, sh.case[1]); cases.rotation.y = sh.case[2] || 0; }
    R.render(scene, cam); const cv = R.domElement; g.drawImage(cv, 0, 0);
    if (L === LT.night || sh.vig) { const q = g.createRadialGradient(540, 900, 520, 540, 960, 1250); q.addColorStop(0, "rgba(0,0,0,0)"); q.addColorStop(1, "rgba(0,0,10,.55)"); g.fillStyle = q; g.fillRect(0, 0, 1080, 1920); }
    { bg.globalCompositeOperation = "source-over"; bg.filter = "blur(9px) brightness(.9)"; bg.drawImage(cv, 0, 0, 270, 480); bg.filter = "none"; g.save(); g.globalCompositeOperation = "soft-light"; g.globalAlpha = 0.28; g.drawImage(blur, 0, 0, 1080, 1920); g.globalCompositeOperation = "screen"; g.globalAlpha = L === LT.night ? 0.3 : 0.07; g.drawImage(blur, 0, 0, 1080, 1920); g.restore(); } // мягкое свечение
    const we = (1 - T0 / 0.13), ow = sh.whip && we > 0 ? we : shots[sh.i + 1]?.whip && sh.e - t < 0.1 ? 1 - (sh.e - t) / 0.1 : 0; if (ow > 0) { const n = 14; for (let i = 1; i <= n; i++) { g.globalAlpha = 1 / (i + 1); const o = (i / n - 0.5) * 900 * ow; g.drawImage(cv, o, 0); g.drawImage(cv, o + (o > 0 ? -1080 : 1080), 0); } g.globalAlpha = 1; }
    if (sh.speed) speed(g, t, 1, sh.speed === 2 ? "255,240,150" : "255,255,255"); if (sh.flash && T0 < 0.1) { g.fillStyle = `rgba(255,255,255,${0.75 * (1 - T0 / 0.1)})`; g.fillRect(0, 0, 1080, 1920); }
    if (sh.fx === "confetti") for (let i = 0; i < 120; i++) { const y = (hash(i + 70) * 2000 + t * (330 + hash(i) * 260)) % 2050 - 60, x = hash(i) * 1080 + S(t * 3 + i) * 40; g.save(); g.translate(x, y); g.rotate(t * 5 + i); g.scale(1, S(t * 8 + i)); g.fillStyle = ["#ffd21f", "#ff4f6d", "#3fb8ff", "#46d66a", "#b36bff"][i % 5]; g.fillRect(-13, -9, 26, 18); g.restore(); }
    for (const s of sh.st || []) sticker(g, t - (s.w !== undefined ? wordAt(tl, sh.line, s.w) : sh.s) - (s.d || 0), s);
    if (proj.title_plate && t < (proj.plate_until || 2.8)) { const a = smooth((proj.plate_until || 2.8) - t > 0.2 ? 1 : ((proj.plate_until || 2.8) - t) / 0.2), ls = proj.title_plate; g.save(); g.globalAlpha = a; g.font = "900 74px Rubik"; g.textAlign = "center"; g.textBaseline = "middle"; const w = Math.max(...ls.map((l) => g.measureText(l).width)) + 90, h = ls.length * 88 + 50; g.fillStyle = "rgba(14,20,28,.78)"; g.beginPath(); g.roundRect(540 - w / 2, 190, w, h, 30); g.fill(); g.fillStyle = "#fff"; ls.forEach((l, i) => g.fillText(l, 540, 190 + 70 + i * 88)); g.restore(); }
  };
}
