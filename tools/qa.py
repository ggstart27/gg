"""Проверка готового файла: размер, длина, громкость, чёрные и застывшие кадры."""
import json, re, subprocess, sys
f = sys.argv[1]; run = lambda *a: subprocess.run(a, capture_output=True, text=True)
i = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f).stdout)
v = next(s for s in i["streams"] if s["codec_type"] == "video"); au = next(s for s in i["streams"] if s["codec_type"] == "audio")
e = run("ffmpeg", "-hide_banner", "-i", f, "-vf", "scale=270:-2,blackdetect=d=0.05:pix_th=0.05,freezedetect=n=0.0003:d=1", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); peak = float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])
ok = [("1080x1920", (v["width"], v["height"]) == (1080, 1920)), ("30 fps", v["avg_frame_rate"] == "30/1"), (f"длина {float(i['format']['duration']):.1f} с (до 180)", float(i["format"]["duration"]) <= 180),
      ("звук и видео одной длины", abs(float(v["duration"]) - float(au["duration"])) < 0.15), (f"громкость {lufs} LUFS", -16 < lufs < -12), (f"пик {peak} dBTP", peak < -0.5),
      ("нет чёрных кадров", "black_start" not in e), ("нет застывших сцен", "freeze_start" not in e)]
for n, o in ok: print(("OK  " if o else "ПЛОХО  ") + n)
sys.exit(not all(o for _, o in ok))
