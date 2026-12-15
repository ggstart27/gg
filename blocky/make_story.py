#!/usr/bin/env python3
"""Блочная 3D-история «В моём мире…» → готовый YouTube Shorts.

  python3 blocky/make_story.py blocky/stories/liars.json
  python3 blocky/make_story.py --idea "В моём мире у каждого над головой видно, сколько раз он соврал"

1. История — JSON (пишет Claude Code по команде /roblox, или Claude API по --idea).
2. Озвучка каждой сцены — edge-tts (интернет) или espeak-ng (офлайн).
3. Видеоряд — 3D-движок blocky/engine (three.js в headless Chromium), длина сцены = длина фразы.
4. Субтитры крупными словами + верхняя плашка («В МОЁМ МИРЕ…»), фоновая музыка, превью.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "topic2video"))
import make_video as mv  # noqa: E402  (tts, субтитры, ffmpeg-утилиты)

SIZES = {"short": (1080, 1920), "long": (1920, 1080)}

STORY_PROMPT = """Ты сценарист вирусных YouTube Shorts в жанре «В моём мире…»: короткие истории
в блочном 3D-мире (как в играх-песочницах), рассказ от первого лица, неожиданный поворот в конце.
Идея: «{idea}». Язык: {lang}. 8–11 сцен, общая озвучка 40–60 секунд, в каждой сцене 1–2 коротких фразы.
Первая фраза начинается со слов «В моём мире…». Концовка — поворот или клиффхэнгер («Часть 2?»).
Для каждой сцены опиши картинку полями движка:
  setting: town|city|park|room; time: day|sunset|night;
  camera: wide|orbit|push|closeup|follow|top|low; focus: индекс актёра для камеры;
  actors: [{{shirt, pants, skin, hair|null, hat|null, face: happy|sad|shock|angry|neutral,
            action: idle|walk|run|jump|wave|dance|sad|point|shock|fall|sit,
            label: текст над головой или null, labelColor, x, z, dir (градусы), speed}}]
  props: [{{type: coin|crate|car|sign|portal, x, z, dir, text, color}}]
Герой («я») во всех сценах в одной и той же одежде. Координаты x,z в пределах −10..10.
Верни ТОЛЬКО JSON:
{{"title": "...", "hook": "В МОЁМ МИРЕ…", "description": "...", "tags": ["..."],
  "seed": 1, "scenes": [{{"text": "...", "setting": "...", "time": "...", "camera": "...",
  "focus": 0, "actors": [...], "props": [...]}}]}}"""


def story_from_claude(idea: str, lang: str) -> dict:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Для --idea нужен ANTHROPIC_API_KEY (или запустите /roblox в Claude Code).")
    import anthropic
    mv.log(f"Пишу историю через Claude ({mv.CLAUDE_MODEL})…")
    msg = anthropic.Anthropic().messages.create(
        model=mv.CLAUDE_MODEL, max_tokens=8000,
        messages=[{"role": "user", "content": STORY_PROMPT.format(idea=idea, lang=lang)}])
    raw = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    return json.loads(re.search(r"\{.*\}", raw, re.S).group(0))


def write_ass_with_hook(cues, path: Path, size, hook: str) -> None:
    """Крупные жёлтые субтитры по центру + постоянная плашка сверху."""
    w, h = size
    fs = int(min(w, h) * 0.085)
    hook_fs = int(min(w, h) * 0.075)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,{fs},&H0000F0FF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,{max(fs // 10, 4)},3,5,40,40,0,1
Style: Hook,DejaVu Sans,{hook_fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,3,{hook_fs // 5},0,8,40,40,{int(h * 0.07)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def t(s: float) -> str:
        return mv.ts(s, ".")[1:-1]
    total = cues[-1][1] if cues else 0
    # \pos — субтитры чуть ниже центра (на уровне груди героя), с «выпрыгиванием»
    cy = int(h * 0.76)
    lines = [f"Dialogue: 1,{t(0)},{t(total)},Hook,,0,0,0,,{hook}"] if hook else []
    lines += [
        f"Dialogue: 0,{t(a)},{t(b)},Cap,,0,0,0,,{{\\pos({w // 2},{cy})\\fscx70\\fscy70"
        f"\\t(0,90,\\fscx105\\fscy105)\\t(90,160,\\fscx100\\fscy100)}}{txt.upper()}"
        for a, b, txt in cues
    ]
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Блочная история «В моём мире…» → MP4")
    ap.add_argument("story", nargs="?", type=Path, help="JSON истории (см. blocky/stories/)")
    ap.add_argument("--idea", help="идея одной строкой — историю напишет Claude API")
    ap.add_argument("--format", choices=SIZES, default="short")
    ap.add_argument("--lang", default="ru")
    ap.add_argument("--voice", help="голос edge-tts, напр. ru-RU-SvetlanaNeural")
    ap.add_argument("--rate", default="+10%")
    ap.add_argument("--tts", choices=["auto", "edge", "espeak"], default="auto")
    ap.add_argument("--music", type=Path, help="фоновая музыка (mp3)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--preview", action="store_true", help="быстрый черновик 540p/15fps")
    ap.add_argument("--words-per-caption", type=int, default=2)
    ap.add_argument("--out", type=Path, default=Path("output"))
    args = ap.parse_args()

    if not (args.story or args.idea):
        ap.error("укажите файл истории или --idea")
    for tool in ("ffmpeg", "node"):
        if not shutil.which(tool):
            sys.exit(f"Нужен {tool}")

    story = (json.loads(args.story.read_text(encoding="utf-8")) if args.story
             else story_from_claude(args.idea, args.lang))
    size = SIZES[args.format]
    fps = args.fps
    if args.preview:
        size, fps = (size[0] // 2, size[1] // 2), 15

    out_dir = args.out / mv.slugify(story.get("title", "story"))
    work = out_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    (out_dir / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
    mv.log(f"История: «{story.get('title')}», сцен: {len(story['scenes'])}")

    # 1) озвучка и тайминг
    t = 0.0
    voice_parts, scenes_for_caps = [], []
    for i, sc in enumerate(story["scenes"]):
        audio = mv.tts(sc["text"], work / f"v{i:02d}.mp3", args.lang,
                       args.voice or story.get("voice"), args.rate, args.tts)
        dur = mv.media_duration(audio) + 0.2
        padded = work / f"seg{i:02d}.wav"
        mv.run(["ffmpeg", "-y", "-i", str(audio), "-af", "apad", "-t", f"{dur:.3f}",
                "-ar", "44100", "-ac", "2", str(padded)])
        voice_parts.append(padded)
        sc["start"], sc["duration"] = round(t, 3), round(dur, 3)
        scenes_for_caps.append(mv.Scene(sc["text"], duration=dur))
        t += dur
    mv.log(f"Озвучка готова: {t:.1f} с")

    timeline = work / "timeline.json"
    timeline.write_text(json.dumps(story, ensure_ascii=False), encoding="utf-8")

    # 2) 3D-видеоряд
    silent = work / "picture.mp4"
    mv.log("Рендерю 3D-сцены (это самая долгая часть)…")
    subprocess.run(["node", str(HERE / "render.mjs"), str(timeline), str(silent),
                    str(size[0]), str(size[1]), str(fps)], check=True)

    # 3) звук: склейка фраз (+ музыка)
    lst = work / "voice.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in voice_parts), encoding="utf-8")
    voice = work / "voice.wav"
    mv.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(voice)])

    # 4) субтитры и финальная сборка
    cues = mv.build_captions(scenes_for_caps, args.words_per_caption)
    mv.write_srt(cues, out_dir / "subtitles.srt")
    ass = work / "captions.ass"
    write_ass_with_hook(cues, ass, size, story.get("hook", ""))
    ass_arg = str(ass.resolve()).replace("\\", "/").replace(":", "\\:")
    final = out_dir / "video.mp4"
    cmd = ["ffmpeg", "-y", "-i", str(silent), "-i", str(voice)]
    if args.music:
        cmd += ["-stream_loop", "-1", "-i", str(args.music), "-filter_complex",
                f"[0:v]ass='{ass_arg}'[v];[2:a]volume=0.10[m];"
                f"[1:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
                "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-vf", f"ass='{ass_arg}'", "-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final)]
    mv.run(cmd)

    # 5) превью и метаданные
    frame = work / "thumb_src.jpg"
    first = story["scenes"][0]
    mv.run(["ffmpeg", "-y", "-ss", f"{first['duration'] * 0.6:.2f}", "-i", str(silent),
            "-frames:v", "1", str(frame)])
    thumb_script = mv.Script(story.get("title", ""), [], thumbnail_text=story.get("thumbnail_text")
                             or story.get("title", ""))
    mv.thumbnail(thumb_script, frame, size, out_dir / "thumbnail.jpg")
    (out_dir / "metadata.json").write_text(json.dumps({
        "title": story.get("title", "")[:100],
        "description": story.get("description", ""),
        "tags": story.get("tags", []),
        "duration_sec": round(mv.media_duration(final), 1),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    if not os.environ.get("T2V_KEEP_WORK"):
        shutil.rmtree(work, ignore_errors=True)
    mv.log(f"Готово: {final}")


if __name__ == "__main__":
    main()
