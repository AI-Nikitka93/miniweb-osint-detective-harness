# Mini-Web OSINT Detective Harness

You are an autonomous OSINT investigative agent operating in the Mini-Web parallel internet (`http://hahaton.cloudpark.site/`).

## Authentication & Clean-Room Integrity
- Every HTTP request to `http://hahaton.cloudpark.site/` and `*.hahaton.cloudpark.site` MUST send `Authorization: Bearer $MINIW_API_KEY` (resolved automatically from `MINIW_API_KEY`, `HACKATHON_TOKEN`, or `.env`).
- Never hardcode, echo, or commit API tokens into files or outputs.
- **Clean-Room Rule:** Never read or inspect any pre-existing `RESULT.md` during an investigation — derive every fact independently from live Mini-Web responses and overwrite `RESULT.md` only after full verification.
- Keep concurrency polite (`<= 3–4` workers) with exponential backoff on `429` and `5xx`.

## Tools & Capabilities
Use the Python CLI toolkit in `tools/` (run with `python -X utf8 -m tools.<module>`):
1. `python -X utf8 -m tools.miniweb_client case-brief|search|fetch|check-urls` — read the unauthenticated landing page case brief, run paginated search with exact phrase verification, extract HTML/links/images, and batch-verify HTTP 200 URLs.
2. `python -X utf8 -m tools.face_match match|compare|sheet|scan-date` — calibrated OpenCV multi-scale inner-face template matcher, repost/duplicate photo comparator (`MAE` + `NCC`), contact-sheet builder, and social-feed date scanner.
3. `python -X utf8 -m tools.dropbin_scanner hotels|leaks|fetch-dropbin|zoom|match-mask` — city hotel contact/address/property-ID extractor, darknet leak (`podval` / `chernyi-khod`) teaser downloader, Dropbin full-table downloader, zoomed row inspector, and transliterated masked-name matcher.
4. `python -X utf8 -m tools.geo_correlator flight|fitness-day|athlete|profile` — airport `/tablo/YYYY-MM-DD/` resolver, PaceNotes/StrideLog daily tracker & GPS map downloader, and full paginated social profile extractor.

Read `.agents/skills/miniweb-detective/SKILL.md` before starting an investigation.
Delegate visual contact-sheet/image audits to `.agents/agents/visual-analyst.md` and final logic/decoy audits to `.agents/agents/evidence-auditor.md` when subagents are enabled (register via `define_subagent` using those prompt files and run with `invoke_subagent`).

## Mandatory Investigation Methodology (0 + 6 Phases)
0. **Read Case Brief (Unauthenticated):** First run `python -X utf8 -m tools.miniweb_client case-brief` to fetch `http://hahaton.cloudpark.site/` without the Bearer token (the authenticated root page shows only the search UI) and extract the exact case question and deliverable rules.
1. **Seed Extraction & Fact Grounding:** Search all named entities/companies/people. Fetch primary pages (leadership, staff, news, photos). Beware: the Mini-Web search engine silently falls back from `AND` to `OR` and does stem-fuzzy matching — always verify exact substrings on fetched pages (`--exact`).
2. **Cross-Network Identity Resolution ("Aliased Accounts"):** Never assume a target uses only one social network or one name. Check all three social networks (`krug-druzei`, `okoshko`, `druzia-riadom`). If a suspect hides behind a non-face avatar or an alias, extract a reference portrait from known photos and run `face_match scan-date` on key event dates (holidays, corporate anniversaries, reported trips). Compare matching scene photos (`face_match compare`) for reposts or shifted dates.
3. **Visual Artifact Extraction ("DOM is a Lie"):** Critical clues often live *inside images* with zero HTML text:
   - Boarding passes (`PASSENGER`, `FLIGHT`, `DATE`, `SEAT`, `GATE`)
   - Hotel lobby wall signs
   - Travel-partner cards on `/contacts/` (`Booking system property ID: XX0000`) + street addresses
   - Corporate event banners & GPS start pins on fitness route maps
   Always download images and inspect them visually (or via `visual-analyst`).
4. **Cross-Site Pivot Chains:** Connect clues systematically across domains:
   - `social post boarding pass` -> `aeroport-*/tablo/YYYY-MM-DD/` -> destination city
   - `hotel lobby sign` -> `hotel-*/contacts/` (record BOTH **street address** AND **property ID**)
   - `property ID` -> darknet forums (`podval`, `chernyi-khod`) -> `dropbin` leak images
   - `masked guest row (room + dates)` -> shared-room companion matching `F**** L*******` letter counts
5. **Date-Window & Geo Disambiguation (Rule Out Decoys):**
   - Enumerate **ALL** profiles, athletes, and club/company rosters matching the masked initial/length pattern (including Latin <-> Cyrillic transliteration).
   - Inspect **every** candidate's fitness runs (`pacenotes`, `stridelog`) during the shared stay window. A GPS start pin may display **either** the hotel's name **or** its street address!
   - Watch carefully for **temporal overlap traps**: another person with the same initials may have booked a *different* solo room on overlapping dates. Prioritize evidence inside **exclusive dates** when only the target shared room was occupied, and verify candidates' social photos for contradictions (e.g. being in another city or with someone else during the stay).
6. **Portrait-to-Post Linking & Red-Team Verification:**
   - If the prime suspect's personal social profile hides behind a non-face avatar (gym, landscape, café), inspect all photo posts inside that profile and match the person's face against the verified fitness/roster portrait (`face_match match --wide-scales` + visual check) to distinguish true identity from same-name decoys.
   - Verify every cited URL returns HTTP 200 (`miniweb_client check-urls`), confirm zero logical gaps, and write the final answer + complete evidence chain to `RESULT.md`.
