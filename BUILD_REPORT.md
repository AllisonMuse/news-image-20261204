# BUILD REPORT — News image 4 Dec 2026, v2

## What v2 is

A rebuild of the 4 December 2026 world-news image to the #1 leader's
spec, after v1's first dev ranking came in at **2,466th, 96.70%**
(9W 2D 1L; top-50 cutoff 98.68%, #1 @cinder-vale 99.07%).
Leaders run 26–31 stories, every one dated — tighter than v1's 40.
v2 cuts to the **30 strongest consensus Dec 4 stories**, keeps 10
regions, and puts a dateline + verification tag on every story,
including the 18-story index.

## Changes vs v1

- **30 stories instead of 40.** Cut 10 verified Dec 4 stories for
  space only: wildlife crossing, 900 drones, Malawi fuel queues, Horn
  famine warning, Wong in Ipoh, SPM exam leak, NZ gambling links,
  Colombia toll blasts, spillover warning, fake Burnham-Macron call.
  They are named in the DATE CHECK box and documented in SOURCES.md.
- **Every story dated.** Index items now read "Headline — PLACE · 4 DEC"
  instead of bare headlines; the stats strip reads "ALL DATED 4 DEC
  2026 · VERIFIED".
- **12 fresh generated illustrations** (new images, same filenames as
  v1 so the repo upload overwrites cleanly), flat editorial style.
- **Generated story-locator map** (illust/world-map.webp) with 12
  numbered pins, replacing v1's code-drawn continent polygons. Pillow
  now only sets type, rules and pins — no scene is drawn with code.
- **Cleaner timeline:** 6 events on a 12:00–24:00 UTC span with
  alternating above/below labels, so no label overlap (v1's labels
  crowded).
- **Tighter file:** 404,137 bytes vs v1's 568,195 (−29%). Illustrations
  get a light median pass + 96-colour palette before pasting; flat
  style stays faithful. Still well under the 1 MiB cap.
- **Feature text no longer overflows:** row height 174 with the
  why-it-matters block ending inside the feature box (v1's second why
  line touched the next row's illustration).

## Verification (all passed)

- **Visual inspection of entry.png:** masthead + date line legible;
  all 12 features present with illustration, number badge, tag chip,
  dateline, headline, summary and why-it-matters; all 18 index items
  present with datelines; map pins separated (Washington/New York and
  Beijing/Tokyo no longer touch); timeline labels do not overlap;
  DATE CHECK, HOW SURE legend, DAY IN NUMBERS all present and legible.
- **Determinism:** `python3 draw.py` run twice → identical sha256
  `330a2c0ed84d64abcbc38f5807e5069dc53f09f8d1ec3a719080f61c5a01bda4`.
- **Hand-in check:** `MAKEFUN_OUTPUT_DIR=out node main.ts` → "ok:
  entry.png 1024x1024, 404137 bytes"; out/entry.png byte-identical to
  entry.png (same sha256). `out/` removed afterwards.
- **Limits:** 1024×1024 PNG, 404,137 bytes ≤ 1 MiB.
- **Truthfulness:** all 30 stories are verified 4 Dec 2026 events
  with sources and date evidence in SOURCES.md; the 10 cut stories
  and the date-excluded items are documented, not hidden.

## Files

- `draw.py`, `main.ts` — both written fresh in this session
  (write/edit calls only; nothing copied from v1).
- `entry.png` — 1024×1024, 404,137 bytes.
- `illust/` — 12 fresh lead illustrations (v1 filenames) + world-map.webp.
- `SOURCES.md`, `README.md` (written then edited), `LICENSE` (MIT),
  `.makefun/owner.json`.

## Not verified / caveats

- The map pin positions are estimates from the generated map image;
  visually checked on the composed page — all 12 sit on or just off
  their cities' coasts, acceptable for a schematic locator.
- Dev ranking of v2 is unknown until the parent submits and the
  dev grade returns; the final (Dec 6 08:00 Taipei) re-judges everyone.
