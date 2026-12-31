# Студия Shorts

Делает готовые вертикальные ролики (1080×1920, 30 fps) из одного файла сценария. Рендер, голос, музыка, звуки и субтитры работают локально, без платных сервисов.

```bash
./setup.sh                               # один раз: зависимости и русские голоса
./make.sh projects/roblox-chisla.json    # -> out/roblox-chisla.mp4
./make.sh projects/nelovko-taksi.json    # -> out/nelovko-taksi.mp4
```

## Шаблоны
| `template` | Что это | Пример |
|---|---|---|
| `roblox` | 3D-город из блоков, «в этом городе есть странное правило», герой Тим | `projects/roblox-chisla.json` |
| `toon` | 2D-мультик про неловкие ситуации, герой Гоша | `projects/nelovko-taksi.json` |

## Как сделать новый ролик
Скопируйте пример из `projects/`, поменяйте `id` и строки `lines`:
- `say` — что говорит диктор (числа пишите словами), `v` — чей голос из `voices`, `gap` — пауза после строки, `hush` — выключить музыку;
- `sfx` — звук на слово номер `w` (с нуля): ding, pop, click, fanfare, sad, boing, thump, boom, whoosh, scratch, brake, meow, applause, rain, plane, wave, splash;
- `shots` — кадры; `w` — с какого слова начинается кадр.

**roblox:** `cam` — `close`, `face`, `mid`, `low`, `two` или своя точка `pos`/`look`/`fov`; `set` меняет героя: `at`, `to`, `rot`, `pose`, `face`, `num` (число над головой), `numTo`. Позы — в `engine/roblox.js`, метод `pose`.
**toon:** `bg` — street, burst, cabin, back, map, highway, terminal, airport, sky, plane, beach; `actors` — кто в кадре, `pose`, `face`; `zoom` — наезд камеры.

Быстро посмотреть все кадры без рендера: `node tools/render.mjs projects/X.json --stills auto` (картинки в `build/X/stills`).

## Проверки
`tools/qa.py` запускается сам: размер, длина, громкость, чёрные и застывшие кадры. `tools/check_voice.py projects/X.json` — Whisper слушает озвучку и показывает неразборчивые строки.

## Из чего собрано
three.js (MIT), Piper и голоса dmitri/denis (данные голосов CC0), Whisper через sherpa-onnx, шрифт Rubik (OFL), ffmpeg. Музыка и звуки синтезируются в `tools/mix.py`, чужих треков нет. Персонажи свои; логотипы Roblox не используются.
