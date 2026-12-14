---
harness: Google Antigravity
version: 2.40.0
model: Gemini 4 Hydrogen
effort: high
---

# Детектив по делу № 1 («Мини-веб — окно в другой интернет»)

## Архитектура харнесса
- Системные инструкции агента: `AGENTS.md` в корне репозитория.
- Навык расследования: `.agents/skills/miniweb-detective/SKILL.md`.
- Субагенты: в `.agents/agents/` (`visual-analyst.md` для анализа изображений и `evidence-auditor.md` для adversarial-проверки кандидатов и ссылок).
- Python CLI-инструментарий: в `tools/` (`miniweb_client.py`, `face_match.py`, `dropbin_scanner.py`, `geo_correlator.py`).

## Подготовка окружения
1. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
2. Задайте персональный Bearer-токен в переменной окружения `MINIW_API_KEY`:
   ```bash
   export MINIW_API_KEY="<ваш_токен>"
   ```
   *(В Windows PowerShell: `$env:MINIW_API_KEY = "<ваш_токен>"`.)*

## Запуск
1. Откройте корень репозитория в **Google Antigravity `2.40.0`** (модель **Gemini 4 Hydrogen**, `effort: high`) либо запустите из корня репозитория Antigravity CLI:
   ```bash
   agy --effort high
   ```
2. Первый запрос агенту:
   ```text
   Реши дело № 1
   ```
3. По итогам работы агент сохранит полный ответ и доказательную цепочку в `RESULT.md`.
