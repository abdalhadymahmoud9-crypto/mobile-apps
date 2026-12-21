#!/usr/bin/env python3
"""Draw one launcher icon per shell: the same dark slate rounded square, a
different white glyph for each app, one PNG per Android density.

    python3 tools/make-icons.py

Writes app/src/<flavour>/res/mipmap-*/ic_launcher.png and the flavour's
values/strings.xml (app name + URL). Standard library only.
"""
import os
import struct
import zlib

BG = (0x2F, 0x48, 0x58, 255)
FG = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)

DENSITIES = (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192))

APPS = {
    "chess":    ("شطرنج",       "https://abdalhadymahmoud9-crypto.github.io/chess-replay/"),
    "expenses": ("مصاريفي",     "https://abdalhadymahmoud9-crypto.github.io/expense-tracker/"),
    "study":    ("خطة مذاكرة",  "https://abdalhadymahmoud9-crypto.github.io/study-planner/"),
    "todo":     ("قائمة مهام",  "https://abdalhadymahmoud9-crypto.github.io/todo-list/"),
    "tuktuk":   ("توك توك",     "https://abdalhadymahmoud9-crypto.github.io/tuktuk-race/"),
    "waei":     ("واعي أخضر",   "https://abdalhadymahmoud9-crypto.github.io/waei-akhdar/"),
    "zaker":    ("ذاكر بقا",    "https://abdalhadymahmoud9-crypto.github.io/zaker-baqa/"),
}


def blank(size):
    return [[CLEAR] * size for _ in range(size)]


def put(px, x, y, c=FG):
    if 0 <= y < len(px) and 0 <= x < len(px):
        px[y][x] = c


def rect(px, x0, y0, x1, y1, c=FG):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            put(px, x, y, c)


def disc(px, cx, cy, r, c=FG):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                put(px, x, y, c)


def ring(px, cx, cy, r_out, r_in, c=FG):
    for y in range(int(cy - r_out), int(cy + r_out) + 1):
        for x in range(int(cx - r_out), int(cx + r_out) + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if r_in * r_in <= d2 <= r_out * r_out:
                put(px, x, y, c)


def line(px, x0, y0, x1, y1, w=2, c=FG):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        disc(px, x, y, w / 2.0, c)


def rounded_square(px, x0, y0, x1, y1, r, c):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            cx = x0 + r if x < x0 + r else (x1 - r if x > x1 - r else x)
            cy = y0 + r if y < y0 + r else (y1 - r if y > y1 - r else y)
            if (x - cx) ** 2 + (y - cy) ** 2 > r * r:
                continue
            put(px, x, y, c)


def glyph(px, name, s):
    """Draw the app's mark inside the 128px design space."""
    if name == "chess":
        # 4x4 checkerboard
        cell = 15 * s
        x0, y0 = 64 * s - 2 * cell, 64 * s - 2 * cell
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    rect(px, x0 + c * cell, y0 + r * cell,
                         x0 + (c + 1) * cell - 1, y0 + (r + 1) * cell - 1)
    elif name == "expenses":
        # three bars of a spending chart
        base = 90 * s
        for i, h in enumerate((22, 40, 56)):
            x = (40 + i * 18) * s
            rect(px, x, base - h * s, x + 11 * s, base)
    elif name == "study":
        # calendar: a white frame with a solid header band, two prongs, four dots
        rounded_square(px, 34 * s, 40 * s, 94 * s, 94 * s, 6 * s, FG)
        rounded_square(px, 40 * s, 52 * s, 88 * s, 88 * s, 4 * s, BG)
        rect(px, 34 * s, 40 * s, 94 * s, 56 * s, FG)
        line(px, 48 * s, 34 * s, 48 * s, 46 * s, 3 * s)
        line(px, 80 * s, 34 * s, 80 * s, 46 * s, 3 * s)
        for r in range(2):
            for c in range(2):
                disc(px, (54 + c * 20) * s, (66 + r * 13) * s, 4 * s)
    elif name == "todo":
        # checklist: three rows, a box and a line each
        for i in range(3):
            y = (46 + i * 18) * s
            rounded_square(px, 36 * s, y, 50 * s, y + 12 * s, 3 * s, FG)
            rect(px, 58 * s, y + 4 * s, 92 * s, y + 8 * s, FG)
    elif name == "tuktuk":
        # two wheels and a cabin
        ring(px, 48 * s, 82 * s, 13 * s, 7 * s)
        ring(px, 84 * s, 82 * s, 13 * s, 7 * s)
        rounded_square(px, 36 * s, 44 * s, 96 * s, 70 * s, 8 * s, FG)
        rect(px, 46 * s, 52 * s, 68 * s, 62 * s, CLEAR)
    elif name == "waei":
        # a leaf: two arcs meeting at the tips, plus a stem
        for y in range(int(40 * s), int(90 * s)):
            t = (y - 40 * s) / (50 * s)
            half = (26 * s) * max(0.0, 1 - abs(2 * t - 1)) ** 0.6
            for x in range(int(64 * s - half), int(64 * s + half) + 1):
                put(px, x, y)
        line(px, 64 * s, 88 * s, 64 * s, 100 * s, 3 * s)
    elif name == "zaker":
        # an open book: two pages tilted down at the outer edges, a clear
        # spine, and a few text lines so it reads as a book even at 48px
        size = len(px)
        for X in range(size):
            x = X / s
            for Y in range(size):
                y = Y / s
                if 30 <= x <= 60:
                    top = 50 - (x - 30) * 6.0 / 30
                    bottom = 88 + (x - 30) * 4.0 / 30
                    if top <= y <= bottom:
                        put(px, X, Y)
                elif 67 <= x <= 97:
                    top = 44 + (x - 67) * 6.0 / 30
                    bottom = 92 - (x - 67) * 4.0 / 30
                    if top <= y <= bottom:
                        put(px, X, Y)
        # text lines on both pages
        for i in range(3):
            y = 58 + i * 10
            for X in range(int(35 * s), int(56 * s)):
                for Y in range(int(y * s), int((y + 2.5) * s) + 1):
                    put(px, X, Y, BG)
            for X in range(int(72 * s), int(93 * s)):
                for Y in range(int(y * s), int((y + 2.5) * s) + 1):
                    put(px, X, Y, BG)


def draw(name, size):
    s = size / 128.0
    px = blank(size)
    rounded_square(px, 10 * s, 10 * s, 118 * s, 118 * s, 22 * s, BG)
    glyph(px, name, s)
    return px


def write_png(path, px):
    size = len(px)
    raw = bytearray()
    for row in px:
        raw.append(0)
        for (r, g, b, a) in row:
            raw += bytes((r, g, b, a))

    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data
                + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    for flavour, (label, url) in APPS.items():
        base = f"app/src/{flavour}"
        os.makedirs(f"{base}/res/values", exist_ok=True)
        with open(f"{base}/res/values/strings.xml", "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n')
            f.write(f'    <string name="app_name">{label}</string>\n')
            f.write(f'    <string name="app_url">{url}</string>\n')
            f.write("</resources>\n")
        for density, px in DENSITIES:
            d = f"{base}/res/mipmap-{density}"
            os.makedirs(d, exist_ok=True)
            write_png(f"{d}/ic_launcher.png", draw(flavour, px))
        print(f"{flavour}: {label} -> {url}")


if __name__ == "__main__":
    main()
