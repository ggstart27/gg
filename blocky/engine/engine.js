// Blocky Story Engine — детерминированный рендер блочного 3D-мира по сценарию.
// API для рендера: window.setupStory(story, w, h) и window.renderAt(seconds).
import * as THREE from 'three';

// ---------------------------------------------------------------- утилиты
function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}
const col = (c, fallback = '#888') => new THREE.Color(c || fallback);
const ease = (x) => x * x * (3 - 2 * x);
const clamp01 = (x) => Math.max(0, Math.min(1, x));

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

const matCache = new Map();
function mat(color, opts = {}) {
  const key = color + JSON.stringify(opts);
  if (!matCache.has(key)) {
    matCache.set(key, new THREE.MeshLambertMaterial({ color: col(color), ...opts }));
  }
  return matCache.get(key);
}

function box(w, h, d, material, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

// ---------------------------------------------------------------- лица
const FACES = {};
function faceTexture(kind, skin) {
  const key = kind + skin;
  if (FACES[key]) return FACES[key];
  FACES[key] = canvasTex(128, 128, (g, w, h) => {
    g.fillStyle = skin; g.fillRect(0, 0, w, h);
    g.fillStyle = '#111';
    const eye = (x, y, r = 9) => { g.beginPath(); g.ellipse(x, y, r * 0.75, r, 0, 0, 7); g.fill(); };
    g.lineWidth = 7; g.lineCap = 'round'; g.strokeStyle = '#111';
    if (kind === 'shock') {
      eye(42, 50, 12); eye(86, 50, 12);
      g.beginPath(); g.ellipse(64, 92, 12, 15, 0, 0, 7); g.fill();
    } else if (kind === 'angry') {
      eye(42, 56); eye(86, 56);
      g.beginPath(); g.moveTo(28, 34); g.lineTo(54, 44); g.moveTo(100, 34); g.lineTo(74, 44); g.stroke();
      g.beginPath(); g.arc(64, 104, 18, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
    } else if (kind === 'sad') {
      eye(42, 54); eye(86, 54);
      g.beginPath(); g.arc(64, 106, 20, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
      g.fillStyle = '#4aa3ff'; g.beginPath(); g.ellipse(36, 74, 5, 9, 0, 0, 7); g.fill();
    } else if (kind === 'neutral') {
      eye(42, 54); eye(86, 54);
      g.beginPath(); g.moveTo(48, 90); g.lineTo(80, 90); g.stroke();
    } else { // happy
      eye(42, 52); eye(86, 52);
      g.beginPath(); g.arc(64, 74, 26, Math.PI * 0.15, Math.PI * 0.85); g.stroke();
    }
  });
  return FACES[key];
}

// ---------------------------------------------------------------- подписи над головой
function labelSprite(text, color = '#ffffff', bg = 'rgba(0,0,0,0.55)') {
  const tex = canvasTex(512, 160, (g, w, h) => {
    g.font = 'bold 92px "DejaVu Sans", Arial, sans-serif';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const tw = Math.min(g.measureText(text).width + 60, w);
    g.fillStyle = bg;
    g.beginPath(); g.roundRect((w - tw) / 2, 10, tw, h - 20, 36); g.fill();
    g.lineWidth = 10; g.strokeStyle = '#000'; g.strokeText(text, w / 2, h / 2 + 4);
    g.fillStyle = color; g.fillText(text, w / 2, h / 2 + 4);
  });
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false }));
  s.scale.set(3.6, 1.125, 1);
  s.renderOrder = 10;
  return s;
}

// ---------------------------------------------------------------- персонаж
// Пропорции классического блочного аватара: голова 1.2, торс 2×2×1, руки и ноги 1×2×1.
function makeCharacter(spec) {
  const skin = spec.skin || '#f5cd30';
  const root = new THREE.Group();
  const body = new THREE.Group();
  root.add(body);

  const legL = new THREE.Group(); legL.position.set(-0.5, 2, 0);
  const legR = new THREE.Group(); legR.position.set(0.5, 2, 0);
  legL.add(box(0.98, 2, 1, mat(spec.pants || '#2c3e50'), 0, -1, 0));
  legR.add(box(0.98, 2, 1, mat(spec.pants || '#2c3e50'), 0, -1, 0));
  body.add(legL, legR);

  const torso = box(2, 2, 1, mat(spec.shirt || '#e74c3c'), 0, 3, 0);
  body.add(torso);

  const armL = new THREE.Group(); armL.position.set(-1.5, 3.9, 0);
  const armR = new THREE.Group(); armR.position.set(1.5, 3.9, 0);
  armL.add(box(1, 2, 1, mat(skin), 0, -0.9, 0));
  armR.add(box(1, 2, 1, mat(skin), 0, -0.9, 0));
  // рукава
  armL.add(box(1.04, 0.8, 1.04, mat(spec.shirt || '#e74c3c'), 0, -0.3, 0));
  armR.add(box(1.04, 0.8, 1.04, mat(spec.shirt || '#e74c3c'), 0, -0.3, 0));
  body.add(armL, armR);

  const head = new THREE.Group(); head.position.set(0, 4, 0);
  const faceMat = new THREE.MeshLambertMaterial({ map: faceTexture(spec.face || 'happy', skin) });
  const sk = mat(skin);
  const headMesh = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 1.2), [sk, sk, sk, sk, faceMat, sk]);
  headMesh.position.y = 0.6; headMesh.castShadow = true;
  head.add(headMesh);
  if (spec.hair) {
    head.add(box(1.3, 0.35, 1.3, mat(spec.hair), 0, 1.28, 0));
    head.add(box(1.3, 0.7, 0.25, mat(spec.hair), 0, 0.95, -0.55));
  }
  if (spec.hat) {
    head.add(box(1.5, 0.15, 1.5, mat(spec.hat), 0, 1.3, 0));
    head.add(box(1.1, 0.6, 1.1, mat(spec.hat), 0, 1.65, 0));
  }
  body.add(head);

  if (spec.label) {
    const l = labelSprite(String(spec.label), spec.labelColor || '#ffffff');
    l.position.set(0, 6.6, 0);
    root.add(l);
  }
  const s = spec.scale || 1;
  root.scale.setScalar(s);
  return { root, body, legL, legR, armL, armR, head, spec };
}

function animateCharacter(c, t) {
  const sp = c.spec;
  const action = sp.action || 'idle';
  const speed = sp.speed ?? (action === 'run' ? 6 : 3);
  const dir = THREE.MathUtils.degToRad(sp.dir ?? 0);
  let x = sp.x ?? 0, z = sp.z ?? 0, y = 0;
  let legSwing = 0, armSwing = 0, bob = 0;
  c.armL.rotation.set(0, 0, 0); c.armR.rotation.set(0, 0, 0);
  c.head.rotation.set(0, 0, 0); c.body.rotation.set(0, 0, 0);

  if (action === 'walk' || action === 'run') {
    const f = action === 'run' ? 11 : 7;
    legSwing = Math.sin(t * f) * (action === 'run' ? 0.9 : 0.6);
    armSwing = -legSwing;
    bob = Math.abs(Math.sin(t * f)) * 0.15;
    x += Math.sin(dir) * speed * t;
    z += Math.cos(dir) * speed * t;
  } else if (action === 'jump') {
    const p = (t * 1.4) % 1;
    y = Math.sin(p * Math.PI) * 3;
    c.armL.rotation.z = -2.6 * Math.sin(p * Math.PI);
    c.armR.rotation.z = 2.6 * Math.sin(p * Math.PI);
  } else if (action === 'wave') {
    c.armR.rotation.z = 2.6 + Math.sin(t * 9) * 0.35;
  } else if (action === 'dance') {
    c.body.rotation.y = Math.sin(t * 4) * 0.5;
    c.armL.rotation.z = -1.4 - Math.sin(t * 8) * 0.8;
    c.armR.rotation.z = 1.4 + Math.sin(t * 8 + 1) * 0.8;
    y = Math.abs(Math.sin(t * 8)) * 0.4;
  } else if (action === 'sad') {
    c.head.rotation.x = 0.35;
    c.armL.rotation.z = 0.08; c.armR.rotation.z = -0.08;
    bob = Math.sin(t * 2) * 0.03;
  } else if (action === 'point') {
    c.armR.rotation.x = -1.5;
  } else if (action === 'shock') {
    c.armL.rotation.z = -2.4; c.armR.rotation.z = 2.4;
    c.body.position.x = Math.sin(t * 40) * 0.04;
  } else if (action === 'fall') {
    c.body.rotation.x = -Math.PI / 2 * ease(clamp01(t * 1.5));
  } else if (action === 'sit') {
    c.legL.rotation.x = c.legR.rotation.x = -Math.PI / 2;
    y = -1.9;
  } else { // idle
    c.armL.rotation.z = -0.05 - Math.sin(t * 2) * 0.04;
    c.armR.rotation.z = 0.05 + Math.sin(t * 2) * 0.04;
    bob = Math.sin(t * 2) * 0.04;
  }
  if (action !== 'sit') {
    c.legL.rotation.x = legSwing; c.legR.rotation.x = -legSwing;
  }
  if (action === 'walk' || action === 'run') {
    c.armL.rotation.x = armSwing; c.armR.rotation.x = -armSwing;
  }
  c.root.position.set(x, y + bob, z);
  c.root.rotation.y = dir;
}

// ---------------------------------------------------------------- окружение
const TIMES = {
  day:    { top: '#4aa8ff', bottom: '#cfeaff', sun: 1.25, hemi: 1.1, fog: '#cfeaff', windows: '#bfe3ff' },
  sunset: { top: '#ff7e5f', bottom: '#feb47b', sun: 0.9, hemi: 0.8, fog: '#f8b58a', windows: '#ffe8a3' },
  night:  { top: '#0b1026', bottom: '#2b3a67', sun: 0.25, hemi: 0.45, fog: '#1b2546', windows: '#ffd75e' },
};

function skyTexture(top, bottom) {
  return canvasTex(4, 256, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, top); gr.addColorStop(1, bottom);
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
}

function groundTexture(base, line) {
  const t = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    g.strokeStyle = line; g.lineWidth = 3; g.strokeRect(0, 0, w, h);
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(60, 60);
  return t;
}

const HOUSE_COLORS = ['#e74c3c', '#3498db', '#f1c40f', '#9b59b6', '#1abc9c', '#e67e22', '#ecf0f1', '#95a5a6'];

function house(r, x, z, rot, windowColor) {
  const g = new THREE.Group();
  const w = 8 + Math.floor(r() * 5), h = 6 + Math.floor(r() * 5), d = 8;
  g.add(box(w, h, d, mat(HOUSE_COLORS[Math.floor(r() * HOUSE_COLORS.length)]), 0, h / 2, 0));
  g.add(box(w + 1, 1, d + 1, mat('#5d4037'), 0, h + 0.5, 0));
  g.add(box(w - 2, 1, d - 2, mat('#6d4c41'), 0, h + 1.5, 0));
  g.add(box(1.8, 3.2, 0.3, mat('#6d4c41'), 0, 1.6, d / 2 + 0.05));
  const wm = mat(windowColor, { emissive: col(windowColor), emissiveIntensity: 0.25 });
  for (const wx of [-w / 2 + 1.8, w / 2 - 1.8]) {
    g.add(box(1.6, 1.6, 0.25, wm, wx, h * 0.55, d / 2 + 0.05));
  }
  g.position.set(x, 0, z); g.rotation.y = rot;
  return g;
}

function tower(r, x, z, windowColor) {
  const g = new THREE.Group();
  const w = 9 + r() * 5, h = 18 + r() * 26, d = 9 + r() * 5;
  g.add(box(w, h, d, mat(['#607d8b', '#78909c', '#455a64', '#8d6e63', '#546e7a'][Math.floor(r() * 5)]), 0, h / 2, 0));
  const wm = mat(windowColor, { emissive: col(windowColor), emissiveIntensity: 0.35 });
  for (let yy = 3; yy < h - 2; yy += 3.2) {
    for (let xx = -w / 2 + 1.6; xx < w / 2 - 1; xx += 2.4) {
      if (r() > 0.25) g.add(box(1.2, 1.6, 0.2, wm, xx, yy, d / 2 + 0.05));
    }
  }
  g.position.set(x, 0, z);
  return g;
}

function tree(r, x, z) {
  const g = new THREE.Group();
  const h = 3 + r() * 2;
  g.add(box(1, h, 1, mat('#6d4c41'), 0, h / 2, 0));
  const green = ['#2ecc71', '#27ae60', '#3fae49'][Math.floor(r() * 3)];
  g.add(box(4, 3, 4, mat(green), 0, h + 1.2, 0));
  g.add(box(2.6, 1.6, 2.6, mat(green), 0, h + 3.2, 0));
  g.position.set(x, 0, z);
  return g;
}

function prop(p) {
  const g = new THREE.Group();
  const type = p.type;
  if (type === 'coin') {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.25, 24),
      mat('#ffd400', { emissive: col('#ffb300'), emissiveIntensity: 0.35 }));
    m.rotation.x = Math.PI / 2; m.position.y = 1.6; g.add(m);
    g.userData.spin = m;
  } else if (type === 'crate') {
    g.add(box(2, 2, 2, mat('#a1662f'), 0, 1, 0));
  } else if (type === 'car') {
    const c = p.color || '#e53935';
    g.add(box(4, 1.4, 7, mat(c), 0, 1.2, 0));
    g.add(box(3.4, 1.2, 3.6, mat('#bbdefb'), 0, 2.5, -0.4));
    for (const [wx, wz] of [[-2, 2.2], [2, 2.2], [-2, -2.2], [2, -2.2]]) {
      g.add(box(0.6, 1.2, 1.2, mat('#222'), wx, 0.6, wz));
    }
  } else if (type === 'sign') {
    g.add(box(0.4, 4, 0.4, mat('#6d4c41'), 0, 2, 0));
    const tex = canvasTex(512, 256, (cx, w, h) => {
      cx.fillStyle = p.color || '#fff8e1'; cx.fillRect(0, 0, w, h);
      cx.strokeStyle = '#5d4037'; cx.lineWidth = 16; cx.strokeRect(0, 0, w, h);
      cx.fillStyle = '#222'; cx.font = 'bold 72px "DejaVu Sans", Arial';
      cx.textAlign = 'center'; cx.textBaseline = 'middle';
      cx.fillText(p.text || '', w / 2, h / 2, w - 40);
    });
    const board = new THREE.Mesh(new THREE.BoxGeometry(5, 2.5, 0.3),
      [mat('#5d4037'), mat('#5d4037'), mat('#5d4037'), mat('#5d4037'),
        new THREE.MeshLambertMaterial({ map: tex }), mat('#5d4037')]);
    board.position.y = 4.6; board.castShadow = true; g.add(board);
  } else if (type === 'portal') {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(3, 0.5, 12, 32),
      mat(p.color || '#b388ff', { emissive: col(p.color || '#7c4dff'), emissiveIntensity: 0.8 }));
    ring.position.y = 3.5; g.add(ring);
    g.userData.spin = ring;
  }
  g.position.set(p.x ?? 0, 0, p.z ?? 0);
  g.rotation.y = THREE.MathUtils.degToRad(p.dir ?? 0);
  return g;
}

function buildWorld(scene, sc, seed) {
  const r = rng(seed);
  const time = TIMES[sc.time] || TIMES.day;
  scene.background = skyTexture(time.top, time.bottom);
  scene.fog = new THREE.Fog(col(time.fog), 60, 190);

  scene.add(new THREE.HemisphereLight(0xffffff, 0x556655, time.hemi));
  const sun = new THREE.DirectionalLight(0xffffff, time.sun);
  sun.position.set(30, 60, 25);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 160 });
  scene.add(sun);

  const setting = sc.setting || 'town';
  const groundColor = setting === 'city' ? '#7f8c8d' : setting === 'room' ? '#b08968' : '#4caf50';
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(500, 500),
    new THREE.MeshLambertMaterial({ map: groundTexture(groundColor, 'rgba(0,0,0,0.12)') }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
  scene.add(ground);

  if (setting === 'room') {
    const wallC = sc.wall || '#f3e5ab';
    scene.add(box(40, 14, 1, mat(wallC), 0, 7, -14));
    scene.add(box(1, 14, 40, mat(wallC), -18, 7, 0));
    scene.add(box(1, 14, 40, mat(wallC), 18, 7, 0));
    scene.add(box(6, 3, 3, mat('#8d6e63'), -10, 1.5, -10));          // стол
    scene.add(box(4, 5, 0.3, mat('#90caf9', { emissive: col('#90caf9'), emissiveIntensity: 0.4 }), 8, 7, -13.4)); // окно
    scene.background = skyTexture(time.top, time.bottom);
    scene.fog = null;
    return;
  }
  if (setting !== 'park') {
    // дорога
    scene.add(box(500, 0.05, 10, mat('#37474f'), 0, 0.03, -14));
    for (let x = -240; x < 240; x += 8) scene.add(box(3, 0.06, 0.4, mat('#fdd835'), x, 0.05, -14));
  }
  if (setting === 'town') {
    for (let i = -5; i <= 5; i++) {
      scene.add(house(r, i * 15 + r() * 3, -32 - r() * 4, 0, time.windows));
      if (r() > 0.4) scene.add(tree(r, i * 15 + 7, -22));
      if (r() > 0.35) scene.add(house(r, i * 16 + r() * 4, 26 + r() * 6, Math.PI, time.windows));
    }
  } else if (setting === 'city') {
    for (let i = -7; i <= 7; i++) {
      scene.add(tower(r, i * 15, -34 - r() * 8, time.windows));
      if (r() > 0.3) scene.add(tower(r, i * 15 + 6, 30 + r() * 10, time.windows));
    }
  } else if (setting === 'park') {
    for (let i = 0; i < 40; i++) {
      const x = (r() - 0.5) * 160, z = (r() - 0.5) * 160;
      if (Math.abs(x) < 12 && Math.abs(z) < 12) continue;
      scene.add(tree(r, x, z));
    }
    scene.add(box(5, 0.5, 1.6, mat('#8d6e63'), 8, 1.5, -6));        // скамейка
    scene.add(box(0.4, 1.5, 1.4, mat('#5d4037'), 6, 0.75, -6));
    scene.add(box(0.4, 1.5, 1.4, mat('#5d4037'), 10, 0.75, -6));
  }
  // облака
  if (sc.time !== 'night') {
    for (let i = 0; i < 10; i++) {
      const c = box(8 + r() * 10, 2, 5 + r() * 5, mat('#ffffff'), (r() - 0.5) * 200, 45 + r() * 15, -60 - r() * 60);
      c.castShadow = false; scene.add(c);
    }
  } else {
    for (let i = 0; i < 120; i++) {
      const s = box(0.4, 0.4, 0.4, new THREE.MeshBasicMaterial({ color: 0xffffff }),
        (r() - 0.5) * 300, 40 + r() * 60, -100 - r() * 40);
      s.castShadow = false; scene.add(s);
    }
  }
}

// ---------------------------------------------------------------- камера
function placeCamera(cam, sc, t, dur, targetPos) {
  const p = clamp01(t / Math.max(dur, 0.01));
  const tgt = targetPos.clone().add(new THREE.Vector3(0, 3.2, 0));
  const mode = sc.camera || 'orbit';
  let pos;
  if (mode === 'wide') {
    pos = tgt.clone().add(new THREE.Vector3(-10 + p * 8, 9, 20));
    tgt.y = 2.5;
  } else if (mode === 'push') {
    const d = 22 - ease(p) * 12;
    pos = tgt.clone().add(new THREE.Vector3(0, 2 + d * 0.15, d));
  } else if (mode === 'closeup') {
    pos = tgt.clone().add(new THREE.Vector3(Math.sin(p * 0.6) * 1.5, 1.6, 11 - p * 1.5));
    tgt.y += 0.9;
  } else if (mode === 'follow') {
    pos = tgt.clone().add(new THREE.Vector3(6, 5, 14));
  } else if (mode === 'top') {
    pos = tgt.clone().add(new THREE.Vector3(0.01, 40 - p * 8, 6));
  } else if (mode === 'low') {
    pos = tgt.clone().add(new THREE.Vector3(-4 + p * 8, -2.4, 9));
    tgt.y += 2;
  } else { // orbit
    const a = -0.6 + p * 1.2;
    pos = tgt.clone().add(new THREE.Vector3(Math.sin(a) * 16, 6, Math.cos(a) * 16));
  }
  cam.position.copy(pos);
  cam.lookAt(tgt);
}

// ---------------------------------------------------------------- состояние
let renderer, camera, scene, story, built = -1, actors = [], props = [];

window.setupStory = (s, w, h) => {
  story = s;
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(w, h);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  document.body.appendChild(renderer.domElement);
  camera = new THREE.PerspectiveCamera(w < h ? 62 : 45, w / h, 0.1, 600);
  return true;
};

function buildScene(i) {
  scene = new THREE.Scene();
  const sc = story.scenes[i];
  buildWorld(scene, sc, (story.seed || 7) * 100 + (sc.seed ?? i));
  actors = (sc.actors || []).map((a) => {
    const c = makeCharacter(a);
    scene.add(c.root);
    return c;
  });
  props = (sc.props || []).map((p) => {
    const g = prop(p);
    scene.add(g);
    return g;
  });
  built = i;
}

window.renderAt = (tGlobal) => {
  let i = story.scenes.findIndex((s) => tGlobal >= s.start && tGlobal < s.start + s.duration);
  if (i < 0) i = story.scenes.length - 1;
  if (i !== built) buildScene(i);
  const sc = story.scenes[i];
  const t = tGlobal - sc.start;
  actors.forEach((c) => animateCharacter(c, t));
  props.forEach((g) => { if (g.userData.spin) g.userData.spin.rotation.z = t * 3; });
  const focus = actors[sc.focus ?? 0];
  placeCamera(camera, sc, t, sc.duration, focus ? focus.root.position : new THREE.Vector3());
  renderer.render(scene, camera);
  return i;
};

window.grabFrame = (q = 0.92) => renderer.domElement.toDataURL('image/jpeg', q);
window.engineReady = true;
