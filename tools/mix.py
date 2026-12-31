"""Звук: синтезированные эффекты и музыка (без чужих прав) + приглушение под голос -> mix.wav, -14 LUFS."""
import json, sys, pathlib, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
SR = 48000; ROOT = pathlib.Path(__file__).resolve().parent.parent
proj = json.load(open(sys.argv[1], encoding="utf-8")); b = ROOT / "build" / proj["id"]
tl = json.load(open(b / "timeline.json", encoding="utf-8")); voice, _ = sf.read(b / "voice.wav"); N = int(tl["total"] * SR)
voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]; R = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
dec = lambda x, d, a=0.003: np.minimum(1, x / a) * np.exp(-x / d)
osc = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
def band(d, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), R.standard_normal(int(d * SR)))
def tone(f, d, x=None, h=(1, .4, .15)): x = T(d * 5) if x is None else x; return sum(a * np.sin(2 * np.pi * f * (i + 1) * x) for i, a in enumerate(h)) * dec(x, d)
def seq(fs, step, d): out = np.zeros(int((len(fs) * step + d * 5) * SR)); [out.__setitem__(slice(int(i * step * SR), int(i * step * SR) + len(tone(f, d))), out[int(i * step * SR):int(i * step * SR) + len(tone(f, d))] + tone(f, d)) for i, f in enumerate(fs)]; return out
def fx(n):
    if n == "ding": return tone(1318, .16) * .5
    if n == "pop": x = T(.2); return osc(900 * np.exp(-x * 12) + 350) * dec(x, .05)
    if n == "click": x = T(.12); return (band(.12, 1500, 9000) * dec(x, .008, .0005) * 1.3 + tone(2100, .02, x)) * .9
    if n == "fanfare": return seq([523, 659, 784, 1047], .085, .16) * .42
    if n == "sad": return seq([392, 370, 349, 294], .17, .16) * .42
    if n == "boing": x = T(.6); return osc(210 + 170 * np.sin(2 * np.pi * 8 * x) * np.exp(-x * 4)) * dec(x, .22) * .6
    if n == "thump": x = T(.5); return osc(62 * (1 + 2.5 * np.exp(-x * 32))) * dec(x, .15) * 1.3
    if n == "boom": x = T(1.6); return osc(44 * (1 + 2 * np.exp(-x * 18))) * dec(x, .55) * 1.2 + band(1.6, 60, 400) * dec(x, .3) * .25
    if n == "whoosh": x = T(.45); return band(.45, 500, 5000) * np.sin(np.pi * x / .45) ** 2 * .45
    if n == "scratch": x = T(.45); return osc(1500 + 1100 * np.sin(2 * np.pi * 5 * x)) * band(.45, 700, 7000) * dec(x, .2) * 1.1
    if n == "brake": x = T(.8); return (osc(1650 - 420 * x + 25 * np.sin(2 * np.pi * 31 * x)) * .22 + band(.8, 1200, 5000) * .16) * np.minimum(1, x / .04) * np.clip((.8 - x) / .2, 0, 1)
    if n == "meow": x = T(.7); return sum(a * osc((520 + 330 * np.sin(np.pi * x / .7)) * k) for k, a in [(1, .5), (2, .35), (3, .2)]) * np.sin(np.pi * x / .7) * .5
    if n == "applause": x = T(2.2); e = np.zeros(len(x)); [e.__setitem__(slice(i, i + 900), np.maximum(e[i:i + 900], np.exp(-np.arange(len(e[i:i + 900])) / 260))) for i in R.integers(0, len(x) - 10, 190)]; return band(2.2, 900, 5000) * e * np.sin(np.pi * x / 2.2) ** .6 * .7
    if n == "rain": x = T(4); return band(4, 1200, 9000) * .13 * np.minimum(1, x / .2) * np.clip((4 - x) / .8, 0, 1)
    if n == "plane": x = T(2.6); return band(2.6, 90, 900) * np.sin(np.pi * x / 2.6) * .55
    if n == "wave": x = T(2.6); return band(2.6, 300, 4000) * np.sin(np.pi * x / 2.6) ** 2 * .3
    if n == "splash": x = T(2); return band(2, 150, 6500) * dec(x, .5, .12) * .95
    raise SystemExit(f"неизвестный эффект: {n}")
sfx = np.zeros(N + 6 * SR)
def put(buf, y, t, g=1.0): i = max(0, int(t * SR)); y = y[:max(0, len(buf) - i)]; buf[i:i + len(y)] += y * g
for l, tm in zip(proj["lines"], tl["lines"]):
    for s in l.get("sfx", []): put(sfx, fx(s["n"]), tm["words"][min(s["w"], len(tm["words"]) - 1)]["s"] - .03, .55)
    for s in l["shots"][1:]: put(sfx, fx("whoosh"), tm["words"][min(s.get("w", 0), len(tm["words"]) - 1)]["s"] - .22, .16)
# музыка: щипковые аккорды + бас + лёгкие ударные
mus = np.zeros(N + 6 * SR); quirky = proj.get("music") == "quirky"; bpm = 112 if quirky else 124; q = 60 / bpm / 2
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [52, 56, 59]] if quirky else [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
mel = [[4, None, 2, 1, None, 2, 4, None], [None, 2, None, 5, 4, None, 2, None]] if quirky else [[3, None, 4, 5, None, 4, 3, None], [5, None, 4, None, 3, 4, None, 2]]
pl = {}
def pluck(m, d=.16): return pl.setdefault((m, d), tone(hz(m), d, None, (1, .55, .3, .14)))
kick, hat, clap = fx("thump") * .5, band(.05, 7000, 16000) * dec(T(.05), .012) * .35, band(.12, 1000, 4500) * dec(T(.12), .035) * .5
step = 0
while step * q < tl["total"]:
    t = step * q; bar, i = divmod(step, 8); c = prog[bar % 4]; sc = c + [n + 12 for n in c]
    if i in (0, 4) or (not quirky and i == 6): put(mus, pluck(c[0] - 12, .24), t, .55)
    if i % 2: [put(mus, pluck(n + 12, .07), t, .17) for n in c]
    n = mel[(bar // 2) % 2][i]
    if n is not None and bar % 8 != 7: put(mus, pluck(sc[n] + 12, .13), t, .24)
    if bar >= 2: put(mus, hat, t, .3); put(mus, kick, t, .6) if i in (0, 4) else None; put(mus, clap, t, .35) if i in (2, 6) else None
    step += 1
act = uniform_filter1d(maximum_filter1d((np.abs(voice) > .02).astype(float), int(.3 * SR)), int(.12 * SR))
g = 10 ** ((-10 - 7 * act) / 20)
for l, tm in zip(proj["lines"], tl["lines"]):
    if l.get("hush"): g[int(tm["s"] * SR):int(tm["e"] * SR)] = 0
g = uniform_filter1d(g, int(.12 * SR)); g[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))
mix = np.stack([voice * 1.5 + mus[:N] * g + sfx[:N] * .6] * 2, 1); sf.write(b / "raw.wav", mix / max(1, np.abs(mix).max()), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", b / "raw.wav", "-af", "acompressor=threshold=-16dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), b / "mix.wav"], check=True)
print("звук готов")
