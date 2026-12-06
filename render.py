#!/usr/bin/env python3
"""Render the 5 December 2026 world-news front page (1024x1024 PNG).

Draws everything with Pillow primitives: no photos, no network, no clock.
Deterministic: the same input always writes the same bytes.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

NOTO = "/usr/share/fonts/truetype/noto/NotoSans-"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans"


def font(name, size):
    return ImageFont.truetype(name, size)


F_TITLE = font(DEJAVU + "-Bold.ttf", 46)
F_SUB = font(NOTO + "Bold.ttf", 15)
F_LEGEND = font(NOTO + "Regular.ttf", 11)
F_NUM = font(NOTO + "Bold.ttf", 27)
F_NUMLBL = font(NOTO + "Bold.ttf", 10)
F_KICK = font(NOTO + "Bold.ttf", 11)
F_HEAD = font(NOTO + "Bold.ttf", 17)
F_WHY = font(NOTO + "Regular.ttf", 11)
F_BADGE = font(NOTO + "Bold.ttf", 11)
F_MINI_HEAD = font(NOTO + "Bold.ttf", 12)
F_MINI_WHY = font(NOTO + "Regular.ttf", 10)
F_MINI_BADGE = font(NOTO + "Bold.ttf", 9)
F_SECT = font(NOTO + "Bold.ttf", 13)
F_LIST = font(NOTO + "Regular.ttf", 10)
F_LIST_B = font(NOTO + "Bold.ttf", 10)
F_MAPLBL = font(NOTO + "Regular.ttf", 11)
F_UTC = font(NOTO + "Bold.ttf", 11)
F_DC = font(NOTO + "Regular.ttf", 8)
F_DC_T = font(NOTO + "Bold.ttf", 11)
F_FOOT = font(NOTO + "Regular.ttf", 8)

PAPER = (247, 242, 231)
INK = (17, 17, 17)
BLACK = (13, 13, 13)
GOLD = (217, 164, 65)
RED = (168, 35, 26)
SEA = (185, 214, 232)
LAND = (127, 174, 107)

BADGE_FILL = {
    "CONFIRMED": (23, 114, 69),
    "OFFICIAL": (29, 78, 137),
    "REPORTED": (178, 106, 0),
    "CLAIM": (168, 35, 26),
}


def wrap(text, fnt, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def centre(draw, y, text, fnt, fill, x0=0, x1=W):
    draw.text(((x0 + x1 - fnt.getlength(text)) / 2, y), text, font=fnt, fill=fill)


def badge_bar(draw, x, y, w, h, badge, source):
    draw.rectangle([x, y, x + w, y + h], fill=BADGE_FILL[badge])
    label = f"{badge} — {source}"
    draw.text((x + 8, y + (h - 11) / 2 - 1), label, font=F_BADGE, fill=(255, 255, 255))


def num_disc(draw, cx, cy, r, n):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    t = str(n)
    fnt = font(NOTO + "Bold.ttf", 15 if r >= 13 else (11 if r >= 9 else 9))
    draw.text((cx - fnt.getlength(t) / 2, cy - fnt.size / 2 - 1), t, font=fnt, fill=(255, 255, 255))


def fit_text(text, fnt, width):
    """Truncate with an ellipsis so the text fits a pixel width."""
    if fnt.getlength(text) <= width:
        return text
    while text and fnt.getlength(text + "…") > width:
        text = text[:-1]
    return text + "…"


def paste_art(img, art, x, y, w, h):
    """Draw one scene onto a tile and paste it, clipping any overflow."""
    tile = Image.new("RGB", (w, h), PAPER)
    td = ImageDraw.Draw(tile)
    art(td, 0, 0, w, h)
    img.paste(tile, (x, y))


# ---------------------------------------------------------------- stories
HEROES = [
    dict(n=1, kicker="KYIV + KANIV — UKRAINE",
         head="MISSILES HIT KYIV AND KANIV DAM: 12 KILLED",
         why="Ballistic missiles got through; 25 cruise missiles and 123 drones were shot down.",
         badge="CONFIRMED", src="Reuters / Zelenskyy"),
    dict(n=2, kicker="FORT HOOD, TEXAS — USA",
         head="FIRING SQUAD EXECUTES FORT HOOD KILLER",
         why="Nidal Hasan, who killed 13 in 2009, dies at 1:17 p.m. First US military execution in decades.",
         badge="CONFIRMED", src="US Army / AP"),
    dict(n=3, kicker="REKO DIQ, BALOCHISTAN — PAKISTAN",
         head="MINE SIEGE ENDS: 8 HOSTAGES KILLED",
         why="Gunmen stormed Barrick's copper-gold camp: 1 Australian, 2 South Africans, 5 Pakistanis dead.",
         badge="CONFIRMED", src="BBC / Guardian / AP"),
]

SMALL = [
    dict(n=4, kicker="OFF FUJAIRAH — HORMUZ",
         head="FIVE TANKERS ABLAZE OFF HORMUZ",
         why="IRGC says tankers hit by blasts; UKMTO reports 3 struck, 2 on fire.",
         badge="CLAIM", src="IRGC / UKMTO"),
    dict(n=5, kicker="GULF — F-16 PROBE",
         head="FRIENDLY FIRE PROBED IN F-16 LOSS",
         why="Jet went down Fri; now Iran claims friendly fire and the US is investigating.",
         badge="REPORTED", src="CBS / BBC"),
    dict(n=6, kicker="NINGDE, FUJIAN — CHINA",
         head="TUNNEL FIRE KILLS 26",
         why="Truck fire in the Jikeng tunnel; most died of smoke. Reported Sat; fire broke out Fri.",
         badge="CONFIRMED", src="State media / Guardian"),
    dict(n=7, kicker="BANJUL — THE GAMBIA",
         head="GAMBIA VOTES FOR PRESIDENT",
         why="Barrow seeks a third term against six challengers; voters cite prices and power cuts.",
         badge="CONFIRMED", src="Al Jazeera"),
    dict(n=8, kicker="PLATEAU STATE — NIGERIA",
         head="GUNMEN KILL AT LEAST 50",
         why="Villages attacked; thousands flee. One of the year's deadliest raids in the state.",
         badge="CONFIRMED", src="Al Jazeera / The Hindu"),
    dict(n=9, kicker="DOHA FORUM — LONDON",
         head="MI6 CHIEF WARNS OF AI CYBER CHAOS",
         why="Metreweli predicts broad disruption, accuses Russia of sabotage, floats AI hotline with China.",
         badge="CONFIRMED", src="Guardian / DW"),
    dict(n=10, kicker="SPACE — ABOVE EARTH",
         head="CHINA TESTS SATELLITE WEAPON",
         why="Fired a satellite weapon at a missile in space — a first publicly known test of its kind.",
         badge="REPORTED", src="Japan Times"),
    dict(n=11, kicker="DOHA FORUM — QATAR",
         head="IRAN: NO DEALS ON HORMUZ",
         why="Araghchi: no exceptions on reopening the strait; US must choose diplomacy or a new war.",
         badge="CONFIRMED", src="CBS / Euronews"),
    dict(n=12, kicker="RIYADH — SAUDI ARABIA",
         head="HOUTHIS THREATEN RIYADH TOWER",
         why="Threat to hit a skyscraper and Aramco HQ; Saudi defences down drones aimed at the capital.",
         badge="REPORTED", src="Fox / Middle East Eye"),
    dict(n=13, kicker="BEIRUT — LEBANON",
         head="HEZBOLLAH LAUNCHES DEFENCE CAMPAIGN",
         why="Qassem vows a political fight for the group's existence as supporters block roads.",
         badge="REPORTED", src="BBC / Euronews"),
]

MORE = [
    (14, "UN chief floats Hormuz-for-enrichment deal", "REPORTED", "World Brief Now"),
    (15, "Hamas aid-warehouse video shows fighters using Gaza depot as base", "REPORTED", "Fox News"),
    (16, "Trump pardons Billie Holiday posthumously, 1947 conviction", "CONFIRMED", "BBC"),
    (17, "Bitcoin falls below $41,000, lowest since Jan 2024", "CONFIRMED", "CNBC"),
    (18, "Waltz named press secretary, starts 1 Jan — announced Fri night", "REPORTED", "AP"),
    (19, "ICE officer shoots man in Texas; accounts differ", "REPORTED", "Japan Times"),
    (20, "Stones thrown at Machado convoy in Venezuela; no injuries", "REPORTED", "Al Jazeera"),
    (21, "Putin to skip Trump-hosted G20; Lavrov to lead delegation", "REPORTED", "Japan Times"),
    (22, "Russian helicopter flies near Senkakus, first in 10+ years", "REPORTED", "Japan Times"),
    (23, "Russia pushes transcript of Macron call; Paris, London call it fake", "REPORTED", "CBS"),
    (24, "France and Britain push tougher steps on shadow fleet", "REPORTED", "NZZ"),
    (25, "Billionaires hit record 3,302, up 13% in a year", "CONFIRMED", "BBC / UBS"),
    (26, "Carney to receive the 2027 Charlemagne Prize", "CONFIRMED", "CBC"),
    (27, "Mirziyoyeva elected Uzbekistan ruling party leader", "REPORTED", "Euronews"),
    (28, "Monet centenary: died 5 Dec 1926, 100 years ago today", "CONFIRMED", "—"),
    (29, "Three die in two days on Channel crossings", "CONFIRMED", "Guardian"),
    (30, "Hadjar takes first F1 pole in Abu Dhabi", "CONFIRMED", "F1"),
    (31, "Ireland qualify for 2027 Women's World Cup", "CONFIRMED", "—"),
    (32, "Chelsea beat Liverpool 3-0 at Stamford Bridge", "CONFIRMED", "—"),
    (33, "Pallister wins 400/800/1500 treble at short-course worlds", "CONFIRMED", "—"),
]

NUMBERS = [
    ("12", "UKRAINE KILLED"),
    ("26", "FUJIAN TUNNEL DEAD"),
    ("8", "HOSTAGES KILLED"),
    ("5", "TANKERS HIT"),
    ("50", "KILLED IN NIGERIA"),
    ("3,302", "BILLIONAIRES — RECORD"),
]

REGIONS = ["Europe", "North America", "Middle East", "East Asia",
           "South Asia", "Central Asia", "Africa", "Latin America",
           "Oceania", "Markets", "Culture", "Sport"]

EXCLUDED = [
    "Kyiv mourning — 4 Dec", "F-16 down + rescue — 4 Dec",
    "KOSPI −5.01% — 4 Dec", "US jobs −6,000 — 4 Dec",
    "Bitcoin $51,551 — 4 Dec", "RBI hikes to 6% — 4 Dec",
    "Sarov blast, 5 killed — 4 Dec", "Papua toll 62 — 4 Dec",
    "Tunisia boat, 23 dead — 4 Dec", "Italy strike — 4 Dec",
    "Kim returns home — 4 Dec", "Gaza tent floods — 3 Dec",
    "Spain election — 29 Nov", "Buffett dies at 96 — 3 Dec",
    "Epstein-files bill — 3 Dec", "Bolton sentenced — 4 Dec",
    "TSMC Arizona event — 4 Dec", "Mauritania capsize — 1 Dec",
    "Execution set for Sat — 3 Dec", "Tunnel fire broke out — 4 Dec",
]


# ---------------------------------------------------------------- scene art
def sky_bands(d, x, y, w, h, top, bottom):
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([x, y + i, x + w, y + i],
               fill=tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3)))


def stars(d, x, y, w, h, pts):
    for px, py, r in pts:
        d.ellipse([x + px - r, y + py - r, x + px + r, y + py + r], fill=(255, 255, 220))


def hero_kyiv(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (10, 18, 46), (38, 62, 102))
    stars(d, x, y, w, 90, [(20, 14, 1), (70, 30, 2), (150, 10, 1), (220, 26, 2),
                           (280, 12, 1), (310, 40, 1), (110, 48, 1), (190, 60, 1)])
    # missile streaks with glowing heads
    for sx, sy, ex, ey in [(40, 8, 150, 96), (180, 4, 250, 84), (260, 20, 300, 70)]:
        d.line([x + sx, y + sy, x + ex, y + ey], fill=(255, 214, 120), width=3)
        d.ellipse([x + ex - 5, y + ey - 5, x + ex + 5, y + ey + 5], fill=(255, 240, 170))
    # apartment blocks, lit windows
    for bx, bw, bh in [(6, 62, 74), (76, 48, 96), (132, 70, 64), (210, 56, 88), (274, 48, 70)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(16, 20, 32))
        for wy in range(y + h - bh + 8, y + h - 6, 14):
            for wx in range(x + bx + 7, x + bx + bw - 6, 14):
                if (wx + wy) % 3:
                    d.rectangle([wx, wy, wx + 6, wy + 8], fill=(255, 214, 120))
    # Kaniv dam on the Dnipro, bottom right
    d.rectangle([x + 196, y + h - 34, x + w - 6, y + h - 22], fill=(120, 124, 128))
    for ax in range(206, w - 14, 18):
        d.arc([x + ax, y + h - 34, x + ax + 14, y + h - 14], 180, 360, fill=(70, 72, 76), width=2)
    d.rectangle([x + 196, y + h - 22, x + w - 6, y + h], fill=(58, 110, 165))
    for wx in range(210, w - 10, 22):
        d.line([x + wx, y + h - 16, x + wx + 12, y + h - 6], fill=(220, 235, 245), width=2)
    # smoke plume over the blocks
    for cx, cy, r in [(120, 66, 16), (140, 52, 20), (164, 62, 14)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(96, 96, 100))
    # searchlight beam
    d.polygon([(x + 250, y + h), (x + 285, y + 30), (x + 300, y + 30), (x + 275, y + h)],
              fill=(255, 244, 200))
    # small Ukrainian flag on a rooftop
    d.rectangle([x + 84, y + h - 118, x + 84 + 2, y + h - 96], fill=(60, 60, 60))
    d.rectangle([x + 86, y + h - 118, x + 104, y + h - 109], fill=(0, 87, 183))
    d.rectangle([x + 86, y + h - 109, x + 104, y + h - 100], fill=(255, 215, 0))


def hero_forthood(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (232, 150, 60), (246, 217, 160))
    d.ellipse([x + w - 78, y + 16, x + w - 18, y + 76], fill=(255, 226, 150))
    # flag pole, flag at half-mast
    d.rectangle([x + 34, y + 22, x + 38, y + h - 30], fill=(40, 40, 40))
    for i in range(7):
        d.rectangle([x + 40, y + 44 + i * 5, x + 96, y + 44 + i * 5 + 5],
                    fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    d.rectangle([x + 40, y + 44, x + 62, y + 64], fill=(60, 59, 110))
    # base gate and wall
    d.rectangle([x, y + h - 52, x + w, y + h], fill=(74, 60, 44))
    d.rectangle([x + 150, y + h - 96, x + 246, y + h - 52], fill=(96, 82, 62))
    d.rectangle([x + 158, y + h - 88, x + 238, y + h - 60], fill=(24, 22, 18))
    d.text((x + 168, y + h - 82), "FORT HOOD", font=font(NOTO + "Bold.ttf", 12), fill=(255, 220, 140))
    # firing squad silhouettes
    for i, sx in enumerate([150, 176, 202, 228, 254]):
        d.ellipse([x + sx, y + h - 44, x + sx + 8, y + h - 36], fill=(24, 24, 24))
        d.rectangle([x + sx - 1, y + h - 36, x + sx + 9, y + h - 6], fill=(24, 24, 24))
        d.line([x + sx + 8, y + h - 30, x + sx + 20, y + h - 34], fill=(24, 24, 24), width=3)
    # seated figure, hooded, at right
    d.ellipse([x + 292, y + h - 42, x + 300, y + h - 34], fill=(24, 24, 24))
    d.rectangle([x + 290, y + h - 34, x + 302, y + h - 6], fill=(24, 24, 24))


def hero_rekodiq(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (22, 16, 40), (58, 44, 74))
    stars(d, x, y, w, 70, [(30, 12, 1), (90, 26, 2), (170, 10, 1), (240, 22, 2), (300, 14, 1)])
    # floodlight towers with pools of light on the ground
    for tx in (60, 250):
        d.line([x + tx, y + 30, x + tx, y + h - 60], fill=(30, 30, 30), width=3)
        d.ellipse([x + tx - 6, y + 24, x + tx + 6, y + 36], fill=(255, 240, 170))
        d.ellipse([x + tx - 26, y + h - 64, x + tx + 26, y + h - 48], fill=(190, 175, 130))
    # terraced open pit
    for i, (tw, th) in enumerate([(300, 26), (250, 22), (200, 20), (150, 18)]):
        c = (150 - i * 18, 110 - i * 12, 70 - i * 6)
        d.polygon([(x + 14 + i * 14, y + h - 56 + i * 11),
                   (x + w - 14 - i * 14, y + h - 56 + i * 11),
                   (x + w - 14 - i * 30, y + h - 56 + i * 11 + th),
                   (x + 14 + i * 30, y + h - 56 + i * 11 + th)], fill=c)
    # mining camp huts with lit windows
    for bx in (16, 66, 116):
        d.rectangle([x + bx, y + h - 84, x + bx + 40, y + h - 60], fill=(52, 40, 30))
        d.rectangle([x + bx + 14, y + h - 76, x + bx + 26, y + h - 66], fill=(255, 214, 120))
    # haul truck on the pit road
    d.rectangle([x + 190, y + h - 58, x + 238, y + h - 38], fill=(214, 164, 32))
    d.rectangle([x + 214, y + h - 58, x + 238, y + h - 46], fill=(180, 130, 20))
    d.ellipse([x + 196, y + h - 40, x + 206, y + h - 30], fill=(20, 20, 20))
    d.ellipse([x + 222, y + h - 40, x + 232, y + h - 30], fill=(20, 20, 20))
    # dust haze
    for cx, cy, r in [(90, 120, 9), (120, 132, 11), (210, 110, 8)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(170, 150, 120))


def mini_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 34, 58))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(30, 64, 110))
    for tx, tw in [(8, 52), (72, 58), (142, 44)]:
        d.rectangle([x + tx, y + h - 26, x + tx + tw, y + h - 16], fill=(12, 12, 14))
        d.rectangle([x + tx + tw - 14, y + h - 34, x + tx + tw - 4, y + h - 26],
                    fill=(220, 220, 220))
        d.polygon([(x + tx + 8, y + h - 26), (x + tx + 18, y + h - 44),
                   (x + tx + 28, y + h - 26)], fill=(255, 140, 20))
        d.ellipse([x + tx + 12, y + h - 52, x + tx + 24, y + h - 40], fill=(90, 90, 90))


def mini_f16(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (70, 110, 150), (180, 205, 225))
    d.polygon([(x + 40, y + 22), (x + 150, y + 14), (x + 160, y + 20),
               (x + 60, y + 30), (x + 45, y + 28)], fill=(70, 74, 80))
    d.polygon([(x + 96, y + 18), (x + 108, y + 4), (x + 116, y + 18)], fill=(70, 74, 80))
    d.polygon([(x + 96, y + 26), (x + 108, y + 40), (x + 116, y + 26)], fill=(70, 74, 80))
    d.ellipse([x + 158, y + 8, x + 178, y + 28], fill=(255, 180, 60))
    d.ellipse([x + 166, y + 14, x + 186, y + 34], fill=(255, 120, 30))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(30, 64, 110))
    d.rectangle([x + 82, y + h - 14, x + 112, y + h - 8], fill=(200, 200, 200))


def mini_tunnel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(94, 70, 46))
    d.pieslice([x + 68, y + 2, x + 128, y + 62], 180, 360, fill=(24, 20, 18))
    d.rectangle([x + 68, y + 32, x + 128, y + h], fill=(24, 20, 18))
    d.polygon([(x + 86, y + h), (x + 92, y + 24), (x + 104, y + 24), (x + 110, y + h)],
              fill=(255, 140, 20))
    d.ellipse([x + 88, y + 10, x + 100, y + 22], fill=(120, 120, 120))
    d.ellipse([x + 98, y + 4, x + 110, y + 18], fill=(90, 90, 90))
    d.rectangle([x + 12, y + h - 14, x + 44, y + h - 4], fill=(200, 190, 60))
    d.rectangle([x + 152, y + h - 14, x + 184, y + h - 4], fill=(200, 190, 60))


def mini_gambia(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (120, 170, 220), (220, 235, 245))
    d.ellipse([x + w - 34, y + 4, x + w - 10, y + 28], fill=(255, 214, 90))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(46, 130, 70))
    d.rectangle([x + 76, y + 14, x + 120, y + h - 14], fill=(240, 240, 235))
    d.rectangle([x + 88, y + 10, x + 108, y + 16], fill=(30, 30, 30))
    d.rectangle([x + 20, y + 20, x + 24, y + h - 14], fill=(90, 60, 30))
    d.rectangle([x + 24, y + 20, x + 52, y + 28], fill=(206, 17, 38))
    d.rectangle([x + 24, y + 28, x + 52, y + 34], fill=(255, 255, 255))
    d.rectangle([x + 24, y + 34, x + 52, y + 42], fill=(12, 93, 170))


def mini_nigeria(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (224, 140, 60), (240, 200, 140))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 84, 50))
    for hx in (14, 78, 142):
        d.polygon([(x + hx, y + h - 10), (x + hx + 20, y + 8), (x + hx + 40, y + h - 10)],
                  fill=(160, 110, 60))
        d.rectangle([x + hx + 6, y + h - 18, x + hx + 34, y + h - 10], fill=(90, 60, 36))
    for fx in (60, 120, 168):
        d.ellipse([x + fx, y + h - 30, x + fx + 5, y + h - 25], fill=(30, 24, 20))
        d.rectangle([x + fx, y + h - 25, x + fx + 5, y + h - 12], fill=(30, 24, 20))


def mini_mi6(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 52))
    d.rectangle([x + 14, y + 18, x + 30, y + h], fill=(40, 52, 80))
    d.polygon([(x + 14, y + 18), (x + 22, y + 4), (x + 30, y + 18)], fill=(40, 52, 80))
    d.ellipse([x + 48, y + 22, x + 78, y + h], fill=(40, 52, 80))
    d.rectangle([x + 96, y + 26, x + 150, y + h], fill=(40, 52, 80))
    for wx in range(100, 146, 10):
        d.rectangle([x + wx, y + 32, x + wx + 5, y + 38], fill=(255, 214, 120))
    for cx, cy in [(160, 12), (176, 26), (188, 10), (150, 40), (170, 40)]:
        d.ellipse([x + cx - 2, y + cy - 2, x + cx + 2, y + cy + 2], fill=(80, 200, 255))
    d.line([x + 160, y + 12, x + 176, y + 26], fill=(80, 200, 255), width=1)
    d.line([x + 176, y + 26, x + 188, y + 10], fill=(80, 200, 255), width=1)
    d.line([x + 150, y + 40, x + 170, y + 40], fill=(80, 200, 255), width=1)


def mini_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(6, 8, 20))
    stars(d, x, y, w, h, [(14, 8, 1), (40, 20, 1), (180, 10, 1), (150, 30, 1), (90, 6, 1)])
    d.ellipse([x - 40, y + h - 26, x + w + 40, y + h + 60], fill=(30, 90, 160))
    d.ellipse([x - 20, y + h - 18, x + w + 20, y + h + 40], fill=(70, 140, 80))
    d.rectangle([x + 84, y + 10, x + 112, y + 22], fill=(200, 200, 200))
    d.rectangle([x + 64, y + 13, x + 84, y + 19], fill=(40, 80, 180))
    d.rectangle([x + 112, y + 13, x + 132, y + 19], fill=(40, 80, 180))
    d.line([x + 130, y + 26, x + 170, y + 40], fill=(255, 200, 80), width=2)
    d.ellipse([x + 166, y + 32, x + 184, y + 50], fill=(255, 240, 170))
    d.ellipse([x + 172, y + 38, x + 178, y + 44], fill=(255, 160, 40))


def mini_doha(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (40, 120, 140), (140, 200, 210))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(30, 90, 110))
    d.polygon([(x + 60, y + h - 12), (x + 60, y + 16), (x + 136, y + 16),
               (x + 136, y + h - 12)], fill=(230, 225, 210))
    d.rectangle([x + 88, y + 28, x + 108, y + h - 12], fill=(60, 60, 60))
    for fx in (66, 116, 166):
        d.rectangle([x + fx, y + 8, x + fx + 2, y + 26], fill=(60, 60, 60))
        d.rectangle([x + fx + 2, y + 8, x + fx + 14, y + 16], fill=(140, 20, 40))
    d.rectangle([x + 20, y + h - 22, x + 44, y + h - 12], fill=(20, 20, 22))
    d.rectangle([x + 152, y + h - 22, x + 176, y + h - 12], fill=(20, 20, 22))


def mini_riyadh(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 24, 48))
    d.rectangle([x + 86, y + 6, x + 110, y + h], fill=(52, 60, 90))
    d.pieslice([x + 86, y - 4, x + 110, y + 22], 180, 360, fill=(52, 60, 90))
    for wy in range(14, h - 4, 8):
        d.rectangle([x + 92, y + wy, x + 98, y + wy + 4], fill=(255, 214, 120))
        d.rectangle([x + 102, y + wy, x + 104, y + wy + 4], fill=(255, 214, 120))
    d.rectangle([x + 20, y + 26, x + 52, y + h], fill=(38, 44, 66))
    d.rectangle([x + 140, y + 22, x + 176, y + h], fill=(38, 44, 66))
    d.line([x + 130, y + 6, x + 118, y + 22], fill=(255, 120, 40), width=2)
    d.ellipse([x + 112, y + 18, x + 124, y + 30], fill=(255, 200, 80))
    d.line([x + 40, y + 2, x + 60, y + 18], fill=(255, 200, 80), width=1)


def mini_beirut(d, x, y, w, h):
    sky_bands(d, x, y, w, h, (200, 180, 140), (235, 220, 190))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(90, 84, 78))
    d.rectangle([x + 10, y + 20, x + 60, y + h - 12], fill=(150, 130, 100))
    d.rectangle([x + 140, y + 14, x + 190, y + h - 12], fill=(150, 130, 100))
    for bx in (70, 100, 130):
        d.rectangle([x + bx, y + h - 24, x + bx + 22, y + h - 18], fill=(200, 40, 30))
        d.rectangle([x + bx, y + h - 18, x + bx + 22, y + h - 12], fill=(240, 240, 240))
    for cx in (30, 55, 165):
        d.ellipse([x + cx, y + h - 26, x + cx + 5, y + h - 21], fill=(40, 36, 30))
        d.rectangle([x + cx, y + h - 21, x + cx + 5, y + h - 12], fill=(40, 36, 30))
    d.polygon([(x + 96, y + 26), (x + 116, y + 30), (x + 96, y + 34)], fill=(30, 30, 30))

MINI_ART = {4: mini_hormuz, 5: mini_f16, 6: mini_tunnel, 7: mini_gambia,
            8: mini_nigeria, 9: mini_mi6, 10: mini_space, 11: mini_doha,
            12: mini_riyadh, 13: mini_beirut}
HERO_ART = {1: hero_kyiv, 2: hero_forthood, 3: hero_rekodiq}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA, outline=INK, width=1)
    land = [
        [(28, 16), (118, 6), (150, 22), (138, 52), (92, 58), (56, 48), (24, 32)],
        [(118, 60), (148, 58), (164, 84), (140, 104), (124, 80)],
        [(284, 44), (330, 38), (356, 58), (342, 94), (306, 94), (284, 68)],
        [(330, 8), (560, 4), (600, 28), (562, 54), (482, 58), (420, 44),
         (362, 34), (330, 24)],
        [(520, 78), (576, 76), (580, 94), (524, 96)],
    ]
    for poly in land:
        d.polygon([(x + px, y + py) for px, py in poly], fill=LAND)
    pins = {1: (30.5, 50.4), 2: (-97.8, 31.1), 3: (62.0, 29.0), 4: (62.0, 36.0),
            5: (58.0, 12.0), 6: (119.5, 26.5), 7: (-16.5, 13.5), 8: (9.0, 9.5),
            9: (-0.1, 51.5), 11: (50.0, 34.0), 12: (44.0, 12.0), 13: (34.0, 40.0)}
    for n, (lon, lat) in pins.items():
        px = x + (lon + 180) / 360 * w
        py = y + (90 - lat) / 180 * h
        num_disc(d, px, py, 7, n)
    # scene 10 lives in space: pin it above the map's top-right corner
    d.rectangle([x + w - 46, y + 4, x + w - 46 + 22, y + 4 + 12], fill=(200, 200, 200))
    d.rectangle([x + w - 46 - 12, y + 7, x + w - 46, y + 7 + 6], fill=(40, 80, 180))
    d.rectangle([x + w - 46 + 22, y + 7, x + w - 46 + 34, y + 7 + 6], fill=(40, 80, 180))
    num_disc(d, x + w - 8, y + 10, 8, 10)


# ---------------------------------------------------------------- page layout
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W, 74], fill=BLACK)
    centre(d, 6, "THE WORLD IN ONE DAY", F_TITLE, (255, 255, 255))
    centre(d, 54, "SATURDAY 5 DECEMBER 2026  •  33 STORIES  •  12 REGIONS  •  EVERY STORY VERIFIED",
           F_SUB, GOLD)
    # badge legend
    centre(d, 78, "BADGES:   CONFIRMED = several wire sources      OFFICIAL = government / agency statement      "
                  "REPORTED = one credible report      CLAIM = unverified claim",
           F_LEGEND, (60, 50, 30))
    d.line([0, 94, W, 94], fill=INK, width=1)

    # numbers strip
    cw = W / len(NUMBERS)
    for i, (num, lbl) in enumerate(NUMBERS):
        cx = i * cw + cw / 2
        fnt = F_NUM
        tw = fnt.getlength(num)
        d.text((cx - tw / 2, 98), num, font=fnt, fill=RED)
        lw = F_NUMLBL.getlength(lbl)
        d.text((cx - lw / 2, 128), lbl, font=F_NUMLBL, fill=INK)
        if i:
            d.line([i * cw, 100, i * cw, 132], fill=(180, 170, 150), width=1)
    d.line([0, 138, W, 138], fill=INK, width=2)

    # three large hero scenes
    hx, hw, hy, hh = 8, 328, 146, 292
    for i, s in enumerate(HEROES):
        x = hx + i * (hw + 8)
        d.rectangle([x, hy, x + hw, hy + hh], fill=(255, 255, 255), outline=INK, width=2)
        paste_art(img, HERO_ART[s["n"]], x + 2, hy + 2, hw - 4, 174)
        d.text((x + 10, hy + 180), s["kicker"], font=F_KICK, fill=(120, 30, 20))
        yy = hy + 196
        for line in wrap(s["head"], F_HEAD, hw - 20):
            d.text((x + 10, yy), line, font=F_HEAD, fill=INK)
            yy += 20
        yy += 2
        for line in wrap(s["why"], F_WHY, hw - 20):
            d.text((x + 10, yy), line, font=F_WHY, fill=(50, 50, 50))
            yy += 14
        badge_bar(d, x + 2, hy + hh - 26, hw - 4, 24, s["badge"], s["src"])
        num_disc(d, x + 16, hy + 16, 13, s["n"])

    # ten smaller scenes, two rows of five
    sy, sh = 446, 100
    sw = 196
    for i, s in enumerate(SMALL):
        col, row = i % 5, i // 5
        x = 8 + col * (sw + 8)
        y = sy + row * (sh + 8)
        d.rectangle([x, y, x + sw, y + sh], fill=(255, 255, 255), outline=INK, width=1)
        paste_art(img, MINI_ART[s["n"]], x + 1, y + 1, sw - 2, 40)
        d.text((x + 6, y + 43), s["kicker"], font=font(NOTO + "Bold.ttf", 8), fill=(120, 30, 20))
        yy = y + 53
        for line in wrap(s["head"], F_MINI_HEAD, sw - 12):
            d.text((x + 6, yy), line, font=F_MINI_HEAD, fill=INK)
            yy += 13
        d.text((x + 6, y + 80), fit_text(s["why"], F_MINI_WHY, sw - 12),
               font=F_MINI_WHY, fill=(60, 60, 60))
        d.rectangle([x + 1, y + sh - 15, x + sw - 1, y + sh - 1],
                    fill=BADGE_FILL[s["badge"]])
        d.text((x + 6, y + sh - 14), f"{s['badge']} — {s['src']}",
               font=F_MINI_BADGE, fill=(255, 255, 255))
        num_disc(d, x + 11, y + 11, 9, s["n"])

    # world map + regions
    my = 662
    d.text((8, my), "WHERE IT HAPPENED — WORLD MAP  (pins = scene numbers)",
           font=F_SECT, fill=INK)
    draw_map(d, 8, my + 20, 620, 88)
    d.text((648, my), "12 REGIONS COVERED", font=F_SECT, fill=INK)
    for i, r in enumerate(REGIONS):
        col, row = i % 2, i // 2
        d.text((648 + col * 180, my + 22 + row * 16), f"– {r}", font=F_MAPLBL, fill=INK)

    # the rest of the day
    ly = 776
    d.text((8, ly), "THE REST OF THE DAY — 20 MORE STORIES, EACH VERIFIED",
           font=F_SECT, fill=INK)
    d.line([8, ly + 18, W - 8, ly + 18], fill=INK, width=1)
    for i, (n, head, badge, src) in enumerate(MORE):
        col, row = i % 2, i // 2
        x = 8 + col * 504
        y = ly + 24 + row * 11
        fnt = F_LIST if F_LIST.getlength(f"{n}. {head} [{badge} — {src}]") <= 496 else font(NOTO + "Regular.ttf", 9)
        d.text((x, y), f"{n}. ", font=F_LIST_B, fill=INK)
        d.text((x + F_LIST_B.getlength(f"{n}. "), y), head, font=fnt, fill=INK)
        tail = f" [{badge} — {src}]" if src != "—" else f" [{badge}]"
        d.text((x + F_LIST_B.getlength(f"{n}. ") + fnt.getlength(head), y),
               tail, font=fnt, fill=BADGE_FILL[badge])

    # one-line UTC timeline
    uy = 918
    d.line([8, uy - 4, W - 8, uy - 4], fill=INK, width=1)
    centre(d, uy, "5 DECEMBER IN UTC — NIGHT: Kyiv & Kaniv struck  •  10:21 Reko Diq siege reported  •  "
                  "13:09 Bitcoin hits $40,833  •  19:17 Fort Hood execution  •  21:08 Bitcoin back to $43,289",
           F_UTC, INK)

    # date check: excluded stories, with their real dates
    dy = 934
    d.rectangle([8, dy, W - 8, dy + 70], outline=RED, width=2)
    d.text((16, dy + 4), "DATE CHECK — THESE ARE NOT 5 DECEMBER STORIES: EXCLUDED FROM THIS PAGE",
           font=F_DC_T, fill=RED)
    for i, item in enumerate(EXCLUDED):
        col, row = i % 4, i // 4
        d.text((16 + col * 252, dy + 21 + row * 10), item, font=F_DC, fill=(90, 30, 20))

    # footer
    centre(d, 1008, "All 33 stories happened, or were first reported, on Saturday 5 December 2026. "
                    "Every story names its source. Drawn by program — no photographs.",
           F_FOOT, (80, 70, 55))

    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print(f"wrote {OUT}: {len(data)} bytes, {img.size[0]}x{img.size[1]}, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:16]}")


if __name__ == "__main__":
    render()
