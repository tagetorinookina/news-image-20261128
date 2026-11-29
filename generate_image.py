#!/usr/bin/env python3
"""World News in One Image - 28 November 2026.

Draws a 1024x1024 front page: a dotted world map with six main story
cards joined to map pins by gold leader lines, plus a dense block of
one-line stories underneath. Deterministic: fixed seed, no clocks,
no network. Output: image.png next to this file.
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = Path(__file__).with_name("image.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = f"{FONT_DIR}/DejaVuSans-Bold.ttf"
REG = f"{FONT_DIR}/DejaVuSans.ttf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

INK = (242, 245, 249)
SUB = (169, 188, 212)
GOLD = (232, 182, 76)
CARD_BG = (20, 36, 58)
CARD_EDGE = (47, 74, 106)
DOT = (96, 128, 164)
PIN_TXT = (16, 26, 40)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap against a pixel width."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else f"{cur} {word}"
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def emoji_tile(draw_img, glyph, size=34):
    """Render one Noto Color Emoji glyph onto a transparent tile."""
    tile = Image.new("RGBA", (144, 144), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.text((8, 8), glyph, font=font(EMOJI_FONT, 109), embedded_color=True)
    return tile.resize((size, size), Image.LANCZOS)


# Coarse land map: 26 rows (lat 80 .. -57) x 80 cols (lon -180 .. 180).
# Each row lists inclusive column spans that are land.
LAND = [
    [(4, 8), (12, 16), (52, 58), (62, 68), (72, 76)],
    [(3, 10), (14, 20), (50, 60), (64, 74)],
    [(3, 14), (18, 24), (38, 42), (46, 76)],
    [(3, 15), (19, 25), (38, 44), (45, 77)],
    [(4, 16), (20, 26), (38, 45), (46, 78)],
    [(5, 17), (21, 27), (37, 46), (47, 77)],
    [(6, 18), (22, 28), (37, 45), (48, 74)],
    [(7, 19), (23, 28), (37, 44), (47, 72), (69, 71)],
    [(8, 19), (24, 27), (37, 46), (47, 70), (69, 70)],
    [(9, 18), (24, 26), (37, 48), (49, 68)],
    [(10, 16), (36, 49), (50, 66), (67, 67)],
    [(11, 15), (37, 50), (54, 64)],
    [(12, 14), (38, 50), (56, 63)],
    [(23, 27), (38, 49), (57, 64), (62, 68)],
    [(23, 29), (39, 48), (60, 70)],
    [(24, 30), (39, 47), (61, 71)],
    [(24, 30), (40, 46), (63, 70)],
    [(25, 30), (40, 46), (66, 72)],
    [(25, 30), (41, 45), (65, 73)],
    [(26, 30), (41, 44), (66, 73)],
    [(26, 29), (41, 43), (67, 72)],
    [(26, 28), (76, 77)],
    [(26, 27), (75, 76)],
    [(26, 27)],
    [(26, 27)],
    [(26, 26)],
]

MAP_X, MAP_Y, MAP_W, MAP_H = 48, 274, 928, 274
COLS, ROWS = 80, 26


def pin_xy(lon, lat):
    x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y + (80.0 - lat) / 137.0 * MAP_H
    return x, y


# number, city, headline, sub, emoji, lon, lat, card slot
STORIES = [
    (1, "MYANMAR", "Airstrikes hit wedding and school",
     "Dozens killed as junta jets strike civilian sites",
     "\U0001F4A5", 96.2, 21.5, "bottom-right"),
    (2, "TAIPEI · TAIWAN", "Ruling DPP surges in local polls",
     "Best result in a decade; seats nearly doubled",
     "\U0001F5F3\uFE0F", 121.0, 23.7, "top-4"),
    (3, "GAZA", "Strike on clinic kills two MSF staff",
     "WHO condemns the hit on a medical facility",
     "\U0001F3E5", 34.3, 31.4, "top-3"),
    (4, "AFGHANISTAN", "Blast near school kills 10 students",
     "More than 100 injured, officials say",
     "\U0001F392", 69.2, 34.5, "bottom-left"),
    (5, "FALKLANDS", "Argentina fails to block oil drilling",
     "Tribunal rejects bid to halt exploration",
     "\U0001F6E2\uFE0F", -59.0, -51.7, "top-2"),
    (6, "CALIFORNIA · US", "OpenAI counter-sues Apple",
     "Secrets allegedly taken via a former employee",
     "\u2696\uFE0F", -122.4, 37.8, "top-1"),
]

BRIEFS = [
    "Costa Rica bars UN rapporteur Albanese at airport",
    "El Ni\u00f1o floods swamp Peru & Ecuador; 34 dead in Ecuador",
    "Macy's parade returns for 100th year after storm delay",
    "WWE wrestler Bronson Reed dies aged 38",
    "Netanyahu floats rotation deal with rival Eisenkot",
    "Russia & Ukraine trade strikes on energy sites",
    "Peru army helicopter crash kills eight",
    "Two US jets clip wings at Reagan National; none hurt",
    "'Poison seller' Kenneth Law apologises in Canada court",
    "Paraguay arrests ex-minister over collapsed Ueno bank",
    "ACLU sues ICE over subpoenas, citing free speech",
    "Brentford rout Man Utd 4-0 in Pochettino home debut",
    "Guatemala climate migrants stranded by US crackdown",
    "NBC pulls ad urging end to US military aid for Israel",
    "Duterte murder trial to reopen drug-war wounds",
]


def background():
    img = Image.new("RGB", (W, H), (10, 22, 40))
    px = img.load()
    top, bot = (13, 27, 50), (8, 17, 33)
    for y in range(H):
        t = y / (H - 1)
        row = tuple(round(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = row
    rng = random.Random(20261128)
    d = ImageDraw.Draw(img)
    for _ in range(130):
        sx, sy = rng.randrange(W), rng.randrange(620)
        r = rng.choice((1, 1, 1, 2))
        d.ellipse([sx, sy, sx + r, sy + r], fill=(120, 145, 180))
    return img


def draw_map(d):
    d.rounded_rectangle([28, 264, 996, 560], 14, outline=(38, 60, 90), width=2)
    step_x = MAP_W / COLS
    step_y = MAP_H / ROWS
    for r, spans in enumerate(LAND):
        cy = MAP_Y + (r + 0.5) * step_y
        for a, b in spans:
            for c in range(a, b + 1):
                cx = MAP_X + (c + 0.5) * step_x
                d.ellipse([cx - 2.6, cy - 2.6, cx + 2.6, cy + 2.6], fill=DOT)


def card_geometry():
    geo = {}
    top_y, card_h, card_w = 116, 140, 233
    for i, slot in enumerate(("top-1", "top-2", "top-3", "top-4")):
        geo[slot] = (28 + i * 245, top_y, card_w, card_h)
    geo["bottom-left"] = (28, 578, 474, 118)
    geo["bottom-right"] = (522, 578, 474, 118)
    return geo


def draw_card(img, d, story, geo):
    num, city, head, sub, glyph, lon, lat, slot = story
    x, y, w, h = geo[slot]
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=CARD_BG,
                        outline=CARD_EDGE, width=2)
    # number badge
    cx, cy, r = x + 27, y + 27, 14
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    nf = font(BOLD, 15)
    label = str(num)
    tw = d.textlength(label, font=nf)
    d.text((cx - tw / 2, cy - 9), label, font=nf, fill=PIN_TXT)
    # emoji tile beside the badge
    img.paste(emoji_tile(d, glyph), (x + 48, y + 10), emoji_tile(d, glyph))
    # city
    d.text((x + 90, y + 17), city, font=font(BOLD, 14), fill=(198, 214, 235))
    # headline and sub
    hf = font(BOLD, 19)
    lines = wrap(d, head, hf, w - 24)[:2]
    ty = y + 50
    for ln in lines:
        d.text((x + 12, ty), ln, font=hf, fill=INK)
        ty += 24
    sf = font(REG, 13)
    for ln in wrap(d, sub, sf, w - 24)[:2]:
        d.text((x + 12, ty + 2), ln, font=sf, fill=SUB)
        ty += 17
    # leader line + pin
    px_, py_ = pin_xy(lon, lat)
    anchor_x = min(max(px_, x + 20), x + w - 20)
    anchor_y = y + h if slot.startswith("top") else y
    d.line([anchor_x, anchor_y, px_, py_], fill=GOLD, width=2)
    pr = 12
    d.ellipse([px_ - pr, py_ - pr, px_ + pr, py_ + pr], fill=GOLD,
              outline=(10, 20, 36), width=2)
    tw = d.textlength(label, font=nf)
    d.text((px_ - tw / 2, py_ - 9), label, font=nf, fill=PIN_TXT)


def draw_briefs(d):
    y0 = 716
    d.text((28, y0), "ALSO TODAY", font=font(BOLD, 17), fill=GOLD)
    note = "15 more stories from Saturday's wires"
    nf = font(REG, 13)
    d.text((1024 - 28 - d.textlength(note, font=nf), y0 + 3), note,
           font=nf, fill=SUB)
    d.line([28, y0 + 28, 996, y0 + 28], fill=(52, 80, 116), width=2)
    bf = font(REG, 15)
    numf = font(BOLD, 15)
    col_x = (28, 524)
    col_w = 472
    per_col = 8
    for i, text in enumerate(BRIEFS):
        col = 0 if i < per_col else 1
        row = i if i < per_col else i - per_col
        x = col_x[col]
        y = y0 + 44 + row * 27
        tag = f"{i + 7}."
        d.text((x, y), tag, font=numf, fill=GOLD)
        off = d.textlength(tag, font=numf) + 7
        line = wrap(d, text, bf, col_w - off)[0]
        d.text((x + off, y), line, font=bf, fill=(219, 228, 240))


def main():
    img = background()
    d = ImageDraw.Draw(img)
    # header
    kick = "SATURDAY \u00b7 28 NOVEMBER 2026"
    kf = font(BOLD, 15)
    d.text(((W - d.textlength(kick, font=kf)) / 2, 24), kick, font=kf,
           fill=(148, 170, 198))
    title = "WORLD NEWS IN ONE IMAGE"
    tf = font(BOLD, 43)
    d.text(((W - d.textlength(title, font=tf)) / 2, 46), title, font=tf,
           fill=INK)
    d.line([28, 104, 996, 104], fill=GOLD, width=2)
    draw_map(d)
    geo = card_geometry()
    for story in STORIES:
        draw_card(img, d, story, geo)
    draw_briefs(d)
    # footer
    foot = "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 The Guardian \u00b7 Al Jazeera"
    ff = font(REG, 13)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 986), foot, font=ff,
           fill=(120, 142, 170))
    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
