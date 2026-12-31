"""Проверка речи: Whisper слушает озвучку, сравниваем с текстом сценария."""
import json, re, sys, pathlib, difflib, numpy as np, soundfile as sf, sherpa_onnx
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent
proj = json.load(open(sys.argv[1], encoding="utf-8")); b = ROOT / "build" / proj["id"]
tl = json.load(open(b / "timeline.json", encoding="utf-8")); y, sr = sf.read(b / "voice.wav", dtype="float32")
m = ROOT / "models/sherpa-onnx-whisper-base"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=str(m / "base-encoder.int8.onnx"), decoder=str(m / "base-decoder.int8.onnx"), tokens=str(m / "base-tokens.txt"), language="ru", num_threads=1)
norm = lambda s: re.sub(r"[^а-я0-9 ]", "", s.lower().replace("ё", "е"))
def one(i):
    l = tl["lines"][i]; s = rec.create_stream(); s.set_option("max_tokens_per_second", "20"); s.accept_waveform(sr, np.pad(y[int(l["s"] * sr):int(l["e"] * sr)], 8000)); rec.decode_stream(s)
    return difflib.SequenceMatcher(None, norm(proj["lines"][i]["say"]), norm(s.result.text)).ratio(), s.result.text
with ThreadPoolExecutor(2) as ex: res = list(ex.map(one, range(len(tl["lines"]))))
print(f"{proj['id']}: разборчивость {np.mean([r[0] for r in res]):.0%}")
for i, (r, t) in enumerate(res):
    if r < 0.85: print(f"  строка {i} {r:.0%}: «{proj['lines'][i]['say']}» -> «{t.strip()}»")
