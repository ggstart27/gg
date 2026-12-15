// Рендер блочной истории в немой MP4: node render.mjs timeline.json out.mp4 [width height fps]
// timeline.json — сценарий, где у каждой сцены уже есть start и duration (секунды).
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = require('playwright'));
} catch {
  console.error('Нужен Playwright: npm i -g playwright && npx playwright install chromium');
  process.exit(1);
}

const [, , timelinePath, outPath, W = '1080', H = '1920', FPS = '30'] = process.argv;
if (!timelinePath || !outPath) {
  console.error('Использование: node render.mjs timeline.json out.mp4 [width height fps]');
  process.exit(1);
}
const width = +W, height = +H, fps = +FPS;
const root = path.dirname(fileURLToPath(import.meta.url));
const story = JSON.parse(await readFile(timelinePath, 'utf8'));
const total = story.scenes.reduce((m, s) => Math.max(m, s.start + s.duration), 0);
const frames = Math.ceil(total * fps);

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const server = createServer(async (req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const file = path.join(root, rel === '/' ? 'engine/index.html' : rel);
  if (!file.startsWith(root)) { res.writeHead(403).end(); return; }
  try {
    const body = await readFile(file);
    res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' });
    res.end(body);
  } catch { res.writeHead(404).end(); }
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const port = server.address().port;

const browser = await chromium.launch({
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage({ viewport: { width, height } });
page.on('pageerror', (e) => console.error('[page]', e.message));
await page.goto(`http://127.0.0.1:${port}/engine/index.html`);
await page.waitForFunction(() => window.engineReady === true);
await page.evaluate(([s, w, h]) => window.setupStory(s, w, h), [story, width, height]);

const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps),
  '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
  '-pix_fmt', 'yuv420p', outPath], { stdio: ['pipe', 'inherit', 'inherit'] });

const t0 = Date.now();
for (let f = 0; f < frames; f++) {
  const url = await page.evaluate((t) => { window.renderAt(t); return window.grabFrame(); }, f / fps);
  const buf = Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');
  if (!ff.stdin.write(buf)) await new Promise((ok) => ff.stdin.once('drain', ok));
  if (f % fps === 0) {
    const el = (Date.now() - t0) / 1000;
    process.stdout.write(`\r[blocky] кадр ${f}/${frames}  (${el.toFixed(0)} с)   `);
  }
}
ff.stdin.end();
await new Promise((ok, fail) => ff.on('close', (c) => (c === 0 ? ok() : fail(new Error('ffmpeg ' + c)))));
await browser.close();
server.close();
console.log(`\n[blocky] видеоряд готов: ${outPath} (${total.toFixed(1)} с, ${frames} кадров)`);
