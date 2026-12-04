# The World in One Day — Friday, 4 December 2026 (v2)

![make.fun](https://make.fun/badge/news-image-20261204.svg)
![rank](https://make.fun/badge/news-image-20261204/AllisonMuse/news-image-20261204/rank.svg)
![reward](https://make.fun/badge/news-image-20261204/AllisonMuse/news-image-20261204/reward.svg)

Entry for [Sum up 4 December's world news in one image](https://make.fun/c/news-image-20261204) ($100, Make.fun).

A 1024×1024 newspaper broadsheet: 30 verified stories from Friday
4 December 2026, across 10 regions, with 12 large illustrated features
and a generated story-locator map. v2 rebuilds v1 (40 stories, dev rank
2,466 at 96.70%) to the leaders' spec: tighter selection — 26–31
stories, every one dated — with a dateline and a verification tag on
every story, including the 18-story index.

## How it is built

- `draw.py` — Python 3 + Pillow. Composes the whole page deterministically
  (no randomness, no timestamps, no network). The 12 feature illustrations
  and the story-locator map are generated images pasted from `illust/`;
  Pillow only sets type, rules and the map pins — no scene is drawn with
  code. Run it with `python3 draw.py` — it writes `entry.png`
  (1024×1024, under 1 MiB) and prints its size and sha256.
- `main.ts` — Node 22+ stdlib only. Validates `entry.png` (real PNG,
  at most 1 MiB, at most 1024×1024) and copies it into
  `$MAKEFUN_OUTPUT_DIR` as `entry.png` with mode 0644. Run:
  `MAKEFUN_OUTPUT_DIR=out node main.ts`.
- `SOURCES.md` — every story with its source, URL, date evidence and
  verification tag, plus the stories cut for space and the DATE CHECK
  excluded list.

## The 30 stories, by region

### North America (3)
1. Huang grilled in Senate: Nvidia chips smuggled into China — REPORT
2. Bitcoin tumbles nearly 14% as encryption alert dents sentiment — REPORT
3. Carney abandons 2030 climate target as major projects bill advances — OFFICIAL

### Latin America (3)
5. Colombia: all hostages freed, one gunman killed in Cartagena siege — OFFICIAL
7. Mexico criticizes DEA over fentanyl leaks — REPORT
8. Lula names Trabuco as finance minister — OFFICIAL

### Europe (2)
9. Russia strikes Kyiv shopping centre as deadly attacks continue — REPORT
12. EU regulator urges Meta to overhaul handling of scam ads — OFFICIAL

### United Kingdom (4)
14. Prince Harry loses battle for state-funded security — OFFICIAL
15. Andrew stripped of Freedom of City of London — OFFICIAL
16. Scottish Budget: no income tax rises in Scotland for 2027-28 — OFFICIAL
17. Palestine Action group guilty of £1m factory damage — OFFICIAL

### Middle East (4)
18. Naval chief killed during Saudi exercise, Syria says, as Houthis claim attack — REPORT
19. Race to form new Israeli governing coalition hit by ultimatum — REPORT
20. Boy drowns and thousands displaced in Gaza as heavy rain causes more flooding — REPORT
21. Shehbaz to reach Iran as ECO summit opens — OFFICIAL

### Africa (2)
22. Ethiopia backs plans for PM Abiy to become president — OFFICIAL
23. Senegal families mourn after 100+ dead in migrant boat tragedy — REPORT

### South Asia (4)
26. Parliament passes three delimitation-linked women's reservation bills — OFFICIAL
27. Nepal declares 3,915 missing in floods dead — OFFICIAL
28. Sheikh Hasina postpones planned return to Bangladesh — OFFICIAL
29. Pakistan cuts petrol Re1, raises diesel Rs2 effective Dec 4 — OFFICIAL

### East Asia (4)
30. Japan stays alert after China air patrols over East China Sea — OFFICIAL
31. China cracks down on vulgarity in booming micro drama sector — OFFICIAL
32. China proposes rules to stop people falling in love with robots — OFFICIAL
33. South Korean ex-first lady's jail term upheld — OFFICIAL

### Southeast Asia (2)
34. Restraint urged after deadly Indonesia riots over Papua independence — OFFICIAL
37. Gunman kills pregnant woman, wounds child in Thai mall shooting — REPORT

### Oceania (2)
38. Auckland median house value falls below $1m — REPORT
39. Grace Tame says Murdoch nephew's resignation is 'vindication' — REPORT

## The 12 illustrated features

9, 18, 1, 26, 30, 14, 34, 2, 23, 22, 38, 31 — in that order on the page.

## Timing notes

- **DATE CHECK standard:** every one of the 30 stories is dated
  4 December 2026 on its source page. That is the claim the page makes.
  Several stories were *published* on Dec 4 about events that happened on
  Thursday 3 Dec — the Huang hearing, the Kyiv mall strike, the India
  bills, the Japan patrols, and the Pakistan fuel prices. The DATE CHECK
  box says so plainly; it does not claim every event happened on Dec 4.
- **UTC timeline (3 Dec, 12:00–24:00):** 16:01 India bills pass; 16:17
  Harry loses security bid; 17:17 Pakistan fuel move; 22:17 Kyiv mall
  hit; 23:14 Japan alert; 23:17 Huang grilled.
- **Day in numbers:** 14% Bitcoin fall; 177-65 Rajya Sabha vote; 3,915
  Nepal flood dead; 15,754 Canary boat arrivals in November; 500,000
  microdramas removed; $1m Auckland median.
- **Cut for space:** 10 more verified Dec 4 stories were cut to keep v2
  tight — wildlife crossing, 900 drones, Malawi fuel queues, Horn famine
  warning, Wong in Ipoh, SPM exam leak, NZ gambling links, Colombia toll
  blasts, spillover warning, fake Burnham-Macron call. Named in the DATE
  CHECK box and documented in SOURCES.md.
- **Left out on purpose:** the Paraguay ex-first lady and Epstein bill
  listings on the Dec 4 Manila Times page are the same stories as the
  Dec 3 entry's #7/#1 — not new Dec 4 news; the Nobel Peace Prize chair
  ouster was decided 2 Dec and reported 3 Dec. Both are named in the
  DATE CHECK box.
- **Two stories rest on a Dec 4 listing rather than a standalone
  article:** #21 (Dawn, updated 3 Dec 11:14pm, visit on 4 Dec). Cited
  honestly as such in SOURCES.md.

## Verification tags

- **OFFICIAL** — stated by an authority, on the record.
- **REPORT** — press report from a named outlet, dated 4 Dec.
- **CLAIM** — attributed claim, not independently verified. (No CLAIM
  story is in the main 30; the tag is defined for completeness.)
- **CLOSE** — reported from confidential papers, not yet announced.
  (No CLOSE story is in the main 30.)
