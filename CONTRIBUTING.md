# Руководство контрибьютора и регламент проверки

Документ определяет порядок локальной разработки, обязательные предкоммитные проверки целостности харнесса и стандарт оформления коммитов.

## 1. Настройка окружения

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

На ОС Windows все запуски Python-модулей выполняйте строго с флагом `-X utf8`:

```powershell
python -X utf8 -m tools.miniweb_client case-brief
```

## 2. Инварианты репозитория (Clean-Room & AST Parity)

Перед отправкой Pull Request убедитесь в соблюдении четырёх обязательных условий:
1. **Синтаксическая чистота:** все модули в `tools/` компилируются без ошибок:
   ```bash
   python -m py_compile tools/__init__.py tools/miniweb_client.py tools/face_match.py tools/dropbin_scanner.py tools/geo_correlator.py
   ```
2. **Нулевая утечка секретов:** в индексе Git отсутствуют `.env`, реальные Bearer-токены и кэши ответов.
3. **Clean-Room изоляция харнесса от ответа:** любые конкретные факты, имена, города, коды отелей, рейсы и маски Дела № 1 разрешены **только** в `RESULT.md`. Код `tools/`, системные промпты (`CLAUDE.md`, `AGENTS.md`, `.claude/`) и документация (`README*`, `docs/`, `llms.txt`) обязаны оставаться универсальными.
4. **100% AST-паритет двуязычных README:** массив уровней заголовков (`[H1, H2, ...]`) вне блоков кода в [`README.md`](./README.md) и [`README.en.md`](./README.en.md) обязан совпадать поэлементно; проверка выполняется автоматически в [`.github/workflows/ci.yml`](./.github/workflows/ci.yml).

## 3. Протокол коммитов (Decision Shadow Commit Protocol)

Сообщения коммитов оформляются с обязательными Git Trailers, фиксирующими архитектурный контекст решения:

```text
<type>(<scope>): <что изменилось> — <почему>

Constraint: <техническое или платформенное ограничение>
Rejected: <отвергнутая альтернатива> | <причина отказа>
Directive: <инструкция для будущих разработчиков и AI-агентов>
Not-tested: <что не покрыто автоматической проверкой>
```
