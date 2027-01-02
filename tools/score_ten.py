"""Музыка к «Чужой тени»: один трек на весь ролик, 120 уд/мин, ре минор, живые сэмплы FluidR3 (MIT). -> build/ten/score.wav"""
import mido, subprocess, random, pathlib
B = pathlib.Path(__file__).resolve().parent.parent / "build/ten"; random.seed(4); Q = .5; ev = []
CH = dict(pizz=(0, 45, 64), bass=(1, 32, 64), mar=(2, 12, 84), box=(3, 10, 44), str=(4, 48, 64), trem=(5, 44, 64), piano=(6, 0, 60), choir=(7, 52, 64), sub=(8, 38, 64), brass=(10, 61, 70), stac=(11, 48, 50), bell=(12, 14, 70), timp=(13, 47, 64), flute=(14, 73, 84))
def n(c, t, m, d, v):
    ch = 9 if c == "dr" else CH[c][0]; t = max(0, t + random.uniform(-.004, .006)); v = max(1, min(127, int(v + random.uniform(-5, 5)))); ev.extend([(t, 1, ch, m, v), (t + d, 0, ch, m, 0)])
MIN = [(50, 53, 57), (46, 50, 53), (43, 46, 50), (45, 49, 52)]; MAJ = [(53, 57, 60), (48, 52, 55), (50, 53, 57), (46, 50, 53)]
K, SN, CL, HH, OH, SH, RIM = 36, 38, 39, 42, 46, 70, 37
RIFF = [(0, 62), (1, 65), (1.5, 62), (2.5, 69), (3, 68), (3.5, 65)], [(0, 62), (.5, 65), (1, 70), (2, 69), (3, 65), (3.5, 64)], [(0, 62), (1, 67), (1.5, 70), (2.5, 69), (3, 67), (3.5, 65)], [(0, 64), (.5, 67), (1, 73), (2, 69), (2.5, 67), (3, 64), (3.5, 61)]
def beats(a, b):  # доли от a до b: время, номер доли
    t = a; i = 0
    while t < b - .05: yield t, i; t += Q; i += 1
def groove(a, b, full=1, ch=MIN, mel=1, v=1.):
    for t, i in beats(a, b):
        bar, q = divmod(i, 4); c = ch[bar % 4]; left = b - t
        if q in (0, 2): n("bass", t, c[0] - 12, .42, 100 * v); n("sub", t, c[0] - 12, .4, 62 * v)
        if q == 3: n("bass", t + .25, c[0], .2, 84 * v)
        if q in (1, 3): [n("pizz", t, x + 12, .2, 62 * v) for x in c]
        if full:
            if q in (0,): n("dr", t, K, .2, 112 * v); n("dr", t + .375, K, .2, 84 * v)
            if q == 2: n("dr", t + .25, K, .2, 104 * v)
            if q in (1, 3): n("dr", t, SN, .2, 78 * v); n("dr", t, CL, .2, 92 * v)
            for j in range(4 if q == 3 and bar % 2 else 2): n("dr", t + j * Q / (4 if q == 3 and bar % 2 else 2), HH, .05, (64 if j == 0 else 48) * v)
            if q == 3: n("dr", t + .25, OH, .2, 50 * v)
        else:
            n("dr", t, RIM if q in (1, 3) else SH, .05, 58 * v); n("dr", t + .25, SH, .05, 42 * v)
        if q == 0 and mel:
            for o, m in RIFF[bar % 4]:
                if o * Q < left - .1:
                    m2 = m if ch is MIN else {0: 65, 1: 64, 2: 65, 3: 62}[bar % 4] + [0, 3, 7, 12, 7, 3, 0][min(6, int(o * 2)) % 7]
                    n("pizz", t + o * Q, m2 + 12, .25, 104 * v); n("mar", t + o * Q, m2 + 12, .25, 74 * v)
                    if full and mel > 1: n("flute", t + o * Q, m2 + 12, .22, 58 * v)
def hit(t, v=110, notes=(26, 38)): n("timp", t, 38, 1.5, v); [n("sub", t, m, 1., v * .8) for m in notes]; n("dr", t, 49, 1.5, v * .5); n("dr", t, K, .3, v)
def swell(a, b, notes, v=90): [n("trem", a, m, b - a, v * .55) for m in notes]; [n("dr", a + (b - a) * k / 16, 49 if k == 15 else 41, .1, 20 + v * .5 * (k / 16) ** 2) for k in range(4, 15)]
# 0–26.4: правило города, бит набирает
groove(0, 7.5, 1, mel=1); [n("dr", 7.5 + j * .083, SN, .05, 50 + j * 9) for j in range(6)]; groove(8, 15.9, 1, mel=2); hit(16.05, 92); n("bell", 16.05, 74, 1.5, 70)
groove(16.75, 26.3, 1, mel=2)
# 26.4–39.1: дом, загадка
for t, i in beats(26.5, 37.9):
    bar, q = divmod(i, 4); c = MIN[bar % 4]
    if q == 0: [n("str", t, x, 1.95, 66) for x in (c[0] - 12, *c)]; n("bass", t, c[0] - 12, .5, 84)
    for j, x in enumerate(((c[0] + 24, c[2] + 24), (c[1] + 24, c[2] + 12), (c[0] + 36, c[2] + 24), (c[1] + 24, c[0] + 25 if bar % 4 == 3 else c[0] + 24))[q]): n("box", t + j * .25, x, .5, 88 - 12 * j)
    n("dr", t, SH, .05, 46); q in (0, 2) and n("dr", t, K, .2, 74); q in (1, 3) and n("dr", t, RIM, .05, 62)
hit(29.1, 84); hit(36.05, 84); swell(37., 39., (57, 58, 62), 110); hit(38.05, 108)
# 39.1–43: брат
[n("str", 39.1, m, 2.1, 70) for m in (41, 53, 57, 60)]; [n("piano", 39.1 + i * .25, m, .8, 82) for i, m in enumerate((65, 69, 72, 77, 76, 72, 69, 65))]
hit(41.2, 112); [n("choir", 41.3, m, 1.8, 84) for m in (50, 53, 56)]; swell(41.3, 43., (62, 63, 68), 84)
# 43–51.3: думает
groove(43, 50, 0, mel=1, v=.95); n("bell", 45.05, 81, 1.2, 84); [n("piano", 50.1 + i * .25, m, .6, 78) for i, m in enumerate((69, 68, 65, 62))]
# 51.3–65.6: закат, нарастание
groove(51.3, 54.8, 1, mel=2); hit(54.95, 96)
for t, i in beats(55, 65.4):
    bar, q = divmod(i, 4); c = MIN[bar % 4]; r = i / 21
    for j in range(2): n("stac", t + j * .25, (c[0] + 12, c[2], c[1] + 12, c[2])[(q * 2 + j) % 4], .18, 66 + 38 * r); n("pizz", t + j * .25, (c[0] + 12, c[2] + 12, c[1] + 12, c[2] + 12)[(q * 2 + j) % 4], .2, 60 + 36 * r)
    if q == 0: [n("str", t, x, 1.95, 58 + 30 * r) for x in (c[0] - 12, c[2])]; n("timp", t, 38, .8, 70 + 36 * r); n("sub", t, c[0] - 12, 1.5, 60)
    n("dr", t, K, .2, (92 if q in (0, 2) else 50) * (.8 + .3 * r)); r > .45 and n("dr", t + .25, 41, .1, 50 + 46 * r)
hit(59.55, 80); swell(63., 65.5, (57, 62, 65, 69), 116)
# 65.6–70.5: шаги, сердце
n("trem", 65.7, 38, 4.5, 50); n("trem", 67.4, 69, 2.9, 44); n("trem", 68., 70, 2.3, 44)
for k in range(6): n("dr", 65.9 + k * .75, K, .2, 92); n("dr", 66.1 + k * .75, K, .2, 66)
# 70.5–79.2: вернулся
[n("brass", 71.05 + i * .125, m, .3, 88) for i, m in enumerate((60, 65, 69))]; [n("brass", 71.42, m, .9, 88) for m in (65, 69, 72)]; n("dr", 71.42, 49, 1, 84); groove(71.4, 73, 1, MAJ, 2)
for t, i in beats(73, 79):
    bar, q = divmod(i, 4); c = MAJ[bar % 4]
    if q == 0: [n("str", t, x, 1.98, 80) for x in (c[0] - 12, *[x + 12 for x in c])]; n("bass", t, c[0] - 12, .9, 92)
    for j, x in enumerate(((c[0] + 12, c[1] + 12), (c[2] + 12, c[0] + 24), (c[1] + 24, c[0] + 24), (c[2] + 12, c[1] + 12))[q]): n("piano", t + j * .25, x, .6, 90 - 8 * j); n("box", t + j * .25, x + 12, .5, 56)
    n("dr", t, SH, .05, 48); n("dr", t + .25, SH, .05, 38); q in (0, 2) and n("dr", t, K, .2, 84); q in (1, 3) and n("dr", t, RIM, .1, 66)
# 79.2–85.4: чья вторая тень
hit(79.25, 104); [n("choir", 79.3, m, 3.6, 92) for m in (38, 50, 53, 57)]; [n("stac", 79.3 + k * .25, (50, 57, 53, 56)[k % 4], .18, 78 + k * 2) for k in range(14)]
for k in range(7): n("dr", 79.3 + k * .5, K, .2, 104); k % 2 and n("dr", 79.3 + k * .5, CL, .2, 80)
hit(82.98, 112); n("trem", 83.1, 38, 2.4, 70); hit(84.3, 122); [n("brass", 84.3, m, 1.1, 96) for m in (38, 44, 50)]; [n("choir", 84.3, m, 1.1, 110) for m in (50, 51, 56, 62)]
M = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); M.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=500000))
for c, (ch, p, pan) in CH.items(): tr.append(mido.Message("program_change", channel=ch, program=p)); tr.append(mido.Message("control_change", channel=ch, control=10, value=pan)); tr.append(mido.Message("control_change", channel=ch, control=91, value=25 if c in ("bass", "sub") else 60))
last = 0
for t, on, ch, m, v in sorted(ev): k = int(t * 960); tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=m, velocity=v, time=k - last)); last = k
M.save(B / "score.mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.5", "-r", "48000", "-F", str(B / "score.wav"), "/usr/share/sounds/sf2/FluidR3_GM.sf2", str(B / "score.mid")], check=True)
