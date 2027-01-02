"""Звук для шаблона blocks: музыка по настроению реплик (bright/tense/soft/off), эффекты, приглушение под голос, -14 LUFS."""
import json, sys, pathlib, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.ndimage import uniform_filter1d, maximum_filter1d
SR = 48000; ROOT = pathlib.Path(__file__).resolve().parent.parent; P = json.load(open(sys.argv[1], encoding="utf-8")); B = ROOT / "build" / P["id"]
tl = json.load(open(B / "timeline.json", encoding="utf-8")); voice, _ = sf.read(B / "voice.wav"); N = int(tl["total"] * SR); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
R = np.random.default_rng(3); T = lambda d: np.arange(int(d * SR)) / SR; dec = lambda x, d, a=.003: np.minimum(1, x / a) * np.exp(-x / d); osc = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
def bp(y, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), y)
noise = lambda d, lo, hi: bp(R.standard_normal(int(d * SR)), lo, hi); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
irx = T(1.4); IR = np.stack([bp(R.standard_normal(len(irx)), 250, 7000) * np.exp(-irx / .32) for _ in range(2)], 1); IR /= np.sqrt((IR ** 2).sum(0)); verb = lambda y, g: np.stack([fftconvolve(y, IR[:, c])[:len(y)] for c in (0, 1)], 1) * g
def vowel(f, x, fm): y = sum(np.sin(2 * np.pi * np.cumsum(f) * k / SR) / k for k in range(1, 14)); return sum(bp(y, a * .85, a * 1.15) * g for a, g in fm)
def fx(n):
    if n == "pop": x = T(.18); return osc(420 + 700 * x / .05 * (x < .05) + 700 * (x >= .05)) * dec(x, .035) * .9
    if n == "ding": x = T(1); return sum(a * np.sin(2 * np.pi * f * x) for f, a in ((1568, .5), (3136, .2), (4704, .08))) * dec(x, .22)
    if n == "thump": x = T(.4); return osc(70 + 150 * np.exp(-x * 40)) * dec(x, .1) * 1.4 + noise(.4, 300, 2500) * dec(x, .025)
    if n == "boom": x = T(2.2); return osc(38 + 70 * np.exp(-x * 14)) * dec(x, .7) * 1.5 + noise(2.2, 40, 260) * dec(x, .5) * .9 + noise(2.2, 800, 5000) * dec(x, .06) * .25
    if n == "whoosh": x = T(.4); e = np.sin(np.pi * x / .4) ** 2; return (noise(.4, 350, 1600) * e + noise(.4, 1500, 7000) * e ** 3) * .6
    if n == "hit": x = T(.7); return noise(.7, 900, 9000) * dec(x, .09) * .35 + osc(60 + 120 * np.exp(-x * 30)) * dec(x, .13)
    if n == "boing": x = T(.55); return osc(230 + 190 * np.sin(2 * np.pi * 9 * x) * np.exp(-x * 5)) * dec(x, .2) * .6
    if n == "horn": y = np.zeros(int(.5 * SR)); x = T(.16); h = sum(np.sign(np.sin(2 * np.pi * f * x)) for f in (392, 494)) * np.minimum(1, x / .01) * np.clip((.16 - x) / .02, 0, 1) * .16; h = bp(h, 300, 3500); y[:len(h)] = h; y[int(.22 * SR):int(.22 * SR) + len(h)] = h; return y
    if n == "scratch": x = T(.5); return bp(osc(900 + 1700 * np.abs(np.sin(2 * np.pi * 3.2 * x))) * .5 + noise(.5, 800, 6000) * .8, 500, 7000) * np.sin(np.pi * x / .5) ** .5 * .8
    if n == "sigh": x = T(1.1); f = 210 - 95 * x / 1.1; e = np.sin(np.pi * np.clip(x / 1.1, 0, 1)) ** .8; return vowel(f, x, ((500, 1.2), (950, .6))) * e * .35 + noise(1.1, 500, 3500) * e * .22
    if n == "scream":
        y = np.zeros(int(1.8 * SR))
        for _ in range(9): d = R.uniform(.8, 1.4); x = T(d); f = R.uniform(330, 720) * (1 + .18 * np.sin(np.pi * x / d) + .02 * np.sin(2 * np.pi * 7 * x)); q = vowel(f, x, ((850, 1), (1300, .7), (2700, .3))) * np.sin(np.pi * x / d) ** .5; i = int(R.uniform(0, .35) * SR); y[i:i + len(q)] += q[:len(y) - i] * .13
        return y
    if n == "fanfare":
        y = np.zeros(int(1.6 * SR))
        for i, m in enumerate((67, 72, 76, 79)): q = brass(m, 1. if i == 3 else .14); j = int(i * .09 * SR); y[j:j + len(q)] += q[:len(y) - j]
        return y * .55
    if n == "knock":                                                   # кулак по толстой двери: глухой удар + дерево
        x = T(.9); y = osc(82 + 70 * np.exp(-x * 60)) * dec(x, .075, .001) * 1.7 + sum(a * np.sin(2 * np.pi * f * x + i) * dec(x, d, .001) for i, (f, a, d) in enumerate(((176, .8, .06), (263, .5, .045), (411, .32, .03), (690, .2, .018))))
        return (y + noise(.9, 250, 2600) * dec(x, .012, .0005) * .9) * 1.5
    if n == "lock":
        y = np.zeros(int(.4 * SR))
        for t0, k in ((0, 1), (.085, .8)): x = T(.3); q = (sum(np.sin(2 * np.pi * f * x) * np.exp(-x / d) for f, d in ((2350, .02), (3720, .03), (5480, .014))) * .3 + noise(.3, 1500, 9000) * dec(x, .008, .0004) + osc(190 + 60 * np.exp(-x * 60)) * dec(x, .02, .001) * .8) * k; i = int(t0 * SR); y[i:i + len(q)] += q
        return y * .8
    if n == "creak":                                                   # петля: рывки трения через резонансы дерева
        x = T(1.25); f = 34 + 26 * np.sin(np.pi * x / 1.25) + 7 * np.sin(2 * np.pi * 2.3 * x); ph = np.cumsum(f) / SR; y = np.where(np.diff(np.floor(ph), prepend=0) > 0, 1., 0.) * R.uniform(.5, 1, len(x)); return sum(bp(y, a * .94, a * 1.06) * g for a, g in ((560, 14), (930, 12), (1480, 9), (2300, 5))) * np.sin(np.pi * x / 1.25) ** .7 * 1.3
    if n == "sting": x = T(2.4); return sum(np.sin(2 * np.pi * hz(m) * c * x + .02 * np.sin(2 * np.pi * 6 * x)) for m in (62, 63, 68, 74, 75) for c in (.996, 1.004)) * np.minimum(1, x / .02) * np.exp(-x / .9) * .11 + osc(34 + 60 * np.exp(-x * 9)) * dec(x, .8) * 1.3
    if n == "hiss": x = T(1.6); e = np.minimum(1, x / .08) * np.clip((1.6 - x) / 1.1, 0, 1); return noise(1.6, 2600, 9500) * e * .55 + noise(1.6, 300, 1400) * e * .35 * (.6 + .4 * np.sin(2 * np.pi * 23 * x))
    if n == "zap": x = T(.75); b = (R.uniform(0, 1, 40) > .45).repeat(int(.75 * SR / 40) + 1)[:len(x)]; b = uniform_filter1d(b * 1., 200) * (x < .42); return (np.sign(np.sin(2 * np.pi * 100 * x)) * .25 + noise(.75, 1800, 8000) * .5) * b + osc(120 * np.exp(-x * 3) + 30) * (x > .42) * np.exp(-(x - .42) / .12) * .9
    raise SystemExit("неизвестный эффект " + n)
def brass(m, d): x = T(d + .15); y = sum(np.sin(2 * np.pi * hz(m) * k * x + .3 * np.sin(2 * np.pi * 5 * x)) / k for k in range(1, 9)); return bp(y, 200, 4500) * np.minimum(1, x / .02) * np.clip((d + .15 - x) / .15, 0, 1) * .4
wet = np.zeros(N + 8 * SR); dry = np.zeros(N + 8 * SR)
def put(b, y, t, g=1.): i = max(0, int(t * SR)); y = y[:max(0, len(b) - i)]; b[i:i + len(y)] += y * g
at = lambda k, w: tl["lines"][k]["words"][min(w, len(tl["lines"][k]["words"]) - 1)]["s"]
for k, l in enumerate(P["lines"]):
    for s in l.get("sfx", []): y = fx(s["n"]); q = at(k, s["w"]) - .02 + s.get("dt", 0); put(dry, y, q, .42 * s.get("g", 1)); put(wet, y, q, .16 * s.get("g", 1))
    for j, s in enumerate(l["shots"]):
        t = at(k, s.get("w", 0)) - .04
        if s.get("whip"): put(dry, fx("whoosh"), t - .2, .5)
        elif (j or k) and P["template"] != "night": put(dry, fx("whoosh"), t - .16, .11)
        if s.get("flash"): put(dry, fx("hit"), t, .3)
        if s.get("speed"): put(dry, fx("whoosh"), t - .05, .25)
# --- музыка: каждый отрезок одного настроения играет своей аранжировкой
mood, cur = [], P.get("music", "bright")
for l, q in zip(P["lines"], tl["lines"]): cur = l.get("music", cur); mood.append((q["s"], q["e"], cur))
seg = []
for a, b, m in mood:
    if seg and seg[-1][2] == m: seg[-1][1] = b
    else: seg.append([a, b, m])
seg[0][0] = 0; seg[-1][1] = tl["total"]; mus = np.zeros((N + 8 * SR, 2)); memo = {}
def cache(f):
    def g(*a): return memo.setdefault((f.__name__, a), f(*a))
    return g
@cache
def pluck(m, d): x = T(d * 5); f = hz(m); return (np.sin(2 * np.pi * f * x) + .5 * np.sin(4 * np.pi * f * x) * np.exp(-x * 9) + .25 * np.sin(2 * np.pi * f * 4.01 * x) * np.exp(-x * 26)) * dec(x, d)
@cache
def bass(m, d): x = T(d); y = sum(np.sin(2 * np.pi * hz(m) * k * x) / k * np.exp(-x * k * 2.2) for k in range(1, 6)); return y * np.minimum(1, x / .004) * np.clip((d - x) / .03, 0, 1)
@cache
def pad(ch, d): x = T(d + .8); y = sum(np.sin(2 * np.pi * hz(n) * c * x + i) for i, n in enumerate(ch) for c in (.997, 1.003)) ; return y * np.minimum(1, x / .35) * np.clip((d + .8 - x) / .8, 0, 1) / len(ch)
@cache
def drum(n):
    if n == "k": x = T(.3); return osc(48 + 130 * np.exp(-x * 38)) * dec(x, .11, .001)
    if n == "s": x = T(.22); return noise(.22, 900, 8500) * dec(x, .055, .001) * .55 + osc(190 + 60 * np.exp(-x * 40)) * dec(x, .05) * .5
    if n == "h": return noise(.07, 7500, 17000) * dec(T(.07), .016, .001) * .5
    return noise(.05, 3500, 9000) * dec(T(.05), .012, .001) * .5
def mput(y, t, g, p=0.): i = int(t * SR); y = y[:max(0, len(mus) - i)]; mus[i:i + len(y), 0] += y * g * (1 - p); mus[i:i + len(y), 1] += y * g * (1 + p)
prog = {"bright": ((60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)), "tense": ((57, 60, 64), (57, 60, 65), (56, 59, 64), (57, 60, 64)), "soft": ((65, 69, 72), (67, 71, 74), (64, 67, 71), (69, 72, 76))}
riff = ((0, 2, 1, None, 2, None, 3, 2), (None, 1, 2, 3, None, 2, 1, 0)); gain = np.zeros(N + 8 * SR)
for a, b, m in seg:
    if m == "off": continue
    if m == "dread":                                                   # гул, ветер, сердцебиение и редкие ноты
        d = b - a + 1; x = T(d); gain[int(a * SR):int(b * SR)] = 1; mput((np.sin(2 * np.pi * 36.7 * x) + .8 * np.sin(2 * np.pi * 55 * x + np.sin(2 * np.pi * .3 * x)) + .5 * np.sin(2 * np.pi * 77.8 * x) * (.5 + .5 * np.sin(2 * np.pi * .17 * x))) * np.minimum(1, x / 1.2), a, .22)
        mput(noise(d, 220, 900) * (.35 + .65 * np.sin(2 * np.pi * .13 * x + 1) ** 2), a, .1, .3); mput(noise(d, 300, 1200) * (.35 + .65 * np.sin(2 * np.pi * .11 * x) ** 2), a, .08, -.3)
        for i in range(int((b - a) / .92)): t = a + i * .92; mput(drum("k"), t, .55); mput(drum("k"), t + .2, .32)
        for i, m2 in enumerate((74, 75, 74, 70, 74, 75, 81, 80, 74, 75)):
            t = a + .5 + i * 1.38
            if t < b - .4: mput(pluck(m2, .5), t, .2, .35 * (-1) ** i)
        continue
    gain[int(a * SR):int(b * SR)] = 1; q = 60 / {"bright": 126, "tense": 146, "soft": 84}[m] / 2; k = 0
    while a + k * q < b:
        t = a + k * q; bar, i = divmod(k, 8); c = prog[m][bar % 4]; sc = c + (c[0] + 12,)
        if m == "bright":
            if i in (0, 3, 6): mput(bass(c[0] - 24, q * 1.4), t, .42)
            if i in (2, 6): [mput(pluck(n, .09), t, .15, .25 * (j - 1)) for j, n in enumerate(c)]
            r = riff[bar % 2][i]
            if r is not None: mput(pluck(sc[r] + 12, .12), t, .2, .3 if i % 2 else -.3)
            mput(drum("h"), t, .22 if i % 2 else .1, .2)
            if i in (0, 4, 5): mput(drum("k"), t, .6)
            if i in (2, 6): mput(drum("s"), t, .4)
        if m == "tense":
            mput(bass(c[0] - 24 + (12 if i % 4 == 3 else 0), q * .8), t, .45)
            if i in (0, 3): mput(drum("k"), t, .8)
            if i == 4: mput(drum("s"), t, .4)
            mput(drum("t"), t + q / 2, .15, .3)
            if i in (0, 6): [mput(brass(n - 12, q * .8), t, .1) for n in c]
        if m == "soft":
            if i == 0: mput(pad(c, q * 8), t, .16); mput(bass(c[0] - 24, q * 6), t, .2)
            mput(pluck((sc[0], sc[1], sc[2], sc[3], sc[2], sc[1], sc[2], sc[1])[i] + 12, .3), t, .15, .3 if i % 2 else -.3)
        k += 1
act = uniform_filter1d(maximum_filter1d((np.abs(voice) > .015).astype(float), int(.35 * SR)), int(.15 * SR)); act = np.pad(act, (0, 8 * SR))
for l, q in zip(P["lines"], tl["lines"]):
    if l.get("hush"): gain[int(q["s"] * SR):int(q["e"] * SR)] = .12
g = uniform_filter1d(gain, int(.1 * SR)) * 10 ** ((-3 - 10 * act) / 20); g[N - int(.6 * SR):N] *= np.linspace(1, 0, int(.6 * SR))
duck = P.get("duck")
if (B / "score.wav").exists():                                         # готовый трек на весь ролик вместо собранного на месте
    q, _ = sf.read(B / "score.wav"); mus[:] = 0; mus[:min(len(q), len(mus))] = q[:len(mus)]; mus = sosfilt(butter(1, 45, "high", fs=SR, output="sos"), mus, axis=0); mus -= .38 * sosfilt(butter(1, 170, "low", fs=SR, output="sos"), mus, axis=0); e = np.sqrt(np.maximum(0, uniform_filter1d((mus ** 2).mean(1), int(1.5 * SR)))); mus *= (.25 / np.maximum(e, .03) * .25) [:, None] ** .45  # выравнивание тихих мест
    g = 10 ** ((P.get("mus_db", -5) - 5 * uniform_filter1d(act, int(.12 * SR))) / 20); g[N - int(.25 * SR):N] *= np.linspace(1, 0, int(.25 * SR))
mus /= np.percentile(np.abs(mus[:N]), 99.5) + 1e-9; mix = (mus + np.stack([fftconvolve(mus[:, c], IR[:, c])[:len(mus)] for c in (0, 1)], 1) * .12)[:N] * g[:N, None] * .42
sf.write(B / 'music.wav', mix / max(1, np.abs(mix).max()), SR); mix += (dry[:, None] + verb(wet, 1.))[:N] * .5 * (1 - .35 * act[:N, None])
big = np.zeros(N)
for l, q in zip(P["lines"], tl["lines"]):
    if l.get("big"): big[int(q["s"] * SR):int(q["e"] * SR)] = 1
big *= voice; mix += voice[:, None] * 1.65 + verb(big, .5) + verb(voice, .035)
sf.write(B / "raw.wav", mix / max(1, np.abs(mix).max()), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", B / "raw.wav", "-af", "acompressor=threshold=-18dB:ratio=2.5:attack=8:release=140,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), B / "mix.wav"], check=True, stdin=subprocess.DEVNULL); print("звук готов")
