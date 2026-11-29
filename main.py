"""Draw a one-page newspaper front page summing up world news of
Saturday 28 November 2026. Everything is drawn in code with Pillow;
no network, no external files, no randomness, so two runs are
byte-identical. Writes entry.png (1024x1024) into the output dir.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (246, 239, 221)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
NAVY_LIGHT = (38, 58, 96)
RED = (179, 38, 30)
GOLD = (201, 162, 39)
GREY = (90, 86, 76)
LINE = (180, 172, 150)
SKY_TOP = (58, 74, 110)
SKY_BOT = (214, 164, 110)
BURST = (242, 140, 40)
BURST_CORE = (255, 205, 80)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_BIG = font("DejaVuSerif-Bold.ttf", 64)
SERIF_HEAD = font("DejaVuSerif-Bold.ttf", 34)
SERIF_CARD = font("DejaVuSerif-Bold.ttf", 22)
SERIF_MID = font("DejaVuSerif-Bold.ttf", 25)
SANS = font("DejaVuSans.ttf", 17)
SANS_SMALL = font("DejaVuSans.ttf", 15)
SANS_BOLD = font("DejaVuSans-Bold.ttf", 16)
SANS_BOLD_SM = font("DejaVuSans-Bold.ttf", 13)
KICKER = font("DejaVuSans-Bold.ttf", 14)
CAPTION = font("DejaVuSans.ttf", 13)
TICKER = font("DejaVuSans-Bold.ttf", 16)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, x0, y, x1, color=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def starburst(draw, cx, cy, outer, inner, points, color):
    pts = []
    for i in range(points * 2):
        ang = math.pi * i / points - math.pi / 2
        r = outer if i % 2 == 0 else inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=color)


def draw_lead_scene(draw, x0, y0, x1, y1):
    """Dusk scene: school building, explosion burst, smoke."""
    draw.rectangle([x0, y0, x1, y1], fill=SKY_TOP)
    # horizon glow
    for i in range(5):
        band_y = y0 + (y1 - y0) * (0.55 + i * 0.09)
        draw.rectangle([x0, band_y, x1, band_y + (y1 - y0) * 0.09],
                       fill=(90 + i * 22, 100 - i * 4, 108 - i * 6))
    ground = y1 - 34
    draw.rectangle([x0, ground, x1, y1], fill=(52, 44, 34))
    # school block, left
    bx0, bx1 = x0 + 26, x0 + 250
    by0, by1 = ground - 96, ground
    draw.rectangle([bx0, by0, bx1, by1], fill=(232, 214, 178))
    draw.rectangle([bx0 - 8, by0 - 14, bx1 + 8, by0], fill=(140, 44, 36))
    for wx in range(bx0 + 18, bx1 - 18, 44):
        draw.rectangle([wx, by0 + 22, wx + 26, by0 + 52], fill=(250, 214, 90))
    draw.rectangle([bx0 + 104, by0 + 58, bx0 + 146, by1], fill=(90, 52, 30))
    # small tree
    tx = x0 + 285
    draw.rectangle([tx - 3, ground - 46, tx + 3, ground], fill=(70, 50, 26))
    draw.ellipse([tx - 24, ground - 88, tx + 24, ground - 40], fill=(52, 96, 58))
    # explosion burst, right of the building
    ex, ey = x0 + 430, y0 + 74
    starburst(draw, ex, ey, 62, 30, 12, BURST)
    starburst(draw, ex, ey, 42, 20, 10, BURST_CORE)
    draw.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=(255, 240, 180))
    # smoke puffs
    for sx, sy, sr in [(ex - 88, ey - 46, 24), (ex - 56, ey - 64, 28),
                       (ex + 62, ey - 54, 22), (ex + 92, ey - 22, 18)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 116, 108))
    # debris dots
    for dx, dy in [(ex - 36, ey + 52), (ex + 26, ey + 60), (ex + 66, ey + 42),
                   (ex - 74, ey + 32)]:
        draw.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(40, 36, 30))


def draw_ballot(draw, cx, cy, s=1.0):
    """A ballot box with a paper slip going in, scaled by s."""
    def X(v):
        return cx + int(v * s)
    def Y(v):
        return cy + int(v * s)
    draw.rectangle([X(-78), Y(-6), X(78), Y(74)], fill=(232, 226, 205),
                   outline=NAVY, width=3)
    draw.rectangle([X(-78), Y(-6), X(78), Y(14)], fill=NAVY)
    draw.rectangle([X(-26), Y(-2), X(26), Y(6)], fill=GOLD)
    # slip above the slot, tilted
    slip = [(X(-34), Y(-74)), (X(26), Y(-84)), (X(38), Y(-30)),
            (X(-22), Y(-20))]
    draw.polygon(slip, fill=(255, 255, 255), outline=INK)
    draw.line([(X(-22), Y(-62)), (X(8), Y(-66))], fill=RED, width=4)
    draw.line([(X(-18), Y(-50)), (X(14), Y(-54))], fill=INK, width=3)
    draw.line([(X(-14), Y(-38)), (X(18), Y(-42))], fill=INK, width=3)
    # red tick on the box front
    draw.line([(X(-34), Y(34)), (X(-12), Y(54)), (X(34), Y(20))],
              fill=RED, width=6)


def draw_drones(draw, x0, y0, x1, y1):
    """Night sky with small drone silhouettes and flak bursts.

    All marks stay inside the strip (y0..y1): drones near the middle,
    bursts small and clear of the strip's bottom edge.
    """
    h = y1 - y0
    draw.rectangle([x0, y0, x1, y1], fill=(16, 22, 44))
    for sx, sy in [(x0 + 40, y0 + 8), (x0 + 150, y0 + 14), (x0 + 260, y0 + 7),
                   (x0 + 330, y0 + 16), (x0 + 90, y0 + 20), (x0 + 300, y0 + 22)]:
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(240, 236, 210))
    for dx, dy, s in [(x0 + 80, y0 + h // 2, 11), (x0 + 210, y0 + h // 3, 13),
                      (x0 + 320, y0 + h // 2 + 4, 10)]:
        draw.line([(dx - s, dy), (dx + s, dy)], fill=(200, 200, 200), width=3)
        draw.line([(dx, dy - 4), (dx, dy + 4)], fill=(200, 200, 200), width=3)
        draw.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(120, 120, 120))
        draw.ellipse([dx - s - 5, dy - 3, dx - s + 5, dy + 3],
                     fill=(160, 160, 160))
        draw.ellipse([dx + s - 5, dy - 3, dx + s + 5, dy + 3],
                     fill=(160, 160, 160))
    for bx, by, r in [(x0 + 160, y0 + h - 12, 10), (x0 + 280, y0 + 14, 8)]:
        starburst(draw, bx, by, r, r // 2, 8, (255, 190, 90))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(30, 34, 40))


def masthead(draw):
    draw.rectangle([0, 0, W, 118], fill=NAVY)
    draw.text((W // 2, 14), "THE WORLD TODAY", font=SERIF_BIG,
              fill=(250, 247, 236), anchor="ma")
    draw.text((W // 2, 88), "SATURDAY, 28 NOVEMBER 2026",
              font=SANS_BOLD, fill=GOLD, anchor="ma")
    draw.text((36, 88), "ONE DAY", font=SANS_BOLD_SM, fill=(200, 205, 220))
    draw.text((988, 88), "ONE PAGE", font=SANS_BOLD_SM, fill=(200, 205, 220),
              anchor="ra")
    rule(draw, 0, 122, W, RED, 5)


def lead_story(draw):
    x0, x1 = 36, 668
    y = 140
    draw.text((x0, y), "AFGHANISTAN  •  LEAD STORY", font=KICKER, fill=RED)
    y += 24
    y = para(draw, x0, y,
             "Blast beside school kills seven pupils",
             SERIF_HEAD, x1 - x0, 40)
    y += 4
    draw_lead_scene(draw, x0, y, x1, y + 150)
    y += 150
    draw.text((x0, y + 6),
              "A depot blast in Asadabad, Kunar — drawn scene, not a photo.",
              font=CAPTION, fill=GREY)
    y += 28
    y = para(draw, x0, y,
             "An explosion at a depot storing mining explosives beside a "
             "middle school in Asadabad killed seven students on Saturday "
             "morning and injured up to 99 people. Officials blamed "
             "negligence; the toll may rise.",
             SANS, x1 - x0, 23)
    return y


def in_brief(draw):
    x0, x1 = 692, 988
    y0 = 140
    draw.rectangle([x0, y0, x1, y0 + 34], fill=NAVY)
    draw.text((x0 + 12, y0 + 7), "IN BRIEF", font=SANS_BOLD, fill=(250, 247, 236))
    items = [
        ("GAZA", "Israeli strike kills two MSF staff outside a Gaza City "
         "clinic; 17 MSF staff now dead in Gaza."),
        ("RIYADH", "Saudi defences destroy a Houthi cruise missile aimed "
         "at Riyadh."),
        ("SPAIN", "Spain votes Sunday in a snap election; the PP leads "
         "final polls."),
        ("PERU", "Helicopter crash in the VRAEM valley kills eight; the "
         "pilot survives."),
    ]
    y = y0 + 46
    for tag, body in items:
        draw.rectangle([x0, y + 4, x0 + 10, y + 14], fill=RED)
        draw.text((x0 + 18, y), tag, font=SANS_BOLD, fill=NAVY)
        y += 21
        y = para(draw, x0 + 18, y, body, SANS_SMALL, x1 - x0 - 18, 19)
        y += 10
        if tag != "PERU":
            rule(draw, x0, y, x1, LINE, 1)
            y += 10
    draw.rectangle([x0, y0, x1, y], outline=NAVY, width=2)
    return y


def middle_cards(draw):
    y0 = 578
    card_w = 464
    card_h = 222
    # --- Taiwan card (left): ballot drawing left, text right ---
    x0 = 36
    draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(255, 252, 240),
                   outline=NAVY, width=2)
    draw.text((x0 + 16, y0 + 12), "TAIWAN VOTES", font=SERIF_CARD, fill=NAVY)
    draw.text((x0 + 16, y0 + 44), "Local elections  •  Nuclear referendum",
              font=SANS_BOLD_SM, fill=RED)
    draw_ballot(draw, x0 + 86, y0 + 150, 0.72)
    para(draw, x0 + 176, y0 + 74,
         "Voters in 22 cities and counties elect mayors and councils and "
         "vote on reversing the nuclear-free policy, as China sends 33 "
         "warplanes and 8 warships around the island.",
         SANS_SMALL, card_w - 192, 19)
    # --- Drone war card (right): night sky strip, text below ---
    x0 = 524
    draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(255, 252, 240),
                   outline=NAVY, width=2)
    draw.text((x0 + 16, y0 + 12), "RECORD NIGHT OF DRONES",
              font=SERIF_CARD, fill=NAVY)
    draw.text((x0 + 16, y0 + 44), "Russia–Ukraine  •  Black Sea",
              font=SANS_BOLD_SM, fill=RED)
    draw_drones(draw, x0 + 16, y0 + 70, x0 + card_w - 16, y0 + 132)
    para(draw, x0 + 16, y0 + 142,
         "Russia says its defences shot down 1,246 Ukrainian drones "
         "overnight — a record claim, unverified. Kyiv says Russia launched "
         "162, and proposes a Black Sea ceasefire; Moscow has not replied.",
         SANS_SMALL, card_w - 32, 19)


def bottom_row(draw):
    y0 = 816
    cols = [
        ("VICTORIA, AUSTRALIA",
         "Conservatives win a landslide in the state election, ending 12 "
         "years of Labor government."),
        ("GERMANY",
         "Bundestag passes a record €556 billion budget for 2027, with "
         "€210 billion in new borrowing."),
        ("KENYA",
         "Doomsday cult leader Paul Mackenzie is found guilty of the "
         "manslaughter of 123 followers."),
        ("SOUTH SUDAN",
         "Voter registration closes for the first general elections since "
         "independence; polling is set for 11 February."),
    ]
    cw = 224
    for i, (tag, body) in enumerate(cols):
        x0 = 36 + i * (cw + 18)
        draw.rectangle([x0, y0, x0 + cw, y0 + 6], fill=RED)
        draw.text((x0, y0 + 16), tag, font=SANS_BOLD, fill=NAVY)
        para(draw, x0, y0 + 40, body, SANS_SMALL, cw, 19)


def footer(draw):
    draw.rectangle([0, 948, W, H], fill=NAVY)
    draw.text((W // 2, 966),
              "MARKETS  •  S&P 500 +1.60%   Nasdaq +2.31%   Brent $90.84 −3.98%   "
              "Gold $3,668.50 +3.75%",
              font=TICKER, fill=(250, 247, 236), anchor="ma")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    lead_story(draw)
    in_brief(draw)
    rule(draw, 36, 566, 988, LINE, 1)
    middle_cards(draw)
    bottom_row(draw)
    footer(draw)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
