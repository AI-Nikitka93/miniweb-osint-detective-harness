# Mini-Web OSINT Detective Harness

**Русский** | [English](./README.en.md)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](./requirements.txt)
[![Claude Code 2.1.150](https://img.shields.io/badge/Claude_Code-2.1.150-D97757?style=flat-square)](./LAUNCH.md)
[![Built with Gemini 4 Hydrogen](https://img.shields.io/badge/Built_with-Gemini_4_Hydrogen-4285F4?style=flat-square&logo=googlegemini&logoColor=white)](./LAUNCH.md)
[![OpenCV 4.9+](https://img.shields.io/badge/OpenCV-4.9%2B-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](./tools/face_match.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=flat-square)](./LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/AI-Nikitka93/miniweb-osint-detective-harness/ci.yml?branch=main&label=CI&style=flat-square)](https://github.com/AI-Nikitka93/miniweb-osint-detective-harness/actions/workflows/ci.yml)

Автономный воспроизводимый OSINT-харнесс для расследования дел в изолированном параллельном вебе проекта «Мини-веб — окно в другой интернет» (`http://hahaton.cloudpark.site/`). Включает детерминированный Python CLI-инструментарий, систему компьютерного зрения для сопоставления портретов и визуальных артефактов, специализированных субагентов, спецификацию запуска [`LAUNCH.md`](./LAUNCH.md) и верифицированный отчёт по Делу № 1 в [`RESULT.md`](./RESULT.md).

## Назначение и эксплуатационные характеристики

Платформа Mini-Web моделирует живую распределённую веб-среду с нестабильными ответами (`429`/`5xx`), откатом поискового индекса с логического `AND` на `OR`, неиндексируемыми уликами внутри изображений (посадочные талоны, вывески отелей, карточки `Booking system property ID`, таблицы утечек Dropbin, GPS-треки пробежек) и скрытыми альт-аккаунтами без лица на аватаре. Харнесс переводит неструктурированный поиск в воспроизводимый конвейер верифицируемых гипотез.

| Подсистема | Техническая гарантия | Реализация |
|---|---|---|
| Сетевой транспорт | Пул `<= 4` потоков, экспоненциальный backoff на `429`/`500`/`502`/`503`/`504`, опциональный дисковый кэш SHA-256 | [`tools/miniweb_client.py`](./tools/miniweb_client.py) |
| Изоляция учётных данных | Автоматическое чтение Bearer-токена из `--token`, переменных окружения или локального `.env`; `0` ключей в Git | [`tools/miniweb_client.py`](./tools/miniweb_client.py) |
| Визуальная идентификация | Калиброванный многомасштабный `TM_CCOEFF_NORMED` по внутреннему кропу лица и `MAE`/`NCC`-сверка репостов по 3 соцсетям | [`tools/face_match.py`](./tools/face_match.py) |
| Анализ даркнет-утечек | Нормализация `.example`-ссылок с картинок-тизеров, зум-кропы двухшрифтовых таблиц Dropbin, транслитерация масок имён | [`tools/dropbin_scanner.py`](./tools/dropbin_scanner.py) |
| Гео- и трек-корреляция | Опрос табло всех аэропортов `/tablo/YYYY-MM-DD/`, пакетная выгрузка GPS-карт и контакт-листов за окно дат | [`tools/geo_correlator.py`](./tools/geo_correlator.py) |
| Контроль целостности | Пакетная проверка `HTTP 200` для всех ссылок отчёта и Clean-Room запрет на чтение существующего `RESULT.md` | [`CLAUDE.md`](./CLAUDE.md), [`AGENTS.md`](./AGENTS.md) |

> [!IMPORTANT]
> Для судейской проверки хакатона точка входа воспроизводимого запуска описана в [`LAUNCH.md`](./LAUNCH.md), а готовый ответ с полной цепочкой доказательств и исключением всех ложных кандидатов зафиксирован в [`RESULT.md`](./RESULT.md). В соответствии с правилом Clean-Room агент при новом прогоне игнорирует существующий `RESULT.md` и выводит все факты заново из живых HTTP-ответов.

## Архитектура и конвейер расследования

Расследование организовано как детерминированный автомат из фазы `0` и `6` операционных фаз под управлением ведущего агента ([`CLAUDE.md`](./CLAUDE.md), навык [`SKILL.md`](./.claude/skills/miniweb-detective/SKILL.md)). Визуальный разбор контакт-листов, посадочных талонов, карточек отелей и стартовых меток GPS делегируется субагенту [`visual-analyst.md`](./.claude/agents/visual-analyst.md), а финальная проверка эксклюзивных окон дат, тёзок и `HTTP 200` — враждебному аудитору [`evidence-auditor.md`](./.claude/agents/evidence-auditor.md).

<details>
<summary>Схема конвейера расследования и маршрутизации инструментов (Mermaid Flowchart)</summary>

```mermaid
flowchart TD
    P0["Phase 0: miniweb_client case-brief (чтение задания без Bearer)"] --> P1["Phase 1: miniweb_client search --exact (сбор первичных сущностей)"]
    P1 --> P2["Phase 2: face_match scan-date all + compare (поиск скрытых альт-аккаунтов)"]
    P2 --> P3["Phase 3: visual-analyst (разбор посадочных талонов, вывесок и карточек ID)"]
    P3 --> P4["Phase 4: geo_correlator flight + dropbin_scanner hotels/leaks/fetch-dropbin"]
    P4 --> P5["Phase 5: geo_correlator fitness-day --mask (сверка окон дат и GPS-стартов)"]
    P5 --> P6["Phase 6: face_match match --wide-scales + evidence-auditor (отсев тёзок и HTTP 200)"]
    P6 --> OUT["RESULT.md: верифицированное имя, URL личной страницы и граф улик"]
```

</details>

## Быстрый старт

Установка зависимостей и настройка ключа доступа (Linux / macOS):

```bash
pip install -r requirements.txt
cp .env.example .env
export MINIW_API_KEY="<ваш_токен>"
```

Установка зависимостей и настройка ключа доступа (Windows PowerShell):

```powershell
pip install -r requirements.txt
Copy-Item .env.example .env
$env:MINIW_API_KEY = "<ваш_токен>"
```

Воспроизводимый запуск автономного агента в соответствии с [`LAUNCH.md`](./LAUNCH.md):

```bash
claude
# Первый запрос агенту:
# Реши дело № 1
```

Быстрая проверка работоспособности CLI-инструментария и целостности ссылок отчёта:

```bash
python -X utf8 -m tools.miniweb_client case-brief
python -X utf8 -m tools.miniweb_client check-urls --from-file RESULT.md
```

## Справочник CLI-инструментов

Все модули вызываются из корня репозитория с флагом `-X utf8` для корректной обработки кириллицы в стандартных потоках ввода-вывода Windows и POSIX.

| Модуль | Подкоманды | Назначение и выходные артефакты |
|---|---|---|
| `tools.miniweb_client` | `case-brief`, `search`, `fetch`, `check-urls` | Чтение открытого лендинга дела; пагинированный поиск с верификацией точной подстроки (`--exact`); извлечение текста, ссылок и `<img>` из `<main>`; пакетный аудит `HTTP 200` |
| `tools.face_match` | `match`, `compare`, `sheet`, `scan-date` | Многомасштабное сопоставление портрета со сценами (`--wide-scales`); попиксельная сверка репостов (`MAE`, `NCC`); сборка контакт-листов; сканирование `/den/YYYY-MM-DD/` по одной или всем (`all`) соцсетям |
| `tools.dropbin_scanner` | `hotels`, `leaks`, `fetch-dropbin`, `zoom`, `match-mask` | Поиск отелей города с фильтрацией `OR`-шума и сбором `/contacts/`; выгрузка тизеров форумов даркнета; скачивание полных таблиц Dropbin (включая `dropbin.example/f/<fid>`); `2x` зум-кропы; транслитерационная сверка масок |
| `tools.geo_correlator` | `flight`, `fitness-day`, `athlete`, `profile` | Поиск рейса по табло всех 12 аэропортов; выборка тренировок за диапазон дат по маске имени с автозагрузкой GPS-карт и контакт-листа; полная выгрузка профиля и постов соцсети |

## Конфигурация и переменные окружения

| Параметр / источник | Приоритет | Описание |
|---|---|---|
| `--token <value>` | `1` (высший) | Явная передача Bearer-токена в любой CLI-модуль |
| `MINIW_API_KEY` | `2` | Основная переменная окружения с личным ключом от `@ai_agents_minsk_hahaton_bot` |
| `HACKATHON_TOKEN` / `MINIWEB_API_KEY` | `3` | Поддерживаемые алиасы переменных окружения для совместимости с тестовыми раннерами |
| `.env` | `4` | Локальный файл в рабочей директории или корне репозитория (исключён из индекса через [`.gitignore`](./.gitignore)) |
| `--cache-dir <path>` | Опционально | Локальное кэширование бинарных и HTML-ответов (`miniweb_client`) для снижения нагрузки на сервер |
| `python -X utf8` | Обязательно | Принудительный режим UTF-8 для предотвращения `UnicodeEncodeError` в консолях Windows |

> [!TIP]
> Серверы параллельного веба чувствительны к пиковым нагрузкам. Не увеличивайте пул потоков `MiniWebClient` выше `4` воркеров — встроенный экспоненциальный backoff автоматически обрабатывает временные коды `429` и `503`.

## Навигация по документации

Документация разделена по методологии **Diátaxis**, чтобы корневой документ оставался компактным справочным диспетчером:

| Документ | Категория Diátaxis | Содержание |
|---|---|---|
| [`LAUNCH.md`](./LAUNCH.md) | Reference (Launch Spec) | Машиночитаемый YAML frontmatter обвязки, версия модели, команда запуска и первый промпт |
| [`RESULT.md`](./RESULT.md) | Deliverable Report | Итоговый ответ по Делу № 1, пошаговая доказательная цепочка из 36 верифицированных URL и таблица отсева тёзок |
| [`CLAUDE.md`](./CLAUDE.md) / [`AGENTS.md`](./AGENTS.md) | System Contract | Системные инструкции ведущего агента, правило Clean-Room и инварианты фаз `0–6` |
| [`.claude/skills/miniweb-detective/SKILL.md`](./.claude/skills/miniweb-detective/SKILL.md) | Operational Playbook | Специфика поисковика, ловушки визуальных артефактов, правила транслитерации и CLI-рецепты |
| [`docs/getting-started.md`](./docs/getting-started.md) | Tutorial & How-To | Пошаговое развёртывание с нуля, примеры запуска всех CLI-модулей и устранение неполадок |
| [`docs/architecture.md`](./docs/architecture.md) | Explanation | Архитектура модулей, математика калибровки `TM_CCOEFF_NORMED` и протокол взаимодействия субагентов |
| [`docs/decisions/0001-clean-room-osint-harness.md`](./docs/decisions/0001-clean-room-osint-harness.md) | MADR 4.0.0 ADR | Архитектурное решение о выборе связки stdlib HTTP + OpenCV CLI + субагенты вместо тяжёлого браузерного стека |
| [`llms.txt`](./llms.txt) | AI Context Index | Компактная машиночитаемая спецификация контрактов и CLI-сигнатур для внешних LLM-агентов |
| [`docs/PROJECT_HISTORY.md`](./docs/PROJECT_HISTORY.md) | Audit Log | Хронологический журнал инженерных изменений и результатов верификации |

## Вклад, безопасность и лицензия

- Правила внесения изменений, требования к проверке AST-паритета двуязычной документации и формат коммитов Decision Shadow Commit описаны в [`CONTRIBUTING.md`](./CONTRIBUTING.md).
- Политика изоляции токенов, фиксации зависимостей и ответственного раскрытия уязвимостей приведена в [`SECURITY.md`](./SECURITY.md).
- Метаданные для научного и инженерного цитирования оформлены в [`CITATION.cff`](./CITATION.cff).
- Проект распространяется на условиях лицензии MIT — полный текст см. в [`LICENSE`](./LICENSE).
- Харнесс, CLI-инструментарий и расследование выполнены с моделью **Gemini 4 Hydrogen**.

---
*Architected & Packaged by [AI_Nikitka](https://t.me/Ai_nikitka93)*
