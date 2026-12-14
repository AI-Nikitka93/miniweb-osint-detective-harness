---
name: Bilingual Docs Parity & Clean-Room Guard
on:
  pull_request:
    paths:
      - "README.md"
      - "README.en.md"
      - "docs/**"
      - "CLAUDE.md"
      - "AGENTS.md"
      - "LAUNCH.md"
permissions:
  contents: read
---

# Agentic Workflow: Bilingual Docs Parity & Clean-Room Guard

При каждом изменении документации или конфигурационных файлов харнесса агент-аудитор выполняет следующие проверки в режиме только для чтения:

1. Извлекает дерево заголовков Markdown (`H1..H6`) вне ограждённых блоков кода из `README.md` и `README.en.md` и проверяет полное поэлементное совпадение массивов глубин (100% AST Parity).
2. Проверяет соблюдение правила двухфазного парсинга `cmark-gfm`: после открывающих тегов `<details><summary>...</summary>` и перед закрывающим `</details>` обязана присутствовать пустая строка, а блоки GFM Alerts (`> [!IMPORTANT]`, `> [!TIP]`, `> [!NOTE]`) не вложены внутрь HTML-тегов.
3. Проверяет, что все внутренние относительные ссылки (`./LAUNCH.md`, `./RESULT.md`, `./docs/...`, `./LICENSE`, `./SECURITY.md`) указывают на реально существующие в репозитории файлы.
4. Убеждается, что в файлах упаковки, системных инструкциях и коде вне `RESULT.md` отсутствуют захардкоженные факты конкретного расследования и секреты `MINIW_API_KEY`.
5. Проверяет наличие обязательной подписи в конце `README.md` и `README.en.md`.
