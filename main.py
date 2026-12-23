#!/usr/bin/env python3
"""Render 'the cat clearly did not knock over that mug' as a 1024x1024 PNG.

Standard library only (the grader image has no Pillow): a small scanline
rasteriser draws the scene at 2x and box-downsamples it, then a minimal
PNG encoder writes /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2                # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)


def blend(i, color, alpha):
    r, g, b = color
    px[i] = int(px[i] * (1 - alpha) + r * alpha)
    px[i + 1] = int(px[i + 1] * (1 - alpha) + g * alpha)
    px[i + 2] = int(px[i + 2] * (1 - alpha) + b * alpha)


def put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            blend(i, color, alpha)


def hline(x0, x1, y, color, alpha=1.0):
    if y < 0 or y >= H:
        return
    x0, x1 = max(0, x0), min(W - 1, x1)
    if x1 < x0:
        return
    if alpha >= 1.0:
        row = bytes(color) * (x1 - x0 + 1)
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row
    else:
        for x in range(x0, x1 + 1):
            blend((y * W + x) * 3, color, alpha)


def rect(x, y, w, h, color, alpha=1.0):
    for yy in range(int(y * S), int((y + h) * S)):
        hline(int(x * S), int((x + w) * S) - 1, yy, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        hline(int(cx - dx), int(cx + dx), yy, color, alpha)


def polygon(points, color, alpha=1.0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            hline(int(a), int(b), yy, color, alpha)


def disc(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for k in range(steps + 1):
        t = k / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
    steps = 90
    prev = None
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


# palette
CREAM = (246, 231, 205)
WALL_D = (232, 211, 176)
WOOD = (176, 124, 78)
WOOD_D = (146, 98, 58)
ORANGE = (238, 148, 62)
ORANGE_D = (205, 108, 38)
CREAM_FUR = (253, 240, 216)
PINK = (244, 164, 164)
TEAL = (38, 140, 150)
TEAL_D = (24, 102, 112)
COFFEE = (92, 52, 28)
COFFEE_L = (140, 88, 48)
INK = (46, 34, 28)
WHITE = (255, 252, 246)
GREEN = (86, 160, 92)


def background():
    for y in range(0, 700):
        t = y / 700
        c = tuple(int(CREAM[i] * (1 - t) + WALL_D[i] * t) for i in range(3))
        rect(0, y, 1024, 1, c)
    rect(0, 700, 1024, 324, WOOD)
    for i, y in enumerate(range(712, 1024, 52)):
        rect(0, y, 1024, 4, WOOD_D)
        for x in range((i * 173) % 300, 1024, 340):
            rect(x, y, 4, 52, WOOD_D)
    rect(0, 694, 1024, 8, WOOD_D)
    # window with morning light, upper left
    rect(70, 70, 300, 360, (120, 84, 52))
    rect(88, 88, 264, 324, (178, 222, 238))
    disc(282, 158, 42, (255, 214, 110))
    ellipse(150, 150, 62, 26, WHITE, 0.85)
    ellipse(196, 138, 48, 22, WHITE, 0.85)
    polygon([(88, 412), (200, 300), (300, 412)], (128, 184, 120))
    polygon([(190, 412), (300, 322), (352, 412)], (104, 164, 104))
    rect(212, 88, 12, 324, (120, 84, 52))
    rect(88, 240, 264, 12, (120, 84, 52))
    polygon([(370, 430), (760, 700), (1024, 700), (640, 430)], (255, 238, 190), 0.20)
    # framed fish picture, upper right
    rect(742, 92, 210, 160, (120, 84, 52))
    rect(758, 108, 178, 128, (240, 246, 240))
    ellipse(842, 172, 52, 26, (240, 170, 80))
    polygon([(888, 172), (922, 146), (922, 198)], (240, 170, 80))
    disc(818, 164, 6, INK)
    # hanging plant
    thick_line(640, 0, 640, 92, 5, (120, 84, 52))
    polygon([(598, 92), (682, 92), (664, 152), (616, 152)], (196, 104, 72))
    for dx, dy in [(-38, 30), (-16, 52), (8, 58), (32, 40), (0, 26), (-28, 66), (24, 70)]:
        ellipse(640 + dx, 96 + dy, 20, 12, (96, 168, 96))


def cat():
    # soft shadow
    ellipse(430, 918, 300, 52, (90, 58, 34), 0.35)
    # tail curling round the front, striped
    arc(438, 800, 268, 118, 168, 392, 54, ORANGE)
    for a in range(196, 386, 34):
        r = math.radians(a)
        x, y = 438 + 268 * math.cos(r), 800 + 118 * math.sin(r)
        thick_line(x - 12, y - 18, x + 12, y + 18, 13, ORANGE_D)
    # haunches and body
    ellipse(292, 800, 118, 132, ORANGE)
    ellipse(568, 800, 118, 132, ORANGE)
    ellipse(430, 690, 196, 238, ORANGE)
    ellipse(430, 742, 118, 168, CREAM_FUR)
    # body stripes: short curved marks hugging each flank
    for y in range(560, 800, 58):
        arc(300, y, 52, 26, 140, 235, 12, ORANGE_D)
        arc(560, y, 52, 26, -55, 40, 12, ORANGE_D)
    # tail tip curling into view in front of the right haunch
    arc(600, 856, 96, 62, -30, 150, 44, ORANGE)
    for a in (0, 55, 110):
        r = math.radians(a)
        x, y = 600 + 96 * math.cos(r), 856 + 62 * math.sin(r)
        thick_line(x - 10, y - 16, x + 10, y + 16, 12, ORANGE_D)
    # front legs and paws, one paw suspiciously coffee-stained
    rect(356, 742, 52, 168, ORANGE)
    rect(452, 742, 52, 168, ORANGE)
    ellipse(382, 916, 52, 26, CREAM_FUR)
    ellipse(478, 916, 52, 26, CREAM_FUR)
    ellipse(506, 908, 30, 16, COFFEE_L, 0.75)
    for x in (362, 382, 402, 458, 478, 498):
        thick_line(x, 902, x, 924, 4, ORANGE_D)
    # ears
    polygon([(300, 392), (322, 238), (420, 330)], ORANGE)
    polygon([(560, 392), (538, 238), (440, 330)], ORANGE)
    polygon([(322, 368), (336, 282), (394, 336)], PINK)
    polygon([(538, 368), (524, 282), (466, 336)], PINK)
    # head
    ellipse(430, 446, 178, 158, ORANGE)
    ellipse(430, 512, 104, 72, CREAM_FUR)
    # forehead stripes
    for dx in (-56, 0, 56):
        thick_line(430 + dx, 300, 430 + dx, 352, 13, ORANGE_D)
    for sgn in (-1, 1):
        thick_line(430 + sgn * 150, 452, 430 + sgn * 108, 466, 11, ORANGE_D)
        thick_line(430 + sgn * 148, 500, 430 + sgn * 110, 504, 11, ORANGE_D)
    # raised innocent brows
    arc(362, 398, 44, 20, 195, 345, 9, ORANGE_D)
    arc(498, 398, 44, 20, 195, 345, 9, ORANGE_D)
    # huge wide eyes staring straight at the viewer
    for cx in (362, 498):
        ellipse(cx, 452, 46, 52, WHITE)
        ellipse(cx, 456, 30, 38, GREEN)
        ellipse(cx, 458, 15, 27, INK)
        disc(cx - 12, 436, 10, WHITE)
        disc(cx + 12, 474, 5, WHITE)
        arc(cx, 452, 46, 52, 180, 360, 7, INK)
    # nose and flat, blameless mouth
    polygon([(414, 522), (446, 522), (430, 542)], (226, 110, 120))
    thick_line(430, 542, 430, 554, 5, INK)
    arc(414, 550, 17, 12, 20, 160, 5, INK)
    arc(446, 550, 17, 12, 20, 160, 5, INK)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in [(-16, -26), (2, 0), (20, 26)]:
            thick_line(430 + sgn * 74, 522 + dy,
                       430 + sgn * 196, 522 + dy + tilt, 4, WHITE, 0.9)
    # blush
    ellipse(306, 520, 34, 18, PINK, 0.45)
    ellipse(554, 520, 34, 18, PINK, 0.45)


def mug_and_spill():
    ellipse(806, 934, 190, 34, (90, 58, 34), 0.30)
    # coffee spill spreading toward the cat
    polygon([(640, 900), (720, 862), (846, 856), (952, 884), (978, 928),
             (900, 968), (742, 972), (652, 944)], COFFEE)
    polygon([(690, 904), (780, 884), (880, 892), (920, 922), (840, 948),
             (724, 940)], COFFEE_L, 0.55)
    # round the puddle's corners with overlapping lobes
    for x, y, rx, ry in [(668, 922, 52, 30), (760, 884, 84, 26),
                         (900, 896, 76, 30), (930, 936, 56, 28),
                         (800, 954, 96, 26), (700, 950, 62, 24)]:
        ellipse(x, y, rx, ry, COFFEE)
    ellipse(756, 906, 58, 13, (196, 140, 92), 0.7)
    for x, y, r in [(622, 922, 15), (596, 948, 10), (966, 862, 12), (700, 976, 9)]:
        ellipse(x, y, r, r * 0.55, COFFEE)
    # paw prints walking away from the scene
    for x, y in [(612, 884), (566, 916), (612, 950)]:
        ellipse(x, y, 17, 13, COFFEE, 0.85)
        for dx in (-18, -6, 6, 18):
            disc(x + dx, y - 17, 6, COFFEE, 0.85)
    # toppled mug on its side, mouth facing the viewer-left
    polygon([(748, 736), (934, 700), (962, 842), (776, 884)], TEAL)
    polygon([(748, 736), (934, 700), (946, 756), (760, 792)], TEAL_D)
    ellipse(762, 810, 34, 76, TEAL_D)
    ellipse(762, 810, 24, 62, COFFEE)
    ellipse(756, 782, 10, 26, COFFEE_L, 0.8)
    # handle, now pointing up
    arc(884, 690, 58, 44, 180, 392, 24, TEAL)
    arc(884, 690, 58, 44, 200, 360, 9, TEAL_D)
    # a painted stripe and a drip escaping the rim
    thick_line(806, 726, 832, 872, 16, (250, 214, 120))
    polygon([(736, 852), (764, 852), (756, 902), (742, 902)], COFFEE)
    ellipse(800, 764, 66, 16, WHITE, 0.28)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]; g += px[i + 1]; b += px[i + 2]
            o = (y * 1024 + x) * 3
            n = S * S
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * 3072:(y + 1) * 3072] for y in range(1024))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    background()
    cat()
    mug_and_spill()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png", downsample())


if __name__ == "__main__":
    main()
