#!/usr/bin/env python3
"""Render the front page for Saturday 5 December 2026 world news.

Fully deterministic: fixed palette, fixed geometry, no randomness,
no network access. Run `python3 draw_news.py` to regenerate entry.png.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

CANVAS_W, CANVAS_H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
DEJAVU = "/usr/share/fonts/truetype/dejavu"

NEWS = (248, 245, 236)      # newsprint
INK = (22, 22, 22)
SOFT = (96, 92, 82)
SCARLET = (172, 30, 24)
NAVY = (28, 62, 104)
TEAL = (16, 92, 92)
AMBER = (188, 96, 18)
SLATE = (52, 58, 66)


def load_font(filename, size):
    return ImageFont.truetype(os.path.join(DEJAVU, filename), size)


def serif_b(size):
    return load_font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return load_font("DejaVuSerif.ttf", size)


def sans_b(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return load_font("DejaVuSans.ttf", size)


def split_lines(draw, text, fnt, width):
    out, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def block(draw, x, y, text, fnt, width, step, fill=INK):
    for line in split_lines(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def tagline(draw, x, y, text, color=SCARLET):
    draw.text((x, y), text, font=sans_b(15), fill=color)
    return y + 21


def hline(draw, x0, y, x1, weight=2):
    draw.line([(x0, y), (x1, y)], fill=INK, width=weight)


def card(draw, x, y, w, h, fill=(255, 255, 255)):
    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=INK, width=2)


def blast_scene(w, h):
    """Night sky over the Sarov research complex; a blast plume rises
    above the low industrial buildings. Returns a clipped image."""
    scene = Image.new("RGB", (w, h), (40, 46, 58))
    dr = ImageDraw.Draw(scene)
    for i in range(h):
        t = i / max(1, h - 1)
        top = (30, 34, 46)
        bot = (86, 92, 108)
        col = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        dr.line([(0, i), (w, i)], fill=col)
    # stars
    for sx, sy in [(40, 12), (120, 26), (210, 10), (330, 22), (430, 8),
                   (520, 24), (580, 12), (70, 44), (470, 40), (280, 34)]:
        dr.ellipse([sx, sy, sx + 3, sy + 3], fill=(220, 224, 232))
    # distant fence / ground
    ground = h - 34
    dr.rectangle([0, ground, w, h], fill=(24, 26, 30))
    # industrial blocks
    for bx, bw, bh in [(0, 120, 46), (120, 90, 60), (210, 150, 40),
                       (360, 110, 56), (470, 150, 44)]:
        dr.rectangle([bx, ground - bh, bx + bw, ground],
                     fill=(58, 62, 70), outline=(16, 18, 22), width=2)
        for wx in range(bx + 12, bx + bw - 8, 26):
            dr.rectangle([wx, ground - bh + 10, wx + 12, ground - bh + 24],
                         fill=(240, 196, 90))
    # chimney
    dr.rectangle([540, ground - 88, 562, ground], fill=(70, 74, 82),
                 outline=(16, 18, 22), width=2)
    # blast plume: fireball with rising smoke puffs
    cx, cy = 300, ground - 52
    for rx, ry, col in [(70, 24, (196, 84, 28)), (54, 19, (226, 128, 44)),
                        (38, 14, (240, 178, 84)), (24, 10, (250, 214, 140))]:
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    for px, py, pr, col in [(cx - 42, cy - 30, 20, (120, 118, 114)),
                            (cx + 8, cy - 40, 24, (146, 142, 138)),
                            (cx + 48, cy - 28, 17, (172, 168, 162)),
                            (cx - 8, cy - 52, 14, (150, 146, 142))]:
        dr.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col)
    # sparks
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        x0 = cx + int(56 * math.cos(a))
        y0 = cy + int(38 * math.sin(a))
        x1 = cx + int(78 * math.cos(a))
        y1 = cy + int(52 * math.sin(a))
        dr.line([(x0, y0), (x1, y1)], fill=(250, 200, 90), width=2)
    return scene


def bitcoin_coin(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(242, 169, 55),
                 outline=(160, 100, 10), width=3)
    draw.ellipse([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10],
                 outline=(255, 220, 140), width=2)
    draw.text((cx, cy), "B", font=sans_b(2 * r - 26), fill=(255, 255, 255),
              anchor="mm")


def chess_mini(draw, x, y, s):
    sq = s // 8
    for r in range(8):
        for c in range(8):
            fill = (238, 232, 216) if (r + c) % 2 == 0 else (38, 38, 38)
            draw.rectangle([x + c * sq, y + r * sq,
                            x + (c + 1) * sq, y + (r + 1) * sq], fill=fill)
    draw.rectangle([x, y, x + s, y + s], outline=INK, width=2)
    # a few pieces as dots: white king, black queen, pawns
    for px, py, col in [(3, 7, (255, 255, 255)), (3, 0, (20, 20, 20)),
                        (4, 6, (255, 255, 255)), (4, 1, (20, 20, 20)),
                        (1, 6, (255, 255, 255)), (6, 1, (20, 20, 20))]:
        draw.ellipse([x + px * sq + 4, y + py * sq + 4,
                      x + (px + 1) * sq - 4, y + (py + 1) * sq - 4],
                     fill=col, outline=INK, width=1)


def main():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), NEWS)
    d = ImageDraw.Draw(img)

    # ---------- masthead ----------
    d.text((512, 24), "THE WORLD IN ONE PICTURE", font=serif_b(56),
           fill=INK, anchor="ma")
    hline(d, 24, 98, 1000, 3)
    d.text((24, 108), "SATURDAY, 5 DECEMBER 2026", font=sans_b(20),
           fill=SCARLET)
    d.text((1000, 108), "ONE DAY  ·  ONE IMAGE  ·  THE WORLD'S NEWS",
           font=sans(16), fill=SOFT, anchor="ra")
    hline(d, 24, 138, 1000, 2)

    # ---------- hero: Sarov ----------
    hx, hy, hw, hh = 24, 152, 620, 332
    card(d, hx, hy, hw, hh)
    img.paste(blast_scene(hw - 4, 118), (hx + 2, hy + 2))
    ty = hy + 124
    tagline(d, hx + 14, ty, "RUSSIA  ·  NUCLEAR RESEARCH")
    y = block(d, hx + 14, ty + 24, "BLAST KILLS FIVE AT RUSSIA'S",
              serif_b(28), hw - 28, 32)
    y = block(d, hx + 14, y, "NUCLEAR ARMS LABORATORY",
              serif_b(28), hw - 28, 32)
    y = block(d, hx + 14, y + 4,
              "Blast at the home of the Soviet bomb",
              serif(19), hw - 28, 24)
    block(d, hx + 14, y + 6,
          "Five staff dead at the Sarov centre, 400 km east of Moscow, "
          "after a charge self-detonated at a munitions shop. Officials "
          "say no radiation was released.",
          sans(15), hw - 28, 19)

    # ---------- Bolton ----------
    ex, ey, ew, eh = 660, 152, 340, 332
    card(d, ex, ey, ew, eh)
    d.ellipse([ex + ew // 2 - 34, ey + 22, ex + ew // 2 + 34, ey + 90],
                 outline=NAVY, width=3)
    d.text((ex + ew // 2, ey + 56), "§", font=serif_b(44), fill=NAVY,
           anchor="mm")
    ty = ey + 108
    tagline(d, ex + 14, ty, "UNITED STATES  ·  JUSTICE", NAVY)
    y = block(d, ex + 14, ty + 24, "BOLTON GETS SIX MONTHS",
              serif_b(26), ew - 28, 30)
    block(d, ex + 14, y + 4,
          "Ex-Trump adviser John Bolton, 78, is jailed for mishandling "
          "classified notes — 1,000+ pages shared with family — and "
          "fined $2.25m. He reports to prison by 8 February.",
          sans(15), ew - 28, 20)

    # ---------- middle row ----------
    my, mh = 500, 170
    slots = [(24, 314), (354, 314), (684, 316)]
    middle = [
        ("MARKETS  ·  CRYPTO", "BITCOIN SLIPS BELOW $50,000",
         "Bitcoin falls under $50,000 as fear grips crypto markets; "
         "traders cite mounting encryption-security worries.",
         "coin"),
        ("INDIA  ·  ECONOMY", "RBI LIFTS RATE TO 6% TO TAME PRICES",
         "India's central bank raises its repo rate by 50 basis "
         "points to 6% in a bid to tame inflation.",
         None),
        ("CHESS  ·  GENEVA", "GUKESH DRAWS GAME 9",
         "World champion Gukesh draws with Sindarov in Game 9; "
         "Sindarov holds the lead.",
         "chess"),
    ]
    for (cx, cw), (kick, head, body, art) in zip(slots, middle):
        card(d, cx, my, cw, mh)
        if art == "coin":
            bitcoin_coin(d, cx + cw - 52, my + 44, 30)
            tx = cx + 12
            tw = cw - 100
        elif art == "chess":
            chess_mini(d, cx + cw - 78, my + 16, 64)
            tx = cx + 12
            tw = cw - 100
        else:
            tx = cx + 12
            tw = cw - 24
        tagline(d, tx, my + 10, kick, AMBER)
        y = block(d, tx, my + 36, head, serif_b(21), tw, 25)
        block(d, tx, y + 4, body, sans(14), tw, 18)

    # ---------- lower row ----------
    ly = 686
    lower = [
        ("LEBANON  ·  UNREST", "GRENADE BLAST HITS TROOPS AMID PROTESTS",
         "Soldiers are hurt in a grenade attack as Hezbollah protests "
         "spread in Lebanon; the PM calls off a trip to Qatar."),
        ("GAZA  ·  MIDDLE EAST", "WINTER RAINS SWAMP GAZA'S CAMPS AGAIN",
         "Torrential winter rain floods displacement camps in Gaza, "
         "deepening the crisis for families already hit this week."),
        ("NORTH KOREA  ·  ASIA", "KIM RETURNS HOME AFTER CHINA VISIT",
         "Kim Jong Un heads home after his state visit to Beijing, "
         "where Xi Jinping pledged “unwavering support”."),
    ]
    for (cx, cw), (kick, head, body) in zip(slots, lower):
        card(d, cx, ly, cw, mh)
        tagline(d, cx + 12, ly + 10, kick, TEAL)
        y = block(d, cx + 12, ly + 36, head, serif_b(21), cw - 24, 25)
        block(d, cx + 12, y + 4, body, sans(14), cw - 24, 18)

    # ---------- ticker ----------
    ty = 872
    d.rectangle([24, ty, 1000, ty + 44], fill=INK)
    d.text((512, ty + 22),
           "Papua unrest toll rises to 62  ·  Iran's president open to "
           "talks with US  ·  King Charles unveils AI safety principles",
           font=sans(14), fill=NEWS, anchor="mm")

    # ---------- footer ----------
    hline(d, 24, 938, 1000, 2)
    d.text((24, 952), "Sources: AP · Reuters · CNN · BBC · WSJ",
           font=sans(15), fill=SOFT)
    d.text((1000, 952), "5 DECEMBER 2026", font=sans_b(15), fill=SOFT,
           anchor="ra")
    d.text((512, 980), "One image, one day: Saturday 5 December 2026.",
           font=serif(15), fill=SOFT, anchor="ma")

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
