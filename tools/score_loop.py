"""Фоновая петля для «в моём городе»: один перебор по кругу, плёночный звук, бас входит позже. score_loop.py <вариант> <сек> <вых.wav> [тихо_с тихо_до]"""
import mido, subprocess, random, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
V, T, OUT = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; Q0, Q1 = (float(x) for x in (sys.argv[4:6] or (1e9, 1e9))); random.seed(V)
# bpm восьмых, аккорды (бас + ноты), рисунок перебора, инструменты GM: (программа, громкость, сдвиг)
S = {1: dict(e=184, ch=[(42, 57, 61, 66, 68), (38, 57, 62, 66, 69), (47, 59, 62, 66, 71), (49, 56, 61, 65, 68)], pat=[1, 3, 2, 4, 3, 2, 1, 3, 4, 2, 3, 1, 2, 4, 3, 2], ins=[(27, 92, 0), (10, 46, 12)], bass=33, kick=1, at=10.4, wow=.0022, lp=6500),
     2: dict(e=168, ch=[(45, 60, 64, 67, 71), (41, 60, 64, 65, 69), (38, 60, 62, 65, 69), (40, 59, 62, 64, 68)], pat=[1, 2, 3, 4, 2, 3, 4, 3, 1, 2, 3, 4, 3, 2, 4, 3], ins=[(4, 96, 0), (11, 40, 12)], bass=33, kick=2, at=11.4, wow=.0032, lp=4600),
     3: dict(e=200, ch=[(40, 64, 67, 71, 76), (36, 64, 67, 72, 76), (45, 64, 69, 72, 76), (47, 63, 66, 71, 75)], pat=[4, 2, 3, 2, 4, 2, 3, 1, 4, 2, 3, 2, 3, 2, 1, 2], ins=[(10, 88, 0), (0, 62, -12)], bass=38, kick=3, at=9.6, wow=.0018, lp=7500)}[V]
ev = []; n = lambda c, t, m, d, v: ev.extend([(t, 1, c, m, max(1, min(127, int(v)))), (t + d, 0, c, m, 0)]); E = 60 / S["e"]; i = 0
while i * E < T + 1:
    t = i * E; bar, k = divmod(i, 16); c = S["ch"][bar % 4]; quiet = Q0 <= t < Q1; on = t >= S["at"] and not quiet; m = c[S["pat"][k]]
    for j, (p, v, o) in enumerate(S["ins"]):
        if j == 0 or t >= S["at"] / 2: n(j, t + random.uniform(0, .008), m + o, E * 2.6, v + (10 if k % 4 == 0 else 0) + random.uniform(-7, 5) - (14 if quiet else 0))
    if on:
        if k in (0, 6, 8, 14): n(4, t, c[0], E * (4 if k in (0, 8) else 1.6), 96 if k in (0, 8) else 78)
        if k == 0: [n(5, t, x - 12, E * 15.5, 44) for x in c[1:4]]
        if k in (0, 8) or (S["kick"] != 2 and k == 11): n(9, t, 36, .2, 84)
        if k in (4, 12): n(9, t, {1: 37, 2: 37, 3: 39}[S["kick"]], .1, 66)
        if k % 2 == 0: n(9, t, 42 if S["kick"] != 2 else 70, .05, 34 + 10 * (k % 4 == 2))
    i += 1
M = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); M.tracks.append(tr); last = 0
for c, p in [*enumerate(x[0] for x in S["ins"]), (4, S["bass"]), (5, 89)]: tr.append(mido.Message("program_change", channel=c, program=p)); tr.append(mido.Message("control_change", channel=c, control=91, value=70 if c < 4 else 25)); tr.append(mido.Message("control_change", channel=c, control=10, value=(56, 78, 0, 0, 64, 64)[c]))
for t, a, c, m, v in sorted(ev): k = int(t * 960); tr.append(mido.Message("note_on" if a else "note_off", channel=c, note=m, velocity=v, time=k - last)); last = k
M.save(OUT + ".mid"); subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "48000", "-F", OUT, "/usr/share/sounds/sf2/FluidR3_GM.sf2", OUT + ".mid"], check=True)
y, sr = sf.read(OUT); N = len(y); x = np.arange(N) / sr  # плёнка: плавание высоты, срез верха, лёгкое насыщение
w = np.cumsum(1 + S["wow"] * (np.sin(2 * np.pi * .55 * x) + .5 * np.sin(2 * np.pi * 3.1 * x + 1))); w *= (N - 1) / w[-1]
y = np.stack([np.interp(w, np.arange(N), y[:, c]) for c in (0, 1)], 1); y = sosfilt(butter(2, S["lp"], "low", fs=sr, output="sos"), y, axis=0); y /= np.percentile(np.abs(y), 99.8); y = np.tanh(y * 1.25) * .7
sf.write(OUT, y[:int((T + 1) * sr)], sr)
