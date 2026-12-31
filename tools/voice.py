"""Озвучка: project.json -> build/<id>/voice.wav + timeline.json (время каждой строки и слова)."""
import json, re, sys, pathlib, numpy as np, soundfile as sf
try: from piper_tts import PiperVoice, SynthesisConfig
except ImportError: from piper import PiperVoice, SynthesisConfig
from scipy.signal import resample_poly
SR = 48000
ROOT = pathlib.Path(__file__).resolve().parent.parent
proj = json.load(open(sys.argv[1], encoding="utf-8"))
out = ROOT / "build" / proj["id"]; out.mkdir(parents=True, exist_ok=True)

_tts = {}
def tts(name):
    if name not in _tts:
        _tts[name] = PiperVoice.load(ROOT / "models" / f"vits-piper-ru_RU-{name}-medium" / f"ru_RU-{name}-medium.onnx")
    return _tts[name]

def say(text, voice, speed, pitch):
    """pitch > 1 выше/моложе, < 1 ниже: меняем частоту и компенсируем скоростью."""
    cfg = SynthesisConfig(length_scale=pitch / speed, noise_scale=0.5, noise_w_scale=0.333)
    ch = list(tts(voice).synthesize(re.sub(r"[«»]", "", text).replace("—", ","), syn_config=cfg))
    y = []
    for c in ch:                          # Piper режет текст на предложения: ставим между ними короткую паузу
        a = c.audio_float_array.astype(np.float64); on = np.where(np.abs(a) > 0.004)[0]
        y += [a[max(0, on[0] - 300): on[-1] + 1800], np.zeros(int(0.10 * c.sample_rate))]
    y = resample_poly(np.concatenate(y), SR // 10, round(ch[0].sample_rate * pitch) // 10)
    on = np.where(np.abs(y) > 0.004)[0]
    y = y[max(0, on[0] - 700): on[-1] + 2600]
    return y / np.sqrt(np.mean(y[np.abs(y) > 0.02] ** 2)) * 0.12

def pauses(y):
    """середины внутренних пауз длиннее 70 мс -> [(начало, конец)] в секундах"""
    n = 480; e = np.sqrt(np.mean(y[: len(y) // n * n].reshape(-1, n) ** 2, axis=1)) < 0.010
    r, s = [], None
    for i, q in enumerate(e):
        if q and s is None: s = i
        if not q and s is not None:
            if i - s >= 7 and s > 5: r.append((s / 100, i / 100))
            s = None
    return r

def word_times(text, y):
    """Слова делим по числу букв, а границы после знаков препинания притягиваем к реальным паузам."""
    ws = [w for w in text.split() if re.search(r"\w", w)]
    total = len(y) / SR - 0.05
    wt = [len(re.sub(r"\W", "", w)) + 1.2 for w in ws]
    ps = pauses(y); speech = total - sum(b - a for a, b in ps)
    cum = np.cumsum([0] + wt) / sum(wt)
    anchors = [(0.0, 0.0, 0.0)]          # (доля текста, конец речи до, начало речи после)
    spoken = lambda t: (t - sum(max(0, min(b, t) - a) for a, b in ps if a < t)) / speech
    brk = [i + 1 for i, w in enumerate(ws[:-1]) if re.search(r"[,.!?:…]$", re.sub(r"[»\"]", "", w)) or text.find(w + " —") >= 0]
    used = -1
    for b in brk:
        c = [(abs(spoken(p[0]) - cum[b]), j) for j, p in enumerate(ps) if j > used]
        if c and min(c)[0] < 0.14:
            used = min(c)[1]; anchors.append((cum[b], *ps[used]))
    anchors.append((1.0, total, total))
    def at(f, side):
        for (f0, _, s0), (f1, e1, s1) in zip(anchors, anchors[1:]):
            if f0 <= f <= f1 + 1e-9:
                if abs(f - f1) < 1e-9 and side == "s" and f1 < 1: continue
                return s0 + (e1 - s0) * (f - f0) / max(1e-9, f1 - f0)
        return total
    return [{"t": w, "s": at(cum[i], "s"), "e": at(cum[i + 1], "e")} for i, w in enumerate(ws)]

voices = proj["voices"]; t = 0.15; track = [np.zeros(int(t * SR))]; lines = []
for ln in proj["lines"]:
    v = voices[ln.get("v", "narrator")]
    y = say(ln["say"], v["name"], v.get("speed", 1.1), v.get("pitch", 1.0))
    w = word_times(ln["say"], y)
    for q in w: q["s"] = round(q["s"] + t, 3); q["e"] = round(q["e"] + t, 3)
    gap = ln.get("gap", 0.16)
    lines.append({"s": round(t, 3), "e": round(t + len(y) / SR + gap, 3), "words": w})
    track += [y, np.zeros(int(gap * SR))]; t += (len(y) + int(gap * SR)) / SR
track.append(np.zeros(int(0.6 * SR))); t += 0.6; lines[-1]["e"] = round(t, 3)
sf.write(out / "voice.wav", np.concatenate(track), SR)
json.dump({"total": round(t, 3), "lines": lines}, open(out / "timeline.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"{proj['id']}: {t:.1f} с, {sum(len(l['words']) for l in lines)} слов")
