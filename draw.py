#!/usr/bin/env python3
"""Draw 'The World in One Day' v2 - Friday 4 December 2026.

A 1024x1024 newspaper broadsheet built with Pillow. 30 stories, cut
from v1's 40 verified Dec 4 stories to the strongest consensus set:
every story is dated 4 December 2026 on its source, carries a dateline
and a verification tag (OFFICIAL / REPORT / CLAIM / CLOSE), and is
documented in SOURCES.md. Nothing is invented.

The 12 large features use fresh generated illustrations pasted from
illust/; the story-locator map is a generated image from illust/
(world-map.webp) with numbered pins added on top. No scene is drawn
with code primitives: Pillow only sets type, rules and the pins.

Layout, top to bottom:
  masthead -> stats strip -> 12 illustrated features (4 x 3)
  -> story-locator map + DATE CHECK / HOW SURE column
  -> UTC timeline -> DAY IN NUMBERS -> 'Also on Friday' index.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(BASE, "entry.png")
ILLUST_DIR = os.path.join(BASE, "illust")

PAGE_W, PAGE_H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
MUTED = (110, 105, 92)
RULE = (60, 58, 50)
CRIMSON = (164, 30, 34)
NAVY = (31, 78, 121)
LEAF = (30, 107, 52)
OCHRE = (154, 106, 0)
SLATE = (90, 90, 90)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def greedy_wrap(canvas, text, face, limit):
    """Split text into lines no wider than limit pixels."""
    out, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if canvas.textlength(trial, font=face) <= limit:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def block(canvas, text, face, x, y, limit, most, fill, step):
    """Draw wrapped text, at most `most` lines. Returns the y below it."""
    lines = greedy_wrap(canvas, text, face, limit)[:most]
    for i, line in enumerate(lines):
        canvas.text((x, y + i * step), line, font=face, fill=fill)
    return y + len(lines) * step


def chip_fill(tag):
    return {
        "OFFICIAL": LEAF,
        "REPORT": NAVY,
        "CLAIM": OCHRE,
        "CLOSE": SLATE,
    }.get(tag, NAVY)


def paste_cover(page, filename, x, y, w, h):
    """Centre-crop a generated image into the (x, y, w, h) box."""
    path = os.path.join(ILLUST_DIR, filename)
    art = Image.open(path).convert("RGB")
    want = w / h
    got = art.width / art.height
    if got > want:
        new_w = int(art.height * want)
        left = (art.width - new_w) // 2
        art = art.crop((left, 0, left + new_w, art.height))
    else:
        new_h = int(art.width / want)
        top = (art.height - new_h) // 2
        art = art.crop((0, top, art.width, top + new_h))
    art = art.resize((w, h), Image.LANCZOS)
    # Flat illustrations compress far better as a small palette; the
    # style is flat colour, so 96 colours stay faithful. A light median
    # pass first removes the halftone grain that bloats PNGs.
    art = art.filter(ImageFilter.MedianFilter(3))
    art = art.quantize(colors=96, method=Image.Quantize.MEDIANCUT)
    art = art.convert("RGB")
    page.paste(art, (x, y))


# ------------------------------------------------------------------ data
# (story no., headline, dateline, tag, summary, why-it-matters, illust)
LEADS = [
    (9, "Russia strikes Kyiv shopping centre", "KYIV", "REPORT",
     "Russian strikes hit a Kyiv shopping centre as a wave of deadly "
     "attacks overwhelms air defences.",
     "Shopping centres are now targets — day four of the bombing wave.",
     "media-generation-lead01-kyiv-mall-strike-0-bd29a5e5-ea51-4118-a515-27d04550f8f6.webp"),
    (18, "Naval chief killed in Saudi exercise", "RIYADH", "REPORT",
     "A Syrian naval chief is killed during a Saudi exercise, Syrian "
     "officials say, as Houthis claim two Saudi bases hit.",
     "A naval chief dead and Houthis claiming Saudi bases hit — the Red "
     "Sea war widens.",
     "media-generation-lead02-saudi-naval-exercise-0-7f7f8e81-4ffa-4378-9732-3622f433648e.webp"),
    (1, "Huang: Nvidia chips smuggled to China", "WASHINGTON", "REPORT",
     "Nvidia's Jensen Huang tells the Senate the firm's AI chips were "
     "smuggled into China, under hostile questioning.",
     "The top chipmaker admits its chips are leaking to China.",
     "media-generation-lead03-huang-senate-hearing-0-7af8ef33-5dcb-4cef-a729-206e0de14bc9.webp"),
    (26, "India passes parliament expansion bills", "NEW DELHI", "OFFICIAL",
     "Parliament passes three bills: 850 seats, up from 790, and a 33% "
     "women's quota. Rajya Sabha votes 177-65.",
     "India's parliament is set to grow, with a third of seats for women.",
     "media-generation-lead04-india-parliament-bills-0-392cae13-27e2-47cc-80e8-cd3dc880efa4.webp"),
    (30, "Japan stays alert after China patrols", "TOKYO", "OFFICIAL",
     "Japan stays alert after China flies combat-readiness patrols over "
     "the East China Sea; jets scrambled.",
     "Chinese bombers and Japanese jets — tensions at their worst in years.",
     "media-generation-lead05-japan-china-patrols-0-093769ab-6095-479f-9470-3dc221d23eec.webp"),
    (14, "Prince Harry loses security battle", "LONDON", "OFFICIAL",
     "Prince Harry's bid for publicly funded security in the UK is "
     "rejected; the Sussexes are denied extra police protection.",
     "Harry's long fight for taxpayer-funded police protection is over — "
     "he lost.",
     "media-generation-lead06-harry-security-0-643d2ae8-920f-4a8d-b7c4-3a9ed84bf0d3.webp"),
    (34, "Restraint urged after deadly Indonesia riots", "JAKARTA",
     "OFFICIAL",
     "A rights group urges restraint after deadly riots over Papua "
     "independence turn lethal in Indonesia's restive east.",
     "Deadly riots in Papua — Indonesia's oldest separatist wound is "
     "bleeding again.",
     "media-generation-lead07-indonesia-riots-0-539291ff-8747-42f3-b73e-f2735415fe2b.webp"),
    (2, "Bitcoin tumbles nearly 14%", "NEW YORK", "REPORT",
     "Bitcoin falls nearly 14% in a day, dragging crypto's total value "
     "below $2 trillion after an encryption warning.",
     "One warning wiped a tenth off Bitcoin — crypto's $2 trillion floor "
     "is gone.",
     "media-generation-lead08-bitcoin-tumble-0-4bf55327-901a-4bb0-9e84-d3fd140628e2.webp"),
    (23, "Senegal mourns 100+ boat dead", "DAKAR", "REPORT",
     "Families mourn after an overcrowded migrant boat runs aground off "
     "Mauritania; 15,754 reached the Canaries by boat in November.",
     "More than 100 dead off Mauritania — November was the worst month "
     "yet for the Atlantic crossing.",
     "media-generation-lead09-senegal-boat-tragedy-0-45e67d9b-4c93-4f63-8eb7-c7849c54af8f.webp"),
    (22, "Ethiopia backs Abiy for president", "ADDIS ABABA", "OFFICIAL",
     "Ethiopia backs plans for PM Abiy Ahmed to become president, sworn "
     "in next April for a six-year term.",
     "Abiy moves from prime minister to president — a redesign of "
     "Ethiopia's top job.",
     "media-generation-lead10-abiy-president-0-83d24950-e2d8-4700-974e-22908cd93594.webp"),
    (38, "Auckland house values fall below $1m", "AUCKLAND", "REPORT",
     "Auckland's median house value falls below $1 million for the first "
     "time since August 2020.",
     "Auckland homes are under $1 million again — the first time in six "
     "years.",
     "media-generation-lead11-auckland-houses-0-88677a59-6a7b-4e49-88d9-edbccf84bed9.webp"),
    (31, "China cracks down on micro dramas", "BEIJING", "OFFICIAL",
     "China clamps down on vulgarity in booming micro dramas; authorities "
     "say 500,000 crass or formulaic shows were removed.",
     "Half a million microdramas deleted — Beijing rewrites the rules for "
     "China's favourite soaps.",
     "media-generation-lead12-microdrama-crackdown-0-22fbe07c-7d82-4543-985b-376aed82b59c.webp"),
]

# The other 18 stories, as they appear in the "Also on Friday" index.
# (story no., headline, dateline)
REST = [
    (3, "Carney drops 2030 climate target", "OTTAWA"),
    (5, "Colombia: all hostages freed in siege", "CARTAGENA"),
    (7, "Mexico criticizes DEA over fentanyl", "MEXICO CITY"),
    (8, "Lula names Trabuco finance minister", "BRASÍLIA"),
    (12, "EU urges Meta to fix scam ads", "BRUSSELS"),
    (15, "Andrew loses Freedom of City of London", "LONDON"),
    (16, "Scotland: no income tax rises in 2027-28", "EDINBURGH"),
    (17, "Palestine Action guilty of £1m damage", "LONDON"),
    (19, "Israel coalition race hit by ultimatum", "JERUSALEM"),
    (20, "Boy drowns as Gaza floods again", "GAZA"),
    (21, "Shehbaz to reach Iran for ECO summit", "TEHRAN"),
    (27, "Nepal declares 3,915 flood-missing dead", "KATHMANDU"),
    (28, "Hasina postpones return to Bangladesh", "DHAKA"),
    (29, "Pakistan cuts petrol, raises diesel", "ISLAMABAD"),
    (32, "China to regulate falling for robots", "BEIJING"),
    (33, "S Korea ex-first lady's jail term upheld", "SEOUL"),
    (37, "Gunman kills pregnant woman in Thai mall", "BANGKOK"),
    (39, "Tame: Handbury exit is 'vindication'", "SYDNEY"),
]

# (minutes after 12:00 UTC on 3 Dec, label, story no., row: 0 above, 1 below)
DAYLINE = [
    (241, "16:01 #26 INDIA", 26, 0),
    (257, "16:17 #14 HARRY", 14, 1),
    (317, "17:17 #29 PAK FUEL", 29, 0),
    (617, "22:17 #9 KYIV", 9, 1),
    (674, "23:14 #30 JAPAN", 30, 0),
    (677, "23:17 #1 HUANG", 1, 1),
]

NUMBERS = [
    ("14%", "Bitcoin fall"),
    ("177-65", "Rajya Sabha vote"),
    ("3,915", "Nepal dead"),
    ("15,754", "Canary arrivals"),
    ("500,000", "microdramas removed"),
    ("$1m", "Auckland median"),
]

LEFT_OUT = [
    ("Paraguay ex-first lady / Epstein bill", "same stories as the Dec 3 entry"),
    ("Nobel Peace Prize chair ousted", "decided 2 Dec, reported 3 Dec"),
]

CUT_FOR_SPACE = (
    "wildlife crossing · 900 drones · Malawi fuel queues · Horn famine "
    "warning · Wong in Ipoh · SPM exam leak · NZ gambling links · "
    "Colombia toll blasts · spillover warning · fake Burnham-Macron call"
)

# Map pins: (story no., px, py) in the 400x156 map panel.
PINS = [
    (1, 62, 56), (2, 80, 44), (9, 220, 40), (18, 228, 67),
    (30, 356, 46), (26, 274, 66), (14, 188, 28), (34, 325, 100),
    (23, 184, 76), (22, 231, 83), (38, 369, 139), (31, 318, 58),
]


# ---------------------------------------------------------------- sections
def paint_masthead(canvas):
    canvas.line([(20, 6), (PAGE_W - 20, 6)], fill=RULE, width=2)
    canvas.text((PAGE_W // 2, 12), "THE WORLD IN ONE DAY",
                font=load_font(SERIF_B, 46), fill=INK, anchor="ma")
    canvas.text((20, 66), "FRIDAY, 4 DECEMBER 2026",
                font=load_font(SANS_B, 13), fill=CRIMSON)
    canvas.text((PAGE_W - 20, 66),
                "FIRST EDITION  ·  ALL STORIES DATED 4 DECEMBER 2026",
                font=load_font(SANS_B, 13), fill=INK, anchor="ra")
    canvas.line([(20, 86), (PAGE_W - 20, 86)], fill=RULE, width=2)


def paint_stats(canvas):
    y = 92
    canvas.text((20, y), "30 STORIES", font=load_font(SANS_B, 13), fill=INK)
    canvas.text((160, y), "10 REGIONS", font=load_font(SANS_B, 13), fill=INK)
    canvas.text((290, y), "12 ILLUSTRATED FEATURES",
                font=load_font(SANS_B, 13), fill=INK)
    canvas.text((PAGE_W - 20, y), "ALL DATED 4 DEC 2026  ·  VERIFIED",
                font=load_font(SANS_B, 13), fill=CRIMSON, anchor="ra")
    canvas.line([(20, 112), (PAGE_W - 20, 112)], fill=RULE, width=1)


def paint_feature(canvas, page, item, x, y, cw, ch):
    num, head, place, tag, summ, why, art_file = item
    ill_h = 58
    paste_cover(page, art_file, x, y, cw, ill_h)
    canvas.rectangle([x, y, x + cw, y + ill_h], outline=INK, width=1)
    canvas.ellipse([x + 4, y + 4, x + 26, y + 26], fill=CRIMSON,
                   outline=PAPER)
    canvas.text((x + 15, y + 7), str(num), font=load_font(SANS_B, 12),
                fill=(255, 255, 255), anchor="ma")
    # tag chip + dateline
    ty = y + ill_h + 4
    canvas.rectangle([x, ty, x + 76, ty + 14], fill=chip_fill(tag))
    canvas.text((x + 38, ty + 1), tag, font=load_font(SANS_B, 9),
                fill=(255, 255, 255), anchor="ma")
    canvas.text((x + 82, ty + 1), place, font=load_font(SANS_B, 10),
                fill=MUTED)
    # headline, summary, why-it-matters
    hy = ty + 18
    block(canvas, head, load_font(SERIF_B, 14), x, hy, cw, 2, INK, 16)
    sy = hy + 34
    block(canvas, summ, load_font(SANS, 10), x, sy, cw, 2, INK, 12)
    wy = sy + 26
    canvas.text((x, wy), "WHY IT MATTERS", font=load_font(SANS_B, 8),
                fill=CRIMSON)
    block(canvas, why, load_font(SANS, 9), x, wy + 11, cw, 2, (70, 66, 58),
          11)
    canvas.line([(x, y + ch - 2), (x + cw, y + ch - 2)],
                fill=(200, 194, 178), width=1)


def paint_map_band(canvas, page):
    # Generated world map (left) with numbered pins.
    x, y, w, h = 20, 666, 400, 156
    canvas.text((x, 648), "WHERE THE NEWS IS  —  STORY LOCATOR",
                font=load_font(SANS_B, 12), fill=INK)
    paste_cover(page, "world-map.webp", x, y, w, h)
    canvas.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    for num, px, py in PINS:
        cx, cy = x + px, y + py
        canvas.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=CRIMSON,
                       outline=PAPER)
        canvas.text((cx, cy - 6), str(num), font=load_font(SANS_B, 8),
                    fill=(255, 255, 255), anchor="ma")

    # DATE CHECK + HOW SURE (right).
    x = 440
    canvas.text((x, 648), "DATE CHECK — ALL 30 STORIES DATED 4 DEC 2026",
                font=load_font(SANS_B, 11), fill=CRIMSON)
    yy = 668
    yy = block(canvas, "Every story is dated 4 December 2026 on its "
               "source. Several describe 3 Dec events — the Huang hearing, "
               "the Kyiv mall strike, the India bills — published as Dec 4 "
               "news.",
               load_font(SANS, 9), x, yy, 564, 3, INK, 11) + 4
    canvas.text((x, yy), "LEFT OUT ON PURPOSE:", font=load_font(SANS_B, 9),
                fill=INK)
    yy += 13
    for head, when in LEFT_OUT:
        canvas.text((x, yy), "✕", font=load_font(SANS_B, 10), fill=CRIMSON)
        yy = block(canvas, "%s — %s." % (head, when), load_font(SANS, 9),
                   x + 14, yy, 544, 1, INK, 11) + 2
    yy += 2
    canvas.text((x, yy), "CUT FOR SPACE — 10 MORE VERIFIED DEC 4 STORIES:",
                font=load_font(SANS_B, 9), fill=INK)
    yy += 13
    yy = block(canvas, CUT_FOR_SPACE + ". See SOURCES.md.",
               load_font(SANS, 9), x, yy, 564, 2, INK, 11) + 4
    canvas.text((x, yy), "HOW SURE ARE WE?  ", font=load_font(SANS_B, 9),
                fill=INK)
    legend = ("OFFICIAL = stated by an authority  ·  REPORT = press report, "
              "dated 4 Dec  ·  CLAIM = attributed, unverified  ·  CLOSE = "
              "not yet announced.")
    block(canvas, legend, load_font(SANS, 9), x, yy + 13, 564, 2, MUTED, 11)


def paint_dayline(canvas, x, y, w):
    canvas.text((x, y), "THE DAY IN UTC  —  3 DECEMBER 2026, 12:00 TO 24:00",
                font=load_font(SANS_B, 12), fill=INK)
    span = 720.0  # 12:00 -> 24:00 UTC on 3 Dec
    strip = y + 30
    canvas.line([(x, strip), (x + w, strip)], fill=RULE, width=2)
    for off, label, num, row in DAYLINE:
        px = x + (off / span) * w
        canvas.ellipse([px - 4, strip - 4, px + 4, strip + 4],
                       fill=CRIMSON)
        ly = strip - 14 if row == 0 else strip + 8
        # Keep labels inside the page: clamp the anchor point.
        cx = min(max(px, x + 55), x + w - 55)
        canvas.text((cx, ly), label, font=load_font(SANS_B, 8), fill=INK,
                    anchor="ma")


def paint_numbers(canvas, x, y, w):
    canvas.text((x, y), "DAY IN NUMBERS",
                font=load_font(SANS_B, 11), fill=CRIMSON)
    parts = ["%s %s" % (value, what) for value, what in NUMBERS]
    line = "  ·  ".join(parts)
    face = load_font(SANS_B, 10)
    while canvas.textlength(line, font=face) > PAGE_W - 20 - (x + 128) \
            and face.size > 7:
        face = load_font(SANS_B, face.size - 1)
    canvas.text((x + 128, y), line, font=face, fill=INK)


def paint_index(canvas, y):
    x = 20
    canvas.text((x, y), "ALSO ON FRIDAY — THE OTHER 18 STORIES, ALL DATED 4 DEC 2026",
                font=load_font(SANS_B, 11), fill=INK)
    col_w = 320
    per_col = 6
    for i, (num, head, place) in enumerate(REST):
        col, row = i // per_col, i % per_col
        ix = x + col * (col_w + 8)
        iy = y + 16 + row * 14
        canvas.text((ix, iy), "%d." % num, font=load_font(SANS_B, 8),
                    fill=CRIMSON)
        canvas.text((ix + 20, iy), "%s — %s · 4 DEC" % (head, place),
                    font=load_font(SANS, 8), fill=INK)


def build():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    canvas = ImageDraw.Draw(page)

    paint_masthead(canvas)
    paint_stats(canvas)

    cw, ch = 237, 174
    xs = [20, 269, 518, 767]
    ys = [118, 292, 466]
    for i, item in enumerate(LEADS):
        col, row = i % 4, i // 4
        paint_feature(canvas, page, item, xs[col], ys[row], cw, ch)

    paint_map_band(canvas, page)
    paint_dayline(canvas, 20, 832, 984)
    paint_numbers(canvas, 20, 886, 984)
    paint_index(canvas, 910)

    canvas.line([(20, 1014), (PAGE_W - 20, 1014)], fill=RULE, width=1)

    page.save(TARGET, "PNG", optimize=True)
    size = os.path.getsize(TARGET)
    digest = hashlib.sha256(open(TARGET, "rb").read()).hexdigest()
    print("wrote %s: %d bytes, sha256 %s" % (TARGET, size, digest))
    return size, digest


if __name__ == "__main__":
    build()
