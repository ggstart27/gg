# gg — фабрика YouTube-видео: одна тема → готовый ролик

В репозитории собраны лучшие open-source инструменты с GitHub для автоматического
создания видео (папка `tools/`) и два своих конвейера:

- **topic2video** (`topic2video/`) — из одной темы готовый MP4 со сценарием, озвучкой,
  субтитрами, превью, названием, описанием и тегами;
- **blocky** (`blocky/`) — блочные 3D-истории «В моём мире…» в стиле Roblox для Shorts.

## Быстрый старт

```bash
git clone https://github.com/ggstart27/gg && cd gg
scripts/setup.sh                       # подмодули + зависимости (нужен ffmpeg)
python3 topic2video/make_video.py "Почему небо голубое"            # Shorts 9:16
python3 topic2video/make_video.py "История интернета" --format long # 16:9
```

Результат появится в `output/<название>/`:

| Файл | Что это |
|---|---|
| `video.mp4` | готовое видео с озвучкой и вшитыми субтитрами |
| `thumbnail.jpg` | превью 1280×720 |
| `subtitles.srt` | субтитры для загрузки на YouTube |
| `metadata.json` | название, описание, теги |
| `script.json` | сценарий: можно поправить и пересобрать через `--script-file` |

### В Claude Code — одной командой

```
/video Почему кошки мурчат
/video История Древнего Рима long
```

Claude сам пишет сценарий (ключ API не нужен), собирает видео и проверяет кадры.
Команда — `.claude/commands/video.md`, навык — `.claude/skills/topic-to-video/`.

## Блочные истории «В моём мире…» (стиль Roblox) — папка `blocky/`

Shorts в жанре «В моём мире у каждого…»: блочные 3D-персонажи, городок, числа и подписи
над головами, озвучка от первого лица, крупные субтитры и плашка «В МОЁМ МИРЕ…» сверху.
Всё рисует собственный 3D-движок (three.js) — без платных сервисов и без логотипов Roblox.

```bash
# в Claude Code — Claude сам пишет историю и собирает видео:
/roblox у каждого над головой видно, сколько раз он соврал

# вручную — из готовой истории:
python3 blocky/make_story.py blocky/stories/liars.json --preview   # быстрый черновик 540p
python3 blocky/make_story.py blocky/stories/liars.json             # финал 1080×1920
```

История — JSON-файл (пример: `blocky/stories/liars.json`). На каждую сцену: фраза диктора
и картинка — место (`town`, `city`, `park`, `room`), время суток (`day`, `sunset`, `night`),
камера (`wide`, `orbit`, `push`, `closeup`, `follow`, `top`, `low`), персонажи (одежда, причёска,
шляпа, лицо `happy/sad/shock/angry/neutral`, действие `idle/walk/run/jump/wave/dance/sad/point/shock/fall/sit`,
подпись над головой) и предметы (`coin`, `crate`, `car`, `sign`, `portal`).
Длина каждой сцены подстраивается под озвучку автоматически. Рендер — около 10 минут на минуту видео.

### Как сделать качество выше

| Переменная / флаг | Что даёт |
|---|---|
| `ANTHROPIC_API_KEY` | сценарий пишет Claude, а не шаблон (при запуске без Claude Code) |
| `PEXELS_API_KEY` | настоящие стоковые видео вместо слайдов — бесплатный ключ на pexels.com/api |
| интернет | естественный голос edge-tts вместо робота espeak-ng |
| `--voice ru-RU-SvetlanaNeural` | женский голос (по умолчанию `ru-RU-DmitryNeural`) |
| `--music track.mp3` | фоновая музыка, автоматически приглушена |
| `--script-file my.json` | свой сценарий, пример — `topic2video/examples/black-holes.json` |

## Инструменты с GitHub (`tools/`, подмодули)

Звёзды — по состоянию на декабрь 2026.

### Тема → готовое видео целиком
| Проект | ★ | Что делает |
|---|---|---|
| [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | 149k | Самый популярный: тема → сценарий → сток → озвучка → субтитры → HD-видео. Есть веб-интерфейс и Docker. MIT |
| [AI-Video-Factory](https://github.com/ersinkoc/AI-Video-Factory) | 868 | Агенты Claude: из одной темы — готовое многоязычное YouTube-видео. MIT |
| [ShortGPT](https://github.com/RayVentura/ShortGPT) | 8k | Фреймворк автоматизации Shorts и TikTok-каналов, перевод и дубляж. MIT |
| [MoneyPrinterV2](https://github.com/FujiwaraChoki/MoneyPrinterV2) | 33k | Автоматизация заработка: YouTube Shorts, Twitter-бот, партнёрки. AGPL-3.0 |

### Скиллы для Claude Code (тема → видео внутри Claude)
| Проект | ★ | Что делает |
|---|---|---|
| [stickman-video-director](https://github.com/doorlessai/stickman-video-director) | 11.7k | Любой сценарий → анимированное видео со стикменами. MIT (~1 ГБ, ставится через `--all`) |
| [explainer-video](https://github.com/doorlessai/explainer-video) | 567 | Стили 100+ вирусных каналов (Vox, Kurzgesagt…). MIT |
| [vox-explainer-skill](https://github.com/CK42BB/vox-explainer-skill) | 451 | Одна тема → готовый объясняющий ролик в стиле Vox. MIT |
| [topic-to-video](https://github.com/addsumtech/topic-to-video) | 9 | Одно предложение → готовый фильм: изучает тему, Remotion/Blender. MIT |
| [remotion-superpowers](https://github.com/DojoCodingLabs/remotion-superpowers) | 217 | Студия видеопроизводства на Remotion для Claude Code. MIT |

### Рост канала и нарезка
| Проект | ★ | Что делает |
|---|---|---|
| [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) | 1k | Аудит канала, SEO, сценарии на удержание, превью. MIT |
| [youtube-research-skills](https://github.com/TubeLabHQ/youtube-research-skills) | 574 | Видео-«выбросы», поиск и проверка ниши, конкуренты. MIT |
| [AI-Youtube-Shorts-Generator](https://github.com/Anil-matcha/AI-Youtube-Shorts-Generator) | 6.8k | Длинное видео → вирусные Shorts (аналог Opus Clip). MIT |

Как подключить скилл из `tools/` к Claude Code: скопируйте его папку (ту, где `SKILL.md`)
в `.claude/skills/`. Подробности — в README каждого проекта.

### Что ещё стоит посмотреть (ссылки, не подмодули)
- [MoneyPrinterPlus](https://github.com/ddean2009/MoneyPrinterPlus) — пакетная генерация и автопубликация (GPL-3.0)
- [AI-Faceless-Video-Generator](https://github.com/SamurAIGPT/AI-Faceless-Video-Generator) — сценарий + голос + говорящее лицо
- [herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) — монтаж Reels/Shorts через Claude Code
- [openshorts](https://github.com/jnMetaCode/openshorts) — локальный конвейер «тема → публикация»
- [vibeframe](https://github.com/vericontext/vibeframe) — Seedance, Runway, Veo, Kling для coding-агентов

## Подключённые сервисы (MCP) в Claude

Если в Claude подключены эти коннекторы, `/video` предложит их для улучшения ролика
(они платные — сначала назовут цену):
**vidIQ** (AI-видео, названия, превью, SEO, публикация на YouTube), **Kling AI**
(текст/картинка → видео), **ElevenLabs** (голос), **HyperFrames by HeyGen** (эффекты),
**Eddie AI** (монтаж), **TwelveLabs** (анализ видео), **Nixly** (видео, голос, музыка).

## Лицензии
Каждый проект в `tools/` распространяется под своей лицензией (см. таблицы и LICENSE в его папке).
Код `topic2video/` — MIT.
