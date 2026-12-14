# Mini-Web OSINT Detective Harness

[Русский](./README.md) | **English**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](./requirements.txt)
[![Claude Code 2.1.150](https://img.shields.io/badge/Claude_Code-2.1.150-D97757?style=flat-square)](./LAUNCH.md)
[![Built with Gemini 4 Hydrogen](https://img.shields.io/badge/Built_with-Gemini_4_Hydrogen-4285F4?style=flat-square&logo=googlegemini&logoColor=white)](./LAUNCH.md)
[![OpenCV 4.9+](https://img.shields.io/badge/OpenCV-4.9%2B-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](./tools/face_match.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F172A?style=flat-square)](./LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/AI-Nikitka93/miniweb-osint-detective-harness/ci.yml?branch=main&label=CI&style=flat-square)](https://github.com/AI-Nikitka93/miniweb-osint-detective-harness/actions/workflows/ci.yml)

Autonomous, reproducible OSINT investigative harness engineered for solving cases inside the isolated parallel web environment of the "Mini-Web — Window into Another Internet" hackathon (`http://hahaton.cloudpark.site/`). Combines a deterministic Python CLI toolkit, computer-vision portrait and visual-artifact matching, specialized subagents, a reproducible launch contract in [`LAUNCH.md`](./LAUNCH.md), and the verified Case #1 evidentiary report in [`RESULT.md`](./RESULT.md).

## Purpose and Operational Characteristics

The Mini-Web environment simulates a live distributed web characterized by transient upstream faults (`429`/`5xx`), silent search-engine fallback from boolean `AND` to `OR`, unindexed visual clues embedded strictly inside raster images (boarding passes, hotel lobby plaques, `Booking system property ID` partner cards, Dropbin leak tables, fitness GPS route maps), and hidden alias accounts behind non-face avatars. This harness converts open-ended exploration into a deterministic, auditable hypothesis pipeline.

| Subsystem | Engineering Guarantee | Implementation |
|---|---|---|
| HTTP Transport | `<= 4` worker pool, exponential backoff across `429`/`500`/`502`/`503`/`504`, optional SHA-256 disk cache | [`tools/miniweb_client.py`](./tools/miniweb_client.py) |
| Credential Isolation | Automatic Bearer token resolution across `--token`, environment variables, or local `.env`; `0` secrets in Git | [`tools/miniweb_client.py`](./tools/miniweb_client.py) |
| Visual Identification | Calibrated multi-scale `TM_CCOEFF_NORMED` inner-face matching and `MAE`/`NCC` repost verification across 3 social networks | [`tools/face_match.py`](./tools/face_match.py) |
| Darknet Leak Analysis | Automatic `.example` teaser URL normalization, dual-font Dropbin table zoom crops, Cyrillic-to-Latin masked-name solver | [`tools/dropbin_scanner.py`](./tools/dropbin_scanner.py) |
| Geo & Activity Correlation | Departure board polling across all 12 `/tablo/YYYY-MM-DD/` airports, batch GPS map & contact-sheet export over stay windows | [`tools/geo_correlator.py`](./tools/geo_correlator.py) |
| Evidentiary Integrity | Batch `HTTP 200` verification of all cited URLs and Clean-Room prohibition against reading pre-existing `RESULT.md` | [`CLAUDE.md`](./CLAUDE.md), [`AGENTS.md`](./AGENTS.md) |

> [!IMPORTANT]
> For hackathon jury evaluation, the reproducible agent execution contract is defined in [`LAUNCH.md`](./LAUNCH.md), and the final Case #1 verdict with a complete evidence chain and decoy-elimination matrix is recorded in [`RESULT.md`](./RESULT.md). Under the Clean-Room Rule, any fresh agent run ignores pre-existing `RESULT.md` and derives every fact from live HTTP responses.

## Architecture and Investigation Pipeline

Investigations execute as a `0 + 6` phase state machine coordinated by the lead agent ([`CLAUDE.md`](./CLAUDE.md), skill [`SKILL.md`](./.claude/skills/miniweb-detective/SKILL.md)). Pixel-level inspection of contact sheets, boarding passes, hotel partner cards, and GPS start pins is delegated to [`visual-analyst.md`](./.claude/agents/visual-analyst.md), while exclusive date-window testing, namesake elimination, and `HTTP 200` link auditing are enforced by [`evidence-auditor.md`](./.claude/agents/evidence-auditor.md).

<details>
<summary>Investigation Pipeline and Tool Routing Diagram (Mermaid Flowchart)</summary>

```mermaid
flowchart TD
    P0["Phase 0: miniweb_client case-brief (unauthenticated brief fetch)"] --> P1["Phase 1: miniweb_client search --exact (seed entity extraction)"]
    P1 --> P2["Phase 2: face_match scan-date all + compare (hidden alias resolution)"]
    P2 --> P3["Phase 3: visual-analyst (boarding passes, lobby plaques, property IDs)"]
    P3 --> P4["Phase 4: geo_correlator flight + dropbin_scanner hotels/leaks/fetch-dropbin"]
    P4 --> P5["Phase 5: geo_correlator fitness-day --mask (date-window & GPS pin correlation)"]
    P5 --> P6["Phase 6: face_match match --wide-scales + evidence-auditor (decoy & HTTP 200 gate)"]
    P6 --> OUT["RESULT.md: verified target identity, personal page URL, and evidence chain"]
```

</details>

## Quickstart

Install dependencies and configure credentials (Linux / macOS):

```bash
pip install -r requirements.txt
cp .env.example .env
export MINIW_API_KEY="<your_token>"
```

Install dependencies and configure credentials (Windows PowerShell):

```powershell
pip install -r requirements.txt
Copy-Item .env.example .env
$env:MINIW_API_KEY = "<your_token>"
```

Launch the autonomous detective agent as specified in [`LAUNCH.md`](./LAUNCH.md):

```bash
claude
# First prompt to the agent:
# Реши дело № 1
```

Run standalone CLI smoke verification and audit all report URLs:

```bash
python -X utf8 -m tools.miniweb_client case-brief
python -X utf8 -m tools.miniweb_client check-urls --from-file RESULT.md
```

## CLI Toolkit Reference

Invoke all modules from the repository root with `-X utf8` to guarantee deterministic UTF-8 stdio handling across Windows and POSIX shells.

| Module | Subcommands | Responsibility and Artifacts |
|---|---|---|
| `tools.miniweb_client` | `case-brief`, `search`, `fetch`, `check-urls` | Unauthenticated case-brief reader; paginated search with exact substring filtering (`--exact`); `<main>` text, link, and `<img>` extraction; batch `HTTP 200` auditor |
| `tools.face_match` | `match`, `compare`, `sheet`, `scan-date` | Multi-scale portrait-to-scene template matching (`--wide-scales`); pixel-level repost verification (`MAE`, `NCC`); labeled contact sheets; `/den/YYYY-MM-DD/` scanning across one or `all` social networks |
| `tools.dropbin_scanner` | `hotels`, `leaks`, `fetch-dropbin`, `zoom`, `match-mask` | City hotel discovery with `OR`-noise filtering and `/contacts/` harvesting; darknet forum teaser extraction; full Dropbin table download (including `dropbin.example/f/<fid>`); `2x` row zoom crops; transliterated mask matching |
| `tools.geo_correlator` | `flight`, `fitness-day`, `athlete`, `profile` | Flight lookup across all 12 airport departure boards; masked date-range fitness activity scan with automated GPS map & contact-sheet export; full paginated social profile extraction |

## Configuration and Environment

| Variable / Flag | Precedence | Description |
|---|---|---|
| `--token <value>` | `1` (highest) | Explicit Bearer token override accepted by every CLI module |
| `MINIW_API_KEY` | `2` | Primary environment variable holding the personal token issued by `@ai_agents_minsk_hahaton_bot` |
| `HACKATHON_TOKEN` / `MINIWEB_API_KEY` | `3` | Supported fallback environment variable names for evaluation runners |
| `.env` | `4` | Local dotenv file in current working directory or repository root (excluded from Git via [`.gitignore`](./.gitignore)) |
| `--cache-dir <path>` | Optional | Disk cache directory for binary and HTML responses in `miniweb_client` |
| `python -X utf8` | Required | Enforces UTF-8 console encoding on Windows to prevent `UnicodeEncodeError` on Cyrillic output |

> [!TIP]
> Mini-Web upstream endpoints enforce rate limits and inject transient faults under burst load. Keep `MiniWebClient` concurrency at `<= 4` workers so the built-in exponential backoff handles `429` and `503` responses cleanly.

## Documentation Dispatcher

Documentation follows the **Diátaxis** architecture so the root README functions strictly as a high-density reference dispatcher:

| Document | Diátaxis Surface | Scope |
|---|---|---|
| [`LAUNCH.md`](./LAUNCH.md) | Reference (Launch Spec) | Machine-readable YAML frontmatter (`harness`, `version`, `model`, `effort`), launch command, and initial prompt |
| [`RESULT.md`](./RESULT.md) | Deliverable Report | Final Case #1 answer, 6-step deductive proof across 36 verified HTTP 200 URLs, and decoy elimination matrix |
| [`CLAUDE.md`](./CLAUDE.md) / [`AGENTS.md`](./AGENTS.md) | System Contract | Lead agent behavioral rules, Clean-Room constraint, and `0–6` phase methodology |
| [`.claude/skills/miniweb-detective/SKILL.md`](./.claude/skills/miniweb-detective/SKILL.md) | Operational Playbook | Search-engine quirks, visual-artifact traps, Cyrillic-to-Latin transliteration rules, and CLI playbook |
| [`docs/getting-started.md`](./docs/getting-started.md) | Tutorial & How-To | Step-by-step environment setup, standalone CLI execution recipes, and troubleshooting |
| [`docs/architecture.md`](./docs/architecture.md) | Explanation | Subsystem internals, `TM_CCOEFF_NORMED` calibration design, and subagent orchestration protocol |
| [`docs/decisions/0001-clean-room-osint-harness.md`](./docs/decisions/0001-clean-room-osint-harness.md) | MADR 4.0.0 ADR | Architectural Decision Record justifying stdlib HTTP + OpenCV CLI + subagents over heavy browser automation |
| [`llms.txt`](./llms.txt) | AI Context Index | Token-dense machine-readable contract and CLI signature map for external LLM agents |
| [`docs/PROJECT_HISTORY.md`](./docs/PROJECT_HISTORY.md) | Audit Log | Timestamped engineering changelog and verification ledger |

## Contributing, Security, and License

- Contribution workflow, bilingual AST heading-parity checks, and Decision Shadow Commit trailer conventions are documented in [`CONTRIBUTING.md`](./CONTRIBUTING.md).
- Credential isolation, dependency hygiene, and private vulnerability disclosure procedures are specified in [`SECURITY.md`](./SECURITY.md).
- Software citation metadata is provided in [`CITATION.cff`](./CITATION.cff).
- Released under the MIT License — see [`LICENSE`](./LICENSE) for full terms.
- Harness architecture, CLI toolkit, and case investigation were engineered with **Gemini 4 Hydrogen**.

---
*Architected & Packaged by [AI_Nikitka](https://t.me/Ai_nikitka93)*
