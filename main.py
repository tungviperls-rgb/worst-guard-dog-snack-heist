#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Wordless comedic scene drawn entirely with the Python standard library:
a proud guard dog stretches one paw out as a platform so his raccoon
accomplice can reach the cookie jar on the kitchen counter.
Writes a deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(falling back to /output).
"""

import math
import os
import struct
import zlib

W = H = 1024
OUT = bytearray(W * H * 3)

# palette
INK = (74, 44, 32)
WALL = (250, 231, 199)
WALL_LINE = (238, 210, 168)
NAVY = (38, 54, 92)
NAVY_D = (27, 39, 70)
MOON = (252, 236, 170)
FLOOR_A = (246, 220, 182)
FLOOR_B = (206, 122, 84)
CABINET = (52, 110, 108)
CABINET_D = (40, 88, 87)
WOOD = (196, 138, 84)
WOOD_D = (160, 106, 60)
DOG = (232, 170, 92)
DOG_D = (198, 128, 62)
CREAM = (255, 240, 214)
EAR = (146, 90, 52)
RED = (206, 62, 56)
GOLD = (250, 196, 64)
PINK = (244, 150, 160)
TONGUE = (238, 110, 130)
RAC = (138, 146, 158)
RAC_D = (84, 92, 106)
RAC_MASK = (52, 58, 72)
COOKIE = (214, 154, 88)
COOKIE_D = (150, 96, 48)
CHIP = (92, 54, 34)
GLASS = (196, 226, 232)
GLASS_D = (140, 188, 200)
WHITE = (255, 252, 246)
BLACK = (40, 32, 30)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        OUT[i], OUT[i + 1], OUT[i + 2] = c


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W - 1, x1)
    y0, y1 = max(0, y0), min(H - 1, y1)
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        OUT[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, outline=None, ow=6):
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        span = int(rx * math.sqrt(1 - dy * dy))
        for x in range(cx - span, cx + span + 1):
            col = c
            if outline is not None:
                ix = (x - cx) / max(1, rx - ow)
                iy = (y - cy) / max(1, ry - ow)
                if ix * ix + iy * iy > 1:
                    col = outline
            px(x, y, col)


def circle(cx, cy, r, c, outline=None, ow=6):
    ellipse(cx, cy, r, r, c, outline, ow)


def poly(points, c, outline=None, ow=5):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1], y, c)
    if outline is not None:
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            line(x0, y0, x1, y1, ow, outline)


def line(x0, y0, x1, y1, w, c):
    dist = max(1, int(math.hypot(x1 - x0, y1 - y0)))
    r = max(1, w // 2)
    for i in range(dist + 1):
        t = i / dist
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)),
               max(1, w // 2), c)


def star(cx, cy, r, c, outline=None):
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((int(cx + rad * math.cos(a)), int(cy + rad * math.sin(a))))
    poly(pts, c, outline, 4)


def cookie(cx, cy, r):
    circle(cx, cy, r, COOKIE, COOKIE_D, 5)
    for dx, dy in ((-0.4, -0.3), (0.25, -0.45), (0.45, 0.2),
                   (-0.15, 0.35), (-0.55, 0.25), (0.05, -0.05)):
        circle(cx + int(dx * r), cy + int(dy * r), max(3, r // 6), CHIP)


def pawprint(cx, cy, s, c):
    ellipse(cx, cy, int(16 * s), int(13 * s), c)
    for dx, dy in ((-18, -14), (-6, -20), (7, -20), (18, -13)):
        ellipse(cx + int(dx * s), cy + int(dy * s),
                int(6 * s), int(8 * s), c)


def draw():
    # ---- kitchen backdrop: tiled wall, night window, shelf, lamp ----
    rect(0, 0, W - 1, H - 1, WALL)
    for y in range(90, 830, 92):
        rect(0, y, W - 1, y + 3, WALL_LINE)
    for x in range(120, W, 150):
        rect(x, 0, x + 3, 830, WALL_LINE)
    # window with moon and stars (top-left)
    rect(56, 52, 300, 292, NAVY)
    rect(56, 52, 300, 66, WOOD_D)
    rect(56, 278, 300, 292, WOOD_D)
    rect(56, 52, 70, 292, WOOD_D)
    rect(286, 52, 300, 292, WOOD_D)
    rect(171, 52, 185, 292, WOOD_D)
    circle(238, 118, 34, MOON)
    circle(222, 106, 30, NAVY)
    for sx, sy in ((104, 96), (140, 150), (96, 210), (248, 220), (132, 248)):
        star(sx, sy, 9, MOON)
    # shelf with plain jars (top-right, no labels)
    rect(640, 150, 990, 166, WOOD)
    rect(640, 166, 990, 174, WOOD_D)
    for jx, jc in ((690, GLASS), (772, (240, 200, 150)), (858, GLASS)):
        rect(jx, 84, jx + 56, 150, jc)
        rect(jx - 4, 72, jx + 60, 86, WOOD_D)
        circle(jx + 28, 122, 15, COOKIE, COOKIE_D, 4)
    circle(952, 116, 30, RED, INK, 5)
    # hanging lamp
    line(512, 0, 512, 84, 8, INK)
    poly([(448, 150), (576, 150), (540, 84), (484, 84)], RED, INK, 5)
    circle(512, 156, 17, MOON, INK, 4)
    # checkered floor
    rect(0, 830, W - 1, H - 1, FLOOR_A)
    for row in range(3):
        y0 = 830 + row * 65
        for col in range(8):
            if (row + col) % 2 == 0:
                rect(col * 128, y0, col * 128 + 127, y0 + 64, FLOOR_B)
    rect(0, 824, W - 1, 832, WOOD_D)
    # paw-print trail sneaking toward the counter
    for i, (tx, ty) in enumerate(((120, 968), (240, 936), (360, 966),
                                  (478, 934), (592, 962))):
        pawprint(tx, ty, 1.0, (176, 116, 76) if i % 2 else (196, 138, 92))

    # ---- counter (right) with tipped cookie jar ----
    rect(688, 505, W - 1, 852, CABINET)
    rect(716, 540, 836, 700, CABINET_D)
    rect(862, 540, 982, 700, CABINET_D)
    rect(716, 722, 982, 826, CABINET_D)
    circle(820, 620, 10, GOLD, INK, 3)
    circle(878, 620, 10, GOLD, INK, 3)
    rect(652, 462, W - 1, 508, WOOD)
    rect(652, 462, W - 1, 476, (222, 170, 110))
    rect(652, 496, W - 1, 508, WOOD_D)
    # tipped jar: body lying on its side, mouth facing the raccoon
    poly([(828, 330), (984, 330), (984, 462), (828, 462)],
         (168, 214, 224), INK, 6)
    cookie(902, 388, 36)
    cookie(948, 424, 30)
    cookie(902, 436, 26)
    for jx in (868, 912, 956):
        rect(jx, 338, jx + 7, 454, GLASS_D)
    # glass highlight so the tipped jar reads as glass, not a box
    poly([(842, 462), (884, 330), (912, 330), (870, 462)], (214, 238, 244))
    cookie(902, 436, 26)
    ellipse(828, 396, 31, 62, (226, 242, 246), INK, 7)
    ellipse(828, 396, 18, 44, (120, 84, 54))
    # lid knocked off beside the jar
    ellipse(986, 448, 30, 13, RED, INK, 5)
    circle(986, 437, 8, GOLD, INK, 3)
    # cookies spilling from the mouth onto the counter
    cookie(772, 446, 24)
    cookie(724, 456, 20)
    cookie(790, 414, 18)

    # ---- the world's worst guard dog (left, sitting tall) ----
    # wagging tail with motion arcs
    arc(150, 760, 105, 130, math.pi * 0.55, math.pi * 1.25, 34, DOG_D)
    arc(118, 700, 78, 96, math.pi * 0.8, math.pi * 1.35, 9, INK)
    # haunch and torso, chest puffed with pride
    ellipse(268, 782, 178, 128, DOG, INK, 7)
    ellipse(310, 668, 182, 222, DOG, INK, 7)
    ellipse(352, 700, 112, 168, CREAM)
    # hind paw with toes
    ellipse(430, 892, 84, 36, DOG, INK, 6)
    for tx in (462, 488):
        line(tx, 866, tx, 890, 6, INK)
    # planted front leg
    line(238, 700, 232, 876, 74, DOG)
    line(206, 712, 202, 868, 7, INK)
    line(272, 712, 266, 868, 7, INK)
    ellipse(234, 890, 62, 30, DOG, INK, 6)
    for tx in (216, 242):
        line(tx, 868, tx, 892, 6, INK)
    # the elevator paw: stretched flat as the raccoon's platform
    line(438, 646, 612, 578, 66, DOG)
    line(446, 618, 606, 552, 7, INK)
    line(452, 676, 612, 606, 7, INK)
    ellipse(648, 566, 76, 27, DOG, INK, 6)
    for tx in (676, 700):
        line(tx, 546, tx, 570, 6, INK)
    # floppy ear behind the head
    poly([(196, 262), (128, 330), (138, 486), (210, 520), (238, 400)],
         EAR, INK, 6)
    # head
    circle(312, 356, 142, DOG, INK, 7)
    # red collar low on the neck, gold badge pendant
    poly([(214, 486), (424, 462), (436, 508), (228, 536)], RED, INK, 6)
    circle(332, 524, 28, GOLD, INK, 5)
    star(332, 524, 17, (214, 140, 40))
    # guard cap, tilted, with a gold star badge
    ellipse(306, 242, 132, 76, NAVY, INK, 6)
    rect(174, 242, 438, 260, NAVY)
    ellipse(414, 272, 92, 22, NAVY_D, INK, 5)
    star(300, 216, 28, GOLD, INK)
    # snout, nose, proud grin with tongue out over the collar
    ellipse(386, 420, 86, 62, CREAM, INK, 6)
    ellipse(438, 392, 34, 25, BLACK)
    circle(428, 384, 9, WHITE)
    arc(392, 428, 52, 40, math.pi * 0.08, math.pi * 0.78, 9, INK)
    ellipse(404, 472, 28, 38, TONGUE, INK, 5)
    line(404, 446, 404, 496, 5, (196, 74, 96))
    # eyes shut in dopey pride, blush
    arc(268, 356, 34, 26, math.pi * 1.08, math.pi * 1.92, 11, INK)
    arc(392, 348, 30, 23, math.pi * 1.08, math.pi * 1.92, 11, INK)
    ellipse(228, 428, 28, 17, PINK)
    # little heart of pure job satisfaction
    circle(508, 300, 24, TONGUE)
    circle(552, 300, 24, TONGUE)
    poly([(486, 312), (574, 312), (530, 372)], TONGUE)

    # ---- raccoon accomplice, standing on the dog's paw ----
    # big striped tail curling behind, kept clear of the jar
    tail_pts = [(716, 520), (790, 575), (845, 545), (858, 480)]
    for i in range(len(tail_pts) - 1):
        x0, y0 = tail_pts[i]
        x1, y1 = tail_pts[i + 1]
        steps = 26
        for s in range(steps):
            t = s / steps
            band = RAC_D if (i * steps + s) // 9 % 2 else RAC
            circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), 34, band)
    arc(858, 512, 38, 66, -0.4, 1.4, 7, INK)
    # feet planted on the platform paw
    ellipse(612, 544, 34, 17, RAC_D, INK, 5)
    ellipse(692, 544, 34, 17, RAC_D, INK, 5)
    # body and belly
    ellipse(652, 452, 90, 104, RAC, INK, 7)
    ellipse(646, 476, 56, 72, CREAM)
    # cookie stack hugged against the belly
    cookie(570, 512, 34)
    cookie(562, 470, 34)
    cookie(572, 430, 32)
    # arm wrapped around the stack
    line(600, 420, 548, 484, 40, RAC)
    circle(546, 490, 22, RAC_D, INK, 5)
    # head: pointed ears, white face, bandit mask
    poly([(592, 268), (578, 196), (648, 238)], RAC, INK, 6)
    poly([(712, 268), (728, 196), (658, 238)], RAC, INK, 6)
    poly([(600, 252), (594, 216), (630, 240)], PINK)
    poly([(704, 252), (712, 216), (676, 240)], PINK)
    circle(652, 322, 84, RAC, INK, 7)
    ellipse(652, 342, 62, 54, WHITE)
    poly([(576, 308), (728, 308), (742, 332), (652, 352), (562, 332)],
         RAC_MASK, INK, 5)
    # eyes glancing sideways at the jar, very pleased
    circle(622, 324, 15, WHITE)
    circle(684, 324, 15, WHITE)
    circle(630, 324, 8, BLACK)
    circle(692, 324, 8, BLACK)
    circle(633, 320, 3, WHITE)
    circle(695, 320, 3, WHITE)
    ellipse(652, 362, 15, 11, BLACK)
    arc(652, 366, 30, 24, math.pi * 0.15, math.pi * 0.85, 8, INK)
    ellipse(598, 368, 18, 11, PINK)
    ellipse(706, 368, 18, 11, PINK)
    # reaching arm: paw at the jar mouth, cookie claimed
    line(716, 428, 786, 404, 42, RAC)
    circle(792, 402, 24, RAC_D, INK, 5)
    cookie(822, 386, 29)

    # ---- crumbs, sparkles, poster frame ----
    for cx, cy in ((700, 660), (742, 700), (668, 724), (786, 640),
                   (620, 664), (560, 900), (660, 918), (740, 896)):
        circle(cx, cy, 7, COOKIE_D)
        circle(cx + 16, cy + 10, 5, COOKIE)
    for sx, sy in ((770, 300), (600, 210), (896, 262)):
        star(sx, sy, 16, GOLD)
    rect(0, 0, W - 1, 13, NAVY_D)
    rect(0, H - 14, W - 1, H - 1, NAVY_D)
    rect(0, 0, 13, H - 1, NAVY_D)
    rect(W - 14, 0, W - 1, H - 1, NAVY_D)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += OUT[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
