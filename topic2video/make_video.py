#!/usr/bin/env python3
"""topic2video — одна тема на входе, готовое видео для YouTube на выходе.

Шаги:
  1. Сценарий     — Claude API (ANTHROPIC_API_KEY), иначе встроенный шаблон.
  2. Озвучка      — edge-tts (бесплатно, нужен интернет), иначе espeak-ng (офлайн).
  3. Картинка     — стоковые видео Pexels (PEXELS_API_KEY), иначе сгенерированные слайды.
  4. Субтитры     — по фразам, синхронно с озвучкой (вшиваются в видео + .srt).
  5. Сборка       — ffmpeg: сцены, субтитры, фоновая музыка (необязательно).
  6. Для YouTube  — название, описание, теги (metadata.json) и превью (thumbnail.png).

Пример:
  python topic2video/make_video.py "Почему небо голубое" --format short
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
import re
import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # pragma: no cover
    sys.exit("Нужен Pillow: pip install -r topic2video/requirements.txt")

FORMATS = {"short": (1080, 1920), "long": (1920, 1080)}
FPS = 30
CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
EDGE_VOICES = {
    "ru": "ru-RU-DmitryNeural",
    "en": "en-US-AndrewNeural",
    "uk": "uk-UA-OstapNeural",
    "kk": "kk-KZ-DauletNeural",
    "de": "de-DE-ConradNeural",
    "es": "es-ES-AlvaroNeural",
}
PALETTES = [
    ("#0f2027", "#2c5364"), ("#1a2a6c", "#b21f1f"), ("#232526", "#414345"),
    ("#141e30", "#243b55"), ("#3a1c71", "#d76d77"), ("#000428", "#004e92"),
    ("#0b486b", "#f56217"), ("#1d4350", "#a43931"),
]


def log(msg: str) -> None:
    print(f"[topic2video] {msg}", flush=True)


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Команда упала: {' '.join(cmd[:6])}…\n{proc.stderr[-2000:]}")


def media_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


# ---------------------------------------------------------------- 1. сценарий
@dataclass
class Scene:
    text: str
    keywords: str = ""
    headline: str = ""
    audio: Path | None = None
    duration: float = 0.0
    visual: Path | None = None


@dataclass
class Script:
    title: str
    scenes: list[Scene]
    description: str = ""
    tags: list[str] = field(default_factory=list)
    thumbnail_text: str = ""


SCRIPT_PROMPT = """Ты сценарист YouTube-канала без лица. Напиши сценарий видео на тему: «{topic}».
Язык: {lang}. Формат: {fmt_desc}. Примерно {n} сцен, в каждой 1–2 коротких разговорных предложения.
Первая сцена — сильный крючок, последняя — призыв подписаться. Факты только проверенные.
Для каждой сцены дай 2–4 английских ключевых слова для поиска стокового видео
и короткий заголовок на экран (2–4 слова на языке видео).
Верни ТОЛЬКО JSON без пояснений:
{{"title": "...", "thumbnail_text": "2-4 слова для превью",
  "description": "описание для YouTube, 2-3 абзаца",
  "tags": ["...", "..."],
  "scenes": [{{"text": "...", "keywords": "...", "headline": "..."}}]}}"""


def script_from_claude(topic: str, lang: str, fmt: str, n: int) -> Script | None:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    try:
        import anthropic
    except ImportError:
        log("Пакет anthropic не установлен — использую шаблон сценария")
        return None
    fmt_desc = "вертикальный Shorts до 60 секунд" if fmt == "short" else "горизонтальное видео 3–5 минут"
    log(f"Пишу сценарий через Claude ({CLAUDE_MODEL})…")
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": SCRIPT_PROMPT.format(
            topic=topic, lang=lang, fmt_desc=fmt_desc, n=n)}],
    )
    raw = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        log("Claude вернул не JSON — использую шаблон")
        return None
    data = json.loads(match.group(0))
    return Script(
        title=data.get("title", topic),
        scenes=[scene_from_dict(s) for s in data["scenes"] if s.get("text")],
        description=data.get("description", ""),
        tags=data.get("tags", []),
        thumbnail_text=data.get("thumbnail_text", ""),
    )


def script_from_template(topic: str, lang: str) -> Script:
    log("ANTHROPIC_API_KEY не задан — беру шаблонный сценарий (для черновика)")
    if lang == "ru":
        lines = [
            (f"Знаете ли вы всё о теме «{topic}»? Спорим, что нет!", topic),
            (f"Сегодня разберём «{topic}» коротко и по делу.", "Коротко и по делу"),
            ("Начнём с главного: почему об этом вообще стоит знать.", "Почему это важно"),
            ("Дальше — факт, который удивляет большинство людей.", "Удивительный факт"),
            ("А вот что можно сделать с этим уже сегодня.", "Что делать"),
            ("Если было полезно — подпишитесь, впереди ещё больше интересного!", "Подпишись!"),
        ]
        desc = f"Коротко и понятно о теме: {topic}."
    else:
        lines = [
            (f"Think you know everything about {topic}? Think again!", topic),
            (f"Today we break down {topic} in under a minute.", "Quick breakdown"),
            ("First, why it matters at all.", "Why it matters"),
            ("Next, the fact that surprises most people.", "Surprising fact"),
            ("And here is what you can do with it today.", "What to do"),
            ("If this helped, subscribe for more!", "Subscribe!"),
        ]
        desc = f"A quick explainer about {topic}."
    words = [w for w in re.findall(r"\w+", topic.lower()) if len(w) > 3][:5]
    return Script(title=topic, scenes=[Scene(t, topic, h) for t, h in lines],
                  description=desc, tags=words or [topic], thumbnail_text=topic)


# ---------------------------------------------------------------- 2. озвучка
async def _edge_tts(text: str, voice: str, out: Path, rate: str) -> None:
    import edge_tts
    last = None
    for attempt in range(5):  # сервис Edge периодически рвёт соединение
        try:
            await asyncio.wait_for(edge_tts.Communicate(text, voice, rate=rate).save(str(out)), 45)
            return
        except Exception as exc:
            last = exc
            await asyncio.sleep(2 + attempt * 2)
    raise last


_EDGE_OK = True


def tts(text: str, out_mp3: Path, lang: str, voice: str | None, rate: str, engine: str) -> Path:
    global _EDGE_OK
    if engine == "edge" or (engine == "auto" and _EDGE_OK):
        try:
            asyncio.run(_edge_tts(text, voice or EDGE_VOICES.get(lang, EDGE_VOICES["en"]), out_mp3, rate))
            if out_mp3.exists() and out_mp3.stat().st_size > 0:
                return out_mp3
        except Exception as exc:  # сеть, отсутствие пакета и т.п.
            if engine == "edge":
                raise
            _EDGE_OK = False
            log(f"edge-tts недоступен ({type(exc).__name__}) — дальше озвучиваю через espeak-ng")
    espeak = shutil.which("espeak-ng") or shutil.which("espeak")
    if not espeak:
        raise RuntimeError("Нет ни edge-tts (интернет), ни espeak-ng. Установите: pip install edge-tts")
    wav = out_mp3.with_suffix(".wav")
    run([espeak, "-v", lang, "-s", "165", "-w", str(wav), text])
    return wav


# ---------------------------------------------------------------- 3. картинка
def pexels_video(query: str, size: tuple[int, int], dest: Path) -> Path | None:
    key = os.environ.get("PEXELS_API_KEY")
    if not key or not query:
        return None
    try:
        import requests
        orientation = "portrait" if size[1] > size[0] else "landscape"
        r = requests.get("https://api.pexels.com/videos/search", timeout=20,
                         headers={"Authorization": key},
                         params={"query": query, "orientation": orientation, "per_page": 10})
        r.raise_for_status()
        videos = r.json().get("videos", [])
        random.shuffle(videos)
        for v in videos:
            files = sorted((f for f in v["video_files"] if f.get("width") and f.get("height")),
                           key=lambda f: abs(f["height"] - size[1]))
            for f in files:
                if f.get("file_type") == "video/mp4":
                    with requests.get(f["link"], stream=True, timeout=60) as resp:
                        resp.raise_for_status()
                        with open(dest, "wb") as fh:
                            for chunk in resp.iter_content(1 << 16):
                                fh.write(chunk)
                    return dest
    except Exception as exc:
        log(f"Pexels: {exc} — рисую слайд")
    return None


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default(size)


def gradient(size: tuple[int, int], c1: str, c2: str) -> Image.Image:
    w, h = size
    top = Image.new("RGB", (1, 2))
    top.putpixel((0, 0), Image.new("RGB", (1, 1), c1).getpixel((0, 0)))
    top.putpixel((0, 1), Image.new("RGB", (1, 1), c2).getpixel((0, 0)))
    return top.resize((w, h), Image.BILINEAR)


def slide(size: tuple[int, int], headline: str, index: int, total: int, dest: Path) -> Path:
    """Фон для сцены без стока: градиент, мягкие круги, крупный заголовок."""
    w, h = size
    # рисуем с запасом 15% — под эффект наезда камеры (zoompan)
    big = (int(w * 1.15), int(h * 1.15))
    c1, c2 = PALETTES[index % len(PALETTES)]
    img = gradient(big, c1, c2)
    layer = Image.new("RGBA", big, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(index)
    for _ in range(7):
        r = rnd.randint(big[0] // 10, big[0] // 3)
        x, y = rnd.randint(0, big[0]), rnd.randint(0, big[1])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(12, 35)))
    layer = layer.filter(ImageFilter.GaussianBlur(40))
    img = Image.alpha_composite(img.convert("RGBA"), layer)
    d = ImageDraw.Draw(img)
    f = font(int(min(big) * 0.075))
    wrapped = textwrap.fill(headline.upper(), width=14 if h > w else 24)
    bbox = d.multiline_textbbox((0, 0), wrapped, font=f, align="center", spacing=18)
    tx = (big[0] - (bbox[2] - bbox[0])) / 2
    ty = big[1] * 0.30 - (bbox[3] - bbox[1]) / 2
    d.multiline_text((tx, ty), wrapped, font=f, fill="white", align="center", spacing=18,
                     stroke_width=6, stroke_fill="black")
    small = font(int(min(big) * 0.03), bold=False)
    d.text((big[0] / 2, big[1] * 0.08), f"{index + 1} / {total}", font=small,
           fill=(255, 255, 255, 200), anchor="mm")
    img.convert("RGB").save(dest, quality=92)
    return dest


def headline_for(sc: Scene) -> str:
    if sc.headline:
        return sc.headline
    first_clause = re.split(r"[,.!?:;—–]", sc.text, maxsplit=1)[0]
    return " ".join(first_clause.split()[:4])


def scene_from_dict(s: dict) -> Scene:
    return Scene(s["text"], s.get("keywords", ""), s.get("headline", ""))


# ---------------------------------------------------------------- 4. субтитры
def split_caption(text: str, max_words: int) -> list[str]:
    words = text.split()
    return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)] or [text]


def ts(sec: float, sep: str = ",") -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def build_captions(scenes: list[Scene], max_words: int) -> list[tuple[float, float, str]]:
    cues, t = [], 0.0
    for sc in scenes:
        chunks = split_caption(sc.text, max_words)
        weights = [max(len(c), 1) for c in chunks]
        total = sum(weights)
        start = t
        for c, wgt in zip(chunks, weights):
            end = start + sc.duration * wgt / total
            cues.append((start, end, c))
            start = end
        t += sc.duration
    return cues


def write_srt(cues, path: Path) -> None:
    path.write_text("\n".join(
        f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n" for i, (a, b, txt) in enumerate(cues, 1)),
        encoding="utf-8")


def write_ass(cues, path: Path, size: tuple[int, int]) -> None:
    w, h = size
    fs = int(min(w, h) * 0.065)
    margin_v = int(h * (0.22 if h > w else 0.08))
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,DejaVu Sans,{fs},&H0000FFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,{max(fs // 12, 3)},2,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def ass_ts(s: float) -> str:
        return ts(s, ".")[1:-1]  # H:MM:SS.cc
    lines = [
        f"Dialogue: 0,{ass_ts(a)},{ass_ts(b)},Main,,0,0,0,,{{\\fad(80,40)}}{txt.upper()}"
        for a, b, txt in cues
    ]
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- 5. сборка
def render_scene(sc: Scene, size: tuple[int, int], out: Path) -> Path:
    w, h = size
    frames = max(int(sc.duration * FPS), 1)
    if sc.visual and sc.visual.suffix == ".mp4":
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
              f"fps={FPS},format=yuv420p")
        cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(sc.visual), "-i", str(sc.audio)]
    else:
        vf = (f"zoompan=z='min(zoom+0.0009,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={frames}:s={w}x{h}:fps={FPS},format=yuv420p")
        cmd = ["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(sc.visual),
               "-i", str(sc.audio)]
    cmd += ["-vf", vf, "-map", "0:v", "-map", "1:a", "-t", f"{sc.duration:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", str(out)]
    run(cmd)
    return out


def assemble(clips: list[Path], ass: Path, music: Path | None, out: Path, work: Path) -> None:
    lst = work / "concat.txt"
    lst.write_text("".join(f"file '{c.resolve()}'\n" for c in clips), encoding="utf-8")
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)])
    ass_arg = str(ass.resolve()).replace("\\", "/").replace(":", "\\:")
    cmd = ["ffmpeg", "-y", "-i", str(joined)]
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music),
                "-filter_complex",
                f"[0:v]ass='{ass_arg}'[v];[1:a]volume=0.12[m];"
                f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
                "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-vf", f"ass='{ass_arg}'", "-map", "0:v", "-map", "0:a"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    run(cmd)


def thumbnail(script: Script, first_visual: Path | None, size: tuple[int, int], dest: Path) -> None:
    tw, th = 1280, 720
    if first_visual and first_visual.suffix != ".mp4":
        base = Image.open(first_visual).convert("RGB")
    else:
        base = gradient((tw, th), *PALETTES[0]).convert("RGB")
    base = base.resize((tw, int(tw * base.height / base.width)))
    top = max((base.height - th) // 2, 0)
    base = base.crop((0, top, tw, top + th)).filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(base)
    text = textwrap.fill((script.thumbnail_text or script.title).upper(), width=16)
    f = font(96)
    d.multiline_text((tw / 2, th / 2), text, font=f, fill="#FFE600", anchor="mm",
                     align="center", spacing=12, stroke_width=8, stroke_fill="black")
    base.save(dest, quality=92)


# ---------------------------------------------------------------- main
def slugify(s: str) -> str:
    s = re.sub(r"[^\w\s-]", "", s.lower(), flags=re.U).strip()
    return re.sub(r"[\s_]+", "-", s)[:60] or "video"


def main() -> None:
    ap = argparse.ArgumentParser(description="Тема → готовое видео для YouTube")
    ap.add_argument("topic", help="тема видео")
    ap.add_argument("--format", choices=FORMATS, default="short",
                    help="short = вертикальное 9:16 (Shorts), long = 16:9")
    ap.add_argument("--lang", default="ru", help="язык сценария и озвучки (ru, en, …)")
    ap.add_argument("--scenes", type=int, default=0, help="число сцен (по умолчанию 7 / 20)")
    ap.add_argument("--voice", help="голос edge-tts, напр. ru-RU-SvetlanaNeural")
    ap.add_argument("--rate", default="+8%", help="скорость речи edge-tts")
    ap.add_argument("--tts", choices=["auto", "edge", "espeak"], default="auto")
    ap.add_argument("--music", type=Path, help="mp3 фоновой музыки (громкость 12%)")
    ap.add_argument("--script-file", type=Path, help="свой сценарий в JSON (формат как у Claude)")
    ap.add_argument("--words-per-caption", type=int, default=3)
    ap.add_argument("--out", type=Path, default=Path("output"))
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("Нужен ffmpeg: https://ffmpeg.org/download.html")

    size = FORMATS[args.format]
    n = args.scenes or (7 if args.format == "short" else 20)

    if args.script_file:
        data = json.loads(args.script_file.read_text(encoding="utf-8"))
        script = Script(data.get("title", args.topic),
                        [scene_from_dict(s) for s in data["scenes"]],
                        data.get("description", ""), data.get("tags", []),
                        data.get("thumbnail_text", ""))
    else:
        script = (script_from_claude(args.topic, args.lang, args.format, n)
                  or script_from_template(args.topic, args.lang))

    out_dir = args.out / slugify(script.title)
    work = out_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    (out_dir / "script.json").write_text(json.dumps({
        "title": script.title, "thumbnail_text": script.thumbnail_text,
        "description": script.description, "tags": script.tags,
        "scenes": [{"text": s.text, "keywords": s.keywords, "headline": s.headline}
                   for s in script.scenes],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"Сценарий: «{script.title}», сцен: {len(script.scenes)}")

    clips = []
    for i, sc in enumerate(script.scenes):
        log(f"Сцена {i + 1}/{len(script.scenes)}: озвучка и картинка")
        audio = tts(sc.text, work / f"voice_{i:02d}.mp3", args.lang, args.voice, args.rate, args.tts)
        sc.duration = media_duration(audio) + 0.25
        padded = work / f"voice_{i:02d}_pad.m4a"
        run(["ffmpeg", "-y", "-i", str(audio), "-af", "apad=pad_dur=0.25",
             "-c:a", "aac", "-b:a", "192k", str(padded)])
        sc.audio = padded
        sc.visual = (pexels_video(sc.keywords, size, work / f"stock_{i:02d}.mp4")
                     or slide(size, headline_for(sc), i, len(script.scenes),
                              work / f"slide_{i:02d}.jpg"))
        clips.append(render_scene(sc, size, work / f"scene_{i:02d}.mp4"))

    cues = build_captions(script.scenes, args.words_per_caption)
    write_srt(cues, out_dir / "subtitles.srt")
    write_ass(cues, work / "subtitles.ass", size)

    final = out_dir / "video.mp4"
    log("Склеиваю финальное видео…")
    assemble(clips, work / "subtitles.ass", args.music, final, work)
    thumbnail(script, script.scenes[0].visual, size, out_dir / "thumbnail.jpg")
    (out_dir / "metadata.json").write_text(json.dumps({
        "title": script.title[:100], "description": script.description,
        "tags": script.tags, "format": args.format,
        "duration_sec": round(media_duration(final), 1),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    if not os.environ.get("T2V_KEEP_WORK"):
        shutil.rmtree(work, ignore_errors=True)
    log(f"Готово: {final}  ({media_duration(final):.1f} с)")


if __name__ == "__main__":
    main()
