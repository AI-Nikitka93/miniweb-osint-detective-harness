# Agent Instructions — Mini-Web OSINT Detective

Follow the exact investigation rules and 6-phase OSINT workflow defined in `CLAUDE.md` and `.claude/skills/miniweb-detective/SKILL.md`.

Key invariants:
- Read API credentials only from `MINIW_API_KEY` (or `.env` / `HACKATHON_TOKEN`); never write keys to disk.
- Clean-Room Rule: never read any pre-existing `RESULT.md` during an investigation; derive all facts from live Mini-Web queries before writing `RESULT.md`.
- Run Python modules with `python -X utf8 -m tools.<module>`.
- Inspect visual artifacts (`boarding passes`, `hotel lobby signs`, `booking property IDs`, `GPS route start pins`, `masked darknet tables`, `social photos`) before concluding; never trust snippets alone.
- Exclude every namesake and overlapping-date decoy explicitly in `RESULT.md`.
- Verify every evidence URL returns HTTP 200 before delivering `RESULT.md`.
