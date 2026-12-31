"""Живая озвучка: Qwen3-TTS (Apache-2.0). Голос придумывается по описанию, затем клонируется на все реплики.
project.json -> build/<id>/voice.wav + timeline.json. Реплики кешируются: меняете строку, пересчитывается только она."""
import sys, json, re, pathlib, hashlib, difflib, subprocess, time, warnings; warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf, torch, gc
from scipy.signal import resample_poly
ROOT = pathlib.Path(__file__).resolve().parent.parent; M = ROOT / "models"; SR = 48000
proj = json.load(open(sys.argv[1], encoding="utf-8")); out = ROOT / "build" / proj["id"]; C = ROOT / "build" / "voice-cache"; out.mkdir(parents=True, exist_ok=True); C.mkdir(exist_ok=True)
torch.set_num_threads(4); norm = lambda s: re.sub(r"[^а-яa-z0-9 ]", "", s.lower().replace("ё", "е")).split()
from faster_whisper import WhisperModel
asr = WhisperModel(str(M / "fw-turbo"), device="cpu", compute_type="int8", cpu_threads=4)
def hear(y, sr):
    a = resample_poly(y, 16000, sr).astype(np.float32); seg, _ = asr.transcribe(np.pad(a, (1600, 8000)), language="ru", word_timestamps=True, beam_size=3)
    return [(w.word.strip(), max(0, w.start - .1), max(0, w.end - .1), w.probability) for s in seg for w in s.words]
score = lambda text, ws: difflib.SequenceMatcher(None, " ".join(norm(text)), " ".join(norm(" ".join(w[0] for w in ws)))).ratio()
_m = {}
def model(kind):
    if kind not in _m:
        _m.clear(); gc.collect(); from qwen_tts import Qwen3TTSModel
        _m[kind] = Qwen3TTSModel.from_pretrained(str(M / ("qwen-vd" if kind == "design" else "qwen-base")), device_map="cpu", dtype=torch.bfloat16)
    return _m[kind]
def make(kind, text, v, ref=None):
    """до 3 дублей; берём тот, что распознаётся лучше всего"""
    key = hashlib.md5(json.dumps([kind, text, v.get("design"), v.get("ref_text") if ref else 0, v.get("seed", 1)], ensure_ascii=False).encode()).hexdigest()[:14]; f = C / f"{key}.wav"
    if f.exists(): return sf.read(f)
    best = (-1, None, 0)
    for k in range(3):
        torch.manual_seed(v.get("seed", 1) + k * 10); m = model(kind); lim = 60 + int(len(text) * 2.2)
        if kind == "design": w, sr = m.generate_voice_design(text=text, language="Russian", instruct=v["design"], max_new_tokens=lim)
        else: w, sr = m.generate_voice_clone(text=text, language="Russian", voice_clone_prompt=ref, max_new_tokens=lim)
        y = np.asarray(w[0], np.float64); q = score(text, hear(y, sr)); long = len(y) / sr > 1.5 + len(text) * .14
        if q - .3 * long > best[0]: best = (q - .3 * long, y, sr)
        if best[0] > .97: break
    print(f"  {best[0]:.2f} {len(best[1]) / best[2]:.1f}с  {text[:60]}", flush=True); sf.write(f, best[1], best[2]); return best[1], best[2]
t0 = time.time(); voices = proj["voices"]; clips = [None] * len(proj["lines"])
def split_take(k, v):
    """готовая запись всего текста одним дублем (Speko, свой голос): режем на строки по самым тихим местам между словами"""
    y, sr = sf.read(ROOT / v["take"]); y = y if y.ndim == 1 else y.mean(1); h = hear(y, sr); idx = [i for i, l in enumerate(proj["lines"]) if l["v"] == k]
    a = [(w, i) for i in idx for w in norm(l_say(i))]; b = [(norm(w[0]) or [""])[0] for w in h]; at = {}
    for o in difflib.SequenceMatcher(None, [w for w, _ in a], b, autojunk=False).get_opcodes():
        if o[0] == "equal": at.update({o[1] + n: h[o[3] + n] for n in range(o[2] - o[1])})
    e = np.sqrt(np.convolve(y ** 2, np.ones(int(.02 * sr)) / int(.02 * sr), "same")); cuts = [0]
    for n in range(1, len(a)):
        if a[n][1] != a[n - 1][1]:
            if n not in at or n - 1 not in at: sys.exit(f"дубль {v['take']}: не расслышал границу строк у слова «{a[n][0]}»")
            p, q = int((at[n - 1][2] - .06) * sr), int((at[n][1] + .1) * sr); cuts.append(p + int(e[p:q].argmin()))
    for i, p, q in zip(idx, cuts, cuts[1:] + [len(y)]): clips[i] = (y[p:q], sr)
l_say = lambda i: proj["lines"][i]["say"]
for k, v in voices.items():
    if v.get("take"): split_take(k, v)
for i, l in enumerate(proj["lines"]):                                  # отдельные реплики персонажей: сразу по описанию
    v = voices[l["v"]]
    if clips[i] is not None: continue
    if not v.get("ref_text"): clips[i] = make("design", l.get("tts", l["say"]), v)
refs = {k: make("design", v["ref_text"], {**v, "seed": v.get("ref_seed", 1)}) for k, v in voices.items() if v.get("ref_text")}
prompts = {}
for i, l in enumerate(proj["lines"]):                                  # рассказчик: один и тот же голос во всех строках
    v = voices[l["v"]]
    if clips[i] is None:
        if l["v"] not in prompts: prompts[l["v"]] = model("clone").create_voice_clone_prompt(ref_audio=(refs[l["v"]][0].astype(np.float32), refs[l["v"]][1]), ref_text=v["ref_text"])
        clips[i] = make("clone", l.get("tts", l["say"]), v, prompts[l["v"]])
def finish(y, sr, tempo, pitch, shift=1):
    e = np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, "same")); on = np.where(e > max(.004, e.max() * .025))[0]; y = y[max(0, on[0] - 700): on[-1] + 2600]
    n = int(.012 * sr); y[:n] *= np.linspace(0, 1, n); y[-3 * n:] *= np.linspace(1, 0, 3 * n); a, b = out / "_a.wav", out / "_b.wav"; sf.write(a, y, sr)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a, "-af", f"asetrate={int(sr * shift)},aresample={SR},rubberband=tempo={tempo / shift}:pitch={pitch}:formant=preserved:transients=crisp,highpass=f=70,aresample={SR}", b], check=True, stdin=subprocess.DEVNULL); y, _ = sf.read(b)
    # длинные паузы внутри реплики ужимаем до 0.22 с
    n = 480; q = np.sqrt(np.mean(y[: len(y) // n * n].reshape(-1, n) ** 2, 1)) < .008; keep = np.ones(len(y), bool); s = None
    for i, z in enumerate(list(q) + [False]):
        if z and s is None: s = i
        if not z and s is not None:
            if i - s > 22 and i < len(q): keep[(s + 11) * n:(i - 11) * n] = False
            s = None
    y = y[keep]; return y / np.sqrt(np.mean(y[np.abs(y) > .02] ** 2)) * .12
t = .1; track = [np.zeros(int(t * SR))]; lines = []
for l, (y, sr) in zip(proj["lines"], clips):
    v = voices[l["v"]]; y = finish(y, sr, l.get("tempo", v.get("tempo", 1)), v.get("pitch", 1), v.get("shift", 1)) * l.get("vol", 1); ws = [w for w in l["say"].split() if re.search(r"\w", w)]; h = hear(y / max(1, l.get("vol", 1)), SR); D = len(y) / SR
    a, b = [norm(w)[0] if norm(w) else "" for w in ws], [norm(w[0])[0] if norm(w[0]) else "" for w in h]; T = [None] * len(ws)
    for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if o[0] == "equal" or (o[0] == "replace" and o[2] - o[1] == o[4] - o[3]):
            for k in range(o[2] - o[1]): T[o[1] + k] = [h[o[3] + k][1], h[o[3] + k][2]]
    for i in range(len(T)):                                            # нераспознанные слова: между соседями
        if T[i] is None:
            j = next((j for j in range(i, len(T)) if T[j]), None); p = T[i - 1][1] if i else 0; q = T[j][0] if j is not None else D; n = (j if j is not None else len(T)) - i; T[i] = [p, p + max(.08, (q - p) / n)]
    T[0][0] = 0
    lines.append({"s": round(t, 3), "e": round(t + D + l.get("gap", .1), 3), "words": [{"t": w, "s": round(t + p, 3), "e": round(t + min(q, D), 3)} for w, (p, q) in zip(ws, T)]})
    track += [y, np.zeros(int(l.get("gap", .1) * SR))]; t += (len(y) + int(l.get("gap", .1) * SR)) / SR
sf.write(out / "voice.wav", np.concatenate(track), SR); json.dump({"total": round(t + .1, 3), "lines": lines}, open(out / "timeline.json", "w", encoding="utf-8"), ensure_ascii=False)
n = sum(len(l["words"]) for l in lines); print(f"{proj['id']}: {t:.1f} с, {n} слов, {n / t:.1f} слов/с, считали {time.time() - t0:.0f} с")
