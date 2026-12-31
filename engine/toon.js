// Шаблон «неловкая история»: 2D-мультик на canvas. Мир 1080x1920, земля на y=1560.
import { INK, clamp, smooth, lerp, hash, pop, drawFace, voiced, wordAt } from "./common.js";
const CAST = {
  gosha: { skin: "#ffd2a6", top: "#2fae7a", pants: "#3c4a7a", hair: "#8a3f1c", scarf: "#ff8a2b", glasses: 1, style: "curl" },
  goshaCoat: { skin: "#ffd2a6", top: "#d9434e", pants: "#3c4a7a", hair: "#8a3f1c", scarf: "#ff8a2b", glasses: 1, style: "curl", coat: 1 },
  girl: { skin: "#f3bd92", top: "#ff6fa5", pants: "#4a3a78", hair: "#2c1a3c", style: "long" },
  friend: { skin: "#c98a5b", top: "#ffd042", pants: "#2f6f6a", hair: "#3a2015", style: "bun" },
  driver: { skin: "#e8ad7c", top: "#6a4b3a", pants: "#333", hair: "#4a4a52", style: "cap", mustache: 1 },
  clerk: { skin: "#ffd9b8", top: "#2c5fc4", pants: "#22386e", hair: "#c8862c", style: "bun", scarf: "#ff4f6d" },
  guard: { skin: "#c57f4d", top: "#ff3b3b", pants: "#ffd21f", hair: "#201410", style: "short", whistle: 1 },
};
let g, T; const S = Math.sin;
const rr = (x, y, w, h, r, f, lw = 9) => { g.beginPath(); g.roundRect(x, y, w, h, r); if (f) { g.fillStyle = f; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); } };
const el = (x, y, a, b, f, lw = 9, rot = 0) => { g.beginPath(); g.ellipse(x, y, a, b, rot, 0, 7); if (f) { g.fillStyle = f; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); } };
const poly = (p, f, lw = 9) => { g.beginPath(); p.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); if (f) { g.fillStyle = f; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.stroke(); } };
const grad = (y0, y1, ...c) => { const q = g.createLinearGradient(0, y0, 0, y1); c.forEach((x, i) => q.addColorStop(i / (c.length - 1), x)); return q; };
const limb = (x1, y1, x2, y2, bx, by, w, c) => { for (const [lw, col] of [[w + 18, INK], [w, c]]) { g.beginPath(); g.moveTo(x1, y1); g.quadraticCurveTo((x1 + x2) / 2 + bx, (y1 + y2) / 2 + by, x2, y2); g.lineWidth = lw; g.strokeStyle = col; g.stroke(); } };
const text = (s, x, y, fs, f = "#fff", o = 0.22) => { g.font = `900 ${fs}px Rubik`; g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; if (o) { g.lineWidth = fs * o; g.strokeStyle = INK; g.strokeText(s, x, y); } g.fillStyle = f; g.fillText(s, x, y); };

/** Герой: (0,0) у ступней, рост около 760. */
function person(a, talk) {
  const L = CAST[a.id], t = T + hash(a.x) * 5, w = t * 9, P = a.pose, br = S(t * 2.6) * 4;
  g.save(); g.translate(a.x, a.y ?? 1560); const s = (a.s || 1) * 1.12; g.scale(a.flip ? -s : s, s); g.lineCap = g.lineJoin = "round";
  const walk = P === "walk" ? S(t * 9) : 0, hop = P === "waveBig" ? Math.abs(S(t * 8)) * 22 : Math.abs(walk) * 10, sit = P === "sit" || P === "wheel";
  if (!sit) {
    g.fillStyle = "rgba(20,16,26,.2)"; g.beginPath(); g.ellipse(0, 4, 150, 24, 0, 0, 7); g.fill();
    for (const q of [-1, 1]) { const fx = q * 48 + walk * q * 75, fy = -14 - Math.max(0, walk * q) * 34; limb(q * 42, -215 - hop, fx, fy, 0, 0, 56, L.pants); rr(fx - 44, fy - 20, 100, 44, 22, "#2a2530"); }
  }
  g.translate(0, -hop + br * 0.5);
  // руки: [кисть левая, правая, изгиб, спереди?]
  const wv = S(w * 1.5) * 42; let l = [-170, -205], r = [170, -205], bl = [-22, 0], brr = [22, 0], front = 0;
  if (P === "wave") { r = [205 + wv, -640]; brr = [70, 40]; }
  if (P === "waveBig") { r = [225 + wv * 2, -690]; l = [-225 - wv * 2, -690]; brr = [70, 40]; bl = [-70, 40]; }
  if (P === "armUp") { r = [165 + S(t * 26) * 3, -730]; brr = [45, 20]; }
  if (P === "pointUp") { r = [150, -690 + S(w) * 8]; brr = [60, 20]; l = [-120, -250]; bl = [-90, 10]; }
  if (P === "hug") { r = [190, -390 + wv * 0.3]; brr = [0, 40]; l = [-150, -260]; }
  if (P === "shrug") { l = [-250, -390 + br]; r = [250, -390 + br]; bl = [-40, 80]; brr = [40, 80]; }
  if (P === "think") { r = [62, -425]; brr = [120, 90]; l = [90, -270]; bl = [-70, 60]; front = 1; }
  if (P === "point") { r = [120, -340 + S(w) * 9]; brr = [110, 40]; front = 1; }
  if (P === "cross") { l = [95, -335]; r = [-95, -315]; bl = [-120, 40]; brr = [120, 40]; front = 1; }
  if (P === "sit") { l = [-70, -190]; r = [70, -190]; bl = [-80, 20]; brr = [80, 20]; front = 1; }
  if (P === "wheel") { l = [-150, -250 + br]; r = [150, -250 - br]; bl = [-60, 40]; brr = [60, 40]; front = 1; }
  if (P === "walk") { l[0] += walk * 55; r[0] += walk * 55; l[1] -= 15; r[1] -= 15; }
  const aw = L.coat ? 72 : 54, arm = (q) => { const [h, b] = q < 0 ? [l, bl] : [r, brr]; limb(q * 92, -395, h[0], h[1], b[0], b[1], aw, L.top); el(h[0], h[1] - (h[1] < -500 ? 22 : -14), 36, 38, L.skin); if (P === "pointUp" && q > 0 || P === "point" && q > 0) limb(h[0], h[1] - 20, h[0], h[1] - 72, 0, 0, 17, L.skin); };
  if (!front) { arm(-1); arm(1); }
  // волосы сзади
  if (L.style === "long") { g.beginPath(); g.moveTo(-138, -610); g.bezierCurveTo(-190, -450, -170, -380, -120, -360); g.lineTo(120, -360); g.bezierCurveTo(170, -380, 190, -450, 138, -610); g.fillStyle = L.hair; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); }
  if (L.style === "bun") el(0, -775 + br, 62, 56, L.hair);
  const bw = L.coat ? 132 : 108, B = new Path2D(); B.moveTo(-bw + 14, -430); B.quadraticCurveTo(0, -462, bw - 14, -430); B.quadraticCurveTo(bw + 14, -300, bw - 6, -185); B.quadraticCurveTo(0, -165, -bw + 6, -185); B.quadraticCurveTo(-bw - 14, -300, -bw + 14, -430);
  g.fillStyle = L.top; g.fill(B); g.save(); g.clip(B); g.fillStyle = "rgba(20,10,40,.16)"; g.beginPath(); g.ellipse(-bw * 0.9, -290, 70, 220, 0.12, 0, 7); g.fill();
  if (L.coat) { g.strokeStyle = "rgba(20,10,40,.4)"; g.lineWidth = 9; for (const y of [-360, -290, -225]) { g.beginPath(); g.moveTo(-160, y); g.quadraticCurveTo(0, y + 26, 160, y); g.stroke(); } g.strokeStyle = INK; g.beginPath(); g.moveTo(0, -440); g.lineTo(0, -170); g.stroke(); }
  g.restore(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(B);
  if (L.whistle) { text("+", 48, -345, 74, "#fff", 0); el(-20, -345, 17, 17, "#ffd21f", 6); }
  if (L.scarf) { rr(-92, -468, 184, 54, 26, L.scarf); poly([[34, -424], [88, -424], [98 + S(t * 4) * 9, -318], [44 + S(t * 4) * 9, -312]], L.scarf); }
  // голова
  g.save(); g.translate(0, -590); g.rotate(S(t * 2.1) * 0.025 + (P === "cross" ? -0.12 : 0) + walk * 0.03);
  for (const q of [-1, 1]) el(q * 142, 12, 25, 32, L.skin);
  rr(-140, -142, 280, 284, 122, L.skin); g.save(); g.beginPath(); g.roundRect(-136, -138, 272, 276, 118); g.clip(); g.fillStyle = "rgba(190,70,40,.13)"; g.beginPath(); g.ellipse(-150, 30, 70, 170, 0, 0, 7); g.fill(); g.restore();
  g.fillStyle = "rgba(255,90,90,.33)"; for (const q of [-1, 1]) { g.beginPath(); g.ellipse(q * 88, 54, 27, 17, 0, 0, 7); g.fill(); }
  g.save(); g.scale(0.94, 0.94); g.translate(-128, -112); drawFace(g, a.face, talk, (t * 0.8) % 2.6 < 0.09); g.restore();
  if (L.glasses) { g.strokeStyle = "#ffcf3d"; for (const q of [-1, 1]) { g.lineWidth = 17; g.strokeStyle = INK; g.beginPath(); g.arc(q * 42, 4, 41, 0, 7); g.stroke(); g.lineWidth = 8; g.strokeStyle = "#ffcf3d"; g.stroke(); } }
  if (L.mustache) { g.fillStyle = L.hair; g.strokeStyle = INK; g.lineWidth = 7; g.beginPath(); g.moveTo(0, 46); g.bezierCurveTo(40, 30, 78, 44, 92, 74); g.bezierCurveTo(60, 72, 30, 74, 0, 64); g.bezierCurveTo(-30, 74, -60, 72, -92, 74); g.bezierCurveTo(-78, 44, -40, 30, 0, 46); g.fill(); g.stroke(); }
  const hair = (pts) => { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.quadraticCurveTo(...pts[i]); g.closePath(); g.fillStyle = L.hair; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); };
  if (L.style === "curl") {
    if (a.wet) hair([[-146, -20], [-160, -150, 0, -158], [160, -150, 146, -20], [128, -60, 112, -14], [100, -70, 66, -34], [48, -90, 14, -40], [-10, -90, -46, -36], [-70, -80, -96, -20], [-120, -60, -146, -20]]);
    else { hair([[-146, -40], [-180, -110, -128, -128], [-130, -190, -66, -170], [-30, -224, 14, -180], [70, -220, 92, -164], [160, -160, 142, -100], [168, -70, 146, -36], [120, -96, 70, -88], [0, -110, -70, -86], [-120, -90, -146, -40]]); g.beginPath(); g.moveTo(10, -180); g.bezierCurveTo(-10, -260, 70, -270, 52, -214); g.lineWidth = 27; g.strokeStyle = INK; g.stroke(); g.lineWidth = 12; g.strokeStyle = L.hair; g.stroke(); }
  }
  if (L.style === "long") hair([[-150, 30], [-180, -170, 0, -176], [180, -170, 150, 30], [140, -50, 96, -80], [20, -60, -40, -106], [-110, -70, -150, 30]]);
  if (L.style === "bun") hair([[-146, -10], [-160, -160, 0, -164], [160, -160, 146, -10], [130, -80, 40, -100], [-90, -110, -146, -10]]);
  if (L.style === "short") hair([[-146, -40], [-150, -164, 0, -168], [150, -164, 146, -40], [130, -90, 0, -92], [-130, -90, -146, -40]]);
  if (L.style === "cap") { hair([[-148, 0], [-150, -90, 0, -90], [150, -90, 148, 0], [130, -60, 0, -60], [-130, -60, -148, 0]]); g.beginPath(); g.moveTo(-152, -70); g.quadraticCurveTo(-140, -196, 0, -192); g.quadraticCurveTo(140, -196, 152, -70); g.closePath(); g.fillStyle = "#f2b81f"; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); rr(-165, -92, 330, 40, 20, "#d99a10"); }
  g.restore();
  if (front) { arm(-1); arm(1); }
  if (a.wet) for (let i = 0; i < 9; i++) { const y = -640 + ((hash(i) * 600 + t * 480) % 620), x = -150 + hash(i + 4) * 300; el(x, y, 9, 15, "#7fd2ff", 5); }
  g.restore();
}

const cloud = (x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = "#fff"; g.beginPath(); for (const [a, b, r] of [[0, 0, 60], [70, -30, 75], [150, -8, 62], [205, 12, 44]]) { g.moveTo(a + r, b); g.arc(a, b, r, 0, 7); } g.rect(0, 0, 205, 56); g.fill(); g.restore(); };
const sky = (a, b) => { g.fillStyle = grad(0, 1300, a, b); g.fillRect(-400, -400, 1900, 2800); };
const taxi = (x, t, mv) => {
  g.save(); g.translate(x, 1600 + (mv ? S(t * 40) * 3 : 0)); g.fillStyle = "rgba(20,16,26,.25)"; g.beginPath(); g.ellipse(0, 72, 430, 26, 0, 0, 7); g.fill();
  poly([[-190, -215], [-110, -370], [170, -370], [265, -215]], "#ffc91f"); poly([[-150, -222], [-92, -340], [20, -340], [20, -222]], "#a8e2ff", 8); poly([[50, -222], [50, -340], [150, -340], [218, -222]], "#a8e2ff", 8);
  rr(-400, -225, 800, 235, 62, "#ffc91f"); for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? "#fff" : INK; g.fillRect(-352 + i * 44, -122, 44, 22); g.fillStyle = i % 2 ? INK : "#fff"; g.fillRect(-352 + i * 44, -100, 44, 22); }
  rr(-75, -432, 180, 62, 14, "#fff"); text("ТАКСИ", 15, -399, 45, INK, 0); el(-365, -150, 27, 32, "#fff6c0"); rr(352, -172, 38, 50, 8, "#ff4040");
  for (const q of [-240, 240]) { el(q, 10, 80, 80, "#2a2530"); el(q, 10, 36, 36, "#d9d9e2"); for (let i = 0; i < 5; i++) { const a = i * 1.256 + (mv ? -t * 22 : 0); el(q + Math.cos(a) * 20, 10 + S(a) * 20, 5, 5, INK, 0); } } g.restore();
};
const palm = (x, y, s, t) => { g.save(); g.translate(x, y); g.scale(s, s); g.lineCap = "round"; limb(0, 0, 60, -620, -60, 0, 48, "#a9713d"); for (let i = 0; i < 7; i++) { const a = -Math.PI * (0.02 + i * 0.16) + S(t * 1.6 + i) * 0.05; g.save(); g.translate(60, -630); g.rotate(a); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(170, -90, 330, 55); g.quadraticCurveTo(160, 10, 0, 0); g.fillStyle = i % 2 ? "#2fa84f" : "#48c763"; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); g.restore(); } el(35, -600, 30, 30, "#7a4a25"); el(85, -590, 30, 30, "#7a4a25"); g.restore(); };
const plane = (x, y, s) => { g.save(); g.translate(x, y); g.rotate(-0.1); g.scale(s, s); poly([[-330, -40], [-420, -200], [-330, -200], [-215, -55]], "#ff4f6d"); rr(-370, -80, 760, 160, 80, "#fff"); poly([[-40, 20], [-170, 230], [-60, 230], [130, 25]], "#cfd9ea"); for (let i = 0; i < 8; i++) el(-240 + i * 62, -18, 17, 21, "#6cc5ff", 6); poly([[300, -52], [370, -20], [300, -10]], "#6cc5ff", 6); g.restore(); };

const BG = {
  street(t) {
    sky("#57b6ff", "#d8f1ff"); for (let i = 0; i < 4; i++) cloud(((i * 420 + t * 18) % 1700) - 350, 200 + hash(i) * 260, 0.8 + hash(i + 3) * 0.5);
    const c = ["#ff9d7a", "#ffd37a", "#8fd0b5", "#b7a2ea", "#ff9fbd"]; for (let i = 0; i < 5; i++) { const x = -220 + i * 310, h = 560 + hash(i + 2) * 330; rr(x, 1390 - h, 300, h + 20, 8, c[i]); rr(x - 12, 1370 - h, 324, 44, 8, "#6b4a5a"); for (let a = 0; a < 2; a++) for (let b = 0; b < Math.floor(h / 210); b++) { rr(x + 42 + a * 126, 1460 - h + b * 200, 90, 120, 8, "#eafaff", 8); g.fillStyle = "#8fd6f7"; g.fillRect(x + 52 + a * 126, 1470 - h + b * 200, 70, 100); } }
    g.fillStyle = "#cfc6bd"; g.fillRect(-400, 1390, 1900, 230); g.strokeStyle = "#a99f98"; g.lineWidth = 6; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(-300 + i * 170, 1392); g.lineTo(-420 + i * 200, 1618); g.stroke(); } g.fillStyle = "#8b8390"; g.fillRect(-400, 1600, 1900, 30); g.fillStyle = "#565465"; g.fillRect(-400, 1630, 1900, 800); g.fillStyle = "#f5f0d8"; for (let i = 0; i < 6; i++) g.fillRect(-250 + i * 330, 1780, 190, 24);
  },
  burst(t) { g.fillStyle = "#ffb52e"; g.fillRect(-400, -400, 1900, 2800); g.fillStyle = "#ffd45c"; for (let i = 0; i < 14; i++) { const a = i * 0.4488 + t * 0.25; g.beginPath(); g.moveTo(540, 900); g.lineTo(540 + Math.cos(a) * 2200, 900 + S(a) * 2200); g.lineTo(540 + Math.cos(a + 0.22) * 2200, 900 + S(a + 0.22) * 2200); g.fill(); } },
  cabin(t, sh) {
    if (sh.beach) { g.fillStyle = grad(300, 1100, "#4fc3ff", "#c9f3ff"); g.fillRect(-400, -400, 1900, 2800); palm(230, 1130, 0.7, t); } else { sky("#7cc8ff", "#e2f5ff"); for (let i = 0; i < 6; i++) { const x = ((i * 330 + t * 700) % 2000) - 420; rr(x, 640 + hash(i) * 200, 260, 700, 6, ["#ffb08f", "#a9d8c4", "#c3b4ee"][i % 3]); } }
    g.fillStyle = "#4a4150"; g.beginPath(); g.rect(-400, -400, 1900, 2800); g.roundRect(-40, 420, 1160, 680, 90); g.fill("evenodd"); g.lineWidth = 12; g.strokeStyle = INK; g.beginPath(); g.roundRect(-40, 420, 1160, 680, 90); g.stroke();
    rr(300, 860, 520, 800, 90, "#7d6a86"); rr(400, 770, 320, 150, 50, "#7d6a86");
  },
  back(t) { BG.cabin(t, {}); rr(60, 900, 960, 900, 80, "#8b5c4a"); g.strokeStyle = "rgba(20,10,30,.4)"; g.lineWidth = 10; for (const x of [300, 540, 780]) { g.beginPath(); g.moveTo(x, 910); g.lineTo(x, 1800); g.stroke(); } },
  highway(t) {
    sky("#ff9a6b", "#ffe3b0"); el(800, 640, 120, 120, "#fff1a8", 0); g.fillStyle = "#7fbf6b"; g.fillRect(-400, 1000, 1900, 1500); poly([[-400, 1000], [-100, 820], [200, 960], [520, 780], [900, 970], [1200, 850], [1500, 1000]], "#a784b8", 0);
    poly([[470, 1000], [610, 1000], [1500, 2100], [-420, 2100]], "#565465"); for (let i = 0; i < 9; i++) { const k = ((i / 9 + t * 0.9) % 1) ** 2.4, y = 1000 + k * 1100, w = 6 + k * 40; g.fillStyle = "#fff"; g.fillRect(540 - w / 2, y, w, 10 + k * 150); }
    g.save(); g.translate(540, 1330 + S(t * 21) * 4); rr(-190, -210, 380, 250, 40, "#ffc91f"); rr(-150, -180, 300, 110, 22, "#a8e2ff"); rr(-215, -60, 430, 150, 34, "#ffc91f"); rr(-195, -30, 70, 44, 10, "#ff4040"); rr(125, -30, 70, 44, 10, "#ff4040"); rr(-75, 5, 150, 54, 8, "#fff"); text("007", 0, 34, 42, INK, 0); rr(-180, 85, 80, 60, 14, "#2a2530"); rr(100, 85, 80, 60, 14, "#2a2530"); rr(-75, -262, 150, 54, 12, "#fff"); text("ТАКСИ", 0, -233, 37, INK, 0); g.restore();
    rr(110, 640, 330, 150, 16, "#2c8f5a"); text("АЭРОПОРТ", 275, 692, 48, "#fff", 0); text("58 км", 275, 750, 48, "#ffe22e", 0); rr(262, 794, 24, 260, 4, "#888");
  },
  map(t, sh, tl) {
    g.fillStyle = "#e9e3d2"; g.fillRect(-400, -400, 1900, 2800); g.fillStyle = "#bfe2a8"; g.beginPath(); g.roundRect(620, 300, 600, 420, 60); g.roundRect(-100, 900, 420, 380, 60); g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 46; for (const y of [260, 560, 860, 1160]) { g.beginPath(); g.moveTo(-100, y); g.lineTo(1200, y + 60); g.stroke(); } for (const x of [150, 470, 800]) { g.beginPath(); g.moveTo(x, -100); g.lineTo(x + 60, 1900); g.stroke(); }
    const a = wordAt(tl, sh.line, sh.mapw[0]) - 0.6, b = wordAt(tl, sh.line, sh.mapw[1]) - 0.7, k = smooth((t - b) / 0.8); g.lineCap = "round"; const path = [[250, 1230], [500, 1180], [500, 880], [820, 600], [830, 330]];
    g.lineWidth = 24; g.strokeStyle = "#ff3b52"; g.beginPath(); g.moveTo(...path[0]); const seg = k * 4; for (let i = 1; i <= 4; i++) { const q = clamp(seg - i + 1); if (q > 0) g.lineTo(lerp(path[i - 1][0], path[i][0], q), lerp(path[i - 1][1], path[i][1], q)); } g.stroke();
    const pin = (x, y, c, s, p) => { if (p <= 0) return; g.save(); g.translate(x, y); g.scale(p, p); g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-90, -110, -70, -190, 0, -190); g.bezierCurveTo(70, -190, 90, -110, 0, 0); g.fillStyle = c; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); el(0, -122, 28, 28, "#fff"); text(s, 0, -240, 62); g.restore(); };
    pin(250, 1230, "#2fae7a", "ТЫ", pop(t - sh.s)); pin(370, 1090, "#4a7dff", "ДОМ", pop(t - a)); pin(830, 330, "#ff3b52", "АЭРОПОРТ", pop(t - b - 0.6)); if (k > 0.5) text("1 ЧАС", 690, 900, 130 * pop(t - b - 0.4), "#ffe22e");
  },
  terminal(t) { sky("#57b6ff", "#d8f1ff"); cloud(120, 260, 1); cloud(700, 380, 0.8); rr(-100, 640, 1300, 760, 20, "#dfe8f2"); for (let i = 0; i < 6; i++) rr(-60 + i * 205, 850, 175, 520, 10, i === 4 ? "#50617c" : "#9bdcff"); rr(120, 690, 840, 120, 16, "#2c5fc4"); text("АЭРОПОРТ", 540, 754, 90, "#fff", 0); g.fillStyle = "#cfc6bd"; g.fillRect(-400, 1390, 1900, 230); g.fillStyle = "#565465"; g.fillRect(-400, 1620, 1900, 900); },
  airport(t) { g.fillStyle = "#e6eef7"; g.fillRect(-400, -400, 1900, 2800); for (let i = 0; i < 4; i++) rr(-60 + i * 310, 330, 280, 600, 12, "#a8dcff"); plane(((t * 90) % 1600) - 200, 560, 0.4); rr(170, 120, 740, 180, 18, "#1d2434"); text("БРАЗИЛИЯ  14:20", 540, 180, 62, "#ffc91f", 0); text(t % 0.8 < 0.55 ? "ПОСАДКА ЗАКАНЧИВАЕТСЯ" : "", 540, 252, 40, "#ff6060", 0); g.fillStyle = "#cbd5e2"; g.fillRect(-400, 1330, 1900, 1200); },
  sky(t) { sky("#2f8dff", "#bfe6ff"); for (let i = 0; i < 9; i++) cloud(1300 - ((i * 270 + t * (240 + hash(i) * 260)) % 2100), 200 + hash(i * 3) * 1500, 0.8 + hash(i) * 1.1); plane(540 + S(t * 1.5) * 20, 820 + S(t * 2.2) * 24, 1.15); },
  plane(t) { g.fillStyle = "#e9edf4"; g.fillRect(-400, -400, 1900, 2800); g.fillStyle = "#d3dae6"; g.fillRect(-400, 260, 1900, 90); for (const x of [90, 760]) { rr(x, 470, 230, 320, 110, "#fff"); g.save(); g.beginPath(); g.roundRect(x + 24, 494, 182, 272, 86); g.clip(); g.fillStyle = "#6cc5ff"; g.fillRect(x, 480, 240, 300); cloud(x + 260 - ((t * 130 + x) % 520), 660, 0.6); g.restore(); } rr(200, 640, 680, 1100, 90, "#3c5ba8"); rr(330, 560, 420, 170, 50, "#f4f6fb"); },
  beach(t) {
    sky("#35b4ff", "#d4f6ff"); el(850, 330, 110, 110, "#fff2a0", 0); cloud(((t * 20) % 1500) - 300, 300, 0.9); g.fillStyle = grad(1000, 1400, "#1f9fd6", "#6fe3e0"); g.fillRect(-400, 1000, 1900, 420); g.strokeStyle = "rgba(255,255,255,.75)"; g.lineWidth = 8; for (let i = 0; i < 14; i++) { const y = 1040 + (i % 7) * 46, x = ((i * 233 + t * 50) % 1500) - 200; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 40, y - 16, x + 80, y); g.stroke(); }
    g.fillStyle = "#ffe09a"; g.beginPath(); g.moveTo(-400, 1390); for (let x = -400; x <= 1500; x += 60) g.lineTo(x, 1385 + S(x * 0.012 + t * 1.4) * 14); g.lineTo(1500, 2400); g.lineTo(-400, 2400); g.fill(); g.fillStyle = "#eec673"; for (let i = 0; i < 40; i++) g.fillRect(hash(i) * 1500 - 200, 1440 + hash(i + 9) * 460, 12, 6); palm(110, 1440, 1.05, t); palm(960, 1420, 0.85, t + 2);
  },
};

export default (proj, tl) => (ctx, t, sh) => {
  g = ctx; T = t; const k = clamp((t - sh.s) / (sh.e - sh.s)), Z = sh.zoom || [1, 1], z = lerp(Z[0], Z[1], smooth(k)) * lerp(1.05, 1, smooth((t - sh.s) / 0.18));
  const sk = sh.shake || 0; g.save(); g.translate(540 + S(t * 61) * sk, 900 + S(t * 73) * sk); g.scale(z, z); g.translate(-540, -900); g.lineCap = g.lineJoin = "round";
  BG[sh.bg](t, sh, tl);
  if (sh.tsunami) { const y = 1500 - smooth(k * 1.6) * 1150; g.beginPath(); g.moveTo(-300, 2400); g.lineTo(-300, y + 60); for (let i = 0; i < 8; i++) g.quadraticCurveTo(-300 + i * 220 + 40, y - 190 - S(t * 5 + i) * 30, -80 + i * 220, y + 40 + S(t * 6 + i) * 20); g.lineTo(1500, 2400); g.fillStyle = grad(y - 100, y + 900, "#d8fbff", "#39b4e8", "#1478b8"); g.fill(); g.lineWidth = 12; g.strokeStyle = INK; g.stroke(); for (let i = 0; i < 16; i++) el(hash(i) * 1300 - 100, y - 70 + S(t * 7 + i) * 50, 24 + hash(i) * 26, 24 + hash(i) * 26, "#fff", 6); }
  if (sh.crowd) for (let i = 0; i < 3; i++) person({ id: ["girl", "friend", "driver"][i], x: [120, 960, 330][i], y: 1440, s: 0.5, pose: "idle", face: "suspicious" }, 0);
  const car = sh.taxi && (() => { const a = wordAt(tl, sh.line, sh.taxi.w) - 0.55, q = 1 - (1 - clamp((t - a) / 0.75)) ** 3; return [lerp(sh.taxi.from, sh.taxi.to, q), q > 0 && q < 0.97]; })();
  const talk = (a) => (a.talk && voiced(tl, sh.line, t) ? [0.25, 1, 0.55, 0.85][Math.floor(t * 11) % 4] : 0);
  (sh.actors || []).forEach((a) => person(a, talk(a))); if (car) taxi(car[0], t, car[1]);
  if (sh.bg === "cabin") { g.lineWidth = 62; g.strokeStyle = INK; g.beginPath(); g.ellipse(560, 1370, 210, 150, 0, 0, 7); g.stroke(); g.lineWidth = 42; g.strokeStyle = "#5b5468"; g.stroke(); el(560, 1370, 60, 48, "#5b5468"); rr(-300, 1500, 1700, 800, 60, "#3a3340"); }
  if (sh.bg === "back") { rr(-300, 1480, 1700, 900, 60, "#3a3340"); }
  if (sh.bg === "plane") { rr(-300, 1440, 1700, 900, 60, "#2d4684"); }
  if (sh.bg === "airport") { rr(330, 1120, 1000, 900, 30, "#2c5fc4"); rr(300, 1080, 1060, 90, 24, "#f4f6fb"); }
  (sh.front || []).forEach((a) => person(a, talk(a)));
  if (sh.note) { const n = sh.note, p = pop(t - wordAt(tl, sh.line, n.w)); if (p) { g.save(); g.translate(n.x, n.y); g.rotate(-0.12); text(n.t, 0, 0, 86 * p, "#ff4f4f"); g.restore(); } }
  g.restore();
  const v = g.createRadialGradient(540, 900, 700, 540, 900, 1250); v.addColorStop(0, "rgba(20,10,40,0)"); v.addColorStop(1, "rgba(20,10,40,.28)"); g.fillStyle = v; g.fillRect(0, 0, 1080, 1920);
};
