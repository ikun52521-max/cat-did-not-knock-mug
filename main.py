"""Draw 'the cat clearly did not knock over that mug' as a 1024x1024 PNG.

Pure standard library: a small raster canvas with ellipse / polygon /
thick-line primitives, encoded as PNG with zlib. The scene: a calm
orange cat sitting upright, paws neatly together, eyes slid sideways
toward a tipped-over mug and a coffee spill, under a hand-lettered
sign that reads NOT ME.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        seg = bytes(rgb) * (min(W, x1) - max(0, x0))
        px[row + max(0, x0) * 3: row + max(0, x0) * 3 + len(seg)] = seg


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        if len(xs) >= 2:
            rect(int(min(xs)), y, int(max(xs)) + 1, y + 1, rgb)


def thick_line(x0, y0, x1, y1, width, rgb):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i / steps
        y = y0 + (y1 - y0) * i / steps
        ellipse(x, y, width, width, rgb)


def ring(cx, cy, rx, ry, width, rgb):
    for y in range(int(cy - ry - width), int(cy + ry + width) + 1):
        for x in range(int(cx - rx - width), int(cx + rx + width) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1.0 <= d <= (1.0 + width / min(rx, ry)) ** 2:
                put(x, y, rgb)


# 5x7 block letters for the sign
FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    " ": ["00000"] * 7,
}


def text(x, y, s, scale, rgb):
    for ch in s:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rect(x + c * scale, y + r * scale, x + (c + 1) * scale, y + (r + 1) * scale, rgb)
        x += 6 * scale


def draw():
    wall = (238, 226, 199)
    floor = (176, 132, 92)
    rect(0, 0, W, 700, wall)
    rect(0, 700, W, H, floor)
    for x in range(0, W, 128):  # floor boards
        rect(x, 700, x + 4, H, (150, 108, 72))
    rect(0, 692, W, 704, (120, 86, 56))
    # window with daylight, left
    rect(70, 90, 330, 420, (150, 196, 222))
    rect(70, 90, 330, 108, (110, 78, 52)); rect(70, 402, 330, 420, (110, 78, 52))
    rect(70, 90, 88, 420, (110, 78, 52)); rect(312, 90, 330, 420, (110, 78, 52))
    rect(192, 90, 208, 420, (110, 78, 52)); rect(70, 246, 330, 262, (110, 78, 52))
    ellipse(255, 165, 42, 42, (250, 214, 90))
    # sign on the wall: NOT ME
    rect(560, 80, 960, 230, (250, 246, 235))
    rect(560, 80, 960, 94, (90, 64, 44)); rect(560, 216, 960, 230, (90, 64, 44))
    rect(560, 80, 574, 230, (90, 64, 44)); rect(946, 80, 960, 230, (90, 64, 44))
    text(628, 118, "NOT ME", 10, (60, 44, 34))
    # rug
    ellipse(512, 905, 430, 95, (150, 70, 70))
    ellipse(512, 905, 380, 78, (176, 92, 88))
    # coffee spill (drawn before the mug and cat paws)
    coffee = (92, 54, 30)
    ellipse(770, 880, 190, 46, coffee)
    ellipse(660, 845, 90, 26, coffee)
    ellipse(905, 905, 70, 20, coffee)
    ellipse(600, 905, 34, 12, coffee)
    ellipse(845, 828, 26, 10, coffee)
    # tipped mug on its side, mouth facing the spill
    mug = (64, 116, 168)
    mug_dark = (44, 84, 128)
    polygon([(700, 790), (860, 760), (875, 845), (715, 875)], mug)
    ellipse(862, 802, 26, 46, mug_dark)
    ellipse(862, 802, 17, 36, coffee)
    ring(705, 832, 34, 40, 11, mug_dark)  # handle
    thick_line(740, 782, 745, 862, 7, (240, 244, 248))  # stripe
    # cat: tail curled around, body, head
    fur = (232, 146, 62)
    fur_dark = (196, 108, 40)
    cream = (252, 232, 200)
    thick_line(250, 880, 430, 930, 34, fur)
    thick_line(430, 930, 560, 915, 30, fur)
    for x in (300, 370, 445):  # tail stripes
        thick_line(x, 884 + (x - 300) // 6, x + 8, 918 + (x - 300) // 6, 9, fur_dark)
    ellipse(415, 720, 175, 215, fur)          # body
    ellipse(415, 770, 105, 150, cream)        # belly
    polygon([(300, 430), (330, 300), (400, 405)], fur)   # ears
    polygon([(530, 430), (500, 300), (430, 405)], fur)
    polygon([(322, 405), (338, 335), (378, 398)], (244, 178, 168))
    polygon([(508, 405), (492, 335), (452, 398)], (244, 178, 168))
    ellipse(415, 475, 165, 140, fur)          # head
    for x in (365, 415, 465):                 # forehead stripes
        thick_line(x, 352, x, 392, 8, fur_dark)
    ellipse(415, 545, 92, 62, cream)          # muzzle
    # eyes slid sideways toward the mug: white, iris pushed right
    for cx in (350, 480):
        ellipse(cx, 468, 34, 26, (255, 255, 255))
        ellipse(cx + 16, 468, 15, 20, (52, 120, 72))
        ellipse(cx + 18, 468, 6, 15, (20, 20, 20))
        ellipse(cx + 21, 460, 4, 4, (255, 255, 255))
    thick_line(312, 428, 382, 418, 7, fur_dark)   # raised innocent brows
    thick_line(518, 428, 448, 418, 7, fur_dark)
    polygon([(398, 522), (432, 522), (415, 540)], (214, 110, 118))  # nose
    thick_line(415, 540, 415, 556, 5, (120, 70, 50))
    thick_line(415, 556, 388, 570, 5, (120, 70, 50))   # small calm mouth
    thick_line(415, 556, 442, 570, 5, (120, 70, 50))
    for dy in (-14, 0, 14):                   # whiskers
        thick_line(320, 535 + dy, 205, 525 + dy * 2, 3, (250, 250, 250))
        thick_line(510, 535 + dy, 625, 525 + dy * 2, 3, (250, 250, 250))
    # front legs straight down, paws neatly together (very innocent)
    rect(352, 760, 398, 905, fur)
    rect(432, 760, 478, 905, fur)
    ellipse(375, 912, 40, 22, cream)
    ellipse(455, 912, 40, 22, cream)
    for x in (362, 388, 442, 468):
        thick_line(x, 900, x, 922, 3, fur_dark)
    # one wet paw print trail leading away from the spill to the cat
    for cx, cy in ((640, 880), (585, 905), (530, 885)):
        ellipse(cx, cy, 16, 12, coffee)
        for dx in (-18, -6, 6, 18):
            ellipse(cx + dx, cy - 16, 6, 8, coffee)


def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(png_bytes())
    os.chmod("/output/entry.png", 0o644)


if __name__ == "__main__":
    main()
