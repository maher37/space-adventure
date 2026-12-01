"""Draws the PLACEHOLDER pixel art for the first room.

Run:  python3 tools/make_placeholder_art.py
Every file this writes is meant to be replaced by real art later. Keep the same file names and
sizes and the game will pick the new art up without code changes.
"""
import math
import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..", "game", "art")
random.seed(7)

# A small fixed palette keeps the chunky retro look.
P = {
    "space": (10, 8, 28), "star": (240, 240, 200), "star2": (140, 150, 220),
    "wall_d": (34, 44, 70), "wall": (52, 66, 102), "wall_l": (78, 96, 140), "rivet": (112, 130, 170),
    "trim": (186, 120, 44), "trim_d": (120, 70, 30),
    "floor_d": (40, 36, 46), "floor": (66, 60, 74), "floor_l": (92, 86, 102),
    "red": (214, 40, 48), "red_d": (130, 20, 30), "yellow": (240, 200, 60), "black": (12, 10, 16),
    "white": (236, 236, 236), "grey": (130, 130, 140), "grey_d": (80, 80, 92),
    "couch": (120, 60, 120), "couch_d": (80, 36, 84), "couch_l": (158, 92, 156),
    "green": (70, 200, 110), "cyan": (90, 220, 230), "glass": (40, 80, 110),
    "skin": (236, 180, 140), "skin_d": (196, 132, 100), "suit": (232, 120, 40), "suit_d": (170, 76, 26),
    "hair": (90, 52, 30), "boot": (40, 36, 50), "coin": (250, 210, 70), "coin_d": (190, 140, 30),
}


def save(img, *parts):
    path = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    print("wrote", os.path.relpath(path, os.path.join(ROOT, "..", "..")))


def rect(d, x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y1], fill=P[c] if isinstance(c, str) else c)


def background():
    w, h = 320, 200
    img = Image.new("RGB", (w, h), P["black"])
    d = ImageDraw.Draw(img)
    # Wall panels.
    rect(d, 0, 0, w - 1, 104, "wall")
    for x in range(0, w, 40):
        rect(d, x, 8, x + 1, 100, "wall_d")
        rect(d, x + 2, 8, x + 2, 100, "wall_l")
    for x in range(6, w, 20):
        d.point((x, 12), fill=P["rivet"]); d.point((x, 96), fill=P["rivet"])
    rect(d, 0, 0, w - 1, 6, "wall_d")
    rect(d, 0, 101, w - 1, 104, "trim")
    rect(d, 0, 104, w - 1, 105, "trim_d")
    # Hazard stripe along the ceiling.
    for x in range(0, w, 8):
        d.polygon([(x, 0), (x + 4, 0), (x + 8, 6), (x + 4, 6)], fill=P["yellow"])
    # Floor plates with simple perspective lines.
    rect(d, 0, 106, w - 1, 150, "floor")
    for y in (114, 124, 136):
        rect(d, 0, y, w - 1, y, "floor_d")
    for i in range(-8, 18):
        x_top = i * 24
        x_bot = 160 + (x_top - 160) * 1.6
        d.line([(x_top, 106), (x_bot, 150)], fill=P["floor_d"])
    rect(d, 0, 106, w - 1, 106, "floor_l")
    rect(d, 0, 151, w - 1, h - 1, "black")

    # Porthole window with stars.
    cx, cy, r = 160, 40, 22
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=P["grey_d"])
    d.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=P["grey"])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=P["space"])
    for _ in range(26):
        a = random.random() * math.tau
        rr = random.random() * (r - 2)
        d.point((cx + int(math.cos(a) * rr), cy + int(math.sin(a) * rr)),
                fill=P["star"] if random.random() < 0.6 else P["star2"])
    # A small ringed planet in the window.
    d.ellipse([cx + 4, cy - 12, cx + 14, cy - 2], fill=(200, 110, 80))
    d.line([(cx + 1, cy - 5), (cx + 17, cy - 9)], fill=P["yellow"])
    for a in range(0, 360, 45):
        x = cx + int(math.cos(math.radians(a)) * (r + 3))
        y = cy + int(math.sin(math.radians(a)) * (r + 3))
        d.point((x, y), fill=P["rivet"])

    # Bridge door (left): sliding door with a keycard reader.
    rect(d, 30, 26, 86, 101, "grey_d")
    rect(d, 34, 30, 82, 101, "grey")
    rect(d, 57, 30, 59, 101, "grey_d")
    rect(d, 40, 40, 52, 48, "glass"); rect(d, 64, 40, 76, 48, "glass")
    for y in range(60, 100, 6):
        rect(d, 36, y, 55, y, "grey_d"); rect(d, 61, y, 80, y, "grey_d")
    rect(d, 34, 22, 82, 25, "trim")
    d.text((42, 14), "BRIDGE", fill=P["white"])
    rect(d, 89, 56, 95, 68, "black")       # Card reader.
    rect(d, 90, 57, 94, 59, "red")
    rect(d, 91, 62, 93, 66, "grey_d")

    # Couch (centre).
    rect(d, 136, 70, 214, 84, "couch_d")
    rect(d, 138, 72, 212, 82, "couch")
    rect(d, 132, 80, 218, 101, "couch_d")
    rect(d, 134, 84, 216, 96, "couch")
    rect(d, 140, 85, 173, 92, "couch_l"); rect(d, 177, 85, 210, 92, "couch_l")
    rect(d, 132, 80, 138, 101, "couch_d"); rect(d, 212, 80, 218, 101, "couch_d")
    rect(d, 134, 99, 137, 103, "black"); rect(d, 213, 99, 216, 103, "black")
    # A sad patch on one cushion.
    rect(d, 192, 87, 197, 90, (190, 150, 70))

    # Airlock (right) with the big red button.
    rect(d, 250, 18, 312, 101, "grey_d")
    d.ellipse([254, 22, 308, 76], fill=P["grey"])
    rect(d, 254, 49, 308, 101, "grey")
    d.ellipse([262, 30, 300, 68], fill=P["grey_d"])
    rect(d, 262, 49, 300, 101, "grey_d")
    for y in range(52, 100, 8):
        d.polygon([(262, y), (270, y), (274, y + 4), (266, y + 4)], fill=P["yellow"])
        d.polygon([(292, y), (300, y), (296, y + 4), (288, y + 4)], fill=P["yellow"])
    rect(d, 276, 40, 286, 48, "glass")
    d.text((262, 8), "AIRLOCK", fill=P["yellow"])
    # The button and its sign.
    rect(d, 226, 46, 246, 70, "black")
    rect(d, 228, 48, 244, 68, "grey_d")
    d.ellipse([230, 52, 242, 64], fill=P["red_d"])
    d.ellipse([231, 52, 241, 61], fill=P["red"])
    d.point((234, 54), fill=P["white"])
    rect(d, 220, 74, 252, 86, "yellow")
    d.text((221, 75), "DON'T", fill=P["black"])

    # Open garbage-chute hatch in the floor (x 176-236, y 116-138). Dex has to walk around it.
    d.polygon([(178, 116), (234, 116), (238, 138), (174, 138)], fill=P["black"])
    for x in range(176, 238, 6):  # Hazard border.
        d.line([(x, 115), (x + 3, 115)], fill=P["yellow"])
        d.line([(x - 2, 139), (x + 1, 139)], fill=P["yellow"])
    d.line([(177, 116), (173, 138)], fill=P["yellow"]); d.line([(235, 116), (239, 138)], fill=P["yellow"])
    d.polygon([(184, 120), (228, 120), (231, 136), (181, 136)], fill=(22, 18, 30))
    for y in (124, 129, 134):  # Chute rungs fading into the dark.
        d.line([(186, y), (226, y)], fill=P["grey_d"])
    # The hatch lid, propped open against the floor behind the hole.
    d.polygon([(180, 108), (232, 108), (234, 115), (178, 115)], fill=P["grey"])
    d.line([(180, 108), (232, 108)], fill=P["grey_d"])
    d.text((192, 107), "CHUTE", fill=P["red"])

    # Little wall poster for flavour.
    rect(d, 196, 18, 216, 44, "white")
    rect(d, 198, 20, 214, 32, "cyan")
    d.ellipse([202, 22, 210, 30], fill=P["yellow"])
    rect(d, 199, 35, 213, 35, "black")
    rect(d, 199, 38, 210, 38, "black")
    save(img, "rooms", "galley", "background.png")


def vending_machine():
    w, h = 34, 64
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rect(d, 0, 0, w - 1, h - 1, "black")
    rect(d, 1, 1, w - 2, h - 2, "red_d")
    rect(d, 2, 2, w - 3, h - 3, "red")
    rect(d, 4, 4, 22, 46, "glass")
    colours = ["yellow", "green", "cyan", "white", "coin", "couch_l"]
    for row in range(4):
        for col in range(3):
            c = colours[(row * 3 + col) % len(colours)]
            rect(d, 6 + col * 6, 7 + row * 10, 9 + col * 6, 12 + row * 10, c)
            rect(d, 5, 13 + row * 10, 21, 13 + row * 10, "grey")
    rect(d, 25, 6, 30, 10, "black")      # Display.
    rect(d, 26, 7, 29, 9, "green")
    for i in range(3):
        rect(d, 25, 14 + i * 5, 30, 17 + i * 5, "grey")
    rect(d, 26, 32, 29, 38, "black")     # Coin slot.
    rect(d, 4, 50, 29, 58, "black")      # Tray.
    rect(d, 6, 52, 27, 56, "grey_d")
    d.text((4, 0), "", fill=P["white"])
    save(img, "rooms", "galley", "vending_machine.png")


def coin(size=8, name=("rooms", "galley", "space_nickel.png")):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, size - 1, size - 1], fill=P["coin_d"])
    d.ellipse([0, 0, size - 2, size - 2], fill=P["coin"])
    d.point((size // 3, size // 3), fill=P["white"])
    save(img, *name)


def inventory_icons():
    # Inventory slots in the 9-verb panel are about 40x24 game pixels.
    img = Image.new("RGBA", (24, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([4, 2, 19, 17], fill=P["coin_d"])
    d.ellipse([4, 2, 18, 16], fill=P["coin"])
    d.ellipse([7, 5, 15, 13], outline=P["coin_d"])
    d.point((8, 6), fill=P["white"])
    save(img, "inventory", "space_nickel.png")

    img = Image.new("RGBA", (24, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rect(d, 2, 4, 21, 15, "white")
    rect(d, 3, 5, 20, 14, "cyan")
    rect(d, 4, 7, 9, 12, "skin")          # Tiny photo.
    rect(d, 11, 7, 19, 7, "black")
    rect(d, 11, 10, 17, 10, "black")
    rect(d, 2, 13, 21, 15, "yellow")
    save(img, "inventory", "keycard.png")

    img = Image.new("RGBA", (24, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(2, 3), (8, 1), (15, 3), (21, 1), (21, 16), (15, 18), (8, 16), (2, 18)], fill=P["white"])
    d.line([(8, 1), (8, 16)], fill=P["grey"]); d.line([(15, 3), (15, 18)], fill=P["grey"])
    rect(d, 4, 6, 7, 9, "cyan"); rect(d, 10, 8, 13, 11, "suit"); rect(d, 16, 6, 19, 10, "cyan")
    d.line([(7, 8), (10, 9)], fill=P["black"]); d.line([(13, 9), (16, 8)], fill=P["black"])
    d.point((11, 9), fill=P["red"])
    save(img, "inventory", "ship_map.png")


DEX_COLOURS = {
    "O": (42, 24, 22), "H": (112, 62, 30), "h": (156, 96, 50), "E": (70, 38, 20),
    "S": (240, 188, 148), "s": (204, 142, 104), "W": (250, 250, 250), "K": (20, 16, 24),
    "M": (150, 50, 50), "m": (90, 24, 30),
}

# Heads are 14 pixels wide. Mouth rows use M (closed) and are swapped for an open mouth when talking.
HEAD_R = [
    "....OOOOOO....",
    "..OOhhHHHHOO..",
    ".OhhHHHHHHHHO.",
    ".OHHHHHHHHHHHO",
    "OHHHHHHHEEEEHO",
    "OHHHSSSSSSSSSO",
    "OHHsSSSSSWWKSO",
    "OHssSSSSSWWKSO",
    "OHSsSSSSSSSSSSO",
    ".OsSSSSSSSSsSSSO",
    ".OsSSSSSSSSssSO",
    "..OsSSSSSSMMMO.",
    "..OOsSSSSSSSO..",
    "....OOssssOO...",
]
HEAD_D = [
    "....OOOOOO....",
    "..OOhhHHHHOO..",
    ".OhhHHHHHHHHO.",
    "OHHHHHHHHHHHHO",
    "OHHEEEHHEEEHHO",
    "OHSSSSSSSSSSHO",
    "OsSWWKSSWWKSsO",
    "OsSWWKSSWWKSsO",
    ".OSSSSSssSSSO.",
    ".OSSSSSssSSSO.",
    ".OsSSSSSSSSsO.",
    "..OsSMMMMSsO..",
    "...OsSSSSsO...",
    "....OOOOOO....",
]
HEAD_U = [
    "....OOOOOO....",
    "..OOhhHHHHOO..",
    ".OhhHHHHHHHHO.",
    "OHHHHHHHHHHHHO",
    "OHHHHHHHHHHHHO",
    "OHHHHHHHHHHHHO",
    "OsHHHHHHHHHHsO",
    "OsHHHHHHHHHHsO",
    ".OHHHHHHHHHHO.",
    ".OHHHHHHHHHHO.",
    ".OHHHHHHHHHHO.",
    "..OHHHHHHHHO..",
    "...OsSSSSsO...",
    "....OOOOOO....",
]


def _paint(img, ox, oy, rows, talk=False):
    px = img.load()
    for y, row in enumerate(rows):
        if talk:
            row = row.replace("MMMM", "mmmm").replace("MMM", "mKm")
        for x, ch in enumerate(row):
            if ch != "." and 0 <= ox + x < img.width:
                px[ox + x, oy + y] = DEX_COLOURS[ch] + (255,)


def dex_sheet():
    """Dex: 24x44 frames. Rows: right, down, up. Columns: idle, walk1-4, talk1-2."""
    fw, fh = 24, 44
    cols, rows = 7, 3
    img = Image.new("RGBA", (fw * cols, fh * rows), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    O = (42, 24, 22)

    def box(x0, y0, x1, y1, c):
        d.rectangle([x0, y0, x1, y1], fill=P[c] if isinstance(c, str) else c)

    def body(ox, oy, facing, phase, talk):
        walking = phase >= 0
        swing = [0, 2, 0, -2][phase] if walking else 0
        bob = 1 if walking and phase in (1, 3) else 0
        top = oy + bob
        # Legs (y 28..39) and boots (40..43).
        if facing == "r":
            for dx, c in ((swing, "suit_d"), (-swing, "suit")):
                box(ox + 9 + dx, oy + 28, ox + 13 + dx, oy + 39, O)
                box(ox + 10 + dx, oy + 28, ox + 12 + dx, oy + 39, c)
                box(ox + 9 + dx, oy + 40, ox + 15 + dx, oy + 43, O)
                box(ox + 10 + dx, oy + 40, ox + 14 + dx, oy + 42, "boot")
        else:
            lift = [0, 2, 0, -2][phase] if walking else 0
            for x0, up in ((6, max(lift, 0)), (13, max(-lift, 0))):
                box(ox + x0, oy + 28, ox + x0 + 4, oy + 39 - up, O)
                box(ox + x0 + 1, oy + 28, ox + x0 + 3, oy + 39 - up, "suit_d")
                box(ox + x0 - 1, oy + 40 - up, ox + x0 + 5, oy + 43 - up, O)
                box(ox + x0, oy + 40 - up, ox + x0 + 4, oy + 42 - up, "boot")
        # Torso: orange jumpsuit with collar, belt and a name patch.
        box(ox + 5, top + 14, ox + 18, top + 29, O)
        box(ox + 6, top + 15, ox + 17, top + 28, "suit")
        box(ox + 6, top + 25, ox + 17, top + 26, "suit_d")          # Belt.
        box(ox + 11, top + 25, ox + 12, top + 26, "yellow")          # Buckle.
        if facing != "u":
            box(ox + 9, top + 15, ox + 14, top + 16, "suit_d")       # Collar.
            px = 7 if facing == "d" else 12
            box(ox + px, top + 18, ox + px + 3, top + 20, "white")   # Name patch.
        # Arms.
        arm = [0, -2, 0, 2][phase] if walking else 0
        if facing == "r":
            box(ox + 10 + arm, top + 16, ox + 14 + arm, top + 26, O)
            box(ox + 11 + arm, top + 17, ox + 13 + arm, top + 25, "suit_d")
            box(ox + 11 + arm, top + 26, ox + 13 + arm, top + 28, "skin")
        else:
            for x0, a in ((3, arm), (17, -arm)):
                box(ox + x0, top + 16, ox + x0 + 3, top + 26 + a, O)
                box(ox + x0 + 1, top + 17, ox + x0 + 2, top + 25 + a, "suit_d")
                box(ox + x0 + 1, top + 26 + a, ox + x0 + 2, top + 27 + a, "skin")
        # Neck and head.
        box(ox + 10, top + 13, ox + 13, top + 15, "skin_d")
        head = {"r": HEAD_R, "d": HEAD_D, "u": HEAD_U}[facing]
        _paint(img, ox + 5, top + 0, head, talk)

    for r, facing in enumerate(["r", "d", "u"]):
        oy = r * fh
        body(0, oy, facing, -1, False)
        for i in range(4):
            body(fw * (1 + i), oy, facing, i, False)
        body(fw * 5, oy, facing, -1, True)
        body(fw * 6, oy, facing, -1, False)
    save(img, "characters", "dex", "dex_sheet.png")


def chute_death_art():
    """Dex falling down the garbage chute, for the death screen."""
    img = Image.new("RGB", (320, 200), (16, 12, 22))
    d = ImageDraw.Draw(img)
    for x in range(0, 320, 40):  # Chute walls rushing past.
        d.rectangle([x, 0, x + 3, 199], fill=(40, 34, 50))
    for _ in range(40):
        x, y = random.randrange(320), random.randrange(200)
        c = random.choice([P["grey_d"], P["green"], P["trim_d"], P["couch_d"]])
        d.rectangle([x, y, x + random.randrange(3, 9), y + random.randrange(2, 6)], fill=c)
    d.ellipse([180, 150, 300, 200], fill=(70, 140, 60))
    d.text((206, 168), "RECYCLER", fill=P["black"])
    save(img, "ui", "death_chute.png")


def death_art():
    """Dex tumbling through space, for the death screen."""
    img = Image.new("RGB", (320, 200), P["space"])
    d = ImageDraw.Draw(img)
    for _ in range(140):
        d.point((random.randrange(320), random.randrange(200)),
                fill=P["star"] if random.random() < 0.5 else P["star2"])
    # The ship, shrinking into the distance.
    rect(d, 236, 30, 290, 42, "grey")
    rect(d, 246, 26, 270, 30, "grey_d")
    rect(d, 290, 33, 296, 39, "red")
    rect(d, 228, 34, 236, 38, "cyan")
    save(img, "ui", "death_space.png")


if __name__ == "__main__":
    background()
    vending_machine()
    coin()
    inventory_icons()
    dex_sheet()
    death_art()
    chute_death_art()
