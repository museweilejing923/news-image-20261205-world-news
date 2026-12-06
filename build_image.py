#!/usr/bin/env python3
"""Build entry.png: Saturday 5 December 2026 world news in one image (v3).

Hybrid layout: v1's clean front page (navy masthead band, huge date,
one hero story, 3x3 panels, 4 Plus briefs) carrying v2's verified
5 December 2026 content with corrected numbers (Ukraine 12 dead,
Pakistan 8 hostages dead, Bitcoin $40,833). 14 dated stories plus a
number strip and a DATE CHECK line naming big stories left out
because they belong to other dates. Local build script only (Pillow);
the sandbox runs main.py, which copies entry.png to /output.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (255, 248, 235)
NAVY = (20, 33, 61)
NAVY2 = (30, 48, 84)
INK = (38, 42, 54)
MUTED = (92, 98, 112)
RED = (198, 40, 40)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
LINE = (222, 214, 196)
GOLD = (250, 200, 90)
GREEN = (28, 128, 68)
AMBER = (196, 128, 18)
SKY = (52, 66, 96)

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


def font(kind, size):
    path = {"b": BOLD, "r": REG}[kind]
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


def chip(draw, xy, text, fill, fg=WHITE, size=12, h=22):
    x, y = xy
    fnt = font("b", size)
    w = text_w(draw, text, fnt) + 16
    draw.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=fill)
    draw.text((x + 8, y + (h - size) // 2 - 1), text, font=fnt, fill=fg)
    return x + w


def flame(draw, cx, cy, s, color):
    pts = [(cx, cy - s), (cx + s * 0.55, cy + s * 0.2), (cx + s * 0.3, cy + s),
           (cx - s * 0.3, cy + s), (cx - s * 0.55, cy + s * 0.2)]
    draw.polygon(pts, fill=color)


def burst(draw, cx, cy, r, color):
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)


# ------------------------------------------------------------------- hero
def scene_ukraine(draw, box):
    """Night strikes on a city skyline: bursts, missile streaks, lit windows."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY)
    # searchlight beams
    draw.polygon([(x0 + 40, y1 - 30), (x0 + 190, y0 + 12), (x0 + 250, y0 + 12)], fill=(86, 104, 140))
    draw.polygon([(x1 - 60, y1 - 30), (x1 - 200, y0 + 20), (x1 - 150, y0 + 14)], fill=(86, 104, 140))
    # missile streaks ending at the bursts
    for (sx, sy, ex, ey) in [(x0 + 26, y0 + 22, x0 + 205, y0 + 74),
                              (x1 - 36, y0 + 16, x1 - 215, y0 + 68),
                              (x0 + 110, y0 + 8, x0 + 300, y0 + 62),
                              (x1 - 130, y0 + 10, x1 - 300, y0 + 58)]:
        draw.line((sx, sy, ex, ey), fill=(240, 244, 255), width=4)
        draw.ellipse((ex - 5, ey - 5, ex + 5, ey + 5), fill=GOLD)
    # drone silhouettes
    for (dx, dy) in [(x0 + 150, y0 + 30), (x0 + 380, y0 + 22), (x1 - 90, y0 + 36)]:
        draw.line((dx - 7, dy, dx + 7, dy), fill=(20, 26, 44), width=3)
        draw.line((dx, dy - 4, dx, dy + 4), fill=(20, 26, 44), width=3)
    # skyline
    base = y1 - 34
    buildings = [(0, 96, 58), (62, 128, 44), (110, 84, 66), (180, 142, 40),
                 (224, 104, 60), (288, 132, 46), (338, 88, 64), (406, 120, 48),
                 (458, 96, 58), (520, 126, 44)]
    for (bx, bh, bw) in buildings:
        if x0 + bx + bw > x1:
            break
        draw.rectangle((x0 + bx, base - bh, x0 + bx + bw, base), fill=(24, 32, 54))
        for wy in range(base - bh + 8, base - 8, 14):
            for wx in range(x0 + bx + 6, x0 + bx + bw - 6, 12):
                if (wx * 7 + wy * 13) % 5 in (0, 1):
                    draw.rectangle((wx, wy, wx + 5, wy + 7), fill=(255, 214, 120))
    # explosion bursts above the rooftops, with smoke puffs
    for (bx, by, br) in [(x0 + 205, y0 + 74, 30), (x1 - 215, y0 + 68, 25), (x0 + 300, y0 + 62, 18)]:
        draw.ellipse((bx - br, by - br - 6, bx + br, by + 4), fill=(88, 96, 118))
        burst(draw, bx, by, br, (255, 150, 40))
        burst(draw, bx, by, int(br * 0.55), (255, 214, 90))
    # river strip (Kaniv dam) along the bottom
    draw.rectangle((x0, base, x1, y1), fill=(26, 60, 92))
    for rx in range(x0 + 14, x1 - 20, 46):
        draw.line((rx, base + 10, rx + 26, base + 10), fill=(120, 180, 220), width=2)
        draw.line((rx + 8, base + 20, rx + 30, base + 20), fill=(120, 180, 220), width=2)
    # caption bar
    draw.rectangle((x0, y1 - 26, x1, y1), fill=NAVY)
    draw.text((x0 + 10, y1 - 21), "KYIV  •  KANIV DAM  •  ZAPORIZHZHIA", font=font("b", 13), fill=WHITE)


# ------------------------------------------------------------------- icons
def icon_tile(draw, box, tint):
    draw.rounded_rectangle(box, 8, fill=tint)


def icon_flag(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (232, 238, 250))
    fx0, fy0 = x0 + 8, y0 + 10
    fw, fh = x1 - x0 - 16, 24
    for i in range(6):
        col = RED if i % 2 == 0 else WHITE
        draw.rectangle((fx0, fy0 + i * 4, fx0 + fw, fy0 + i * 4 + 4), fill=col)
    draw.rectangle((fx0, fy0, fx0 + 16, fy0 + 12), fill=NAVY2)
    draw.rectangle((fx0 + 2, fy0 + 2, fx0 + 5, fy0 + 5), fill=WHITE)
    draw.rectangle((fx0 + 8, fy0 + 2, fx0 + 11, fy0 + 5), fill=WHITE)
    draw.rectangle((fx0 + 5, fy0 + 6, fx0 + 8, fy0 + 9), fill=WHITE)
    draw.line((fx0, fy0, fx0, y1 - 8), fill=(90, 90, 90), width=2)


def icon_mine(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (250, 240, 220))
    draw.polygon([(x0 + 6, y1 - 10), (x0 + 22, y0 + 16), (x0 + 34, y1 - 10)], fill=(150, 110, 70))
    draw.polygon([(x0 + 26, y1 - 10), (x0 + 40, y0 + 22), (x1 - 6, y1 - 10)], fill=(120, 88, 56))
    draw.line((x0 + 14, y0 + 12, x0 + 30, y0 + 28), fill=(80, 80, 80), width=3)
    draw.arc((x0 + 10, y0 + 6, x0 + 30, y0 + 20), 200, 340, fill=(80, 80, 80), width=3)


def icon_jet(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (232, 238, 250))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.polygon([(cx - 20, cy + 8), (cx + 4, cy - 12), (cx + 20, cy - 14),
                  (cx + 10, cy + 2), (cx + 20, cy + 12), (cx + 2, cy + 8)], fill=(90, 110, 150))
    draw.ellipse((cx - 22, cy + 10, cx - 12, cy + 18), fill=(180, 190, 205))
    draw.ellipse((cx - 28, cy + 16, cx - 16, cy + 24), fill=(200, 208, 220))


def icon_drum(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (238, 248, 238))
    cx = (x0 + x1) // 2
    draw.ellipse((cx - 6, y0 + 7, cx + 6, y0 + 19), fill=RED)
    draw.rectangle((cx - 14, y0 + 20, cx + 14, y0 + 26), fill=(120, 84, 50))
    draw.polygon([(cx - 14, y0 + 26), (cx + 14, y0 + 26), (cx + 10, y1 - 8), (cx - 10, y1 - 8)], fill=(150, 106, 62))
    draw.ellipse((cx - 10, y1 - 12, cx + 10, y1 - 6), fill=(120, 84, 50))


def icon_tent(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (232, 244, 250))
    cx = (x0 + x1) // 2
    draw.polygon([(x0 + 8, y1 - 16), (cx, y0 + 12), (x1 - 8, y1 - 16)], fill=(200, 170, 110))
    draw.polygon([(cx - 7, y1 - 16), (cx, y0 + 26), (cx + 7, y1 - 16)], fill=(120, 96, 60))
    for wy in (y1 - 11, y1 - 5):
        for wx in range(x0 + 8, x1 - 14, 12):
            draw.arc((wx, wy - 4, wx + 12, wy + 4), 0, 180, fill=(70, 140, 200), width=2)


def icon_skyline(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (240, 238, 250))
    for (bx, bh, bw) in [(8, 22, 10), (20, 32, 12), (34, 26, 10)]:
        draw.rectangle((x0 + bx, y1 - 10 - bh, x0 + bx + bw, y1 - 10), fill=(96, 110, 150))
    burst(draw, x0 + 38, y0 + 14, 7, RED)


def icon_shield(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (232, 248, 238))
    cx = (x0 + x1) // 2
    draw.polygon([(cx, y0 + 8), (x1 - 10, y0 + 14), (x1 - 12, y0 + 28),
                  (cx, y1 - 8), (x0 + 12, y0 + 28), (x0 + 10, y0 + 14)], fill=GREEN)
    draw.line((cx - 8, (y0 + y1) // 2, cx - 2, (y0 + y1) // 2 + 6), fill=WHITE, width=3)
    draw.line((cx - 2, (y0 + y1) // 2 + 6, cx + 9, (y0 + y1) // 2 - 6), fill=WHITE, width=3)


def icon_ball(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (238, 248, 238))
    cx, cy = (x0 + x1) // 2 - 4, (y0 + y1) // 2 + 2
    draw.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=WHITE, outline=(60, 60, 60), width=2)
    draw.polygon([(cx, cy - 6), (cx + 6, cy - 1), (cx + 4, cy + 6), (cx - 4, cy + 6), (cx - 6, cy - 1)], fill=(40, 40, 40))
    fnt = font("b", 13)
    draw.text((x1 - 24, y0 + 6), "3-0", font=fnt, fill=RED)


def icon_tunnel(draw, box):
    x0, y0, x1, y1 = box
    icon_tile(draw, box, (250, 238, 228))
    draw.pieslice((x0 + 8, y0 + 10, x1 - 8, y1 + 14), 180, 360, fill=(70, 70, 80))
    draw.rectangle((x0 + 8, (y0 + y1) // 2, x1 - 8, y1 - 8), fill=(70, 70, 80))
    flame(draw, (x0 + x1) // 2, (y0 + y1) // 2 + 8, 11, (255, 140, 30))
    flame(draw, (x0 + x1) // 2, (y0 + y1) // 2 + 10, 6, GOLD)


# ------------------------------------------------------------------- panels
PANELS = [
    ("JUSTICE • USA", RED, icon_flag, "FORT HOOD GUNMAN EXECUTED",
     "Nidal Hasan, 56, shot Sat 1:17pm CT for the 2009 killing of 13. First US military execution since 1961.",
     "AP • Reuters", None),
    ("CONFLICT • PAKISTAN", RED, icon_mine, "MINE SIEGE ENDS: 8 DEAD",
     "Reko Diq attack ends Sat night: 1 Australian, 2 South Africans, 5 Pakistanis killed; 7 attackers + 1 soldier dead.",
     "Govt • Al Jazeera", None),
    ("HORMUZ • IRAN CLAIM", AMBER, icon_jet, "F-16 'FRIENDLY FIRE'?",
     "Iran Sat: US jet downed by own side Fri. US: cause unclear. 2 tankers hit off UAE Sat (UKMTO).",
     "Haaretz • Al Jazeera", "CLAIM"),
    ("POLITICS • GAMBIA", GREEN, icon_drum, "GAMBIA COUNTS MARBLES",
     "Polls closed 17:00 GMT; 1.14m voters. Barrow seeks 3rd term vs 6 rivals. Result due Sunday.",
     "AP • Al Jazeera", None),
    ("HEALTH • GAZA", (30, 110, 160), icon_tent, "GAZA CAMPS FLOODED",
     "12 displacement camps flooded overnight, 4,000+ hit. WHO: 570 meningitis cases since mid-Oct, 4x last year.",
     "Al Jazeera • WHO", None),
    ("DIPLOMACY • QATAR", (110, 80, 160), icon_skyline, "DOHA FORUM OPENS",
     "6,750 delegates, 126 nations. Qatar PM: dialogue 'saves lives'. Guterres: keep Hormuz open.",
     "Al Jazeera", None),
    ("CONFLICT • SAUDI ARABIA", RED, icon_shield, "SAUDI DOWNS MISSILE",
     "Coalition Sat dawn: Houthi missile + drone downed en route to Riyadh. Farasan port hit, no injuries.",
     "Reuters", None),
    ("FOOTBALL", GREEN, icon_ball, "CHELSEA 3-0 LIVERPOOL",
     "Caicedo 17' header; Barcola sent off; Emegha 82', Estevao 87' seal rout at Stamford Bridge.",
     "Reuters", None),
    ("DISASTER • CHINA", AMBER, icon_tunnel, "TUNNEL FIRE KILLS 26",
     "Truck blaze Fri night in Fujian's Jikeng Tunnel: 26 dead, 5 detained. CCTV reported Sat.",
     "CCTV", None),
]

NUMBERS = [
    ("12", "UKRAINE DEATHS", RED),
    ("8", "HOSTAGES KILLED", RED),
    ("1961", "LAST US EXECUTION", NAVY),
    ("1.14m", "GAMBIA VOTERS", NAVY),
    ("12", "GAZA CAMPS FLOODED", NAVY),
    ("$40,833", "BITCOIN SAT LOW", NAVY),
]

BRIEFS = [
    ("CRYPTO", "BITCOIN $40,833", "Sat low, lowest since Jan 2024 (Reuters)."),
    ("F1 • ABU DHABI", "HADJAR TAKES POLE", "1:23.956; Antonelli +0.117. First F1 pole."),
    ("SPACE", "SPACEX SPY LAUNCH", "NROL-132 Sat 21:00Z, Vandenberg; booster back."),
    ("US SPORT", "GEORGIA 34-17 TEXAS", "SEC three-peat in the final SEC title game."),
]

DATE_CHECK = ("DATE CHECK — NOT 5 DEC, SO LEFT OUT: US payrolls -6,000 (4 Dec) • Sarov blast 5 dead (3 Dec) • "
              "Pretorius 124 (4 Dec) • TSMC $265bn ceremony (4 Dec) • Billie Holiday pardon (4 Dec) • WMO El Nino update (3 Dec)")


def draw_panel(draw, box, panel):
    kicker, kcolor, icon_fn, title, body, source, badge = panel
    x0, y0, x1, y1 = box
    card(draw, box)
    icon_fn(draw, (x0 + 10, y0 + 10, x0 + 62, y0 + 62))
    tx = x0 + 72
    draw.text((tx, y0 + 10), kicker, font=font("b", 11.5), fill=kcolor)
    if badge:
        bw = text_w(draw, badge, font("b", 11)) + 16
        chip(draw, (x1 - 10 - bw, y0 + 8), badge, AMBER, size=11, h=20)
    if not badge:
        sw = text_w(draw, source, font("r", 10.5))
        draw.text((x1 - 10 - sw, y0 + 11), source, font=font("r", 10.5), fill=MUTED)
    draw_wrap(draw, (tx, y0 + 26), title, font("b", 26), NAVY, x1 - tx - 10, 28, max_lines=2)
    draw_wrap(draw, (x0 + 10, y0 + 84), body, font("r", 16), INK, x1 - x0 - 20, 18, max_lines=3)
    if badge:
        sw = text_w(draw, source, font("r", 10.5))
        draw.text((x1 - 10 - sw, y1 - 16), source, font=font("r", 10.5), fill=MUTED)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # navy masthead band
    d.rectangle((0, 0, W, 40), fill=NAVY)
    d.text((16, 11), "THE WORLD IN ONE DAY", font=font("b", 17), fill=WHITE)
    right = "14 DATED STORIES  •  EVERY ITEM SOURCED"
    rw = text_w(d, right, font("b", 13))
    d.text((W - 16 - rw, 13), right, font=font("b", 13), fill=GOLD)

    # huge date
    date_txt = "SATURDAY, 5 DECEMBER 2026"
    dfnt = font("b", 68)
    dw = text_w(d, date_txt, dfnt)
    d.text(((W - dw) / 2, 48), date_txt, font=dfnt, fill=NAVY)
    sub = "THE WORLD IN ONE PAGE  •  EVERY STORY REPORTED SAT 5 DEC 2026"
    sfnt = font("b", 15)
    sw = text_w(d, sub, sfnt)
    d.text(((W - sw) / 2, 124), sub, font=sfnt, fill=RED)
    d.rectangle((16, 146, W - 16, 149), fill=RED)

    # number strip
    card(d, (16, 156, W - 16, 210))
    cell_w = (W - 32) / 6
    for i, (num, label, color) in enumerate(NUMBERS):
        cx = 16 + cell_w * i + cell_w / 2
        nfnt = font("b", 30)
        nw = text_w(d, num, nfnt)
        d.text((cx - nw / 2, 162), num, font=nfnt, fill=color)
        lfnt = font("b", 10)
        lw = text_w(d, label, lfnt)
        d.text((cx - lw / 2, 196), label, font=lfnt, fill=MUTED)
        if i:
            d.line((16 + cell_w * i, 164, 16 + cell_w * i, 202), fill=LINE, width=1)

    # hero
    hero = (16, 218, W - 16, 434)
    card(d, hero)
    scene_ukraine(d, (24, 226, 588, 426))
    hx = 604
    d.text((hx, 228), "TOP STORY • CONFLICT • UKRAINE", font=font("b", 13.5), fill=RED)
    draw_wrap(d, (hx, 248), "RUSSIA STRIKES KILL 12 IN UKRAINE", font("b", 38), NAVY, W - 16 - hx - 8, 40, max_lines=3)
    draw_wrap(d, (hx, 330), "25 cruise missiles shot down, 123 drones launched; ballistic hits on Kyiv and the "
                            "Kaniv dam. Zaporizhzhia 4 dead Sat pm.", font("r", 17.5), INK, W - 16 - hx - 8, 21, max_lines=4)
    cx = chip(d, (hx, 396), "12 DEAD", RED, size=12.5, h=23)
    chip(d, (cx + 8, 396), "123 DRONES", NAVY, size=12.5, h=23)
    hsrc = "Reuters"
    hsw = text_w(d, hsrc, font("r", 10.5))
    d.text((W - 26 - hsw, 404), hsrc, font=font("r", 10.5), fill=MUTED)

    # 3x3 panels
    px0, py0 = 16, 442
    pw = (W - 32 - 12) / 3
    ph = 140
    for i, panel in enumerate(PANELS):
        col, row = i % 3, i // 3
        x = int(px0 + col * (pw + 6))
        y = int(py0 + row * (ph + 6))
        draw_panel(d, (x, y, x + int(pw), y + ph), panel)

    # Plus briefs
    by = py0 + 3 * ph + 2 * 6 + 6
    card(d, (16, by, W - 16, by + 74))
    bw = (W - 32) / 4
    for i, (kicker, title, body) in enumerate(BRIEFS):
        x = 16 + i * bw + 10
        d.text((x, by + 7), kicker, font=font("b", 10.5), fill=RED)
        d.text((x, by + 20), title, font=font("b", 18.5), fill=NAVY)
        draw_wrap(d, (x, by + 42), body, font("r", 13.5), INK, bw - 18, 15.5, max_lines=2)
        if i:
            d.line((16 + i * bw, by + 8, 16 + i * bw, by + 66), fill=LINE, width=1)

    # date check strip
    dy = by + 80
    d.rounded_rectangle((16, dy, W - 16, dy + 28), 6, fill=(253, 240, 230), outline=(230, 200, 170), width=1)
    draw_wrap(d, (24, dy + 4), DATE_CHECK, font("r", 12.5), (120, 70, 30), W - 48, 15, max_lines=2)

    # footer
    d.rectangle((0, H - 32, W, H), fill=NAVY)
    d.text((16, H - 24), "Reported Sat 5 Dec 2026 • Sources: Reuters, AP, Al Jazeera, CCTV, WHO, UKMTO",
           font=font("r", 13), fill=WHITE)
    ed = "SATURDAY EDITION"
    ew = text_w(d, ed, font("b", 13))
    d.text((W - 16 - ew, H - 24), ed, font=font("b", 13), fill=GOLD)

    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
