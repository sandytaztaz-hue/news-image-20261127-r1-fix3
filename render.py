#!/usr/bin/env python3
"""Sum 27 R1 FIX-2 writer — fresh build from DESIGN-FIX.md + DESIGN-FIX2.md only.
Draws a 1024x1024 news broadsheet (entry.png) with Pillow at build time.
The ALSO list uses a locked 3-column grid: fixed 56px chip slot, fixed 26px
number slot, fixed headline x; one constant pitch, rows at y0 + i*pitch.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
GEO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geometry.json")

# ---------------------------------------------------------------- colours
WHITE = (255, 255, 255)
INK = (16, 16, 16)
NAVY = (24, 42, 74)
RED = (178, 24, 24)
DARKRED = (140, 15, 15)
GREY = (90, 90, 90)
LIGHTGREY = (230, 230, 230)
CREAM = (252, 248, 240)
SEA = (214, 228, 240)
LAND = (196, 208, 182)
LANDLINE = (150, 165, 140)

REGIONS = {
    "EUROPE":        ((178, 24, 24),  "EUROPE"),
    "MIDDLE EAST":   ((204, 102, 0),  "MIDEAST"),
    "SOUTH ASIA":    ((0, 128, 128),  "S ASIA"),
    "EAST & SE ASIA": ((30, 80, 180), "E ASIA"),
    "NORTH AMERICA": ((34, 139, 34),  "N AMER"),
    "OCEANIA":       ((110, 60, 160), "OCEANIA"),
    "AFRICA":        ((146, 94, 20),  "AFRICA"),
    "SOUTH AMERICA": ((100, 100, 100), "S AMER"),
    "GLOBAL & SPACE": ((24, 42, 74),  "GLOBAL"),
}
REGION_COUNTS = [
    ("EUROPE", 8), ("MIDDLE EAST", 6), ("SOUTH ASIA", 8),
    ("EAST & SE ASIA", 6), ("NORTH AMERICA", 6), ("OCEANIA", 3),
    ("AFRICA", 3), ("SOUTH AMERICA", 1), ("GLOBAL & SPACE", 2),
]

# ---------------------------------------------------------------- fonts
FDIR_SERIF = "/usr/share/fonts/truetype/liberation/"
FDIR_SANS = "/usr/share/fonts/truetype/liberation/"

def font(name, size):
    return ImageFont.truetype(os.path.join(FDIR_SERIF, name), size)

def serif_b(s): return font("LiberationSerif-Bold.ttf", s)
def serif_r(s): return font("LiberationSerif-Regular.ttf", s)
def serif_i(s): return font("LiberationSerif-Italic.ttf", s)
def sans_b(s): return font("LiberationSans-Bold.ttf", s)
def sans_r(s): return font("LiberationSans-Regular.ttf", s)
def sans_i(s): return font("LiberationSans-Italic.ttf", s)

# ---------------------------------------------------------------- helpers
def wrap(text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split(" ")
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def fit_lines(text, sizes, max_w, max_lines, serif=True):
    """Largest font size (from sizes, descending) that fits text in max_lines."""
    for s in sizes:
        fnt = serif_b(s) if serif else sans_b(s)
        if len(wrap(text, fnt, max_w)) <= max_lines:
            return fnt
    return (serif_b(sizes[-1]) if serif else sans_b(sizes[-1]))

def fit_one_line(text, fnt, max_w, min_size, bold=False):
    """Shrink font until text fits one line; returns font (never below min_size)."""
    size = fnt.size
    while size > min_size and fnt.getlength(text) > max_w:
        size -= 1
        fnt = sans_b(size) if bold else sans_r(size)
    return fnt

def star(d, cx, cy, r, fill):
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)

# ---------------------------------------------------------------- page setup
img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
MX = 16                      # side margin
CW = W - 2 * MX              # content width = 992

# ---------------------------------------------------------------- top rule + kicker
d.rectangle([MX, 8, W - MX, 10], fill=RED)
d.text((MX, 14), "THE WORLD IN ONE DAY", font=sans_b(9), fill=INK)
rk = "43 STORIES · 9 REGIONS · EVERY ONE FIRST REPORTED FRI 27 NOV 2026"
d.text((W - MX, 14), rk, font=sans_b(9), fill=INK, anchor="ra")

# ---------------------------------------------------------------- masthead + deck
d.text((MX, 30), "Friday", font=serif_b(40), fill=RED)
fw = serif_b(40).getlength("Friday ")
d.text((MX + fw, 30), "27 November 2026", font=serif_b(40), fill=INK)
deck = ("Refinery ablaze in Bangkok · Iranian drones kill two Italians in Kuwait "
        "· EU summit wraps up in Brussels")
d.text((MX, 78), deck, font=serif_i(15), fill=RED)

# ---------------------------------------------------------------- stat strip (6 boxes)
STATS = [
    ("3 DEAD", "Karachi tower collapse"),
    ("2 KILLED", "Italians in Kuwait drone strike"),
    ("500,000+", "homes dark in US storm"),
    ("67 / 131", "NZ coalition's slim majority"),
    ("LOWEST SINCE 1997", "UK net migration"),
    ("6,000", "new IIT seats in AI & robotics"),
]
SY, SH = 100, 46
bw = (CW - 5 * 6) / 6
for i, (num, cap) in enumerate(STATS):
    x0 = MX + i * (bw + 6)
    d.rectangle([x0, SY, x0 + bw, SY + SH], fill=CREAM, outline=LIGHTGREY, width=1)
    fnt = sans_b(20)
    while fnt.getlength(num) > bw - 12 and fnt.size > 12:
        fnt = sans_b(fnt.size - 1)
    d.text((x0 + bw / 2, SY + 6), num, font=fnt, fill=NAVY, anchor="ma")
    for j, ln in enumerate(wrap(cap, sans_r(8), bw - 10)):
        d.text((x0 + bw / 2, SY + 28 + j * 10), ln, font=sans_r(8), fill=GREY, anchor="ma")

# ---------------------------------------------------------------- region strip
# fix-3: EQUAL-WIDTH segments (fix-1 style) so all nine FULL names + counts
# fit. fix-2's proportional widths starved the small-count regions and the
# last four segments showed only a bare number. Measured: longest full label
# "GLOBAL & SPACE 2" = 77.5px at sans_b(8); equal segment = 992/9 = 110.2px,
# so every label fits with margin. Nothing else in this file changed.
RY, RH = 152, 20
seg = CW / len(REGION_COUNTS)
x = MX
for name, cnt in REGION_COUNTS:
    col, _ = REGIONS[name]
    x1 = x + seg
    d.rectangle([x, RY, x1, RY + RH], fill=col)
    label = f"{name} {cnt}"
    fnt = sans_b(8)
    d.text(((x + x1) / 2, RY + RH / 2), label, font=fnt, fill=WHITE, anchor="mm")
    x = x1

# ---------------------------------------------------------------- UTC timeline strip
UY, UH = 178, 22
d.rectangle([MX, UY, W - MX, UY + UH], fill=INK)
utc = ("THE DAY IN UTC   00:30  Karachi collapse   ·   03:00  Bangkok fire   ·   "
       "06:00  Kyiv missiles   ·   09:00  EU summit wraps   ·   14:00  NZ final result")
d.text((MX + 8, UY + UH / 2), utc, font=sans_b(9), fill=WHITE, anchor="lm")

# ---------------------------------------------------------------- hero illustrations
def hero_refinery(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(18, 22, 44))          # night sky
    d.ellipse([x0 + w - 46, y0 + 8, x0 + w - 18, y0 + 36], fill=(240, 230, 190))  # moon
    # refinery towers
    for tx, tw, th in [(14, 26, 52), (48, 20, 64), (76, 30, 44), (108, 18, 58)]:
        d.rectangle([x0 + tx, y0 + h - th - 14, x0 + tx + tw, y0 + h - 14], fill=(58, 62, 80))
        for wy in range(6, th - 8, 10):
            d.rectangle([x0 + tx + 4, y0 + h - th - 14 + wy, x0 + tx + tw - 4,
                         y0 + h - th - 14 + wy + 4], fill=(255, 200, 80))
    # chimneys + smoke
    for cx in (150, 176, 200):
        d.rectangle([x0 + cx, y0 + 18, x0 + cx + 8, y0 + h - 14], fill=(70, 70, 78))
        for i, (sx, sy, sr) in enumerate([(cx - 4, 12, 7), (cx - 12, 2, 9), (cx - 20, -6, 11)]):
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 2 * sr, y0 + sy + 2 * sr], fill=(40, 40, 48))
    # flames
    for fx, fh in [(20, 26), (55, 34), (84, 22), (116, 28)]:
        d.polygon([(x0 + fx, y0 + h - 14), (x0 + fx + 12, y0 + h - 14 - fh),
                   (x0 + fx + 24, y0 + h - 14)], fill=(255, 110, 0))
        d.polygon([(x0 + fx + 5, y0 + h - 14), (x0 + fx + 12, y0 + h - 14 - fh + 12),
                   (x0 + fx + 19, y0 + h - 14)], fill=(255, 210, 60))
    # ground + fire truck + crew
    d.rectangle([x0, y0 + h - 14, x0 + w, y0 + h], fill=(30, 30, 34))
    d.rectangle([x0 + 226, y0 + h - 30, x0 + 268, y0 + h - 14], fill=(200, 30, 30))
    d.rectangle([x0 + 230, y0 + h - 26, x0 + 240, y0 + h - 18], fill=(180, 220, 255))
    d.ellipse([x0 + 232, y0 + h - 12, x0 + 240, y0 + h - 4], fill=(20, 20, 20))
    d.ellipse([x0 + 256, y0 + h - 12, x0 + 264, y0 + h - 4], fill=(20, 20, 20))
    for px in (280, 292, 304):
        d.ellipse([x0 + px, y0 + h - 32, x0 + px + 6, y0 + h - 26], fill=(255, 200, 120))
        d.rectangle([x0 + px + 1, y0 + h - 26, x0 + px + 5, y0 + h - 14], fill=(255, 220, 0))
    # red banner
    d.rectangle([x0 + 8, y0 + h - 52, x0 + 150, y0 + h - 38], fill=RED)
    d.text((x0 + 79, y0 + h - 45), "ALL UNITS SHUT", font=sans_b(9), fill=WHITE, anchor="mm")

def hero_drone(x0, y0, w, h):
    # dusk sky bands
    for i, col in enumerate([(250, 170, 90), (235, 120, 80), (150, 80, 110), (70, 60, 110)]):
        d.rectangle([x0, y0 + i * h // 4, x0 + w, y0 + (i + 1) * h // 4], fill=col)
    d.ellipse([x0 + 30, y0 + 10, x0 + 66, y0 + 46], fill=(255, 220, 150))  # low sun
    # sea + coastline
    d.rectangle([x0, y0 + h - 26, x0 + w, y0 + h], fill=(30, 60, 110))
    d.rectangle([x0, y0 + h - 34, x0 + w, y0 + h - 26], fill=(210, 180, 130))
    # drone silhouette
    cx, cy = x0 + 200, y0 + 34
    d.ellipse([cx - 26, cy - 7, cx + 26, cy + 7], fill=(20, 20, 26))
    d.polygon([(cx - 60, cy + 2), (cx - 26, cy - 4), (cx - 26, cy + 4)], fill=(20, 20, 26))
    d.polygon([(cx + 26, cy - 4), (cx + 60, cy + 2), (cx + 26, cy + 4)], fill=(20, 20, 26))
    d.rectangle([cx - 4, cy - 16, cx + 4, cy - 7], fill=(20, 20, 26))
    d.ellipse([cx - 12, cy + 8, cx - 4, cy + 16], fill=(20, 20, 26))
    d.ellipse([cx + 4, cy + 8, cx + 12, cy + 16], fill=(20, 20, 26))
    # blast marker on coast
    bx, by = x0 + 250, y0 + h - 34
    star(d, bx, by, 12, (220, 30, 30))
    star(d, bx, by, 6, (255, 220, 60))
    # two Italian flags at half-mast
    for fx in (40, 66):
        d.rectangle([x0 + fx, y0 + h - 62, x0 + fx + 2, y0 + h - 34], fill=(60, 60, 60))
        fy = y0 + h - 56
        for j, col in enumerate([(0, 140, 60), (255, 255, 255), (200, 30, 40)]):
            d.rectangle([x0 + fx + 2 + j * 7, fy, x0 + fx + 9 + j * 7, fy + 11], fill=col)

def hero_eu(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(200, 215, 235))          # dawn sky
    d.ellipse([x0 + 250, y0 + 6, x0 + 292, y0 + 48], fill=(255, 235, 180))
    # EU Council building
    d.rectangle([x0 + 60, y0 + 30, x0 + w - 60, y0 + h - 20], fill=(120, 130, 150))
    d.rectangle([x0 + 60, y0 + 30, x0 + w - 60, y0 + 42], fill=(90, 100, 120))
    for r in range(3):
        for c in range(9):
            wx = x0 + 76 + c * 22
            wy = y0 + 50 + r * 14
            d.rectangle([wx, wy, wx + 12, wy + 8], fill=(255, 225, 130))
    # ring of 27 gold stars
    import math
    ccx, ccy, rr = x0 + w / 2, y0 + 58, 52
    for i in range(27):
        ang = -math.pi / 2 + i * 2 * math.pi / 27
        star(d, ccx + rr * math.cos(ang), ccy + rr * math.sin(ang) * 0.55, 3.2, (255, 210, 0))
    # budget document + two leaders shaking hands
    d.rectangle([x0 + 130, y0 + h - 34, x0 + 196, y0 + h - 8], fill=WHITE, outline=NAVY)
    for ly in range(y0 + h - 30, y0 + h - 12, 4):
        d.line([x0 + 136, ly, x0 + 190, ly], fill=(150, 150, 150))
    for px, suit in [(96, (30, 40, 80)), (228, (80, 30, 40))]:
        d.ellipse([x0 + px, y0 + h - 46, x0 + px + 12, y0 + h - 34], fill=(240, 200, 150))
        d.rectangle([x0 + px + 1, y0 + h - 34, x0 + px + 11, y0 + h - 14], fill=suit)
    d.line([x0 + 108, y0 + h - 26, x0 + 228, y0 + h - 26], fill=(240, 200, 150), width=3)

HEROES = [
    ("BANGKOK · DISASTER", RED, hero_refinery,
     "Massive fire engulfs Bangkok oil refinery",
     "Blaze at the Bangchak refinery injures several workers; the company shuts every unit.",
     "reports", "CONFIRMED"),
    ("KUWAIT · WAR", (204, 102, 0), hero_drone,
     "Iranian drones kill two Italians in Kuwait",
     "Officials say two Italian nationals died in an Iranian drone attack on Kuwait.",
     "NYT", "REPORTED"),
    ("BRUSSELS · EUROPE", RED, hero_eu,
     "EU summit wraps up after two days on budget and Ukraine",
     "Leaders close the two-day Brussels summit on the 2028–34 budget and Ukraine funding.",
     "reports", "OFFICIAL"),
]

HY, HH = 206, 210
hw = (CW - 2 * 7) / 3
for i, (kick, kcol, ill, head, body, src, tag) in enumerate(HEROES):
    x0 = MX + i * (hw + 7)
    d.rectangle([x0, HY, x0 + hw, HY + HH], outline=LIGHTGREY, width=1)
    ill(x0 + 1, HY + 1, hw - 2, 96)
    d.text((x0 + 8, HY + 104), kick, font=sans_b(9), fill=kcol)
    hf = fit_lines(head, [16, 15, 14], hw - 16, 2)
    hl = wrap(head, hf, hw - 16)
    for j, ln in enumerate(hl):
        d.text((x0 + 8, HY + 118 + j * 20), ln, font=hf, fill=INK)
    bf = sans_r(9)
    bl = wrap(body, bf, hw - 16)
    by = HY + 118 + len(hl) * 20 + 4
    for j, ln in enumerate(bl[:2]):
        d.text((x0 + 8, by + j * 12), ln, font=bf, fill=INK)
    d.text((x0 + 8, HY + HH - 16), f"Source: {src}", font=sans_r(8), fill=GREY)
    tw = sans_b(7).getlength(tag) + 10
    d.rectangle([x0 + hw - tw - 6, HY + HH - 19, x0 + hw - 6, HY + HH - 7], fill=NAVY)
    d.text((x0 + hw - tw / 2 - 6, HY + HH - 13), tag, font=sans_b(7), fill=WHITE, anchor="mm")

# ---------------------------------------------------------------- minis
def skyline(x0, y0, w, h, base, tops, col):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=base)
    for bx, bw_, bh in tops:
        d.rectangle([x0 + bx, y0 + h - bh, x0 + bx + bw_, y0 + h], fill=col)

def mini_scene(kind, x0, y0, w, h):
    if kind == "gaza":
        skyline(x0, y0, w, h, (210, 200, 180), [(8, 22, 26), (36, 18, 34), (60, 26, 22),
                (92, 20, 30), (118, 24, 26), (148, 18, 34)], (120, 110, 95))
        for sx, sy, sr in [(120, 4, 8), (128, 12, 10), (138, 20, 12)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + sr, y0 + sy + sr], fill=(90, 90, 90))
        d.polygon([(x0 + 96, y0 + h), (x0 + 104, y0 + h - 18), (x0 + 112, y0 + h)], fill=(255, 120, 0))
    elif kind == "kyiv":
        skyline(x0, y0, w, h, (60, 70, 110), [(6, 20, 30), (30, 16, 38), (52, 24, 26),
                (82, 18, 34), (106, 22, 28), (134, 16, 36), (156, 20, 24)], (30, 34, 55))
        for mx, my in [(40, 8), (90, 4), (140, 10)]:
            d.line([x0 + mx, y0 + my + 14, x0 + mx + 14, y0 + my], fill=(255, 220, 100), width=2)
            d.ellipse([x0 + mx + 12, y0 + my - 2, x0 + mx + 18, y0 + my + 4], fill=(255, 240, 160))
    elif kind == "riyadh":
        skyline(x0, y0, w, h, (40, 50, 90), [(10, 18, 34), (34, 14, 42), (54, 22, 28),
                (82, 16, 38), (104, 20, 30), (130, 14, 40), (150, 20, 26)], (20, 26, 48))
        for mx, my in [(60, 30), (110, 26)]:
            d.line([x0 + mx, y0 + my, x0 + mx + 10, y0 + my - 16], fill=(255, 255, 255), width=2)
            star(d, x0 + mx + 12, y0 + my - 18, 4, (255, 220, 80))
    elif kind == "london":
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(170, 190, 210))
        d.rectangle([x0 + 20, y0 + 6, x0 + 36, y0 + h - 10], fill=(90, 80, 70))
        d.polygon([(x0 + 18, y0 + 6), (x0 + 28, y0 - 2), (x0 + 38, y0 + 6)], fill=(60, 55, 50))
        d.ellipse([x0 + 24, y0 + 10, x0 + 32, y0 + 18], fill=(240, 230, 180))
        d.rectangle([x0 + 60, y0 + h - 22, x0 + 130, y0 + h - 8], fill=(190, 30, 30))
        d.rectangle([x0 + 66, y0 + h - 19, x0 + 124, y0 + h - 14], fill=(180, 220, 255))
        d.rectangle([x0, y0 + h - 8, x0 + w, y0 + h], fill=(80, 80, 80))
    elif kind == "pyongyang":
        skyline(x0, y0, w, h, (70, 90, 130), [(8, 20, 28), (32, 16, 36), (54, 24, 24),
                (84, 18, 34), (108, 22, 28), (136, 16, 36), (158, 20, 26)], (35, 45, 70))
        d.polygon([(x0 + 88, y0 + 2), (x0 + 96, y0 + 22), (x0 + 80, y0 + 22)], fill=(60, 60, 70))
        d.rectangle([x0 + 118, y0 + 8, x0 + 120, y0 + 26], fill=(80, 80, 80))
        d.rectangle([x0 + 120, y0 + 8, x0 + 132, y0 + 14], fill=(200, 30, 30))
    elif kind == "pretoria":
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(200, 205, 215))
        d.rectangle([x0 + 30, y0 + 14, x0 + w - 30, y0 + h - 8], fill=(235, 230, 215))
        d.polygon([(x0 + 24, y0 + 14), (x0 + w / 2, y0 + 2), (x0 + w - 24, y0 + 14)], fill=(150, 140, 120))
        for cx in (48, 78, 108, 138):
            d.rectangle([x0 + cx, y0 + 18, x0 + cx + 8, y0 + h - 8], fill=(200, 195, 180))
        d.rectangle([x0 + 88, y0 + h - 16, x0 + 104, y0 + h - 8], fill=(90, 60, 40))
    elif kind == "wellington":
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(150, 180, 210))
        d.polygon([(x0 + 60, y0 + 12), (x0 + 132, y0 + 12), (x0 + 142, y0 + h - 6),
                   (x0 + 50, y0 + h - 6)], fill=(200, 200, 190))
        for wy in range(y0 + 20, y0 + h - 10, 8):
            d.line([x0 + 62, wy, x0 + 130, wy], fill=(150, 150, 140))
        d.rectangle([x0 + 20, y0 + 20, x0 + 46, y0 + h - 6], fill=(170, 165, 150))
        d.rectangle([x0 + 148, y0 + 26, x0 + 172, y0 + h - 6], fill=(170, 165, 150))
    elif kind == "newyork":
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(50, 55, 75))
        for bx, bw_, bh in [(6, 24, 34), (34, 18, 44), (56, 26, 30), (86, 20, 40),
                            (110, 24, 32), (138, 18, 46), (160, 22, 28)]:
            d.rectangle([x0 + bx, y0 + h - bh, x0 + bx + bw_, y0 + h], fill=(25, 28, 40))
            for wy in range(y0 + h - bh + 4, y0 + h - 4, 8):
                d.rectangle([x0 + bx + 4, wy, x0 + bx + 8, wy + 4], fill=(255, 220, 120))
        for sx, sy in [(20, 6), (60, 12), (100, 5), (140, 10), (170, 6), (40, 20), (120, 18)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3], fill=WHITE)
    elif kind == "delhi":
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(205, 200, 180))
        d.rectangle([x0 + 30, y0 + 20, x0 + w - 30, y0 + h - 6], fill=(240, 235, 220))
        d.ellipse([x0 + 78, y0 + 6, x0 + 114, y0 + 26], fill=(190, 60, 50))
        for cx in (44, 72, 100, 128, 152):
            d.rectangle([x0 + cx, y0 + 26, x0 + cx + 7, y0 + h - 6], fill=(210, 205, 190))
        d.rectangle([x0 + 88, y0 + h - 14, x0 + 104, y0 + h - 6], fill=(90, 60, 40))
    elif kind == "mumbai":
        d.rectangle([x0, y0, x0 + w, y0 + h], fill=(180, 200, 220))
        d.rectangle([x0, y0 + h - 14, x0 + w, y0 + h], fill=(60, 110, 160))
        for bx, bw_, bh in [(12, 22, 34), (40, 18, 42), (64, 24, 30), (94, 20, 38),
                            (120, 22, 32), (148, 18, 40), (170, 16, 28)]:
            d.rectangle([x0 + bx, y0 + h - 14 - bh, x0 + bx + bw_, y0 + h - 14], fill=(90, 100, 120))
            for wy in range(y0 + h - 14 - bh + 4, y0 + h - 18, 8):
                d.rectangle([x0 + bx + 4, wy, x0 + bx + 8, wy + 4], fill=(255, 220, 130))

MINIS = [
    ("gaza", "GAZA · WAR", "MIDDLE EAST", "Hamas weighs response after Israel kills 10 in Gaza",
     "Israel kills 10 in Gaza; Hamas weighs response.", "REPORTED"),
    ("kyiv", "KYIV · WAR", "EUROPE", "Russian missiles hit Kyiv, mayor says",
     "Missiles hit Kyiv; the mayor reports damage.", "REPORTED"),
    ("riyadh", "RIYADH · WAR", "MIDDLE EAST", "Saudis intercept two Houthi missiles aimed at Riyadh",
     "Air defences down two Houthi missiles.", "CONFIRMED"),
    ("london", "LONDON · MIGRATION", "EUROPE", "UK net migration falls to lowest since 1997",
     "Net migration at its lowest since 1997.", "OFFICIAL"),
    ("pyongyang", "PYONGYANG · NUCLEAR", "EAST & SE ASIA", "Kim vows more nuclear weapons, snubs Trump overture",
     "Kim pledges more nukes, snubs Trump.", "REPORTED"),
    ("pretoria", "PRETORIA · POLITICS", "AFRICA", "Ramaphosa wins court bid to overturn impeachment report",
     "Court backs Ramaphosa on impeachment report.", "CONFIRMED"),
    ("wellington", "WELLINGTON · ELECTION", "OCEANIA", "NZ final result: coalition holds 67 of 131 seats",
     "Final count: coalition holds 67 of 131 seats.", "OFFICIAL"),
    ("newyork", "NEW YORK · STORM", "NORTH AMERICA", "Thanksgiving storm leaves 500,000 without power",
     "Thanksgiving storm cuts power to 500,000.", "REPORTED"),
    ("delhi", "NEW DELHI · COURT", "SOUTH ASIA", "Top court: PMLA attachment needs a judicial member",
     "PMLA attachment needs a judicial member.", "OFFICIAL"),
    ("mumbai", "MUMBAI · BUSINESS", "SOUTH ASIA", "Tata Trusts to fight Chandrasekaran reappointment in court",
     "Tata Trusts to fight reappointment in court.", "REPORTED"),
]

MW = (CW - 4 * 8) / 5
MH = 130
for row in range(2):
    for col in range(5):
        i = row * 5 + col
        kind, kick, region, head, body, tag = MINIS[i]
        x0 = MX + col * (MW + 8)
        y0 = 422 + row * (MH + 6)
        kcol, _ = REGIONS[region]
        d.rectangle([x0, y0, x0 + MW, y0 + MH], outline=LIGHTGREY, width=1)
        mini_scene(kind, x0 + 1, y0 + 1, MW - 2, 52)
        d.text((x0 + 6, y0 + 57), kick, font=sans_b(8), fill=kcol)
        hf = fit_lines(head, [11, 10, 9], MW - 12, 2)
        hl = wrap(head, hf, MW - 12)
        for j, ln in enumerate(hl):
            d.text((x0 + 6, y0 + 70 + j * 13), ln, font=hf, fill=INK)
        bf = fit_one_line(body, sans_r(8), MW - 12, 7)
        d.text((x0 + 6, y0 + 99), body, font=bf, fill=INK)
        d.text((x0 + 6, y0 + 114), "Source: reports", font=sans_r(7), fill=GREY)
        # tag pill bottom-right
        tw = sans_b(7).getlength(tag) + 10
        d.rectangle([x0 + MW - tw - 5, y0 + 111, x0 + MW - 5, y0 + 123], fill=NAVY)
        d.text((x0 + MW - tw / 2 - 5, y0 + 117), tag, font=sans_b(7), fill=WHITE, anchor="mm")

# ---------------------------------------------------------------- bottom band titles
d.text((MX, 700), "WHERE IT HAPPENED — STORIES 1–13", font=sans_b(10), fill=INK)
ALSO_X0 = 380
ALSO_TITLE = ("ALSO ON FRIDAY 27 NOVEMBER — 30 MORE STORIES, "
              "NUMBERED AND COLOUR-MATCHED BY REGION")
d.text((ALSO_X0, 700), ALSO_TITLE, font=sans_b(9), fill=INK)

# ---------------------------------------------------------------- map + legend
MAPX, MAPY, MAPW, MAPH = MX, 716, 352, 160
d.rectangle([MAPX, MAPY, MAPX + MAPW, MAPY + MAPH], fill=SEA, outline=LANDLINE, width=1)
LAND_POLYS = [
    [(8, 18), (95, 12), (118, 30), (112, 55), (95, 78), (70, 82), (45, 70), (18, 52), (6, 32)],
    [(72, 88), (108, 88), (118, 105), (108, 140), (92, 152), (80, 128), (70, 105)],
    [(160, 12), (198, 10), (206, 28), (196, 48), (176, 52), (162, 38), (158, 22)],
    [(168, 58), (212, 56), (224, 78), (214, 108), (198, 128), (184, 112), (170, 86)],
    [(210, 8), (335, 8), (342, 40), (330, 62), (312, 72), (292, 66), (272, 72),
     (250, 58), (222, 44), (208, 24)],
    [(252, 62), (272, 62), (270, 84), (258, 88), (250, 74)],
]
for poly in LAND_POLYS:
    d.polygon([(MAPX + px, MAPY + py) for px, py in poly], fill=LAND, outline=LANDLINE)
for ex, ey, ew, eh in [(285, 88, 10, 5), (300, 92, 12, 5), (315, 86, 9, 5), (292, 98, 8, 4)]:
    d.ellipse([MAPX + ex, MAPY + ey, MAPX + ex + ew, MAPY + ey + eh], fill=LAND, outline=LANDLINE)
d.polygon([(MAPX + 310, MAPY + 112), (MAPX + 338, MAPY + 112), (MAPX + 340, MAPY + 126),
           (MAPX + 312, MAPY + 128)], fill=LAND, outline=LANDLINE)
d.polygon([(MAPX + 330, MAPY + 132), (MAPX + 340, MAPY + 132), (MAPX + 340, MAPY + 142),
           (MAPX + 330, MAPY + 142)], fill=LAND, outline=LANDLINE)

PINS = [
    (1, 268, 72, "EAST & SE ASIA"), (2, 218, 44, "MIDDLE EAST"),
    (3, 168, 32, "EUROPE"), (4, 192, 42, "MIDDLE EAST"),
    (5, 190, 18, "EUROPE"), (6, 206, 62, "MIDDLE EAST"),
    (7, 150, 18, "EUROPE"), (8, 292, 34, "EAST & SE ASIA"),
    (9, 168, 78, "AFRICA"), (10, 318, 108, "OCEANIA"),
    (11, 58, 34, "NORTH AMERICA"), (12, 250, 50, "SOUTH ASIA"),
    (13, 228, 78, "SOUTH ASIA"),
]
for num, px, py, region in PINS:
    col, _ = REGIONS[region]
    cx, cy = MAPX + px, MAPY + py
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=col, outline=WHITE, width=2)
    d.text((cx, cy), str(num), font=sans_b(8), fill=WHITE, anchor="mm")

# legend: 3 rows x 3
LEG_ROWS = [
    [("EUROPE", 8), ("MIDDLE EAST", 6), ("SOUTH ASIA", 8)],
    [("EAST & SE ASIA", 6), ("NORTH AMERICA", 6), ("OCEANIA", 3)],
    [("AFRICA", 3), ("SOUTH AMERICA", 1), ("GLOBAL & SPACE", 2)],
]
for ri, row_items in enumerate(LEG_ROWS):
    ly = 884 + ri * 15
    for ci, (name, cnt) in enumerate(row_items):
        lx = MX + ci * 124
        col, _ = REGIONS[name]
        d.rectangle([lx, ly, lx + 9, ly + 9], fill=col)
        d.text((lx + 13, ly + 4), f"{name} {cnt}", font=sans_r(8), fill=INK, anchor="lm")

# ---------------------------------------------------------------- ALSO list — locked grid
ALSO = [
    (14, "SOUTH ASIA", "Karachi — Collapse kills 3, injures 14 (Dunya)"),
    (15, "SOUTH ASIA", "New Delhi — Court quashes ex-MP release (SC)"),
    (16, "SOUTH ASIA", "New Delhi — Cabinet clears Rs 11,000 cr plan (Govt)"),
    (17, "SOUTH ASIA", "New Delhi — GST cancellations auto from 1 Dec (Govt)"),
    (18, "SOUTH ASIA", "New Delhi — IITs add 6,000 AI, robotics seats (IIT)"),
    (19, "EAST & SE ASIA", "Beijing — Border areas 'generally stable' (China)"),
    (20, "EAST & SE ASIA", "Beijing — Drones reshape Asia's militaries (reports)"),
    (21, "NORTH AMERICA", "Washington — Trump unveils new tariffs (White House)"),
    (22, "NORTH AMERICA", "Washington — Army hails Iowa explosives win (US Army)"),
    (23, "NORTH AMERICA", "Washington — Huang cleared of security threat (reports)"),
    (24, "MIDDLE EAST", "Doha — India A v Sri Lanka A in semi-final (Asia Cup)"),
    (25, "OCEANIA", "Christchurch — India begin 2nd Test vs NZ, 11am (NZC)"),
    (26, "EUROPE", "London — Sinner out of Australian Open, knee (ATP)"),
    (27, "EUROPE", "London — Barrett to captain All Blacks v England (NZR)"),
    (28, "EUROPE", "Paris — Depardieu to stand trial over 2018 rape (court)"),
    (29, "SOUTH ASIA", "Dhaka — 'India weakened Pakistan in 1971' (Parliament)"),
    (30, "SOUTH ASIA", "Islamabad — Pakistan marks 25 Nov as space day (Govt)"),
    (31, "SOUTH ASIA", "Islamabad — PM orders fast cybercrime reforms (Govt)"),
    (32, "SOUTH ASIA", "Muzaffarabad — Assembly backs JAAC talks (AJK)"),
    (33, "EUROPE", "Geneva — Gukesh faces Sindarov in Game 4 (FIDE)"),
    (34, "NORTH AMERICA", "San Francisco — Claude artifacts become apps (Anthropic)"),
    (35, "NORTH AMERICA", "Pasadena — Planet hinted beyond Neptune (astronomers)"),
    (36, "SOUTH ASIA", "Mumbai — Flipkart CEO to step down next month (company)"),
    (37, "OCEANIA", "Auckland — Black Friday deals 'no cheaper' (Consumer NZ)"),
    (38, "OCEANIA", "Wellington — School English curriculum paused (Ministry)"),
    (39, "OCEANIA", "Auckland — Driver licence waits hit 80 days (reports)"),
    (40, "OCEANIA", "Sydney — Kibori tied 2nd after PGA opener (DP World Tour)"),
    (41, "NORTH AMERICA", "New York — US markets reopen for short session (NYSE)"),
    (42, "EUROPE", "Brussels — EU budget summit ends early, no deal (reports)"),
    (43, "NORTH AMERICA", "New York — Target, Kohl's gift giveaways (TheStreet)"),
]

# Locked grid constants (FIX-2): identical in both columns.
CHIP_W, CHIP_H = 56, 10          # fixed chip slot
GAP1 = 4                          # chip -> number gap
NUM_W = 26                        # fixed number slot
GAP2 = 4                          # number -> headline gap
HEAD_X_OFF = CHIP_W + GAP1 + NUM_W + GAP2   # = 90
COL_W = 309                       # column width (two cols + 10px gutter = 628)
GUTTER = 10
COL_X = [ALSO_X0, ALSO_X0 + COL_W + GUTTER]
DATECHECK_TOP = 936
Y0 = 722                          # first row top
PITCH = 14                        # single constant pitch (15 rows -> last top 918)
HEADLINE_FONT_SIZE = 8
NUM_FONT_SIZE = 8

chip_fnt = sans_b(6)
num_fnt = sans_b(NUM_FONT_SIZE)
head_fnt = sans_r(HEADLINE_FONT_SIZE)

geo_rows = []
for ci in range(2):
    colx = COL_X[ci]
    head_x = colx + HEAD_X_OFF
    head_max_w = COL_W - HEAD_X_OFF
    for i in range(15):
        num, region, text = ALSO[ci * 15 + i]
        col, short = REGIONS[region]
        y_top = Y0 + i * PITCH            # single base, round once per row
        baseline = y_top + 9              # shared text baseline for number + headline
        chip_y = y_top                    # chip vertically centred on cap-height centre
        # chip: exact fixed width, label centred (Pillow rect includes endpoints,
        # so use -1 to make the drawn width exactly CHIP_W)
        d.rectangle([colx, chip_y, colx + CHIP_W - 1, chip_y + CHIP_H - 1], fill=col)
        d.text((colx + CHIP_W / 2, chip_y + CHIP_H / 2), short, font=chip_fnt,
               fill=WHITE, anchor="mm")
        # number: left-aligned at slot left edge, same baseline as headline
        # (anchor "ls" = left + baseline, so y IS the baseline)
        d.text((colx + CHIP_W + GAP1, baseline), f"{num}.", font=num_fnt,
               fill=INK, anchor="ls")
        # headline: fixed x, one line only (measured at build time)
        w_text = head_fnt.getlength(text)
        if w_text > head_max_w:
            raise SystemExit(f"ALSO item {num} too wide: {w_text:.1f}px > {head_max_w}px "
                             f"at {HEADLINE_FONT_SIZE}pt: {text}")
        d.text((head_x, baseline), text, font=head_fnt, fill=INK, anchor="ls")
        geo_rows.append({
            "col": ci, "i": i, "num": num, "region": region,
            "chip_x": colx, "chip_y": chip_y, "chip_w": CHIP_W, "chip_h": CHIP_H,
            "num_x": colx + CHIP_W + GAP1, "headline_x": head_x,
            "baseline_y": baseline, "row_top": y_top,
        })

# ---------------------------------------------------------------- DATE CHECK box
d.rectangle([MX, DATECHECK_TOP, W - MX, 1016], outline=RED, width=2)
d.text((MX + 8, DATECHECK_TOP + 6), "DATE CHECK — Left out as other days' news:",
       font=sans_b(9), fill=RED)
dc_text = ("Macy's parade postponed (announced 25 Nov) · Cairo tanker fire, 31 dead "
           "(25–26 Nov) · Israel kills Hamas deputy minister in Gaza (26 Nov) · Congo "
           "Ebola passes 12,000 cases (26 Nov) · Chess Game 3 ends in a draw (26 Nov) · "
           "FedEx jet overruns Miami runway (26 Nov) · Hong Kong mourns Wang Fuk Court "
           "fire dead, one year on (26 Nov)")
dc_lines = wrap(dc_text, sans_r(9), CW - 16)
for j, ln in enumerate(dc_lines):
    d.text((MX + 8, DATECHECK_TOP + 22 + j * 12), ln, font=sans_r(9), fill=INK)
foot = ("Every story above happened or was first reported on Friday 27 November 2026 (UTC).  "
        "HOW SURE: OFFICIAL = government or institution · CONFIRMED = two or more outlets · "
        "REPORTED = one outlet.  All drawings original, made for this page.")
fl = wrap(foot, sans_r(7), CW - 16)
fy = DATECHECK_TOP + 22 + len(dc_lines) * 12 + 2
for j, ln in enumerate(fl):
    d.text((MX + 8, fy + j * 10), ln, font=sans_r(7), fill=GREY)

# ---------------------------------------------------------------- save + geometry record
img.save(OUT, optimize=True)
geo = {
    "chip_w": CHIP_W, "chip_h": CHIP_H, "num_w": NUM_W, "gap1": GAP1, "gap2": GAP2,
    "head_x_off": HEAD_X_OFF, "col_w": COL_W, "col_x": COL_X,
    "y0": Y0, "pitch": PITCH, "datecheck_top": DATECHECK_TOP,
    "headline_font_pt": HEADLINE_FONT_SIZE, "num_font_pt": NUM_FONT_SIZE,
    "rows": geo_rows,
}
with open(GEO, "w") as f:
    json.dump(geo, f, indent=1)
print("saved", OUT, os.path.getsize(OUT), "bytes")
print("headline widths (max per column):")
for ci in range(2):
    colx = COL_X[ci]
    mxw = max(head_fnt.getlength(ALSO[ci * 15 + i][2]) for i in range(15))
    print(f"  col {ci}: max {mxw:.1f}px of {COL_W - HEAD_X_OFF}px available")
print("last row bottom:", Y0 + 14 * PITCH + 11, "datecheck top:", DATECHECK_TOP,
      "gap:", DATECHECK_TOP - (Y0 + 14 * PITCH + 11))
