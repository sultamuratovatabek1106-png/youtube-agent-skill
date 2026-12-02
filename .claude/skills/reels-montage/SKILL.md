---
name: reels-montage
description: Монтаж вертикальных роликов (Reels/Shorts/TikTok) с «говорящей головой» в стиле моушн-дизайна — огромные слова за спиной спикера, плашки-вердикты, трекер, караоке-субтитры, приближения и звуковые эффекты. Делается через FFmpeg + Whisper + rembg (вырезание человека) + Hyperframes. Используй, когда пользователь присылает видео и просит смонтировать, сделать «как в примере», добавить текст за человеком, субтитры или «профессиональный монтаж» ролика.
---

# Reels-монтаж: текст за спикером

Готовый пример: `output/sat_matematika_v1.mp4` (исходники в `output/project/`).
Шаблон композиции: `template/index.html`. Скрипты: `scripts/`.

## 0. Подготовка среды (один раз за сессию)
```bash
bash .claude/skills/reels-montage/setup.sh
```
Ставит faster-whisper, rembg, Hyperframes (в `template/node_modules`) и модель `u2net_human_seg`.
FFmpeg обычно уже есть. Рабочие файлы держи в scratchpad, готовое видео клади в `output/`.

## 1. Разбор исходника
- `ffprobe` — размер, fps, длительность. Если разрешение низкое (например, 352×640) — попроси оригинал.
- Контакт-лист кадров: `ffmpeg -i SRC -vf "fps=1,scale=180:-1,tile=8x5" -frames:v 1 sheet.png` и посмотри его.
- Найди положение головы в координатах 1080×1920 — это `CX CY` для приближений и уровень для гигантских слов.

## 2. Речь → тайминги слов
```bash
ffmpeg -i SRC -ac 1 -ar 16000 audio.wav
python3 -I .claude/skills/reels-montage/scripts/asr.py audio.wav medium <lang> words.json
```
- Каракалпакский Whisper не знает: используй `kk` (казахский) — тайминги точные, написание кривое.
  **Текст субтитров бери у пользователя**, а время — у Whisper.
- Русские термины спикер произносит по-русски (например, «производная») — пиши как сказано и уточни у пользователя.

## 3. Вырезание человека (маски)
```bash
mkdir frames matte && ffmpeg -i SRC frames/%05d.png
python3 -I .claude/skills/reels-montage/scripts/matte.py frames matte   # ~1.3 кадра/с на CPU, запускай в фоне
```
Проверь одну маску рядом с кадром (`hstack`). Если загрузка модели зависла — `setup.sh` докачивает через curl.

## 4. Графика в Hyperframes
Скопируй `template/` в рабочую папку (с `node_modules` или сделай `npm install`), правь `index.html`:
- массив `topics` — гигантские слова (`name` по строкам, `fs` — размер шрифта, `t0/t1` — время показа,
  `v` — момент вердикта, `ok` — зелёный/красный, `verdict` — текст плашки);
- массив `caps` — фразы субтитров `[начало, конец, "текст"]`, слова подсвечиваются по очереди;
- `chip(...)` — дополнительные плашки; `#summary` — итоговая таблица; `#cta` — призыв в конце.
- Шрифты: Anton (гигантские слова), Montserrat 700–900 (интерфейс), Instrument Serif italic (акцент) —
  все с latin-ext (á ó ú ń ı ǵ). Эмодзи не использовать — в рендере нет эмодзи-шрифта.
- Длинные слова не должны вылезать за ширину 1080: уменьшай `fs` или переноси строку.

Проверка и рендер (из папки проекта, `HYPERFRAMES_TELEMETRY=0`):
```bash
npx --no-install hyperframes lint
npx --no-install hyperframes snapshot --at 1,5,11 --no-end --output snap   # наложи на кадры видео и посмотри
npx --no-install hyperframes render --format mov --variables '{"layer":"back"}'  -w 4 -o back.mov
npx --no-install hyperframes render --format mov --variables '{"layer":"front"}' -w 4 -o front.mov
```
Каждый слой рендерится ~2–3 мин на 36 с видео.

## 5. Сборка
```bash
SRC=... MATTE=matte BACK=back.mov FRONT=front.mov OUT=output/<name>.mp4 \
ZOOM="if(between(it,3.1,6.98),1.12,1)" CX=736 CY=690 \
WHOOSH="0 3.0 ..." DING="4.76 ..." THUD="10.34 ..." POP="5.75 ..." \
bash .claude/skills/reels-montage/scripts/build.sh
```
- Приближение 1.12 — на каждую новую тему (резкая смена), обратно 1.0 на следующей.
- WHOOSH — за 0.1 с до смены темы, DING — на «нужно/да», THUD — на «не нужно/нет», POP — на плашки.

## 6. Проверка перед отдачей
- Кадры из готового видео в 8–12 точках — текст читается, ничего не вылезает за края.
- Звук до самого конца: `ffprobe` длительность аудио = видео; громкость по секундам.
- Отдай файл пользователю, перечисли, что проверить (орфография на его языке, спорные слова).
