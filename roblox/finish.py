#!/usr/bin/env python3
"""Запись из Roblox Studio → готовый Shorts.

  python3 roblox/finish.py recording.mp4 output/roblox/<история> [--music track.mp3]

Находит конец зелёного кадра (метка из StoryCamera), обрезает запись под длину озвучки,
кадрирует в 9:16 (или 16:9), накладывает озвучку, крупные субтитры и плашку «В МОЁМ МИРЕ…».
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "topic2video"))
import make_video as mv  # noqa: E402

SIZES = {"short": (1080, 1920), "long": (1920, 1080)}


def find_story_start(video: Path, scan_seconds: float = 120, fps: int = 20) -> float:
    """Секунда, на которой заканчивается зелёный кадр-метка."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-t", str(scan_seconds), "-i", str(video),
         "-vf", f"fps={fps},scale=8:8,scale=1:1:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    seen_green, last_green = False, -1
    for i in range(0, len(raw) - 2, 3):
        r, g, b = raw[i], raw[i + 1], raw[i + 2]
        is_green = g > 150 and r < 110 and b < 110
        if is_green:
            seen_green, last_green = True, i // 3
        elif seen_green:
            return (last_green + 1) / fps
    if not seen_green:
        raise SystemExit("Зелёный кадр-метка не найден. Укажите начало вручную: --start <секунды>")
    raise SystemExit("Запись кончилась на зелёном кадре — история не началась?")


def main() -> None:
    ap = argparse.ArgumentParser(description="Запись Roblox → готовое видео")
    ap.add_argument("recording", type=Path)
    ap.add_argument("story_dir", type=Path, help="папка от make_roblox.py")
    ap.add_argument("--start", type=float, help="начало истории в записи (иначе — по зелёному кадру)")
    ap.add_argument("--music", type=Path)
    args = ap.parse_args()

    d = args.story_dir
    story = json.loads((d / "story.json").read_text(encoding="utf-8"))
    w, h = SIZES[story.get("format", "short")]
    voice = d / "voice.wav"
    total = mv.media_duration(voice)
    start = args.start if args.start is not None else find_story_start(args.recording)
    mv.log(f"История в записи начинается на {start:.2f} с, длина {total:.1f} с")

    # кадрирование: заполнить кадр w×h по центру (широкое окно → вырезается середина)
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,"
          f"ass='{str((d / 'captions.ass').resolve()).replace(chr(92), '/').replace(':', chr(92) + ':')}'")
    cmd = ["ffmpeg", "-y", "-ss", f"{start:.3f}", "-t", f"{total:.3f}", "-i", str(args.recording),
           "-i", str(voice)]
    if args.music:
        cmd += ["-stream_loop", "-1", "-i", str(args.music), "-filter_complex",
                f"[0:v]{vf}[v];[2:a]volume=0.10[m];[1:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
                "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-vf", vf, "-map", "0:v", "-map", "1:a"]
    final = d / "video.mp4"
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final)]
    mv.run(cmd)

    frame = d / "thumb_src.jpg"
    mv.run(["ffmpeg", "-y", "-ss", f"{start + 1.5:.2f}", "-i", str(args.recording), "-frames:v", "1", str(frame)])
    mv.thumbnail(mv.Script(story.get("title", ""), [], thumbnail_text=story.get("thumbnail_text") or story.get("title", "")),
                 frame, (w, h), d / "thumbnail.jpg")
    frame.unlink(missing_ok=True)
    (d / "metadata.json").write_text(json.dumps({
        "title": story.get("title", "")[:100], "description": story.get("description", ""),
        "tags": story.get("tags", []), "duration_sec": round(mv.media_duration(final), 1),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    mv.log(f"Готово: {final}")


if __name__ == "__main__":
    main()
