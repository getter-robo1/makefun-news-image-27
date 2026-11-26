"""News image -- Friday 27 November 2026.

Draws one 1024x1024 newspaper front page summing up the day's world news:
the drone attack on Kuwait, the Bangkok refinery fire, Kim Jong Un's
nuclear vow, Ramaphosa's court win, the storm that stopped the Macy's
parade, and the Cairo tanker fire.

Pure Python standard library: its own 5x7 bitmap font, its own shape
drawing, its own PNG encoder (zlib + struct). No network, no system
fonts, no third-party packages. Deterministic: the same bytes every run.

Usage:
    python3 main.py            # writes /output/entry.png (or out.png)
    python3 main.py out.png    # writes out.png instead
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 229)
INK = (25, 25, 25)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
NAVY = (14, 27, 51)
NIGHT = (18, 32, 58)
OCHRE = (198, 138, 46)
DARKOCHRE = (150, 100, 40)
ORANGE = (230, 120, 30)
YELLOW = (245, 196, 66)
GREY = (120, 120, 115)
LIGHTGREY = (200, 200, 192)
SKY = (232, 201, 160)
STEEL = (90, 100, 115)
WHITE = (250, 250, 248)
PALE = (245, 230, 180)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, "1" = ink.
# ---------------------------------------------------------------------------

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}


def text_width(s, scale):
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def wrap_text(s, max_w, scale):
    """Split s into lines that fit max_w pixels at the given scale."""
    lines = []
    for chunk in s.split("\n"):
        words = chunk.split(" ")
        cur = ""
        for w in words:
            trial = w if not cur else cur + " " + w
            if text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                while text_width(w, scale) > max_w:
                    cut = max_w // (6 * scale)
                    lines.append(w[:cut])
                    w = w[cut:]
                cur = w
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# Canvas + PNG encoder
# ---------------------------------------------------------------------------

class Canvas(object):
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(x, x + t):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                self.set(xx, y, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def circle(self, cx, cy, r, c, t=1):
        for a in range(360):
            rad = math.radians(a)
            x = int(cx + r * math.cos(rad))
            y = int(cy + r * math.sin(rad))
            for b in range(t):
                self.set(x + b, y, c)

    def fill_poly(self, pts, c):
        ys = [p[1] for p in pts]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, yy0 = pts[i]
                x1, yy1 = pts[(i + 1) % n]
                if yy0 == yy1:
                    continue
                if (y >= min(yy0, yy1)) and (y < max(yy0, yy1)):
                    x = x0 + (y - yy0) * (x1 - x0) / (yy1 - yy0)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, c)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(ry * ry))))
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def rect(self, x, y, w, h, c, t=2):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def text(self, s, x, y, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.fill_rect(cx + col * scale, y + r * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, s, cx, y, scale, c):
        x = cx - text_width(s, scale) // 2
        self.text(s, x, y, scale, c)

    def para(self, s, x, y, max_w, scale, c, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        yy = y
        for line in wrap_text(s, max_w, scale):
            self.text(line, x, yy, scale, c)
            yy += leading
        return yy


def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(w, h, px):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += px[y * w * 3:(y + 1) * w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# Small pictograms
# ---------------------------------------------------------------------------

def flame(cv, cx, base_y, w, h):
    """A flame rising from (cx, base_y)."""
    cv.fill_poly([(cx - w // 2, base_y), (cx, base_y - h),
                  (cx + w // 2, base_y)], ORANGE)
    cv.fill_poly([(cx - w // 4, base_y), (cx, base_y - int(h * 0.62)),
                  (cx + w // 4, base_y)], YELLOW)
    cv.fill_circle(cx, base_y - h // 5, max(2, w // 8), YELLOW)


def smoke(cv, cx, cy, r):
    cv.fill_circle(cx, cy, r, GREY)
    cv.fill_circle(cx - r, cy + r // 2, r * 3 // 4, GREY)
    cv.fill_circle(cx + r, cy + r // 2, r * 3 // 4, GREY)
    cv.fill_circle(cx, cy - r, r // 2, LIGHTGREY)


def kicker(cv, x, y, label, scale=2):
    w = text_width(label, scale) + 14
    h = 7 * scale + 8
    cv.fill_rect(x, y, w, h, RED)
    cv.text(label, x + 7, y + 4, scale, WHITE)
    return w, h


# ---------------------------------------------------------------------------
# Panels
# ---------------------------------------------------------------------------

def lead_panel(cv, x, y, w, h):
    cv.rect(x, y, w, h, INK, 2)
    ax, ay = x + 16, y + 16
    aw, ah = 556, h - 32
    # --- night sky over the Gulf ---
    cv.fill_rect(ax, ay, aw, ah, NIGHT)
    for (sx, sy) in [(40, 26), (120, 60), (210, 30), (300, 70), (380, 40),
                      (470, 26), (520, 80), (90, 110), (250, 120), (430, 110)]:
        cv.fill_rect(ax + sx, ay + sy, 3, 3, WHITE)
    cv.fill_circle(ax + 480, ay + 52, 26, PALE)
    cv.fill_circle(ax + 472, ay + 46, 22, NIGHT)
    # desert dunes
    cv.fill_poly([(ax, ay + ah), (ax, ay + ah - 70), (ax + 200, ay + ah - 40),
                  (ax + 380, ay + ah - 74), (ax + aw, ay + ah - 44),
                  (ax + aw, ay + ah)], DARKOCHRE)
    cv.fill_poly([(ax, ay + ah), (ax, ay + ah - 34), (ax + 260, ay + ah - 12),
                  (ax + aw, ay + ah - 30), (ax + aw, ay + ah)], OCHRE)
    # radar station: mast + dish
    mx, my = ax + 150, ay + ah - 96
    cv.fill_rect(mx - 4, my - 92, 8, 92, STEEL)
    cv.fill_rect(mx - 26, my, 52, 8, STEEL)
    cv.fill_circle(mx, my - 104, 30, LIGHTGREY)
    cv.fill_circle(mx, my - 104, 20, GREY)
    cv.line(mx, my - 104, mx + 58, my - 138, YELLOW, 2)
    cv.line(mx, my - 104, mx + 74, my - 118, YELLOW, 2)
    # drone silhouette
    dx, dy = ax + 330, ay + 96
    cv.fill_rect(dx - 16, dy - 6, 32, 12, INK)
    cv.line(dx - 30, dy - 14, dx + 30, dy - 14, INK, 2)
    cv.line(dx - 30, dy + 14, dx + 30, dy + 14, INK, 2)
    cv.fill_circle(dx - 30, dy - 14, 5, INK)
    cv.fill_circle(dx + 30, dy - 14, 5, INK)
    cv.fill_circle(dx - 30, dy + 14, 5, INK)
    cv.fill_circle(dx + 30, dy + 14, 5, INK)
    cv.fill_rect(dx - 3, dy + 6, 6, 14, INK)
    # explosion over the station
    ex, ey = ax + 430, ay + 150
    cv.fill_circle(ex, ey, 46, ORANGE)
    cv.fill_circle(ex, ey, 30, YELLOW)
    cv.fill_circle(ex, ey, 14, WHITE)
    flame(cv, ex - 26, ey - 24, 20, 34)
    flame(cv, ex + 22, ey - 28, 18, 30)
    flame(cv, ex - 2, ey - 40, 20, 38)
    smoke(cv, ex - 10, ey - 66, 16)
    smoke(cv, ex + 26, ey - 80, 12)
    # --- text column ---
    tx = x + 600
    tw = x + w - 16 - tx
    kicker(cv, tx, y + 18, "GULF CRISIS")
    cv.text("DRONES OVER", tx, y + 58, 5, INK)
    cv.text("KUWAIT", tx, y + 104, 5, RED)
    cv.hline(tx, tx + tw, y + 152, INK, 2)
    cv.para("Iranian drones hit a Kuwait air-defence site on "
            "Thursday, killing two Italian technicians. Italy "
            "and Kuwait blame Tehran; Iran denies it.", tx, y + 166,
            tw, 2, INK)
    cv.text("2 KILLED - 2 WOUNDED", tx, y + 268, 2, RED)
    cv.text("RHEINMETALL TECHNICIANS", tx, y + 288, 2, INK)
    cv.text("SOURCES: REUTERS - CNN - WSJ", tx, y + 308, 2, GREY)


def bangkok_panel(cv, x, y, w, h):
    cv.rect(x, y, w, h, INK, 2)
    ax, ay = x + 14, y + 14
    aw, ah = w - 28, 64
    cv.fill_rect(ax, ay, aw, ah, SKY)
    # refinery towers
    for (tx, twd, th) in [(30, 34, 52), (86, 26, 40), (132, 40, 58)]:
        cv.fill_rect(ax + tx, ay + ah - th, twd, th, STEEL)
        cv.fill_rect(ax + tx - 3, ay + ah - th - 6, twd + 6, 6, INK)
    cv.line(ax + 64, ay + ah - 26, ax + 130, ay + ah - 26, STEEL, 4)
    cv.fill_circle(ax + 200, ay + 40, 22, LIGHTGREY)
    cv.fill_rect(ax + 196, ay + 40, 8, ah - 40, STEEL)
    flame(cv, ax + 52, ay + ah - 48, 32, 44)
    flame(cv, ax + 150, ay + ah - 54, 26, 38)
    smoke(cv, ax + 250, ay + 16, 12)
    smoke(cv, ax + 300, ay + 10, 10)
    ty = y + 90
    kicker(cv, x + 14, ty, "THAILAND")
    cv.text("BANGKOK", x + 14, ty + 28, 3, INK)
    cv.text("REFINERY BLAZE", x + 14, ty + 50, 3, RED)
    cv.para("Blast and fire at Bangchak's Phra Khanong refinery "
            "injures nine, three critically. All units shut.",
            x + 14, ty + 76, w - 28, 2, INK, leading=16)


def korea_panel(cv, x, y, w, h):
    cv.rect(x, y, w, h, INK, 2)
    ax, ay = x + 14, y + 14
    aw, ah = w - 28, 64
    cv.fill_rect(ax, ay, aw, ah, NAVY)
    for (sx, sy) in [(30, 18), (90, 40), (160, 14), (240, 34), (330, 20),
                      (400, 44), (60, 52), (280, 50)]:
        cv.fill_rect(ax + sx, ay + sy, 3, 3, WHITE)
    # missile on its launcher, nose up
    mx, my = ax + 210, ay + ah - 12
    cv.fill_poly([(mx - 9, my), (mx - 9, my - 44), (mx, my - 58),
                  (mx + 9, my - 44), (mx + 9, my)], LIGHTGREY)
    cv.fill_poly([(mx - 9, my - 44), (mx, my - 58), (mx + 9, my - 44)],
                 RED)
    cv.fill_poly([(mx - 16, my), (mx - 9, my - 12), (mx - 9, my)], RED)
    cv.fill_poly([(mx + 16, my), (mx + 9, my - 12), (mx + 9, my)], RED)
    flame(cv, mx, my, 20, 22)
    cv.fill_rect(ax, ay + ah - 6, aw, 6, INK)
    ty = y + 90
    kicker(cv, x + 14, ty, "NORTH KOREA")
    cv.text("KIM VOWS", x + 14, ty + 28, 3, INK)
    cv.text("MORE NUKES", x + 14, ty + 50, 3, RED)
    cv.para("Kim inspects two nuclear plants and orders more "
            "weapons built, snubbing Trump's offer to meet.",
            x + 14, ty + 76, w - 28, 2, INK, leading=16)


def small_panel(cv, x, y, w, h, tag, head1, head2, body, art):
    cv.rect(x, y, w, h, INK, 2)
    ax, ay = x + 12, y + 12
    aw = w - 24
    art(cv, ax, ay, aw, 40)
    ty = y + 58
    kicker(cv, x + 12, ty, tag)
    cv.text(head1, x + 12, ty + 24, 2, INK)
    cv.text(head2, x + 12, ty + 40, 2, RED)
    cv.para(body, x + 12, ty + 58, w - 24, 2, INK, leading=15)


def art_court(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, PAPER)
    cx = x + w // 2
    cv.fill_rect(cx - 3, y + 6, 6, h - 12, INK)
    cv.fill_rect(cx - 34, y + h - 8, 68, 6, INK)
    cv.hline(cx - 52, cx + 52, y + 12, INK, 3)
    for sgn in (-1, 1):
        px = cx + sgn * 44
        cv.line(cx + sgn * 50, y + 12, px, y + 30, INK, 2)
        cv.fill_poly([(px - 16, y + 30), (px + 16, y + 30),
                      (px, y + 44)], OCHRE)


def art_storm(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (168, 190, 214))
    cx = x + w // 2
    cv.fill_ellipse(cx, y + 22, 46, 20, RED)
    cv.vline(cx - 22, y + 8, y + 36, WHITE, 2)
    cv.vline(cx + 22, y + 8, y + 36, WHITE, 2)
    cv.fill_rect(cx - 8, y + 42, 16, 8, OCHRE)
    for (rx, ry) in [(20, 8), (60, 20), (110, 6), (160, 22), (210, 10),
                      (250, 26), (40, 34), (140, 38), (220, 40)]:
        cv.line(x + rx, y + ry, x + rx - 6, y + ry + 10, BLUE, 2)


def art_tanker(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (214, 196, 168))
    cv.fill_rect(x, y + h - 16, w, 16, (70, 70, 70))
    cx = x + w // 2
    cv.fill_rect(cx - 70, y + 22, 140, 18, STEEL)
    cv.fill_circle(cx - 70, y + 31, 9, INK)
    cv.fill_circle(cx + 70, y + 31, 9, INK)
    cv.fill_circle(cx - 46, y + 44, 7, INK)
    cv.fill_circle(cx + 46, y + 44, 7, INK)
    flame(cv, cx - 30, y + 22, 24, 22)
    flame(cv, cx + 24, y + 22, 20, 18)
    smoke(cv, cx + 60, y + 4, 9)


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------

def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.text_center("THE WORLD TODAY", W // 2, 22, 8, INK)
    cv.text_center("FRIDAY 27 NOVEMBER 2026", W // 2, 92, 3, INK)
    cv.hline(28, W - 28, 122, INK, 2)
    cv.hline(28, W - 28, 127, INK, 1)
    # lead
    lead_panel(cv, 28, 140, 968, 330)
    # second row
    bangkok_panel(cv, 28, 482, 476, 218)
    korea_panel(cv, 520, 482, 476, 218)
    # third row
    small_panel(cv, 28, 714, 312, 168, "SOUTH AFRICA",
                "RAMAPHOSA WINS", "IN COURT",
                "High Court sets aside the Phala Phala report; "
                "inquiry ends.", art_court)
    small_panel(cv, 356, 714, 312, 168, "USA",
                "STORM STOPS", "MACY'S PARADE",
                "Nor'easter forces the first postponement of the "
                "100th parade.", art_storm)
    small_panel(cv, 684, 714, 312, 168, "EGYPT",
                "CAIRO TANKER", "FIRE: 31 DEAD",
                "Tanker crash ignites a blaze; 21 hurt, "
                "27 vehicles burned.", art_tanker)
    # footer
    cv.hline(28, W - 28, 898, INK, 2)
    kicker(cv, 28, 912, "ALSO TODAY")
    cv.para("EU LEADERS WEIGH A EUR 1.6 TRILLION BUDGET AND MORE AID "
            "FOR UKRAINE - FRESH ISRAELI STRIKES HIT GAZA AS THE "
            "CEASEFIRE STRAINS - CHESS: GUKESH AND SINDAROV DRAW "
            "MARATHON GAME 3 - INDONESIA SEARCHES FOR MINERS TRAPPED "
            "IN AN ILLEGAL GOLD MINE - US WEIGHS NEW TARIFFS ON "
            "INDIA, CHINA AND THE EU", 28, 940, W - 56, 2, INK)
    return cv


def main(argv):
    if len(argv) > 1:
        out = argv[1]
    elif os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = "out.png"
    cv = build()
    data = encode_png(W, H, cv.px)
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
