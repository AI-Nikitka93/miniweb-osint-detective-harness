---
name: miniweb-detective
description: Step-by-step OSINT workflow, pitfalls, and CLI reference for solving investigative cases in the Mini-Web parallel internet.
---

# Mini-Web OSINT Detective Skill

Use this skill whenever investigating a case on `http://hahaton.cloudpark.site/`.

## 1. Environment & Search Engine Quirks
- Set `MINIW_API_KEY` in environment before running CLI commands.
- Search engine behavior (`/?q=...&p=N`):
  - Multi-word queries perform `AND` when `AND` has matches, **and silently fall back to `OR`** when `AND` returns 0. Always verify exact substrings on fetched pages using `--exact`.
  - List pages (`/lyudi/`, `/den/`, `/day/`, `/athletes/`, `/sotrudniki/`, `/team/`) often show up in search hits; always check exact page contents before discarding them.
- Rate limits: keep workers `<= 3–4`. The `MiniWebClient` handles `429`/`5xx` exponential backoff automatically.

## 2. Visual Traps & World Archetypes
- **Two Darknet Leak Table Styles & `.example` Teaser Links:**
  - Darknet forum threads (`podval`, `chernyi-khod`) embed a sample image whose bottom line reads `full: dropbin.example/f/<fid>` (using the `.example` placeholder domain). Pass `<fid>` (or `dropbin.example/f/<fid>`) to `python -X utf8 -m tools.dropbin_scanner fetch-dropbin <fid> <out.jpg>` to download the full table from `http://dropbin.hahaton.cloudpark.site/f/<fid>/`.
  - Dropbin hotel guest exports appear in both dark-background monospace and light-background proportional fonts, and some tilted exports clip 1–3 leftmost characters. Always build zoomed crops (`tools.dropbin_scanner zoom`) for asterisk-count verification.
- **Foreign Hotel Language vs Cyrillic Tablo Cities:** Airport departure boards may display foreign destinations in Cyrillic, while international hotel websites are indexed in English. Search directly for the exact Latin hotel name read from a lobby plaque (`miniweb_client search "<Hotel Name>" --exact`), or pass the English city name to `dropbin_scanner hotels "<City>"`.
- **Hidden/Alt Social Accounts:** Targets often maintain an alias account on another social network (`krug-druzei`, `okoshko`, `druzia-riadom`) using a non-face avatar (café, gym, park). To catch an alias:
  1. Grab a clear 320x320 portrait of the person of interest (or crop from news/event photos).
  2. Scan `/den/YYYY-MM-DD/` on the anniversary/event/trip date across all social networks with `python -X utf8 -m tools.face_match scan-date`.
  3. Any match `>= 0.72` (typical true match `0.75–0.88` vs false positive `<= 0.59`) MUST be visually verified via a contact sheet.
  4. Compare scene photos across accounts with `python -X utf8 -m tools.face_match compare` — an alibi account often reposts the same photo days later!
- **Unindexed Image Facts ("DOM is a Lie"):**
  - Boarding passes: JPGs on forums or social posts containing `PASSENGER: SURNAME/NAME`, `FLIGHT`, `DATE`, `SEAT`, `GATE`.
  - Hotel signs: Lobby photos show the hotel name on a wall plaque above the reception desk.
  - Hotel property IDs: Found on `/contacts/` — sometimes as text, sometimes **only inside an embedded image card** (`Booking system property ID: XX0000`). Note the street address on `/contacts/` too!
  - GPS route maps (`pacenotes`, `stridelog`): Activity titles without a landmark name still have an image map whose **green start pin** sits next to a hotel name or its **street address**.
- **Russian <-> Latin Transliteration Rules:**
  Darknet hotel tables mask Latinized names (`F**** L*******`). Note Mini-Web's transliteration conventions: `ч->ch` (2 chars), `ш->sh` (2), `щ->shch` (4), `ц->ts` (2), `х->kh` (2), `ю->iu` (2), `я->ia` (2), `й->i` (1), `ь/ъ->""` (0). Use `python -X utf8 -m tools.dropbin_scanner match-mask "<Full Name>" "<Mask>"` to check exact character counts cleanly.

## 3. Standard CLI Playbook
```bash
# Phase 0: Read the exact case prompt from the unauthenticated landing page
python -X utf8 -m tools.miniweb_client case-brief

# Search & verify exact matches
python -X utf8 -m tools.miniweb_client search "<query>" --max-pages 5 --exact

# Scan all 3 social networks on an event date for a portrait face match
python -X utf8 -m tools.face_match scan-date all YYYY-MM-DD ref_avatar.jpg --out-sheet ./work/hits.jpg

# Compare two suspected duplicate/reposted photos
python -X utf8 -m tools.face_match compare img_a.jpg img_b.jpg

# Resolve a flight code to destination city on YYYY-MM-DD
python -X utf8 -m tools.geo_correlator flight "XX 123" YYYY-MM-DD

# Find hotels in destination city (collects /contacts/ text, address, and partner ID images)
python -X utf8 -m tools.dropbin_scanner hotels "<City>"

# Find darknet forum leaks -> inspect teaser image for dropbin.hahaton.cloudpark.site/f/<fid>/ -> download full table
python -X utf8 -m tools.dropbin_scanner leaks <PROPERTY_ID> --download-dir ./work/teasers
python -X utf8 -m tools.dropbin_scanner fetch-dropbin <fid> ./work/leaks/<fid>.jpg
python -X utf8 -m tools.dropbin_scanner zoom ./work/leaks/<fid>.jpg 0.15 0.40 ./work/zoom.png --scale 2

# Scan fitness logs during stay window, auto-download GPS maps + sheet, and inspect social profiles
python -X utf8 -m tools.geo_correlator fitness-day YYYY-MM-DD YYYY-MM-DD --mask "A**** B******" --download-dir ./work/maps --sheet ./work/maps_sheet.jpg
python -X utf8 -m tools.geo_correlator athlete http://pacenotes.hahaton.cloudpark.site/athlete/<id>/ --download-dir ./work/maps
python -X utf8 -m tools.geo_correlator profile http://krug-druzei.hahaton.cloudpark.site/id<num>/ --download-dir ./work/social --sheet ./work/social_sheet.jpg

# Final audit: verify every cited URL in RESULT.md returns HTTP 200
python -X utf8 -m tools.miniweb_client check-urls --from-file RESULT.md
```

## 4. Red-Team Quality Gate Before Final Answer
Before writing `RESULT.md`, confirm:
1. Have ALL candidates matching the masked initials/length been listed?
2. Is the target's shared-room companion cleanly separated from overlapping-date solo bookings or same-name decoys?
3. If the target's personal social profile uses a non-face avatar, do its post photos visually and quantitatively match the verified candidate's portrait?
4. Do 100% of cited URLs return HTTP 200?
