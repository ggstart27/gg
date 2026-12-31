// node tools/render.mjs <project.json> [--stills t1,t2|auto] [--jobs 4] [--fps 30]
import { createRequire } from "module"; import { spawn, execFileSync } from "child_process"; import fs from "fs"; import path from "path"; import { build } from "esbuild";
let chromium; try { ({ chromium } = createRequire(import.meta.url)("playwright")); } catch { ({ chromium } = createRequire(path.join(execFileSync("npm", ["root", "-g"]).toString().trim(), "x.js"))("playwright")); }
const root = path.resolve(import.meta.dirname, ".."), a = process.argv.slice(2), opt = (n, d) => (a.includes(n) ? a[a.indexOf(n) + 1] : d);
const proj = JSON.parse(fs.readFileSync(a[0])), dir = `${root}/build/${proj.id}`, tl = JSON.parse(fs.readFileSync(`${dir}/timeline.json`)), fps = +opt("--fps", 30), jobs = +opt("--jobs", 4);
await build({ entryPoints: [`${root}/engine/main.js`], bundle: true, format: "iife", outfile: `${dir}/bundle.js`, loader: { ".woff2": "dataurl" }, logLevel: "error" });
fs.writeFileSync(`${dir}/index.html`, `<!doctype html><meta charset=utf8><body><script src="bundle.js"></script>`);
const open = async () => { const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await b.newPage(); p.on("pageerror", (e) => console.error("JS:", e.message)); await p.goto(`file://${dir}/index.html`); await p.evaluate(([x, y]) => window.init(x, y), [proj, tl]); return [b, p]; };
const t0 = Date.now(), stills = opt("--stills");
if (stills) {
  const [b, p] = await open(), T = stills === "auto" ? (await p.evaluate(() => window.shotTimes)).map(([s, e]) => s + (e - s) * 0.6) : stills[0] === "#" ? await p.evaluate((l) => l.map((i) => window.shotTimes[i]), stills.slice(1).split(",").map(Number)).then((l) => l.map(([s, e]) => s + (e - s) * 0.6)) : stills.split(",").map(Number); // #3,7 = середина кадров 3 и 7
  fs.rmSync(`${dir}/stills`, { recursive: true, force: true }); fs.mkdirSync(`${dir}/stills`);
  for (const [i, t] of T.entries()) fs.writeFileSync(`${dir}/stills/${String(i).padStart(3, "0")}.jpg`, Buffer.from(await p.evaluate((t) => window.frame(t), t), "base64"));
  await b.close(); console.log(`${T.length} кадров, ${((Date.now() - t0) / T.length / 1000).toFixed(2)} с/кадр`);
} else {
  const N0 = Math.round(+opt("--from", 0) * fps), N = Math.round(Math.min(tl.total, +opt("--to", tl.total)) * fps) - N0, parts = [], res = a.includes("--from") ? "patch" : "video"; // --from/--to: перерендер куска
  await Promise.all([...Array(jobs).keys()].map(async (j) => {
    const f0 = N0 + Math.floor((N * j) / jobs), f1 = N0 + Math.floor((N * (j + 1)) / jobs), out = `${dir}/${res}-part${j}.mp4`; parts[j] = `file '${out}'`;
    const [b, p] = await open(), ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", fps, "-i", "-", "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-threads", "1", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], { stdio: ["pipe", "inherit", "inherit"] });
    const done = new Promise((r, x) => ff.on("close", (c) => (c ? x(new Error("ffmpeg " + c)) : r())));
    for (let f = f0; f < f1; f++) { const d = Buffer.from(await p.evaluate((t) => window.frame(t), f / fps), "base64"); if (!ff.stdin.write(d)) await new Promise((r) => ff.stdin.once("drain", r)); if (j === 0 && (f - f0) % 100 === 0) console.log(`${Math.round((100 * (f - f0)) / (f1 - f0))}%`); }
    ff.stdin.end(); await done; await b.close();
  }));
  fs.writeFileSync(`${dir}/parts.txt`, parts.join("\n")); execFileSync("ffmpeg", ["-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", `${dir}/parts.txt`, "-c", "copy", `${dir}/${res}.mp4`]);
  console.log(`видео: ${N} кадров за ${((Date.now() - t0) / 1000).toFixed(0)} с`);
}
