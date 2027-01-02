"""Закольцовывает инструментальное вступление трека: loop_intro.py <трек.wav> <первая нота, с> <период, с> <сек> <вых.wav>"""
import sys, numpy as np, soundfile as sf
y, sr = sf.read(sys.argv[1]); t0, P, T = (float(x) for x in sys.argv[2:5]); L, s, F = int(P * sr), int((t0 - .02) * sr), int(.02 * sr)
seg = y[s:s + L + F].copy(); w = np.linspace(0, 1, F)[:, None]; seg[:F] *= w; seg[-F:] *= 1 - w; n = int(T * sr); o = np.zeros((n + 2 * L, 2))
for p in range(0, n, L): o[p:p + L + F] += seg
sf.write(sys.argv[5], o[:n], sr)
