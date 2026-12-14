# Руководство по быстрому старту и эксплуатации CLI

Документ описывает развёртывание локального окружения, запуск автономного детективного агента по спецификации [`LAUNCH.md`](../LAUNCH.md) и ручное выполнение отдельных OSINT-операций через модули пакета `tools`.

## 1. Системные требования

- Python `3.10` или новее (`3.11+` рекомендуется).
- Пакеты компьютерного зрения и матричных вычислений из [`requirements.txt`](../requirements.txt): `opencv-python-headless>=4.9.0`, `numpy>=1.26.0`, `pillow>=10.2.0`.
- Установленный Google Antigravity версии `1.5.25` (CLI `agy` или IDE с моделью **Gemini 4 Hydrogen**, читающие `AGENTS.md` и `.agents/`).
- Персональный Bearer-токен от бота `@ai_agents_minsk_hahaton_bot`.

## 2. Установка и передача ключа

Склонируйте репозиторий и установите зависимости в изолированное виртуальное окружение:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Для Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Откройте `.env` и подставьте выданный токен вместо шаблона `your_bearer_token_here`, либо экспортируйте переменную окружения в текущей сессии (`export MINIW_API_KEY="..."` / `$env:MINIW_API_KEY = "..."`). Файл `.env` исключён из Git через [`.gitignore`](../.gitignore).

## 3. Воспроизводимый запуск автономного агента

В корне репозитория выполните команду из [`LAUNCH.md`](../LAUNCH.md):

```bash
agy --effort high
```

Передайте первый запрос:

```text
Реши дело № 1
```

В соответствии с правилом Clean-Room из [`AGENTS.md`](../AGENTS.md) агент начинает с неавторизованного запроса `case-brief`, не читает существующий `RESULT.md`, проходит фазы `0–6` и перезаписывает `RESULT.md` только после проверки всех ссылок на `HTTP 200`.

## 4. Пошаговые рецепты работы с CLI-инструментарием

Ниже приведены синтетические примеры вызова модулей с нейтральными идентификаторами.

### Чтение задания и точный поиск (`tools.miniweb_client`)

```bash
# Чтение условия дела с публичного лендинга (без заголовка Authorization)
python -X utf8 -m tools.miniweb_client case-brief

# Поиск с фильтрацией отката AND -> OR по точному вхождению подстроки
python -X utf8 -m tools.miniweb_client search "Example Corp" --max-pages 3 --exact

# Извлечение текста, ссылок и URL изображений из <main> конкретной страницы
python -X utf8 -m tools.miniweb_client fetch http://example-site.hahaton.cloudpark.site/

# Пакетная верификация HTTP 200 для всех URL внутри отчёта
python -X utf8 -m tools.miniweb_client check-urls --from-file RESULT.md
```

### Поиск скрытых аккаунтов по лицу и сверка репостов (`tools.face_match`)

```bash
# Сканирование всех трёх соцсетей за выбранную дату по эталонному портрету
python -X utf8 -m tools.face_match scan-date all 2026-02-15 ./work/ref_avatar.jpg --threshold 0.72 --out-sheet ./work/hits_sheet.jpg

# Многомасштабное сопоставление портрета кандидата с фотографиями на дальнем плане
python -X utf8 -m tools.face_match match --wide-scales ./work/athlete_avatar.jpg ./work/stadium_post.jpg

# Попиксельное сравнение двух сцен (MAE и NCC) для выявления отложенных репостов
python -X utf8 -m tools.face_match compare ./work/post_early.jpg ./work/post_late.jpg
```

### Отели, тизеры даркнета и таблицы Dropbin (`tools.dropbin_scanner`)

```bash
# Поиск отелей города (с отсевом OR-шума) и сбор адресов + карточек Property ID из /contacts/
python -X utf8 -m tools.dropbin_scanner hotels "Lisbon"

# Выгрузка картинок-тизеров из тем форумов даркнета по коду отеля
python -X utf8 -m tools.dropbin_scanner leaks AA1234 --download-dir ./work/teasers

# Скачивание полной таблицы гостей по ID или .example-ссылке с тизера
python -X utf8 -m tools.dropbin_scanner fetch-dropbin "dropbin.example/f/abc1234" ./work/table.jpg

# Увеличенный кроп строк таблицы (2x) для точного подсчёта звёздочек в маске
python -X utf8 -m tools.dropbin_scanner zoom ./work/table.jpg 0.15 0.40 ./work/zoom_rows.png --scale 2

# Проверка соответствия полного имени (кириллица или латиница) маске из таблицы утечки
python -X utf8 -m tools.dropbin_scanner match-mask "Иван Петров" "I*** P*****"
```

### Табло рейсов, GPS-треки и профили соцсетей (`tools.geo_correlator`)

```bash
# Поиск рейса по табло вылетов всех 12 аэропортов на заданную дату
python -X utf8 -m tools.geo_correlator flight "XX 123" 2026-03-01

# Выборка тренировок по маске имени за окно дат с автозагрузкой GPS-карт и сборкой контакт-листа
python -X utf8 -m tools.geo_correlator fitness-day 2026-03-01 2026-03-07 --mask "A**** B******" --download-dir ./work/maps --sheet ./work/maps_sheet.jpg

# Полная выгрузка профиля соцсети со всеми страницами пагинации и фотолентой
python -X utf8 -m tools.geo_correlator profile http://okoshko.hahaton.cloudpark.site/id1001/ --download-dir ./work/profile --sheet ./work/profile_sheet.jpg
```

## 5. Диагностика типовых сбоев

| Симптом | Причина | Решение |
|---|---|---|
| `UnicodeEncodeError` при выводе в консоль Windows | Кодовая страница терминала отлична от UTF-8 | Всегда запускайте интерпретатор с флагом `python -X utf8` |
| `RuntimeError: Missing Mini-Web API token` | Не задана переменная `MINIW_API_KEY` и не заполнен `.env` | Проверьте `.env` (значение не должно оставаться `your_bearer_token_here`) или передайте `--token` |
| Поиск по городу выдаёт профили спортсменов вместо отелей | Первые страницы общей выдачи заняты трекерами пробежек | Используйте `tools.dropbin_scanner hotels "<English City>"` либо ищите точное латинское название отеля с флагом `--exact` |
| Временные ответы `HTTP 503` / `HTTP 429` | Ограничение скорости запросов на стороне сервера Mini-Web | Встроенный `MiniWebClient` выполняет до 4 попыток с экспоненциальной паузой `0.6s -> 1.2s -> 2.4s -> 4.8s` при пуле `<= 4` потоков |
