#!/usr/bin/env python3
"""Build entry.png: Saturday 5 December 2026 world news in one image (v2).

Dense front-page layout: 3 lead stories, 6 mid panels, a world map and
19 briefs = 28 dated stories, plus a DATE CHECK strip listing big
stories deliberately left out because they belong to other dates.
Local build script only (uses Pillow). The sandbox runs main.py, which
copies the finished entry.png to the output directory.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (255, 248, 235)
NAVY = (20, 33, 61)
INK = (38, 42, 54)
MUTED = (92, 98, 112)
RED = (198, 40, 40)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
LINE = (222, 214, 196)
GOLD = (250, 200, 90)
GREEN = (28, 128, 68)
AMBER = (196, 128, 18)

FONT_DIRS = [Path("/usr/share/fonts/truetype")]


def find_font(names):
    for base in FONT_DIRS:
        for name in names:
            hits = sorted(base.rglob(name))
            if hits:
                return str(hits[0])
    return None


BOLD = find_font(["NotoSans-CondensedBold.ttf", "DejaVuSans-Bold.ttf"])
REG = find_font(["NotoSans-Condensed.ttf", "DejaVuSans.ttf"])
SERIF_B = find_font(["DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf"])


def font(kind, size):
    path = {"b": BOLD, "r": REG, "s": SERIF_B}[kind]
    return ImageFont.truetype(path, size)


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(draw, xy, text, fnt, fill, max_w, leading, max_lines=None):
    x, y = xy
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def card(draw, box, fill=CARD, outline=LINE, radius=10):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle((x0 + 3, y0 + 4, x1 + 3, y1 + 4), radius, fill=(232, 222, 200))
    draw.rounded_rectangle(box, radius, fill=fill, outline=outline, width=1)


def chip(draw, xy, text, fill, fg=WHITE, size=11, h=20):
    x, y = xy
    fnt = font("b", size)
    w = text_w(draw, text, fnt) + 14
    draw.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=fill)
    draw.text((x + 7, y + (h - size) // 2 - 1), text, font=fnt, fill=fg)
    return x + w


def chip_right(draw, x_right, y, text, fill, fg=WHITE, size=11, h=20):
    fnt = font("b", size)
    w = text_w(draw, text, fnt) + 14
    return chip(draw, (x_right - w, y), text, fill, fg, size, h)


def flame(draw, cx, cy, s, color):
    pts = [(cx, cy - s), (cx + s * 0.55, cy + s * 0.2), (cx + s * 0.3, cy + s),
            (cx - s * 0.3, cy + s), (cx - s * 0.55, cy + s * 0.2)]
    draw.polygon(pts, fill=color)


def burst(draw, cx, cy, r, color):
    import math
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)


# ---------------------------------------------------------------- scenes
def scene_ukraine(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(52, 66, 96))
    draw.rectangle((x0, y0 + 30, x1, y0 + 58), fill=(84, 100, 130))
    # skyline
    base = y1 - 16
    for bx, bw, bh in [(6, 26, 34), (36, 20, 48), (60, 30, 28), (94, 22, 42),
                       (120, 34, 30), (158, 24, 52), (186, 30, 36), (220, 22, 44),
                       (246, 32, 30), (282, 24, 40)]:
        draw.rectangle((x0 + bx, base - bh, x0 + bx + bw, base), fill=(30, 38, 58))
        for wy in range(3):
            draw.rectangle((x0 + bx + 4, base - bh + 6 + wy * 10,
                            x0 + bx + 9, base - bh + 10 + wy * 10), fill=(250, 220, 130))
    draw.rectangle((x0, base, x1, y1), fill=(24, 30, 48))
    # missile arcs + bursts
    for sx, sy, ex, ey in [(x0 + 40, y0 + 8, x0 + 150, base - 30),
                           (x0 + 250, y0 + 6, x0 + 200, base - 36)]:
        mx, my = (sx + ex) // 2, min(sy, ey) - 14
        draw.line((sx, sy, mx, my), fill=(240, 240, 235), width=2)
        draw.line((mx, my, ex, ey), fill=(240, 240, 235), width=2)
        burst(draw, ex, ey, 13, (250, 170, 60))
        burst(draw, ex, ey, 7, (255, 230, 150))
    flame(draw, x0 + 120, base - 12, 12, (232, 110, 30))
    flame(draw, x0 + 268, base - 10, 10, (232, 110, 30))
    # dam water at bottom
    for i in range(7):
        wx = x0 + 10 + i * 44
        draw.arc((wx, y1 - 13, wx + 30, y1 - 3), 180, 360, fill=(120, 190, 220), width=2)


def scene_mine(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(226, 206, 170))
    draw.ellipse((x1 - 58, y0 + 8, x1 - 26, y0 + 40), fill=(250, 190, 70))
    draw.polygon([(x0, y1 - 18), (x0 + 70, y0 + 26), (x0 + 140, y1 - 18)], fill=(140, 106, 72))
    draw.polygon([(x0 + 100, y1 - 18), (x0 + 190, y0 + 14), (x0 + 280, y1 - 18)], fill=(118, 88, 60))
    draw.polygon([(x0 + 220, y1 - 18), (x0 + 280, y0 + 34), (x1, y1 - 18)], fill=(150, 118, 84))
    draw.rectangle((x0, y1 - 18, x1, y1), fill=(160, 128, 90))
    # camp tents
    for tx in (x0 + 30, x0 + 86, x0 + 142, x0 + 238):
        draw.polygon([(tx, y1 - 18), (tx + 16, y1 - 38), (tx + 32, y1 - 18)], fill=(238, 232, 214))
        draw.polygon([(tx + 12, y1 - 18), (tx + 16, y1 - 30), (tx + 20, y1 - 18)], fill=(120, 100, 70))
    # helicopter
    hx, hy = x0 + 196, y0 + 20
    draw.ellipse((hx - 16, hy - 6, hx + 18, hy + 10), fill=(52, 60, 74))
    draw.polygon([(hx + 14, hy), (hx + 40, hy - 4), (hx + 40, hy + 2)], fill=(52, 60, 74))
    draw.line((hx - 30, hy - 12, hx + 30, hy - 12), fill=(52, 60, 74), width=3)
    draw.line((hx, hy - 12, hx, hy - 6), fill=(52, 60, 74), width=3)
    flame(draw, x0 + 58, y1 - 30, 9, (232, 110, 30))


def scene_forthood(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(196, 220, 238))
    draw.ellipse((x0 + 18, y0 + 8, x0 + 50, y0 + 40), fill=(250, 200, 80))
    base = y1 - 14
    # base buildings
    for bx, bw, bh in [(120, 44, 30), (168, 30, 40), (202, 52, 26), (258, 36, 34)]:
        draw.rectangle((x0 + bx, base - bh, x0 + bx + bw, base), fill=(150, 140, 120))
        draw.polygon([(x0 + bx - 3, base - bh), (x0 + bx + bw // 2, base - bh - 10),
                      (x0 + bx + bw + 3, base - bh)], fill=(110, 96, 76))
    draw.rectangle((x0, base, x1, y1), fill=(120, 150, 100))
    # flag pole + US flag
    fx = x0 + 64
    draw.line((fx, y0 + 10, fx, base), fill=(70, 70, 78), width=3)
    fw, fh = 52, 28
    for i in range(7):
        draw.rectangle((fx + 2, y0 + 12 + i * 4, fx + 2 + fw, y0 + 16 + i * 4),
                       fill=(198, 40, 40) if i % 2 == 0 else WHITE)
    draw.rectangle((fx + 2, y0 + 12, fx + 24, y0 + 26), fill=(30, 50, 120))
    # sign board, clear of the rooftops
    draw.rounded_rectangle((x0 + 196, base - 78, x0 + 292, base - 56), 4, fill=NAVY)
    draw.text((x0 + 244, base - 73), "FORT HOOD", font=font("b", 15), fill=WHITE, anchor="ma")
    draw.line((x0 + 216, base - 56, x0 + 216, base - 30), fill=(70, 70, 78), width=3)
    draw.line((x0 + 272, base - 56, x0 + 272, base - 30), fill=(70, 70, 78), width=3)


# ---------------------------------------------------------------- icons
def icon_jet(draw, b):
    x0, y0, x1, y1 = b
    draw.rectangle((x0 + 4, y1 - 18, x1 - 4, y1 - 12), fill=(28, 110, 140))
    for i in range(3):
        wx = x0 + 8 + i * 20
        draw.arc((wx, y1 - 17, wx + 18, y1 - 9), 180, 360, fill=(140, 205, 225), width=2)
    jx, jy = x0 + 14, y0 + 12
    draw.polygon([(jx, jy + 26), (jx + 34, jy), (jx + 42, jy + 6), (jx + 22, jy + 22),
                  (jx + 26, jy + 34), (jx + 14, jy + 28)], fill=(210, 218, 228),
                 outline=(52, 64, 82), width=2)
    draw.polygon([(jx + 28, jy + 12), (jx + 40, jy + 22), (jx + 24, jy + 20)], fill=(120, 134, 152))
    flame(draw, x0 + 52, y1 - 24, 10, (232, 110, 30))


def icon_vote(draw, b):
    x0, y0, x1, y1 = b
    draw.polygon([(x0 + 14, y0 + 20), (x1 - 14, y0 + 20), (x1 - 20, y1 - 10), (x0 + 20, y1 - 10)],
                 fill=(120, 90, 60))
    draw.ellipse((x0 + 14, y0 + 12, x1 - 14, y0 + 28), fill=(240, 230, 200))
    draw.ellipse((x0 + 14, y0 + 12, x1 - 14, y0 + 28), outline=(120, 90, 60), width=2)
    draw.ellipse(((x0 + x1) // 2 - 6, y0 + 4, (x0 + x1) // 2 + 6, y0 + 16), fill=RED)
    draw.ellipse((x0 + 10, y1 - 13, x0 + 20, y1 - 3), fill=(50, 130, 180))
    draw.ellipse((x1 - 20, y1 - 13, x1 - 10, y1 - 3), fill=(70, 160, 90))


def icon_tent(draw, b):
    x0, y0, x1, y1 = b
    draw.polygon([(x0 + 8, y1 - 22), ((x0 + x1) // 2, y0 + 12), (x1 - 8, y1 - 22)],
                 fill=(210, 180, 130))
    draw.polygon([((x0 + x1) // 2 - 8, y1 - 22), ((x0 + x1) // 2, y0 + 26),
                  ((x0 + x1) // 2 + 8, y1 - 22)], fill=(120, 95, 60))
    for i in range(3):
        wx = x0 + 8 + i * 20
        draw.arc((wx, y1 - 20, wx + 20, y1 - 7), 180, 360, fill=(50, 130, 180), width=3)


def icon_forum(draw, b):
    x0, y0, x1, y1 = b
    base = y1 - 10
    for bx, bw, bh in [(10, 12, 30), (26, 16, 44), (46, 12, 26)]:
        draw.rectangle((x0 + bx, base - bh, x0 + bx + bw, base), fill=(90, 110, 140))
    draw.pieslice((x0 + 24, y0 + 2, x0 + 46, y0 + 24), 180, 360, fill=(70, 140, 170))
    draw.rectangle((x0 + 33, y0 + 12, x0 + 37, base - 44), fill=(70, 140, 170))
    draw.ellipse((x0 + 44, y0 + 8, x0 + 60, y0 + 24), outline=(198, 40, 40), width=3)
    draw.line((x0 + 52, y0 + 16, x0 + 52, y0 + 22), fill=(198, 40, 40), width=2)


def icon_shield(draw, b):
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.polygon([(cx, y0 + 8), (cx + 16, y0 + 14), (cx + 16, cy + 6), (cx, y1 - 8),
                  (cx - 16, cy + 6), (cx - 16, y0 + 14)], fill=(60, 130, 90))
    draw.line((cx - 8, cy, cx - 2, cy + 7), fill=WHITE, width=3)
    draw.line((cx - 2, cy + 7, cx + 9, cy - 6), fill=WHITE, width=3)
    draw.line((x0 + 8, y0 + 10, cx - 14, y0 + 18), fill=RED, width=3)
    burst(draw, cx - 12, y0 + 18, 6, (250, 170, 60))


def icon_ball(draw, b):
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=WHITE, outline=(52, 64, 82), width=2)
    draw.polygon([(cx, cy - 7), (cx + 7, cy - 2), (cx + 4, cy + 6), (cx - 4, cy + 6),
                  (cx - 7, cy - 2)], fill=(52, 64, 82))
    for dx, dy in [(0, -20), (19, -6), (12, 16), (-12, 16), (-19, -6)]:
        draw.line((cx + dx // 3, cy + dy // 3, cx + dx, cy + dy), fill=(52, 64, 82), width=2)
    draw.text((x1 - 26, y0 + 2), "3-0", font=font("b", 14), fill=RED)


# ---------------------------------------------------------------- content
LEADS = [
    ("1 • CONFLICT • UKRAINE", "RUSSIA STRIKES KILL 12 IN UKRAINE",
     "25 cruise missiles shot down, 123 drones launched; ballistic hits on Kyiv and the Kaniv dam. Zaporizhzhia 4 dead Sat pm.",
     "WHY: Air defence stops cruise, not ballistic", "Reuters", (70, 90, 140), (226, 234, 248), scene_ukraine),
    ("2 • CONFLICT • PAKISTAN", "PAKISTAN SIEGE ENDS: 8 HOSTAGES DEAD",
     "Reko Diq mine attack ends Sat night: 1 Australian, 2 South Africans, 5 Pakistanis killed; 7 attackers + 1 soldier dead.",
     "WHY: Insurgency hits flagship mine", "Govt • Al Jazeera", (150, 60, 40), (250, 232, 222), scene_mine),
    ("3 • JUSTICE • USA", "FORT HOOD GUNMAN EXECUTED BY FIRING SQUAD",
     "Nidal Hasan, 56, shot at 1:17 pm CT for the 2009 killing of 13. First US military execution since 1961.",
     "WHY: Death penalty returns after 65 yrs", "AP • Reuters", (40, 90, 160), (222, 234, 250), scene_forthood),
]

MIDS = [
    ("4 • HORMUZ", "F-16 'FRIENDLY FIRE'?",
     "Iran Sat: US jet downed by own side Fri. US: cause unclear. 2 tankers hit off UAE Sat (UKMTO).",
     "CLAIM", AMBER, (190, 90, 20), (252, 238, 220), icon_jet),
    ("5 • GAMBIA", "GAMBIA COUNTS MARBLES",
     "Polls closed 17:00 GMT; 1.14m voters. Barrow seeks 3rd term vs 6 rivals. Result due Sunday.",
     "AP • Al Jazeera", None, (110, 80, 160), (236, 230, 250), icon_vote),
    ("6 • GAZA", "GAZA CAMPS FLOODED",
     "12 camps flooded overnight, 4,000+ hit. WHO: 570 meningitis cases since mid-Oct, 4x last year.",
     "Al Jazeera • WHO", None, (30, 120, 150), (220, 240, 248), icon_tent),
    ("7 • QATAR", "DOHA FORUM OPENS",
     "6,750 delegates, 126 nations. Qatar PM: dialogue 'saves lives'. Guterres: keep Hormuz open.",
     "Al Jazeera", None, (70, 140, 170), (222, 240, 248), icon_forum),
    ("8 • SAUDI ARABIA", "SAUDI DOWNS MISSILE",
     "Coalition Sat dawn: Houthi missile + drone downed en route to Riyadh. Farasan port hit, no injuries.",
     "Reuters", None, (60, 130, 90), (226, 242, 228), icon_shield),
    ("9 • FOOTBALL", "CHELSEA 3-0 LIVERPOOL",
     "Caicedo 17' header; Barcola sent off; Emegha 82', Estevao 87' seal rout at Stamford Bridge.",
     "Reuters", None, (40, 90, 160), (222, 234, 250), icon_ball),
]

BRIEFS = [
    "10 CHINA — Tunnel fire toll 26; 5 detained — CCTV",
    "11 CRYPTO — Bitcoin slides to $40,833 Sat — Reuters",
    "12 F1 — Hadjar first pole, Abu Dhabi — F1",
    "13 VENEZUELA — Machado convoy stoned; unhurt — Reuters",
    "14 GREECE — Tax portal offline 3h, cyberattack — BBC",
    "15 INDIA — SpiceJet halts scheduled flights — PTI",
    "16 UKRAINE — Rolling power cuts all Saturday — Ukrenergo",
    "17 ITALY — Meloni addresses Atreju in Rome — Adnkronos",
    "18 BOLIVIA — Transport strike day 6; talks held — local",
    "19 S AFRICA — 6m waves warning for KZN coast — SAWS",
    "20 FOOTBALL — 7 teams book 2027 World Cup spots — Reuters",
    "21 US SPORT — Georgia 34-17 Texas, SEC crown — AP",
    "22 LEBANON — Beirut protests resume; grenade — Reuters",
    "23 HEALTH — WHO warns on Nauru HIV test rule — WHO",
    "24 JUDO — Keldiyorova gold, Tokyo Slam — IJF",
    "25 SPACE — SpaceX launches NROL-132 spy sat — SN",
    "26 US SPORT — Wake Forest 34-31 Miami, ACC — AP",
    "27 UKRAINE — Drone wounds toddler + baby brother — local",
    "28 DIPLOMACY — Araghchi urges talks at Doha — Al Jazeera",
]

NUMBERS = [
    ("12", "UKRAINE DEATHS"),
    ("8", "HOSTAGES KILLED"),
    ("1961", "LAST US EXECUTION"),
    ("1.14m", "GAMBIA VOTERS"),
    ("12", "GAZA CAMPS FLOODED"),
    ("$40,833", "BITCOIN SAT LOW"),
]

DATE_CHECK = ("US payrolls -6,000 (4 Dec) • Sarov blast 5 dead (3 Dec) • Pretorius 124 (4 Dec) • "
              "TSMC $265bn ceremony (4 Dec) • Chess Game 9 draw (4 Dec) • Billie Holiday pardon (4 Dec) • "
              "Mauritania boat capsize (1 Dec) • WMO El Nino update (3 Dec)")


# ---------------------------------------------------------------- map
def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 10, fill=(214, 232, 242), outline=LINE, width=1)
    draw.text((x0 + 10, y0 + 7), "WHERE IT HAPPENED — STORIES 1-9", font=font("b", 13), fill=NAVY)
    mx, my = x0 + 8, y0 + 28
    mw, mh = (x1 - x0) - 16, (y1 - y0) - 38
    land = (196, 214, 170)
    # rough continent blobs (x, y fractions of map area)
    def poly(pts):
        draw.polygon([(mx + px * mw, my + py * mh) for px, py in pts], fill=land)
    poly([(0.02, 0.18), (0.10, 0.05), (0.24, 0.06), (0.30, 0.16), (0.27, 0.30),
          (0.20, 0.36), (0.13, 0.30), (0.05, 0.28)])                      # N America
    poly([(0.20, 0.44), (0.28, 0.42), (0.31, 0.58), (0.26, 0.80), (0.21, 0.86),
          (0.18, 0.62)])                                                  # S America
    poly([(0.44, 0.10), (0.52, 0.06), (0.57, 0.14), (0.54, 0.24), (0.46, 0.24),
          (0.43, 0.16)])                                                  # Europe
    poly([(0.44, 0.30), (0.56, 0.28), (0.60, 0.44), (0.55, 0.66), (0.49, 0.72),
          (0.45, 0.52)])                                                  # Africa
    poly([(0.57, 0.08), (0.78, 0.04), (0.94, 0.12), (0.92, 0.28), (0.82, 0.34),
          (0.76, 0.50), (0.70, 0.44), (0.64, 0.52), (0.60, 0.36), (0.56, 0.22)])  # Asia
    poly([(0.80, 0.62), (0.92, 0.60), (0.94, 0.74), (0.84, 0.78)])        # Australia
    pins = [(1, 0.545, 0.185), (2, 0.665, 0.30), (3, 0.175, 0.26), (4, 0.635, 0.235),
            (5, 0.435, 0.38), (6, 0.535, 0.245), (7, 0.625, 0.325), (8, 0.555, 0.355),
            (9, 0.465, 0.135)]
    for num, px, py in pins:
        cx, cy = mx + px * mw, my + py * mh
        draw.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=RED, outline=WHITE, width=2)
        draw.text((cx, cy - 6), str(num), font=font("b", 12), fill=WHITE, anchor="ma")


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    M = 12
    # top bar
    d.rectangle((0, 0, W, 34), fill=NAVY)
    d.text((M, 8), "THE WORLD IN ONE DAY", font=font("b", 17), fill=WHITE)
    d.text((W - M, 10), "28 DATED STORIES  •  EVERY ITEM SOURCED", font=font("b", 13),
           fill=GOLD, anchor="ra")
    # header: big date + red date box
    d.text((M, 42), "Saturday 5 December 2026", font=font("s", 45), fill=NAVY)
    bx0, by0, bx1, by1 = 716, 44, W - M, 100
    d.rounded_rectangle((bx0, by0, bx1, by1), 8, outline=RED, width=2)
    draw_wrap(d, (bx0 + 10, by0 + 7),
              "Every story happened or was first reported on Sat 5 Dec 2026",
              font("b", 13), RED, bx1 - bx0 - 20, 16, max_lines=3)
    d.text((M, 106), "Ukraine toll hits 12  •  Pakistan siege ends  •  Fort Hood firing squad  •  "
                     "Gambia counts marbles  •  Chelsea 3-0 Liverpool",
           font=font("b", 15), fill=INK)
    d.rectangle((M, 128, W - M, 131), fill=RED)
    # numbers strip
    ny0, ny1 = 136, 180
    card(d, (M, ny0, W - M, ny1))
    cw = (W - 2 * M) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + cw * i + cw / 2
        d.text((cx, ny0 + 6), num, font=font("b", 26), fill=NAVY, anchor="ma")
        d.text((cx, ny0 + 36), label, font=font("b", 10), fill=MUTED, anchor="ma")
        if i:
            d.line((M + cw * i, ny0 + 8, M + cw * i, ny1 - 8), fill=LINE, width=1)
    # leads
    ly0, lh, lw, gap = 186, 300, 328, 8
    for i, (tag, title, body, why, source, accent, tint, scene) in enumerate(LEADS):
        x0 = M + i * (lw + gap)
        x1, y1 = x0 + lw, ly0 + lh
        card(d, (x0, ly0, x1, y1))
        scene(d, (x0 + 8, ly0 + 8, x1 - 8, ly0 + 96))
        d.text((x0 + 12, ly0 + 102), tag, font=font("b", 13), fill=accent)
        chip_right(d, x1 - 10, ly0 + 100, "CONFIRMED", GREEN)
        draw_wrap(d, (x0 + 12, ly0 + 122), title, font("b", 27), NAVY, lw - 24, 30, max_lines=3)
        draw_wrap(d, (x0 + 12, ly0 + 214), body, font("r", 14), INK, lw - 24, 17, max_lines=3)
        d.rounded_rectangle((x0 + 8, y1 - 34, x1 - 8, y1 - 8), 6, fill=tint)
        d.text((x0 + 14, y1 - 28), why, font=font("b", 12), fill=INK)
        d.text((x1 - 14, y1 - 28), source, font=font("r", 11), fill=MUTED, anchor="ra")
    # mids 3x2
    my0, mh = 492, 141
    for i, (tag, title, body, src, chip_fill, accent, tint, icon) in enumerate(MIDS):
        col, row = i % 3, i // 3
        x0 = M + col * (lw + gap)
        y0 = my0 + row * (mh + 6)
        x1, y1 = x0 + lw, y0 + mh
        card(d, (x0, y0, x1, y1))
        d.rounded_rectangle((x0 + 10, y0 + 10, x0 + 78, y0 + 78), 8, fill=tint)
        icon(d, (x0 + 10, y0 + 10, x0 + 78, y0 + 78))
        d.text((x0 + 88, y0 + 10), tag, font=font("b", 13), fill=accent)
        if chip_fill:
            chip_right(d, x1 - 10, y0 + 8, src, chip_fill)
        else:
            d.text((x1 - 10, y0 + 12), src, font=font("r", 11), fill=MUTED, anchor="ra")
        draw_wrap(d, (x0 + 88, y0 + 28), title, font("b", 26), NAVY, lw - 100, 28, max_lines=2)
        draw_wrap(d, (x0 + 12, y0 + 88), body, font("r", 13), INK, lw - 24, 16, max_lines=3)
    # bottom: map + briefs
    by0, bh = 786, 168
    draw_map(d, (M, by0, M + 336, by0 + bh))
    px0, px1 = M + 344, W - M
    d.rounded_rectangle((px0 + 3, by0 + 4, px1 + 3, by0 + bh + 4), 10, fill=(232, 222, 200))
    d.rounded_rectangle((px0, by0, px1, by0 + bh), 10, fill=NAVY)
    d.text((px0 + 12, by0 + 8), "ALSO ON SATURDAY 5 DECEMBER — 19 MORE STORIES",
           font=font("b", 15), fill=GOLD)
    colw = (px1 - px0 - 24) / 2
    for i, brief in enumerate(BRIEFS):
        col = 0 if i < 10 else 1
        row = i if i < 10 else i - 10
        tx = px0 + 12 + col * (colw + 8)
        ty = by0 + 32 + row * 13.4
        fnt = font("r", 12)
        text = brief
        while text_w(d, text, fnt) > colw and len(text) > 10:
            text = text[:-2]
        d.text((tx, ty), text, font=fnt, fill=WHITE)
    # date check strip
    dy0 = by0 + bh + 6
    d.rounded_rectangle((M, dy0, W - M, dy0 + 34), 6, fill=(252, 232, 224), outline=(240, 200, 185), width=1)
    label = "DATE CHECK — NOT 5 DEC, SO LEFT OUT:  "
    d.text((M + 10, dy0 + 6), label, font=font("b", 12), fill=RED)
    lw2 = text_w(d, label, font("b", 12))
    draw_wrap(d, (M + 10 + lw2, dy0 + 6), DATE_CHECK, font("r", 12), INK,
              W - 2 * M - 20 - lw2, 14, max_lines=2)
    # footer
    fy = dy0 + 38
    d.rectangle((0, fy, W, H), fill=NAVY)
    d.text((M, fy + 6), "All 28 stories happened or were first reported Sat 5 Dec 2026 (any time zone)",
           font=font("b", 13), fill=WHITE)
    d.text((W - M, fy + 6), "CONFIRMED 2+ outlets  •  CLAIM unverified", font=font("b", 12),
           fill=GOLD, anchor="ra")
    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, optimize=True)
    size = out.stat().st_size
    if size > 1024 * 1024:
        img.quantize(colors=256, method=Image.MEDIANCUT).save(out, optimize=True)
        size = out.stat().st_size
    print(f"wrote {out} ({size} bytes, {img.size[0]}x{img.size[1]})")
    return out


if __name__ == "__main__":
    build()
