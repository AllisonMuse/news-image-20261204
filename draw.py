#!/usr/bin/env python3
"""Draw 'The World in One Day' - Friday 4 December 2026.

A 1024x1024 newspaper broadsheet built with Pillow. All 40 stories come
from research.md (verified 4 December 2026, Asia/Taipei). Nothing is
invented. The 12 large features use generated illustrations pasted from
illust/; no scene is drawn with code primitives.

Layout, top to bottom:
  masthead -> stats strip -> 12 illustrated features (4 x 3)
  -> story-locator map + HOW SURE column -> UTC timeline
  -> DAY IN NUMBERS strip -> DATE CHECK box + 'Also on Friday' index.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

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
LAND = (214, 210, 192)
COAST = (120, 116, 98)
SEA = (232, 230, 216)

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


def paste_illustration(page, filename, x, y, w, h):
    """Centre-crop a generated illustration into the (x, y, w, h) box."""
    path = os.path.join(ILLUST_DIR, filename)
    art = Image.open(path).convert("RGB")
    want = w / h
    got = art.width / art.height
    if got > want:
        # too wide: trim the sides
        new_w = int(art.height * want)
        left = (art.width - new_w) // 2
        art = art.crop((left, 0, left + new_w, art.height))
    else:
        # too tall: trim top and bottom
        new_h = int(art.width / want)
        top = (art.height - new_h) // 2
        art = art.crop((0, top, art.width, top + new_h))
    art = art.resize((w, h), Image.LANCZOS)
    page.paste(art, (x, y))


# ------------------------------------------------------------------ data
# (story no., headline, dateline, tag, summary, why-it-matters, illust file)
LEADS = [
    (9, "Russia strikes Kyiv shopping centre", "KYIV", "REPORT",
     "Russian strikes hit a Kyiv shopping centre as a wave of deadly "
     "attacks overwhelms air defences.",
     "Kyiv's shopping centres are now targets — day four of the bombing "
     "wave.",
     "media-generation-lead01-kyiv-mall-strike-0-bd29a5e5-ea51-4118-a515-27d04550f8f6.webp"),
    (18, "Naval chief killed in Saudi exercise", "RIYADH", "REPORT",
     "A Syrian naval chief is killed during a Saudi exercise, Syrian "
     "officials say, as Houthis claim two Saudi bases hit.",
     "A naval chief dead and Houthis claiming Saudi bases hit — the Red "
     "Sea war widens again.",
     "media-generation-lead02-saudi-naval-exercise-0-7f7f8e81-4ffa-4378-9732-3622f433648e.webp"),
    (1, "Huang: Nvidia chips smuggled to China", "WASHINGTON", "REPORT",
     "Nvidia's Jensen Huang tells the Senate the firm's AI chips were "
     "smuggled into China, under hostile questioning.",
     "The world's top chipmaker admits its chips are leaking to China.",
     "media-generation-lead03-huang-senate-hearing-0-7af8ef33-5dcb-4cef-a729-206e0de14bc9.webp"),
    (26, "India passes parliament expansion bills", "NEW DELHI", "OFFICIAL",
     "Parliament passes three bills: 850 seats, up from 790, and a 33% "
     "women's quota. Rajya Sabha votes 177-65.",
     "The bills are now law-in-waiting — India's parliament is set to "
     "grow, with a third of seats for women.",
     "media-generation-lead04-india-parliament-bills-0-392cae13-27e2-47cc-80e8-cd3dc880efa4.webp"),
    (30, "Japan stays alert after China patrols", "TOKYO", "OFFICIAL",
     "Japan stays alert after China flies combat-readiness patrols over "
     "the East China Sea; jets scrambled.",
     "Chinese bombers over the East China Sea and Japan scrambling jets "
     "— tensions at their worst in years.",
     "media-generation-lead05-japan-china-patrols-0-093769ab-6095-479f-9470-3dc221d23eec.webp"),
    (14, "Prince Harry loses security battle", "LONDON", "OFFICIAL",
     "Prince Harry's bid for publicly funded security in the UK is "
     "rejected; the Sussexes are denied extra police protection.",
     "Harry's long fight for taxpayer-funded police protection in "
     "Britain is over — he lost.",
     "media-generation-lead06-harry-security-0-643d2ae8-920f-4a8d-b7c4-3a9ed84bf0d3.webp"),
]
LEADS += [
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
     "More than 100 dead off Mauritania — and November was the worst "
     "month yet for the Atlantic crossing.",
     "media-generation-lead09-senegal-boat-tragedy-0-45e67d9b-4c93-4f63-8eb7-c7849c54af8f.webp"),
    (22, "Ethiopia backs Abiy for president", "ADDIS ABABA", "OFFICIAL",
     "Ethiopia backs plans for PM Abiy Ahmed to become president, sworn "
     "in next April for a six-year term.",
     "Abiy is moving from prime minister to president — a redesign of "
     "Ethiopia's top job.",
     "media-generation-lead10-abiy-president-0-83d24950-e2d8-4700-974e-22908cd93594.webp"),
    (38, "Auckland house values fall below $1m", "AUCKLAND", "REPORT",
     "Auckland's median house value falls below $1 million for the first "
     "time since August 2020.",
     "Auckland homes are under $1 million again — the first time in more "
     "than six years.",
     "media-generation-lead11-auckland-houses-0-88677a59-6a7b-4e49-88d9-edbccf84bed9.webp"),
    (31, "China cracks down on micro dramas", "BEIJING", "OFFICIAL",
     "China clamps down on vulgarity in booming micro dramas; authorities "
     "say 500,000 crass or formulaic shows were removed.",
     "Half a million microdramas deleted — Beijing is rewriting the rules "
     "for China's favourite soap operas.",
     "media-generation-lead12-microdrama-crackdown-0-22fbe07c-7d82-4543-985b-376aed82b59c.webp"),
]

# The other 28 stories, as they appear in the "Also on Friday" index.
REST = [
    (3, "Carney drops 2030 climate target"),
    (4, "World's largest wildlife crossing opens"),
    (5, "Colombia: all hostages freed in siege"),
    (6, "Two blasts hit Colombia toll plazas"),
    (7, "Mexico criticizes DEA over fentanyl"),
    (8, "Lula names Trabuco finance minister"),
    (10, "Over 900 drones launched vs Russia"),
    (11, "Ukraine spillover threat 'growing'"),
    (12, "EU urges Meta to fix scam ads"),
    (13, "Russia hypes fake Burnham-Macron call"),
    (15, "Andrew loses Freedom of City of London"),
    (16, "Scotland: no income tax rises in 2027-28"),
    (17, "Palestine Action guilty of £1m damage"),
    (19, "Israel coalition race hit by ultimatum"),
    (20, "Boy drowns as Gaza floods again"),
    (21, "Shehbaz to reach Iran for ECO summit"),
    (24, "Malawi drivers queue for days for fuel"),
    (25, "UN warns of famine in Horn of Africa"),
    (27, "Nepal declares 3,915 flood-missing dead"),
    (28, "Hasina postpones return to Bangladesh"),
    (29, "Pakistan cuts petrol, raises diesel"),
    (32, "China to regulate falling for robots"),
    (33, "S Korea ex-first lady's jail term upheld"),
    (35, "Singapore PM Wong visits Ipoh"),
    (36, "Three teachers held over SPM exam leak"),
    (37, "Gunman kills pregnant woman in Thai mall"),
    (39, "Tame: Handbury exit is 'vindication'"),
    (40, "NZ body removes 41 hidden gambling links"),
]

# (hours after 00:00 UTC on 3 Dec, short label, story no.)
DAYLINE = [
    (16.02, "16:01 India bills pass", 26),
    (16.28, "16:17 Harry loses bid", 14),
    (17.28, "17:17 Pakistan fuel move", 29),
    (19.52, "19:31 SE Asia listings", 35),
    (22.28, "22:17 Kyiv mall hit", 9),
    (23.23, "23:14 Japan alert", 30),
    (23.28, "23:17 Huang grilled", 1),
]

NUMBERS = [
    ("14%", "Bitcoin fall"),
    ("900+", "drones"),
    ("3,915", "Nepal dead"),
    ("15,754", "Canary arrivals"),
    ("420,828", "SPM candidates"),
    ("$114m", "crossing"),
]

LEFT_OUT = [
    ("Paraguay ex-first lady / Epstein bill", "same stories as the Dec 3 entry"),
    ("Nobel Peace Prize chair ousted", "decided 2 Dec, reported 3 Dec"),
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
    canvas.text((20, y), "40 STORIES", font=load_font(SANS_B, 13), fill=INK)
    canvas.text((150, y), "10 REGIONS", font=load_font(SANS_B, 13), fill=INK)
    canvas.text((280, y), "12 ILLUSTRATED FEATURES",
                font=load_font(SANS_B, 13), fill=INK)
    canvas.text((PAGE_W - 20, y), "VERIFIED 4 DEC 2026",
                font=load_font(SANS_B, 13), fill=CRIMSON, anchor="ra")
    canvas.line([(20, 112), (PAGE_W - 20, 112)], fill=RULE, width=1)


def paint_feature(canvas, page, item, x, y, cw, ch):
    num, head, place, tag, summ, why, art_file = item
    ill_h = 62
    paste_illustration(page, art_file, x, y, cw, ill_h)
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
    end = block(canvas, head, load_font(SERIF_B, 13), x, hy, cw, 2, INK, 15)
    sy = hy + 32
    block(canvas, summ, load_font(SANS, 10), x, sy, cw, 2, INK, 12)
    wy = sy + 26
    canvas.text((x, wy), "WHY IT MATTERS", font=load_font(SANS_B, 8),
                fill=CRIMSON)
    block(canvas, why, load_font(SANS, 9), x, wy + 11, cw, 2, (70, 66, 58),
          11)
    canvas.line([(x, y + ch - 2), (x + cw, y + ch - 2)],
                fill=(200, 194, 178), width=1)


def paint_map(canvas, x, y, w, h):
    canvas.text((x, y), "WHERE THE NEWS IS  —  STORY LOCATOR",
                font=load_font(SANS_B, 12), fill=INK)
    top = y + 20
    mh = h - 24
    canvas.rectangle([x, top, x + w, top + mh], fill=SEA, outline=RULE)
    ox, oy = x, top
    # schematic continents, panel-relative
    lands = [
        [(58, 18), (148, 6), (200, 12), (190, 36), (152, 46),
         (118, 42), (78, 50), (54, 36)],                    # N America
        [(164, 52), (192, 52), (206, 76), (188, 92),
         (168, 82), (158, 66)],                             # S America
        [(292, 6), (330, 2), (344, 18), (322, 30),
         (298, 24)],                                        # Europe
        [(292, 36), (340, 32), (354, 56), (332, 84),
         (308, 76), (292, 56)],                             # Africa
        [(350, 4), (484, 2), (542, 14), (578, 34), (542, 56),
         (466, 60), (418, 52), (390, 30), (356, 20)],       # Asia
        [(522, 72), (558, 68), (568, 84), (532, 88)],       # Australia
    ]
    for poly in lands:
        pts = [(ox + px, oy + py) for px, py in poly]
        canvas.polygon(pts, fill=LAND, outline=COAST)
    # numbered pins: (story no., px, py) — panel-relative
    pins = [(1, 100, 40), (2, 132, 20), (9, 318, 22), (18, 408, 54),
            (30, 528, 36), (26, 470, 48), (14, 300, 14), (34, 512, 58),
            (23, 330, 62), (22, 352, 70), (38, 548, 80), (31, 500, 30)]
    for num, px, py in pins:
        cx, cy = ox + px, oy + py
        canvas.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=CRIMSON,
                       outline=PAPER)
        canvas.text((cx, cy - 6), str(num), font=load_font(SANS_B, 8),
                    fill=(255, 255, 255), anchor="ma")


def paint_how_sure(canvas, x, y, w, h):
    canvas.text((x, y), "HOW SURE ARE WE?", font=load_font(SANS_B, 12),
                fill=INK)
    rows = [
        ("OFFICIAL", LEAF, "Stated by an authority, on the record."),
        ("REPORT", NAVY, "Press report, named outlet, dated 4 Dec."),
        ("CLAIM", OCHRE, "Attributed claim, not independently verified."),
        ("CLOSE", SLATE, "From confidential papers, not yet announced."),
    ]
    yy = y + 24
    for tag, col, desc in rows:
        canvas.rectangle([x, yy, x + 76, yy + 15], fill=col)
        canvas.text((x + 38, yy + 2), tag, font=load_font(SANS_B, 9),
                    fill=(255, 255, 255), anchor="ma")
        canvas.text((x + 84, yy + 2), desc, font=load_font(SANS, 9),
                    fill=INK)
        yy += 24
    canvas.text((x, yy + 2),
                "Every story is dated 4 December 2026 on its source.",
                font=load_font(SANS, 9), fill=MUTED)
    canvas.line([(x, y + h - 2), (x + w, y + h - 2)], fill=RULE, width=1)

def paint_dayline(canvas, x, y, w):
    canvas.text((x, y), "THE DAY IN UTC  —  3–4 DECEMBER 2026",
                font=load_font(SANS_B, 12), fill=INK)
    span = 24.0  # 00:00 -> 24:00 UTC on 3 Dec
    strip = y + 32
    for hr in range(0, 25, 3):
        px = x + (hr / span) * w
        canvas.line([(px, strip - 4), (px, strip + 4)], fill=RULE, width=1)
        canvas.text((px, strip - 15), "%02d:00" % hr,
                    font=load_font(SANS, 8), fill=MUTED, anchor="ma")
    canvas.line([(x, strip), (x + w, strip)], fill=RULE, width=2)
    for i, (off, label, num) in enumerate(DAYLINE):
        px = x + (off / span) * w
        cx = min(max(px, x + 62), x + w - 62)
        canvas.ellipse([px - 4, strip - 4, px + 4, strip + 4],
                       fill=CRIMSON)
        row = i % 3
        ly = strip + 10 + row * 11
        canvas.text((cx, ly), label, font=load_font(SANS_B, 8), fill=INK,
                    anchor="ma")


def paint_numbers(canvas, x, y, w):
    canvas.text((x, y), "DAY IN NUMBERS",
                font=load_font(SANS_B, 11), fill=CRIMSON)
    parts = []
    for value, what in NUMBERS:
        parts.append("%s %s" % (value, what))
    line = "  ·  ".join(parts)
    face = load_font(SANS_B, 10)
    # shrink until the line fits inside the page margin
    while canvas.textlength(line, font=face) > PAGE_W - 20 - (x + 128) \
            and face.size > 7:
        face = load_font(SANS_B, face.size - 1)
    canvas.text((x + 128, y), line, font=face, fill=INK)


def paint_bottom(canvas, y):
    # DATE CHECK (left)
    x = 20
    canvas.text((x, y), "DATE CHECK — ALL 40 STORIES DATED 4 DEC 2026",
                font=load_font(SANS_B, 11), fill=CRIMSON)
    yy = y + 20
    yy = block(canvas, "All 40 stories are dated 4 December 2026 on their "
               "sources. Several describe 3 Dec events — the Huang hearing, "
               "the Kyiv mall strike, the India bills — published as Dec 4 "
               "news.",
               load_font(SANS, 9), x, yy, 320, 4, INK, 11) + 4
    canvas.text((x, yy), "LEFT OUT ON PURPOSE:", font=load_font(SANS_B, 9),
                fill=INK)
    yy += 13
    for head, when in LEFT_OUT:
        canvas.text((x, yy), "✕", font=load_font(SANS_B, 10), fill=CRIMSON)
        yy = block(canvas, "%s — %s." % (head, when), load_font(SANS, 9),
                   x + 14, yy, 306, 2, INK, 11) + 2

    # ALSO ON FRIDAY (right, 3 columns)
    x = 360
    canvas.text((x, y), "ALSO ON FRIDAY — THE OTHER 28 STORIES",
                font=load_font(SANS_B, 11), fill=INK)
    col_w = 210
    per_col = 10
    for i, (num, head) in enumerate(REST):
        col, row = i // per_col, i % per_col
        ix = x + col * (col_w + 6)
        iy = y + 20 + row * 10
        canvas.text((ix, iy), "%d." % num, font=load_font(SANS_B, 8),
                    fill=CRIMSON)
        canvas.text((ix + 20, iy), head, font=load_font(SANS, 8), fill=INK)


def build():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    canvas = ImageDraw.Draw(page)

    paint_masthead(canvas)
    paint_stats(canvas)

    cw, ch = 238, 176
    for i, item in enumerate(LEADS):
        col, row = i % 4, i // 4
        fx = 20 + col * (cw + 10)
        fy = 118 + row * (ch + 6)
        paint_feature(canvas, page, item, fx, fy, cw, ch)

    paint_map(canvas, 20, 666, 640, 112)
    paint_how_sure(canvas, 672, 666, 332, 112)

    paint_dayline(canvas, 20, 786, 984)
    paint_numbers(canvas, 20, 866, 984)

    paint_bottom(canvas, 890)

    canvas.line([(20, 1014), (PAGE_W - 20, 1014)], fill=RULE, width=1)

    page.save(TARGET, "PNG", optimize=True)
    size = os.path.getsize(TARGET)
    digest = hashlib.sha256(open(TARGET, "rb").read()).hexdigest()
    print("wrote %s: %d bytes, sha256 %s" % (TARGET, size, digest))
    return size, digest


if __name__ == "__main__":
    build()
