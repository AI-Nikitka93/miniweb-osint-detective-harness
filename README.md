# Mini-Web OSINT Detective Harness

Автономный детективный харнесс для расследования дел в параллельном вебе проекта «Мини-веб — окно в другой интернет» (`http://hahaton.cloudpark.site/`).

## Структура репозитория

- [`CLAUDE.md`](CLAUDE.md) / [`AGENTS.md`](AGENTS.md) — системные инструкции детектива и 6-этапная методология расследования.
- [`.claude/skills/miniweb-detective/SKILL.md`](.claude/skills/miniweb-detective/SKILL.md) — подробный OSINT-навык: специфика поисковика, визуальные артефакты (посадочные талоны, вывески отелей, карты партнёров, таблицы Dropbin, GPS-треки), правила транслитерации и red-team аудит.
- [`.claude/agents/`](.claude/agents/) — специализированные субагенты:
  - [`visual-analyst.md`](.claude/agents/visual-analyst.md) — визуальный разбор контакт-листов, посадочных талонов, таблиц утечек и GPS-карт;
  - [`evidence-auditor.md`](.claude/agents/evidence-auditor.md) — враждебный аудит версий, исключение тёзок и проверка HTTP 200.
- [`tools/`](tools/) — переиспользуемый Python-инструментарий (`python -X utf8`):
  - [`miniweb_client.py`](tools/miniweb_client.py) — чтение условия дела (`case-brief`), клиент с `Bearer`-авторизацией из `MINIW_API_KEY`, backoff при `429`/`5xx`, пагинация поиска, точная проверка подстрок (`--exact`) и пакетная проверка URL (`check-urls`);
  - [`face_match.py`](tools/face_match.py) — откалиброванный многомасштабный детектор лиц (`TM_CCOEFF_NORMED`), сравнение репостов (`MAE` + `NCC`), генератор контакт-листов и сканер соцсетей по датам (`/den/YYYY-MM-DD/`);
  - [`dropbin_scanner.py`](tools/dropbin_scanner.py) — поиск отелей и их `/contacts/`, выгрузка тизеров и полных таблиц darknet-утечек с `dropbin` (`leaks`, `fetch-dropbin`), зум-кропы таблиц и проверка масок `F**** L*******` с транслитерацией;
  - [`geo_correlator.py`](tools/geo_correlator.py) — проверка табло аэропортов `/tablo/YYYY-MM-DD/`, сканирование `pacenotes`/`stridelog` и выгрузка профилей/постов соцсетей.
- [`LAUNCH.md`](LAUNCH.md) — спецификация воспроизводимого запуска агента.
- [`RESULT.md`](RESULT.md) — итоговый отчёт по Делу № 1 с полной доказательной цепочкой и верифицированными ссылками.

## Быстрая установка и настройка

```bash
pip install -r requirements.txt
export MINIW_API_KEY="<ваш_токен>"
```

Для Windows PowerShell:

```powershell
pip install -r requirements.txt
$env:MINIW_API_KEY = "<ваш_токен>"
```
