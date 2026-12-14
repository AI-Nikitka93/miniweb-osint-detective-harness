# Журнал изменений проекта (Project History)

Хронологический реестр инженерных изменений, упаковки репозитория и результатов верификации.

### 2026-12-14 17:25:00 +03:00 — Полная миграция на нативный формат Google Antigravity (`2.40.0`) + `Gemini 4 Hydrogen`
- Changed: Системные инструкции, навык расследования и определения субагентов полностью унифицированы в нативной структуре Google Antigravity (`AGENTS.md`, `.agents/skills/miniweb-detective/SKILL.md`, `.agents/agents/visual-analyst.md`, `.agents/agents/evidence-auditor.md`); в `LAUNCH.md` зафиксированы реальная среда и модель (`harness: Google Antigravity`, `version: 2.40.0`, `model: Gemini 4 Hydrogen`, `effort: high`, IDE `2.40.0` / CLI `agy --effort high`); обновлены `README.md`, `README.en.md`, `docs/`, `llms.txt`, `CONTRIBUTING.md`, `CITATION.cff`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/workflows/docs-parity.md`, `.github/workflows/ci.yml` и метаданные GitHub-репозитория (`About` и `Topics`).
- Files: `AGENTS.md`, `.agents/skills/miniweb-detective/SKILL.md`, `.agents/agents/visual-analyst.md`, `.agents/agents/evidence-auditor.md`, `LAUNCH.md`, `README.md`, `README.en.md`, `docs/getting-started.md`, `docs/architecture.md`, `docs/decisions/0001-clean-room-osint-harness.md`, `docs/PROJECT_HISTORY.md`, `llms.txt`, `CONTRIBUTING.md`, `CITATION.cff`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/workflows/docs-parity.md`, `.github/workflows/ci.yml`.
- Verification: `python -m py_compile tools/*.py` (Exit Code 0); аудит отсутствия посторонних упоминаний неиспользуемых раннеров/моделей во всех файлах; AST-паритет `README.md` / `README.en.md` (`[1, 2, 2, 2, 2, 2, 2, 2]`); проверка всех относительных ссылок; валидация `36/36` URL в `RESULT.md` и 0 спойлеров; зелёный прогон GitHub Actions и визуальная проверка на GitHub.
- Status: DONE.

### 2026-12-14 17:18:00 +03:00 — Визуальная полировка GitHub-витрины, фикс таблицы `RESULT.md`, живой CI-бейдж и атрибуция Gemini 4 Hydrogen
- Changed: В таблице Шага 5 (`RESULT.md`) длинные raw URL в бэктиках заменены на компактные Markdown-ссылки для исключения горизонтального скролла на GitHub при полном сохранении всех 36 URL; в `README.en.md` исправлен русский плейсхолдер `<ваш_токен>` на `<your_token>`; в `README.md` и `README.en.md` добавлен динамический бейдж статуса GitHub Actions (`CI`), уточнена подпись `(Mermaid Flowchart)` и добавлена атрибуция **Gemini 4 Hydrogen**.
- Files: `RESULT.md`, `README.md`, `README.en.md`, `LAUNCH.md`, `.github/workflows/ci.yml`, `docs/PROJECT_HISTORY.md`.
- Verification: `python -m py_compile tools/*.py` (Exit Code 0); проверка AST-паритета `README.md` / `README.en.md` (`[1, 2, 2, 2, 2, 2, 2, 2]`), валидация `LAUNCH.md` frontmatter, подсчёт уникальных URL в `RESULT.md` (`36`), скан спойлеров (`0`) и визуальная проверка на живом GitHub (скриншот таблицы Шага 5 и зелёный прогон Actions).
- Status: DONE.

### 2026-12-14 16:48:00 +03:00 — Полная упаковка репозитория по стандарту P-GITHUB (Diátaxis, EN/RU AST Parity, MADR, CI)
- Changed: Создан бэкап `.github_backup/README_backup_20261214.md` (исключён в `.gitignore`); оформлены двуязычные `README.md` (RU) и `README.en.md` (EN) со 100% AST-паритетом заголовков, Mermaid-схемой конвейера в `<details>` и нативными GFM Alerts; добавлена документация Diátaxis (`docs/getting-started.md`, `docs/architecture.md`), архитектурное решение `docs/decisions/0001-clean-room-osint-harness.md` (MADR 4.0.0), индекс контекста для ИИ `llms.txt`, пакет комьюнити и безопасности (`LICENSE` MIT, `SECURITY.md`, `CONTRIBUTING.md`, `CITATION.cff`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/PULL_REQUEST_TEMPLATE.md`) и автоматизация CI (`.github/workflows/ci.yml`, `.github/workflows/docs-parity.md`) без затрагивания рабочего кода `tools/*.py`, `LAUNCH.md` и `RESULT.md`.
- Files: `.gitignore`, `README.md`, `README.en.md`, `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, `CITATION.cff`, `llms.txt`, `docs/getting-started.md`, `docs/architecture.md`, `docs/decisions/0001-clean-room-osint-harness.md`, `docs/PROJECT_HISTORY.md`, `.github/ISSUE_TEMPLATE/bug_report.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/workflows/ci.yml`, `.github/workflows/docs-parity.md`.
- Verification: `python -m py_compile tools/*.py` (Exit Code 0); проверка 100% совпадения AST-глубин заголовков `README.md` и `README.en.md` (`[1, 2, 2, 2, 2, 2, 2, 2]`); проверка всех внутренних относительных ссылок и YAML-схем; `tools.miniweb_client check-urls --from-file RESULT.md` (`36/36 HTTP 200`); аудит отсутствия секретов и спойлеров вне `RESULT.md` (Exit Code 0).
- Status: DONE.

### 2026-12-14 16:36:41 +03:00 — Защита судейского прогона (Clean-Room Rule, `.env`, интеграция инструментов)
- Changed: Добавлено автоматическое чтение токена из `.env`, правило Clean-Room против чтения существующего `RESULT.md` при новом прогоне, режим `scan-date all` по 3 соцсетям и пакетная выгрузка GPS-карт в `fitness-day`.
- Files: `LAUNCH.md`, `AGENTS.md`, `RESULT.md`, `tools/miniweb_client.py`, `tools/face_match.py`, `tools/dropbin_scanner.py`, `tools/geo_correlator.py`.
- Verification: Холодный тест `face_match scan-date` (`0.8750`), тест `.env` в изолированной директории, `fetch-dropbin` на `.example`-ссылке, `check-urls` на `36/36` URL (`HTTP 200`), коммит `ee22ed1`.
- Status: DONE.
