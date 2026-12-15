#!/usr/bin/env python3
"""История «В моём мире…» → скрипты для НАСТОЯЩЕГО Roblox Studio + озвучка и субтитры.

Шаг 1 (здесь):   python3 roblox/make_roblox.py blocky/stories/liars.json
Шаг 2 (Studio):  вставить install.luau в Command Bar (или Claude через Roblox Studio MCP),
                 нажать Play и записать окно (OBS / встроенная запись Roblox).
Шаг 3 (здесь):   python3 roblox/finish.py запись.mp4 output/roblox/<история>

Формат истории тот же, что у blocky/ — одну историю можно отрисовать и в 3D-движке, и в Roblox.
Дополнительно у актёра можно указать username или userId — тогда в кадре будет настоящий
аватар этого игрока со всей одеждой, или shirtId/pantsId/hairId/hatId/faceId из каталога.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "topic2video"))
sys.path.insert(0, str(HERE.parent / "blocky"))
import make_video as mv  # noqa: E402
from make_story import write_ass_with_hook  # noqa: E402

SIZES = {"short": (1080, 1920), "long": (1920, 1080)}


def long_string(text: str) -> str:
    """Luau long string literal [==[ ... ]==] с уровнем, которого нет в тексте."""
    level = 1
    while f"]{'=' * level}]" in text:
        level += 1
    eq = "=" * level
    return f"[{eq}[{text}]{eq}]"


def render_script(template: Path, story: dict) -> str:
    data = json.dumps(story, ensure_ascii=False, separators=(",", ":"))
    return template.read_text(encoding="utf-8").replace("__STORY_JSON__", long_string(data))


def install_snippet(server_src: str, client_src: str) -> str:
    return f"""-- Вставьте целиком в View > Command Bar Roblox Studio и нажмите Enter
-- (или Claude выполнит это через Roblox Studio MCP: execute_luau / run_code).
local SSS = game:GetService("ServerScriptService")
local SPS = game:GetService("StarterPlayer"):WaitForChild("StarterPlayerScripts")
workspace.StreamingEnabled = false -- сцены в 600 studs друг от друга, персонажа нет: стриминг скрыл бы их от клиента
for _, pair in ipairs({{{{SSS, "StoryServer"}}, {{SPS, "StoryCamera"}}}}) do
	local old = pair[1]:FindFirstChild(pair[2])
	if old then old:Destroy() end
end
local s = Instance.new("Script")
s.Name = "StoryServer"
s.Source = {long_string(server_src)}
s.Parent = SSS
local c = Instance.new("LocalScript")
c.Name = "StoryCamera"
c.Source = {long_string(client_src)}
c.Parent = SPS
print("[Story] скрипты установлены — нажмите Play (F5) и начните запись")
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="История → скрипты Roblox Studio + озвучка")
    ap.add_argument("story", type=Path)
    ap.add_argument("--format", choices=SIZES, default="short")
    ap.add_argument("--lang", default="ru")
    ap.add_argument("--voice")
    ap.add_argument("--rate", default="+10%")
    ap.add_argument("--tts", choices=["auto", "edge", "espeak"], default="auto")
    ap.add_argument("--lead-in", type=float, default=3.0, help="секунды зелёного кадра перед историей")
    ap.add_argument("--words-per-caption", type=int, default=2)
    ap.add_argument("--out", type=Path, default=Path("output/roblox"))
    args = ap.parse_args()

    story = json.loads(args.story.read_text(encoding="utf-8"))
    out = args.out / mv.slugify(story.get("title", "story"))
    work = out / "voice_parts"
    work.mkdir(parents=True, exist_ok=True)

    t = 0.0
    parts, caps = [], []
    for i, sc in enumerate(story["scenes"]):
        audio = mv.tts(sc["text"], work / f"v{i:02d}.mp3", args.lang,
                       args.voice or story.get("voice"), args.rate, args.tts)
        dur = mv.media_duration(audio) + 0.2
        seg = work / f"seg{i:02d}.wav"
        mv.run(["ffmpeg", "-y", "-i", str(audio), "-af", "apad", "-t", f"{dur:.3f}",
                "-ar", "44100", "-ac", "2", str(seg)])
        parts.append(seg)
        sc["duration"] = round(dur, 3)
        caps.append(mv.Scene(sc["text"], duration=dur))
        t += dur
    story["leadIn"] = args.lead_in
    story["format"] = args.format

    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
    mv.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out / "voice.wav")])
    shutil.rmtree(work, ignore_errors=True)

    cues = mv.build_captions(caps, args.words_per_caption)
    mv.write_srt(cues, out / "subtitles.srt")
    write_ass_with_hook(cues, out / "captions.ass", SIZES[args.format], story.get("hook", ""))

    server = render_script(HERE / "luau" / "StoryServer.server.luau", story)
    client = render_script(HERE / "luau" / "StoryCamera.client.luau", story)
    (out / "StoryServer.server.luau").write_text(server, encoding="utf-8")
    (out / "StoryCamera.client.luau").write_text(client, encoding="utf-8")
    (out / "install.luau").write_text(install_snippet(server, client), encoding="utf-8")
    (out / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")

    mv.log(f"Готово: {out}")
    mv.log(f"Озвучка {t:.1f} с. Дальше: install.luau → Command Bar в Studio → Play → запись "
           f"(~{t + args.lead_in + 3:.0f} с) → python3 roblox/finish.py <запись.mp4> {out}")


if __name__ == "__main__":
    main()
