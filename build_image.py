#!/usr/bin/env python3
"""Build entry.png: Saturday 5 December 2026 world news in one image.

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


def draw_wrap(draw, xy, text, fnt, fill, max_w, leading):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def card(draw, box, fill=CARD, outline=LINE, radius=10):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle((x0 + 3, y0 + 4, x1 + 3, y1 + 4), radius, fill=(232, 222, 200))
    draw.rounded_rectangle(box, radius, fill=fill, outline=outline, width=1)


def chip(draw, xy, text, fill, fg=WHITE):
    x, y = xy
    fnt = font("b", 15)
    w = text_w(draw, text, fnt) + 18
    draw.rounded_rectangle((x, y, x + w, y + 26), 13, fill=fill)
    draw.text((x + 9, y + 4), text, font=fnt, fill=fg)
    return x + w + 8


def flame(draw, cx, cy, s, color):
    pts = [(cx, cy - s), (cx + s * 0.55, cy + s * 0.2), (cx + s * 0.3, cy + s),
            (cx - s * 0.3, cy + s), (cx - s * 0.55, cy + s * 0.2)]
    draw.polygon(pts, fill=color)


def draw_main_scene(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # sky bands
    for i, c in enumerate([(168, 205, 232), (190, 219, 238), (226, 233, 224), (250, 226, 183)]):
        draw.rectangle((x0, y0 + i * 34, x1, y0 + (i + 1) * 34 + 2), fill=c)
    # sun and far coast (Iran side)
    draw.ellipse((x1 - 92, y0 + 14, x1 - 44, y0 + 62), fill=(250, 190, 70))
    draw.polygon([(x0, y0 + 96), (x0 + 130, y0 + 58), (x0 + 250, y0 + 92),
                  (x0 + 380, y0 + 66), (x1, y0 + 98), (x1, y0 + 118), (x0, y0 + 118)],
                 fill=(88, 102, 124))
    # sea
    sea_y = y0 + 150
    draw.rectangle((x0, sea_y, x1, y1), fill=(28, 110, 140))
    for i in range(9):
        wx = x0 + 18 + i * 62
        draw.arc((wx, sea_y + 66 + (i % 3) * 16, wx + 44, sea_y + 84 + (i % 3) * 16),
                 180, 360, fill=(140, 205, 225), width=3)
    # tanker with fire, raised so the hull clears the caption strip
    tx, ty = x0 + 52, sea_y + 8
    draw.polygon([(tx, ty + 44), (tx + 26, ty + 66), (tx + 300, ty + 66), (tx + 332, ty + 44),
                  (tx + 332, ty + 30), (tx, ty + 30)], fill=(52, 44, 48))
    draw.rectangle((tx + 18, ty + 18, tx + 316, ty + 32), fill=(150, 52, 44))
    draw.rectangle((tx + 262, ty - 24, tx + 306, ty + 20), fill=(240, 240, 235))
    draw.rectangle((tx + 270, ty - 24, tx + 298, ty - 10), fill=(70, 90, 120))
    draw.rectangle((tx + 282, ty - 40, tx + 296, ty - 24), fill=(52, 44, 48))
    for fx, fs in [(tx + 70, 30), (tx + 120, 40), (tx + 175, 34), (tx + 225, 26)]:
        flame(draw, fx, ty + 6, fs, (232, 110, 30))
        flame(draw, fx, ty + 14, fs * 0.55, (250, 190, 60))
    for sx, sy, sr in [(tx + 126, ty - 40, 11), (tx + 152, ty - 54, 13), (tx + 184, ty - 66, 15)]:
        draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(168, 170, 176))
    # falling F-16 with a bright contrail, high in the sky for contrast
    jx, jy = x0 + 352, y0 + 26
    for i in range(6):
        cxp, cyp = jx + 58 + i * 20, jy + 2 - i * 3
        draw.ellipse((cxp, cyp, cxp + 16, cyp + 9), fill=(252, 252, 250))
    draw.polygon([(jx + 4, jy + 38), (jx + 64, jy + 4), (jx + 76, jy + 14), (jx + 40, jy + 34),
                  (jx + 48, jy + 52), (jx + 28, jy + 44)], fill=(210, 218, 228),
                 outline=(52, 64, 82), width=2)
    draw.polygon([(jx + 54, jy + 22), (jx + 72, jy + 38), (jx + 48, jy + 34)], fill=(120, 134, 152),
                 outline=(52, 64, 82), width=2)
    draw.polygon([(jx + 22, jy + 26), (jx + 34, jy + 16), (jx + 32, jy + 28)], fill=(70, 130, 180))
    # parachute over open water, clear of the tanker, rescue boat below
    px, py = x0 + 462, sea_y + 16
    draw.pieslice((px - 36, py - 28, px + 36, py + 24), 180, 360, fill=(240, 130, 40))
    draw.pieslice((px - 36, py - 28, px + 36, py + 24), 180, 360, outline=(180, 90, 20), width=2)
    for dx in (-30, -10, 10, 30):
        draw.line((px + dx, py - 8, px, py + 26), fill=(40, 44, 56), width=2)
    draw.ellipse((px - 6, py + 24, px + 6, py + 36), fill=(40, 44, 56))
    draw.line((px, py + 36, px - 6, py + 52), fill=(40, 44, 56), width=4)
    draw.line((px, py + 36, px + 7, py + 52), fill=(40, 44, 56), width=4)
    bx, by = x0 + 414, sea_y + 56
    draw.polygon([(bx, by + 16), (bx + 12, by + 28), (bx + 78, by + 28), (bx + 92, by + 16)],
                 fill=(245, 245, 240))
    draw.rectangle((bx + 34, by, bx + 62, by + 16), fill=(240, 130, 40))
    # caption strip
    draw.rectangle((x0, y1 - 30, x1, y1), fill=NAVY)
    draw.text((x0 + 12, y1 - 24), "STRAIT OF HORMUZ  •  GULF OF OMAN",
              font=font("b", 16), fill=WHITE)
    draw.text((x1 - 128, y1 - 24), "PILOT RESCUED", font=font("b", 16), fill=(250, 200, 90))


def icon_mine(draw, b):
    x0, y0, x1, y1 = b
    draw.polygon([(x0 + 6, y1 - 12), (x0 + 30, y0 + 22), (x0 + 46, y1 - 12)], fill=(120, 92, 64))
    draw.polygon([(x0 + 34, y1 - 12), (x0 + 54, y0 + 30), (x1 - 6, y1 - 12)], fill=(150, 118, 84))
    draw.line((x0 + 22, y0 + 16, x0 + 44, y0 + 34), fill=(70, 60, 50), width=4)
    draw.arc((x0 + 16, y0 + 6, x0 + 50, y0 + 30), 300, 80, fill=(70, 60, 50), width=4)
    draw.ellipse((x0 + 52, y0 + 10, x0 + 64, y0 + 22), fill=(250, 200, 70))


def icon_tunnel(draw, b):
    x0, y0, x1, y1 = b
    draw.pieslice((x0 + 8, y0 + 14, x1 - 8, y1 + 30), 180, 360, fill=(90, 90, 98))
    draw.pieslice((x0 + 20, y0 + 26, x1 - 20, y1 + 30), 180, 360, fill=(40, 40, 46))
    flame(draw, (x0 + x1) // 2, y1 - 30, 20, (232, 110, 30))
    flame(draw, (x0 + x1) // 2, y1 - 24, 11, (250, 190, 60))


def icon_city(draw, b):
    x0, y0, x1, y1 = b
    for i, (bx, bh) in enumerate([(8, 34), (26, 48), (44, 30)]):
        draw.rectangle((x0 + bx, y1 - 10 - bh, x0 + bx + 15, y1 - 10), fill=(90, 110, 140))
        for wy in range(3):
            draw.rectangle((x0 + bx + 3, y1 - 18 - wy * 10, x0 + bx + 7, y1 - 14 - wy * 10),
                           fill=(250, 220, 130))
    draw.polygon([(x0 + 62, y0 + 8), (x0 + 52, y0 + 26), (x0 + 58, y0 + 28), (x0 + 50, y0 + 40),
                  (x0 + 66, y0 + 22)], fill=(198, 40, 40))
    flame(draw, x0 + 58, y1 - 26, 12, (232, 110, 30))


def icon_island(draw, b):
    x0, y0, x1, y1 = b
    draw.polygon([(x0 + 8, y1 - 22), (x0 + 24, y0 + 26), (x0 + 44, y0 + 18), (x0 + 62, y0 + 30),
                  (x1 - 8, y1 - 22)], fill=(90, 140, 90))
    draw.rectangle((x0 + 8, y1 - 22, x1 - 8, y1 - 12), fill=(60, 130, 160))
    for cx in (24, 38, 52):
        draw.ellipse((x0 + cx - 4, y0 + 38, x0 + cx + 4, y0 + 46), fill=(40, 44, 56))
        draw.line((x0 + cx, y0 + 46, x0 + cx, y0 + 56), fill=(40, 44, 56), width=3)


def icon_chart(draw, b):
    x0, y0, x1, y1 = b
    for i, bh in enumerate([30, 38, 24, 14]):
        draw.rectangle((x0 + 12 + i * 15, y1 - 12 - bh, x0 + 23 + i * 15, y1 - 12),
                       fill=(70, 120, 180) if i < 2 else (198, 80, 60))
    draw.line((x0 + 10, y0 + 16, x1 - 14, y0 + 38), fill=RED, width=4)
    draw.polygon([(x1 - 14, y0 + 38), (x1 - 26, y0 + 36), (x1 - 18, y0 + 26)], fill=RED)


def icon_coin(draw, b):
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) // 2 - 4, (y0 + y1) // 2
    draw.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=(240, 150, 40))
    draw.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), outline=(255, 220, 150), width=2)
    draw.text((cx - 8, cy - 15), "B", font=font("b", 30), fill=WHITE)
    draw.line((cx + 16, cy - 20, cx + 30, cy - 4), fill=RED, width=4)
    draw.polygon([(cx + 30, cy - 4), (cx + 20, cy - 6), (cx + 28, cy - 14)], fill=RED)


def icon_tent(draw, b):
    x0, y0, x1, y1 = b
    draw.polygon([(x0 + 10, y1 - 24), ((x0 + x1) // 2, y0 + 14), (x1 - 10, y1 - 24)],
                 fill=(210, 180, 130))
    draw.polygon([((x0 + x1) // 2 - 9, y1 - 24), ((x0 + x1) // 2, y0 + 30),
                  ((x0 + x1) // 2 + 9, y1 - 24)], fill=(120, 95, 60))
    for i in range(3):
        wx = x0 + 10 + i * 22
        draw.arc((wx, y1 - 22, wx + 22, y1 - 8), 180, 360, fill=(50, 130, 180), width=3)


def icon_heat(draw, b):
    x0, y0, x1, y1 = b
    draw.ellipse((x0 + 8, y0 + 8, x0 + 34, y0 + 34), fill=(250, 170, 50))
    for a in range(8):
        import math
        cx, cy = x0 + 21, y0 + 21
        dx, dy = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
        draw.line((cx + dx * 16, cy + dy * 16, cx + dx * 21, cy + dy * 21),
                  fill=(240, 140, 40), width=3)
    draw.rounded_rectangle((x0 + 48, y0 + 10, x0 + 60, y1 - 18), 6, outline=(198, 40, 40), width=3)
    draw.rectangle((x0 + 52, y0 + 26, x0 + 56, y1 - 22), fill=(198, 40, 40))
    draw.ellipse((x0 + 44, y1 - 24, x0 + 64, y1 - 6), fill=(198, 40, 40))
    for i in range(2):
        wx = x0 + 10 + i * 26
        draw.arc((wx, y1 - 16, wx + 26, y1 - 4), 180, 360, fill=(50, 130, 180), width=3)


def icon_vote(draw, b):
    x0, y0, x1, y1 = b
    draw.polygon([(x0 + 18, y0 + 22), (x1 - 18, y0 + 22), (x1 - 24, y1 - 12), (x0 + 24, y1 - 12)],
                 fill=(120, 90, 60))
    draw.ellipse((x0 + 18, y0 + 14, x1 - 18, y0 + 30), fill=(240, 230, 200))
    draw.ellipse((x0 + 18, y0 + 14, x1 - 18, y0 + 30), outline=(120, 90, 60), width=2)
    draw.ellipse(((x0 + x1) // 2 - 6, y0 + 6, (x0 + x1) // 2 + 6, y0 + 18), fill=(198, 40, 40))
    draw.ellipse((x0 + 12, y1 - 14, x0 + 22, y1 - 4), fill=(50, 130, 180))
    draw.ellipse((x1 - 22, y1 - 14, x1 - 12, y1 - 4), fill=(70, 160, 90))


PANELS = [
    ("CONFLICT • PAKISTAN", "MINE HOSTAGES:\n5 DEAD", "Gunmen seized about 24-30 people at the Reko Diq copper-gold mine, including foreigners.",
     (150, 60, 40), (250, 232, 222), icon_mine),
    ("DISASTER • CHINA", "TUNNEL FIRE\nKILLS 26", "A truck blaze in Fujian's Jikeng Tunnel: 22 died at the scene, 4 later in hospital.",
     (190, 90, 20), (252, 238, 220), icon_tunnel),
    ("CONFLICT • UKRAINE", "KYIV STRIKES\nKILL 4", "A missile hit the Oasis mall in Kyiv. Zelensky again urged allies to send Patriot interceptors.",
     (70, 90, 140), (226, 234, 248), icon_city),
    ("CONFLICT • INDONESIA", "PAPUA TOLL\nREACHES 62", "69 injured in Jayapura unrest; police say more than 50 of the dead were civilians.",
     (60, 120, 80), (226, 242, 228), icon_island),
    ("ECONOMY • USA", "US JOBS FALL\n6,000", "November payrolls missed a +90,000 forecast. S&P 500 down 1.47%, Nasdaq down 2.37% on AI worries.",
     (40, 90, 160), (222, 234, 250), icon_chart),
    ("TECH • CRYPTO", "BITCOIN BELOW\n$50,000", "It tumbled to about $42,000 as $400bn+ of crypto was wiped out in two days on encryption fears.",
     (180, 110, 20), (252, 240, 218), icon_coin),
    ("HEALTH • GAZA", "FLOODS SWAMP\nGAZA CAMPS", "12 displacement camps flooded overnight. Meningitis cases pass 570, about 70% in children.",
     (30, 120, 150), (220, 240, 248), icon_tent),
    ("CLIMATE • GLOBAL", "EL NIÑO:\nSTRONGEST EVER", "UN: the strongest since records began in 1950. Somalia cholera cases up 60% in 3 weeks.",
     (190, 70, 30), (252, 232, 222), icon_heat),
    ("POLITICS • GAMBIA", "GAMBIA VOTES:\n3RD TERM?", "President Barrow is favoured in a one-round vote cast with marbles and drums.",
     (110, 80, 160), (236, 230, 250), icon_vote),
]

BRIEFS = [
    ("TECH • ARIZONA", "TSMC: $265BN, NOT $365BN",
     "Fifth-fab groundbreaking in Phoenix; TSMC clarifies its US total is unchanged.", (40, 90, 160)),
    ("ECONOMY • INDIA", "INDIA HIKES 50BP TO 6%",
     "The RBI acts as retail inflation reached 6.09% in October.", (20, 130, 110)),
    ("SPORT • CULTURE", "PRETORIUS, 20, MAKES HISTORY",
     "124 vs Bangladesh: youngest with 100s in Tests, T20s and ODIs. Plus: Billie Holiday pardoned for her 1947 case.", (170, 60, 110)),
]


def build():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # header
    d.text((512, 10), "W O R L D   N E W S", font=font("s", 36), fill=NAVY, anchor="ma")
    d.text((512, 50), "SATURDAY, 5 DECEMBER 2026", font=font("b", 48), fill=NAVY, anchor="ma")
    d.text((512, 102), "THE WORLD IN ONE PAGE  •  14 STORIES  •  EVERY STORY REPORTED 5 DEC 2026",
           font=font("b", 15), fill=RED, anchor="ma")
    d.rectangle((14, 126, 1010, 130), fill=RED)
    # main story
    card(d, (14, 138, 1010, 418))
    draw_main_scene(d, (26, 150, 586, 406))
    tx = 602
    d.text((tx, 154), "TOP STORY • CONFLICT", font=font("b", 16), fill=RED)
    d.text((tx, 176), "US F-16 DOWN", font=font("b", 42), fill=NAVY)
    d.text((tx, 218), "NEAR HORMUZ", font=font("b", 42), fill=NAVY)
    d.text((tx, 260), "PILOT RESCUED", font=font("b", 42), fill=RED)
    body = ("Iran claims friendly fire; Washington says the cause is still unclear. "
            "Two tankers caught fire after attacks off the UAE, and US forces say they "
            "destroyed a second Iranian mine-laying sea drone this week.")
    y = draw_wrap(d, (tx, 308), body, font("r", 17), INK, 392, 21)
    cx = chip(d, (tx, y + 6), "2 TANKERS ABLAZE", NAVY)
    chip(d, (cx, y + 6), "PILOT: 'IN GREAT SHAPE'", RED)
    # 3x3 panels
    gx, gy, cw, ch, gap = 14, 428, 328, 140, 8
    for i, (tag, title, text, accent, tint, icon) in enumerate(PANELS):
        col, row = i % 3, i // 3
        x0 = gx + col * (cw + gap)
        y0 = gy + row * (ch + gap)
        card(d, (x0, y0, x0 + cw, y0 + ch))
        d.rounded_rectangle((x0 + 10, y0 + 10, x0 + 86, y0 + 86), 8, fill=tint)
        icon(d, (x0 + 10, y0 + 10, x0 + 86, y0 + 86))
        d.text((x0 + 96, y0 + 10), tag, font=font("b", 13), fill=accent)
        ty = y0 + 28
        for line in title.split("\n"):
            d.text((x0 + 96, ty), line, font=font("b", 26), fill=NAVY)
            ty += 29
        draw_wrap(d, (x0 + 12, y0 + 94), text, font("r", 14), INK, cw - 24, 17)
    # bottom briefs
    by = gy + 3 * (ch + gap) + 2
    for i, (tag, title, text, accent) in enumerate(BRIEFS):
        x0 = gx + i * (cw + gap)
        card(d, (x0, by, x0 + cw, by + 112))
        d.rectangle((x0, by, x0 + cw, by + 6), fill=accent)
        d.text((x0 + 12, by + 12), tag, font=font("b", 13), fill=accent)
        d.text((x0 + 12, by + 30), title, font=font("b", 21), fill=NAVY)
        draw_wrap(d, (x0 + 12, by + 58), text, font("r", 14), INK, cw - 24, 17)
    # footer
    fy = by + 122
    d.rectangle((0, fy, W, H), fill=NAVY)
    d.text((14, fy + 8), "Reported 5 Dec 2026 · Sources: Reuters, BBC, Al Jazeera, Xinhua, WION, CCTV, WHO, UN",
           font=font("b", 14), fill=WHITE)
    d.text((1010, fy + 8), "SATURDAY EDITION", font=font("b", 14), fill=(250, 200, 90), anchor="ra")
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
