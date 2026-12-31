# Студия Shorts

Делает готовые вертикальные ролики (1080×1920, 30 fps) из одного файла сценария. Рендер, голос, музыка, звуки и субтитры работают локально, без платных сервисов.

```bash
./setup.sh live                          # один раз: зависимости и живые голоса (около 9 ГБ)
./make.sh projects/gorod-privet.json     # -> out/gorod-privet.mp4   (основной шаблон)
./make.sh projects/roblox-chisla.json    # -> out/roblox-chisla.mp4
./make.sh projects/nelovko-taksi.json    # -> out/nelovko-taksi.mp4
```

## Шаблоны
| `template` | Что это | Пример |
|---|---|---|
| `night` | Страшная история: классические блочные герои, волосы прядями, тёплые лампы и ночь. Кадры описаны в `engine/night.js`, объект `SC` | `projects/tri-stuka.json` |
| `blocks` | **Основной.** «В этом городе…»: гладкий пластик, улица, машины, день/закат/ночь, живой голос | `projects/gorod-privet.json` |
| `roblox` | 3D-город из блоков, «в этом городе есть странное правило», герой Тим | `projects/roblox-chisla.json` |
| `toon` | 2D-мультик про неловкие ситуации, герой Гоша | `projects/nelovko-taksi.json` |

## Как сделать новый ролик
Скопируйте пример из `projects/`, поменяйте `id` и строки `lines`:
- `say` — что говорит диктор (числа пишите словами), `v` — чей голос из `voices`, `gap` — пауза после строки, `hush` — выключить музыку;
- `sfx` — звук на слово номер `w` (с нуля): ding, pop, click, fanfare, sad, boing, thump, boom, whoosh, scratch, brake, meow, applause, rain, plane, wave, splash;
- `shots` — кадры; `w` — с какого слова начинается кадр.

**blocks:** `c` — камера `[x,y,z, куда x,y,z, угол]`, `c2` — куда она приедет; `on` — кто в кадре: `[x, z, поворот, поза, лицо, {to, s, talk}]`; `light` — day, dusk, night, shade; `ex` — толпа: walk, flee, look, hi, dull, none; `whip`, `flash`, `shake`, `speed` — склейки и удары; `st` — наклейки. Позы — `POSE`, лица — `FC` в `engine/blocks.js`.
**Живой голос** (`"tts": "live"`): в `voices` опишите голос словами в `design`. Для рассказчика добавьте `ref_text`, тогда один голос держится на весь ролик; `tempo` — скорость.
**roblox:** `cam` — `close`, `face`, `mid`, `low`, `two` или своя точка `pos`/`look`/`fov`; `set` меняет героя: `at`, `to`, `rot`, `pose`, `face`, `num` (число над головой), `numTo`. Позы — в `engine/roblox.js`, метод `pose`.
**toon:** `bg` — street, burst, cabin, back, map, highway, terminal, airport, sky, plane, beach; `actors` — кто в кадре, `pose`, `face`; `zoom` — наезд камеры.

Быстро посмотреть все кадры без рендера: `node tools/render.mjs projects/X.json --stills auto` (картинки в `build/X/stills`).

## Проверки
`tools/qa.py` запускается сам: размер, длина, громкость, чёрные и застывшие кадры. `tools/check_voice.py projects/X.json` — Whisper слушает озвучку и показывает неразборчивые строки.

## Из чего собрано
three.js (MIT), Qwen3-TTS (Apache-2.0), Whisper turbo через faster-whisper (MIT), Piper и голоса dmitri/denis (данные голосов CC0), Whisper через sherpa-onnx, шрифт Rubik (OFL), ffmpeg. Музыка и звуки синтезируются в `tools/mix.py`, чужих треков нет. Персонажи свои; логотипы Roblox не используются.

Ритм, склейки и подача шаблона `blocks` — по открытым разборам формата: [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill) и [roblox-in-this-town](https://github.com/laSenu/roblox-in-this-town) (оба MIT). Код, модели и сюжет свои.

### Готовый дубль вместо синтеза
Озвучку из любого сервиса или свою запись можно положить одним файлом: в `voices` укажите `"take": "projects/voice/имя.wav"`.
Файл сам режется на строки, субтитры и кадры встают по словам. `shift` поднимает тон вместе с тембром (1.28 = взрослый голос звучит подростком), `tempo` задаёт итоговую скорость.
Пример: `projects/tri-stuka.json` (Speko, `inworld-tts-2`, голос Dmitry).
