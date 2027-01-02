// Общее для всех шаблонов: лицо, субтитры, выбор кадра по времени.
export const INK = "#14101a";
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, k) => a + (b - a) * k;
export const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const pop = (t) => (t < 0 ? 0 : t < 0.1 ? lerp(0.5, 1.18, t / 0.1) : t < 0.2 ? lerp(1.18, 1, (t - 0.1) / 0.1) : 1);

// брови: [внутр, внешн] сдвиг, рот, размер глаз, взгляд
const F = {
  neutral: { b: [0, 0], m: "line" }, smile: { b: [-4, 0], m: "smile" }, grin: { b: [-9, -3], m: "big" },
  laugh: { b: [-12, -4], m: "big", closed: 1 }, smug: { b: [5, -7], m: "smirk", lid: 1 }, worried: { b: [-13, 7], m: "frown" },
  sad: { b: [-15, 9], m: "frown", ly: 5 }, cry: { b: [-16, 9], m: "wavy", tears: 1 }, angry: { b: [12, -7], m: "line" },
  shocked: { b: [-18, -18], m: "o", e: 1.3 }, suspicious: { b: [9, -5], m: "smirk", lid: 1, lx: 7 }, nervous: { b: [-12, 6], m: "wavy", sweat: 1 },
  bored: { b: [2, 2], m: "line", lid: 1 }, up: { b: [-12, -8], m: "o", ly: -12, e: 1.1 },
};
/** Лицо в квадрате 256x256 (центр 128,128). */
export function drawFace(g, expr, talk, blink) {
  const p = F[expr] || F.neutral;
  g.save(); g.lineCap = g.lineJoin = "round"; g.strokeStyle = g.fillStyle = INK;
  for (const i of [0, 1]) {
    const x = i ? 172 : 84, y = 116, s = i ? -1 : 1;
    if (blink || p.closed) {
      g.lineWidth = 10; g.beginPath();
      if (p.closed) { g.moveTo(x - 19, y + 6); g.quadraticCurveTo(x, y - 18, x + 19, y + 6); } else { g.moveTo(x - 17, y + 2); g.lineTo(x + 17, y + 2); }
      g.stroke();
    } else {
      const e = p.e || 1;
      g.fillStyle = "#fff"; g.lineWidth = 6; g.beginPath(); g.ellipse(x, y, 25 * e, 30 * e, 0, 0, 7); g.fill(); g.stroke();
      g.save(); g.clip();
      g.fillStyle = INK; g.beginPath(); g.arc(x + s * 4 + (p.lx || 0), y + 4 + (p.ly || 0), 14, 0, 7); g.fill();
      g.fillStyle = "#fff"; g.beginPath(); g.arc(x + s * 4 - 5 + (p.lx || 0), y - 2 + (p.ly || 0), 5, 0, 7); g.fill();
      if (p.lid) { g.fillStyle = "rgba(60,30,30,.35)"; g.fillRect(x - 40, y - 42, 80, 32); g.fillStyle = INK; g.fillRect(x - 40, y - 13, 80, 6); }
      g.restore();
    }
    g.fillStyle = INK; const by = 66, xi = x + 21 * s, xo = x - 25 * s;
    g.beginPath(); g.moveTo(xo, by + p.b[1]); g.lineTo(xi, by + p.b[0]); g.lineTo(xi, by + 12 + p.b[0]); g.lineTo(xo, by + 9 + p.b[1]); g.fill();
    if (p.tears) { g.fillStyle = "#6cc5ff"; g.fillRect(x - 9, y + 30, 18, 80); }
  }
  const y = 192, m = talk ? "talk" : p.m; g.lineWidth = 10; g.fillStyle = INK; g.beginPath();
  if (m === "line") { g.moveTo(104, y); g.lineTo(152, y); g.stroke(); }
  if (m === "smile") { g.moveTo(92, y - 8); g.quadraticCurveTo(128, y + 24, 164, y - 8); g.stroke(); }
  if (m === "smirk") { g.moveTo(100, y + 3); g.quadraticCurveTo(142, y + 10, 164, y - 13); g.stroke(); }
  if (m === "frown") { g.moveTo(98, y + 11); g.quadraticCurveTo(128, y - 15, 158, y + 11); g.stroke(); }
  if (m === "wavy") { g.moveTo(92, y); g.bezierCurveTo(108, y - 16, 116, y + 16, 128, y); g.bezierCurveTo(140, y - 16, 150, y + 16, 164, y); g.stroke(); }
  if (m === "o") { g.ellipse(128, y + 4, 17, 24, 0, 0, 7); g.fill(); }
  if (m === "big") { g.moveTo(86, y - 17); g.lineTo(170, y - 17); g.quadraticCurveTo(166, y + 34, 128, y + 36); g.quadraticCurveTo(90, y + 34, 86, y - 17); g.fill(); g.fillStyle = "#fff"; g.fillRect(97, y - 14, 62, 12); g.fillStyle = "#e4566a"; g.beginPath(); g.ellipse(128, y + 24, 22, 9, 0, 0, 7); g.fill(); }
  if (m === "talk") { g.ellipse(128, y + 2, 26, 8 + 17 * talk, 0, 0, 7); g.fill(); g.fillStyle = "#e4566a"; g.beginPath(); g.ellipse(128, y + 4 + 10 * talk, 15, 6 * talk, 0, 0, 7); g.fill(); }
  if (p.sweat) { g.fillStyle = "#6cc5ff"; g.lineWidth = 5; g.beginPath(); g.moveTo(222, 40); g.quadraticCurveTo(242, 80, 222, 84); g.quadraticCurveTo(202, 80, 222, 40); g.fill(); g.stroke(); }
  g.restore();
}

/** Плоский список кадров с абсолютным временем. */
export function flatten(proj, tl) {
  const shots = [];
  proj.lines.forEach((ln, i) => ln.shots.forEach((s) => {
    const w = tl.lines[i].words;
    shots.push({ ...s, line: i, s: s.w ? w[Math.min(s.w, w.length - 1)].s - 0.04 : i ? tl.lines[i].s - 0.04 : 0 });
  }));
  shots.forEach((s, i) => { s.e = shots[i + 1]?.s ?? tl.total; s.i = i; });
  return shots;
}
export const wordAt = (tl, line, w) => { const a = tl.lines[line].words; return a[Math.min(w, a.length - 1)].s; };
export const voiced = (tl, line, t) => tl.lines[line].words.some((w) => t >= w.s && t < w.e);

/** Субтитры: 1-3 слова, активное слово жёлтое. Держим выше нижней зоны интерфейса Shorts. */
export function makeCaptions(tl) {
  const ch = [];
  for (const l of tl.lines) {
    let cur = [];
    for (const w of l.words) {
      cur.push(w); const len = cur.reduce((a, x) => a + x.t.length, 0);
      if (cur.length === 3 || len > 13 || /[.,!?:]$/.test(w.t.replace(/»/g, ""))) { ch.push(cur); cur = []; }
    }
    if (cur.length) ch.push(cur);
  }
  return (g, t, y = 1395) => {
    let k = -1; for (let i = 0; i < ch.length; i++) if (ch[i][0].s <= t + 0.02) k = i;
    if (k < 0) return; const c = ch[k]; if (t > c.at(-1).e + 0.45) return;
    const txt = c.map((w) => w.t.replace(/[«»,.:]/g, "").toUpperCase());
    g.save(); g.textBaseline = "middle"; g.lineJoin = "round"; g.textAlign = "left";
    let fs = 104; g.font = `900 ${fs}px Rubik`; const sp = 28;
    let W = txt.reduce((a, x) => a + g.measureText(x).width, 0) + sp * (txt.length - 1);
    if (W > 900) { fs = fs * 900 / W; g.font = `900 ${fs}px Rubik`; W = txt.reduce((a, x) => a + g.measureText(x).width, 0) + sp * (txt.length - 1); }
    const p = lerp(0.86, 1, smooth((t - c[0].s + 0.02) / 0.09));
    g.translate(540, y); g.scale(p, p); let x = -W / 2;
    txt.forEach((s, i) => {
      const on = t >= c[i].s - 0.02 && (i === c.length - 1 || t < c[i + 1].s - 0.02);
      g.strokeStyle = "#0d0a12"; g.lineWidth = fs * 0.24; g.strokeText(s, x, 6); g.strokeText(s, x, 0);
      g.fillStyle = on ? "#ffe22e" : "#fff"; g.fillText(s, x, 0); x += g.measureText(s).width + sp;
    });
    g.restore();
  };
}

/** По одному слову, белое с чёрной обводкой; ключевое слово (shout) крупное, жёлтое, со встряской. */
export function oneWord(proj, tl) {
  const ws = []; tl.lines.forEach((l, i) => l.words.forEach((w, j) => { const next = l.words[j + 1]; ws.push({ ...w, big: (proj.shout || []).includes(w.t.toLowerCase().replace(/[^а-яё]/g, "")) && proj.lines[i].v === "n", end: next ? next.s : Math.min(w.e + 0.35, l.e) }); }));
  return (g, t) => {
    const w = ws.findLast((x) => x.s - 0.03 <= t); if (!w || t > w.end) return;
    const a = t - w.s + 0.03, txt = w.t.replace(/[«».,:—]/g, "").toUpperCase(); if (!txt) return;
    let f = w.big ? 210 : 122; g.save(); g.font = `900 ${f}px Rubik`; const W = g.measureText(txt).width, M = w.big ? 960 : 860; if (W > M) f *= M / W; g.font = `900 ${f}px Rubik`;
    const k = a < 0.07 ? lerp(w.big ? 0.4 : 0.72, w.big ? 1.18 : 1.06, a / 0.07) : a < 0.14 ? lerp(w.big ? 1.18 : 1.06, 1, (a - 0.07) / 0.07) : 1;
    g.translate(540, w.big ? 1390 : 1345); if (w.big) g.rotate(-0.07 + Math.sin(t * 50) * 0.02 * Math.exp(-a * 6)); g.scale(k, k);
    g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.strokeStyle = "#0d0b12"; g.lineWidth = f * 0.2; g.shadowColor = "rgba(0,0,0,.45)"; g.shadowBlur = 16; g.shadowOffsetY = 8; g.strokeText(txt, 0, 0); g.shadowColor = "transparent";
    g.fillStyle = w.big ? "#ffe02e" : "#fff"; g.fillText(txt, 0, 0); g.restore();
  };
}

/** Строчными, по одному слову, как в живых Roblox-историях; слова из proj.shout жёлтые. */
export function lowWord(proj, tl) {
  const ws = []; tl.lines.forEach((l) => l.words.forEach((w, j) => ws.push({ ...w, end: l.words[j + 1]?.s ?? Math.min(w.e + 0.3, l.e) })));
  return (g, t) => {
    const w = ws.findLast((x) => x.s - 0.03 <= t); if (!w || t > w.end) return;
    const a = t - w.s + 0.03, txt = w.t.replace(/[«».,:—!]/g, "").toLowerCase(); let f = proj.capf || 104; g.save(); g.font = `900 ${f}px Rubik`; const W = g.measureText(txt).width; if (W > 880) f *= 880 / W; g.font = `900 ${f}px Rubik`;
    const k = a < 0.06 ? lerp(0.8, 1.06, a / 0.06) : a < 0.12 ? lerp(1.06, 1, (a - 0.06) / 0.06) : 1; g.translate(540, 1350); g.scale(k, k); g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.strokeStyle = "#050507"; g.lineWidth = f * 0.21;
    g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 14; g.shadowOffsetY = 9; g.strokeText(txt, 0, 0); g.shadowColor = "transparent"; g.fillStyle = (proj.red || []).includes(txt) ? "#ff4d42" : (proj.shout || []).includes(txt) ? "#ffe02e" : "#fff"; g.fillText(txt, 0, 0); g.restore();
  };
}
