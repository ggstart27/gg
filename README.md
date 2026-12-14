# gg — фабрика YouTube-видео: одна тема → готовый ролик

В репозитории собраны лучшие open-source инструменты с GitHub для автоматического
создания видео (папка `tools/`) и свой конвейер **topic2video** (папка `topic2video/`),
который из одной темы делает готовый MP4 со сценарием, озвучкой, субтитрами, превью,
названием, описанием и тегами.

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
