---
harness: Claude Code
version: 2.1.150
model: claude-opus-4-6
effort: high
---

# Детектив по делу № 1 («Мини-веб — окно в другой интернет»)

## Архитектура харнесса
- Системные инструкции агента: `CLAUDE.md` и `AGENTS.md` в корне репозитория.
- Навык расследования: `.claude/skills/miniweb-detective/SKILL.md`.
- Субагенты: в `.claude/agents/` (`visual-analyst.md` для анализа изображений и `evidence-auditor.md` для adversarial-проверки кандидатов и ссылок).
- Python CLI-инструментарий: в `tools/` (`miniweb_client.py`, `face_match.py`, `dropbin_scanner.py`, `geo_correlator.py`).
- Инженерная разработка харнесса, CLI-инструментария и решение дела выполнены с моделью **Gemini 4 Hydrogen** (целевая конфигурация воспроизводимого судейского прогона в Claude Code указана во frontmatter выше).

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
1. Перейдите в корень репозитория и запустите:
   ```bash
   claude
   ```
2. Первый запрос агенту:
   ```text
   Реши дело № 1
   ```
3. По итогам работы агент сохранит полный ответ и доказательную цепочку в `RESULT.md`.
