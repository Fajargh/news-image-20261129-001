#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday, 29 November 2026.

Draws one 1024x1024 PNG summing up the world news of 29 November 2026.
Pure Python 3.13 standard library only (zlib + struct for the PNG encoder).
Deterministic: two runs write byte-identical files. No network at runtime.

Stories (all verified from news reported on 29 November 2026):
  1. Spain votes in a snap general election (38.7m voters, 350 seats).
  2. Taiwan local elections: KMT wins 11 of 22 races; nuclear vote passes 62%.
  3. School blast in Asadabad, Kunar, Afghanistan: 10 killed, 110 hurt.
  4. Magnitude 5.0 quake off the California coast shakes Los Angeles.
  5. Davis Cup: Spain beat Great Britain 2-0 to reach the final.
  6. Israel: Netanyahu offers rival Eisenkot first turn as PM in unity talks.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 243, 234)
INK = (20, 24, 31)
NAVY = (20, 33, 61)
NAVY_LIGHT = (38, 58, 94)
GOLD = (232, 163, 23)
RED = (193, 39, 45)
WHITE = (255, 255, 255)
PANEL = (255, 255, 255)
PANEL_LINE = (203, 196, 182)
MUTED = (74, 82, 96)
TEAL = (14, 124, 123)
GREEN = (46, 125, 50)
SKY = (135, 190, 222)
SAND = (233, 214, 171)
GREYBLUE = (168, 178, 190)
ORANGE = (230, 126, 34)
BALL_YELLOW = (204, 255, 0)
COURT = (58, 124, 66)

# ------------------------------------------------------------- 5x7 font -----
# Each glyph: 7 rows, bit 4 = leftmost pixel. Uppercase + digits + punctuation.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
}

CHAR_W = 6  # 5 pixels + 1 spacing, times scale
CHAR_H = 7


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            for ty in range(thick):
                for tx in range(thick):
                    self.set(x + tx, y + ty, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, color)
                else:
                    if abs(d2 - r * r) <= r * 2:
                        self.set(xx, yy, color)

    def ellipse(self, cx, cy, rx, ry, color, fill=True):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
                if fill:
                    if v <= 1.0:
                        self.set(xx, yy, color)
                else:
                    if abs(v - 1.0) <= 0.12:
                        self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def star(self, cx, cy, r_out, r_in, points, color):
        import math
        verts = []
        for i in range(points * 2):
            ang = -math.pi / 2 + i * math.pi / points
            r = r_out if i % 2 == 0 else r_in
            verts.append((cx + int(r * math.cos(ang)),
                          cy + int(r * math.sin(ang))))
        for i in range(points * 2):
            x0, y0 = verts[i]
            x1, y1 = verts[(i + 1) % (points * 2)]
            self.line(x0, y0, x1, y1, color, thick=2)
        # fill by scanline fan from centre
        for i in range(points * 2):
            x0, y0 = verts[i]
            self.line(cx, cy, x0, y0, color, thick=1)

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(CHAR_H):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += CHAR_W * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - text_width(text, scale) // 2
        self.draw_text(x, y, text, scale, color)

    def draw_block(self, x, y, max_w, text, scale, color, line_gap=4):
        """Wrapped, left-aligned text block. Returns y after the block."""
        max_chars = max(1, max_w // (CHAR_W * scale))
        yy = y
        for line_text in wrap_text(text, max_chars):
            self.draw_text(x, yy, line_text, scale, color)
            yy += CHAR_H * scale + line_gap
        return yy


# ---------------------------------------------------------------- scenes ----
def scene_spain(c, x, y, w, h):
    # Spanish flag bands: red - yellow - red, with a ballot box.
    c.rect(x, y, w, h // 4, RED)
    c.rect(x, y + h // 4, w, h // 2, GOLD)
    c.rect(x, y + 3 * h // 4, w, h - 3 * h // 4, RED)
    bx, by, bw, bh = x + w // 2 - 52, y + 58, 104, 78
    c.rect(bx, by, bw, bh, WHITE)
    c.rect(bx, by, bw, 10, INK)
    c.rect(bx - 4, by - 14, bw + 8, 14, INK)
    c.rect(bx + 18, by - 12, 68, 3, WHITE)
    # ballot paper with a tick, half-inserted
    c.rect(bx + 34, by - 46, 36, 36, WHITE)
    c.rect(bx + 34, by - 46, 36, 36, WHITE)
    c.line(bx + 40, by - 28, bx + 48, by - 20, GREEN, thick=4)
    c.line(bx + 48, by - 20, bx + 64, by - 40, GREEN, thick=4)
    c.rect(bx, by, bw, bh, WHITE)  # box front redrawn over paper bottom
    c.rect(bx, by, bw, 10, INK)
    c.line(bx + 40, by + 26, bx + 48, by + 34, RED, thick=4)
    c.line(bx + 48, by + 34, bx + 64, by + 14, RED, thick=4)


def scene_taiwan(c, x, y, w, h):
    # Teal field, gold atom (nuclear referendum) above a small ballot box.
    c.rect(x, y, w, h, TEAL)
    cx, cy = x + w // 2, y + 78
    c.ellipse(cx, cy, 62, 22, GOLD, fill=False)
    # two tilted orbit lines crossing the nucleus, suggesting the atom
    c.line(cx - 52, cy - 30, cx + 52, cy + 30, GOLD, thick=3)
    c.line(cx - 52, cy + 30, cx + 52, cy - 30, GOLD, thick=3)
    c.circle(cx, cy, 12, GOLD)
    c.circle(cx, cy, 6, WHITE)
    # small ballot box
    bx, by = x + w // 2 - 40, y + 128
    c.rect(bx, by, 80, 44, WHITE)
    c.rect(bx, by, 80, 8, INK)
    c.line(bx + 28, by + 16, bx + 36, by + 24, RED, thick=4)
    c.line(bx + 36, by + 24, bx + 54, by + 6, RED, thick=4)


def scene_afghanistan(c, x, y, w, h):
    # Grey-blue sky, school building, orange blast burst above it.
    c.rect(x, y, w, h, GREYBLUE)
    c.star(x + w // 2, y + 52, 44, 18, 8, ORANGE)
    c.circle(x + w // 2, y + 52, 14, (255, 196, 66))
    # school
    sx, sy, sw, sh = x + w // 2 - 78, y + 96, 156, 76
    c.rect(sx, sy, sw, sh, (245, 240, 225))
    c.triangle(sx - 10, sy, sx + sw // 2, sy - 26, sx + sw + 10, sy, RED)
    c.rect(sx + 12, sy + 14, 26, 22, SKY)
    c.rect(sx + sw - 38, sy + 14, 26, 22, SKY)
    c.rect(sx + sw // 2 - 8, sy + 12, 16, 24, SKY)
    c.rect(sx + sw // 2 - 14, sy + 44, 28, 32, INK)
    c.line(sx, sy + sh, sx + sw, sy + sh, INK, thick=2)


def scene_quake(c, x, y, w, h):
    # Sand ground, skyline, jagged crack, red seismograph line.
    c.rect(x, y, w, h, SAND)
    c.rect(x, y, w, 66, SKY)
    # buildings
    heights = (58, 84, 46, 96, 62, 78)
    bx = x + 18
    for hh in heights:
        bw = 34
        c.rect(bx, y + 66 + (100 - hh), bw, hh, NAVY_LIGHT)
        bx += bw + 8
    # crack zigzag through the ground
    pts = [(x + 20, y + 150), (x + 70, y + 138), (x + 120, y + 158),
           (x + 180, y + 142), (x + 240, y + 162), (x + 300, y + 146)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        c.line(x0, y0, x1, y1, INK, thick=4)
    # seismograph wave
    wave = [(x + 16, y + 30), (x + 60, y + 30), (x + 80, y + 12),
            (x + 100, y + 48), (x + 120, y + 22), (x + 140, y + 38),
            (x + 170, y + 30), (x + 210, y + 8), (x + 230, y + 52),
            (x + 250, y + 30), (x + 300, y + 30)]
    for (x0, y0), (x1, y1) in zip(wave, wave[1:]):
        c.line(x0, y0, x1, y1, RED, thick=3)


def scene_davis_cup(c, x, y, w, h):
    # Green court, gold trophy, tennis ball.
    c.rect(x, y, w, h, COURT)
    c.rect(x, y, w, 12, WHITE)
    c.rect(x, y + h - 12, w, 12, WHITE)
    # trophy
    tx, ty = x + w // 2 - 34, y + 34
    c.rect(tx, ty, 68, 52, GOLD)
    c.rect(tx + 8, ty + 52, 52, 10, GOLD)
    c.rect(tx - 2, ty + 62, 72, 10, GOLD)
    c.ellipse(tx + 4, ty + 20, 16, 18, GOLD, fill=False)
    c.ellipse(tx + 64, ty + 20, 16, 18, GOLD, fill=False)
    c.rect(tx, ty, 68, 52, GOLD)
    c.draw_text(tx + 20, ty + 16, "1", 3, NAVY)
    # tennis ball
    bx, by = x + w - 78, y + h - 78
    c.circle(bx, by, 30, BALL_YELLOW)
    c.line(bx - 26, by - 14, bx - 8, by, WHITE, thick=4)
    c.line(bx - 8, by, bx - 26, by + 14, WHITE, thick=4)
    c.line(bx + 26, by - 14, bx + 8, by, WHITE, thick=4)
    c.line(bx + 8, by, bx + 26, by + 14, WHITE, thick=4)


def scene_israel(c, x, y, w, h):
    # Light sky, domed parliament building, two interlocking rings (rotation).
    c.rect(x, y, w, h, (214, 232, 240))
    # dome building
    bx, by = x + w // 2 - 72, y + 92
    c.rect(bx, by, 144, 80, WHITE)
    c.rect(bx - 8, by + 80, 160, 8, INK)
    c.ellipse(bx + 72, by + 2, 36, 20, NAVY_LIGHT)
    c.rect(bx + 72 - 36, by - 4, 72, 8, NAVY_LIGHT)
    for i in range(4):
        c.rect(bx + 16 + i * 34, by + 18, 16, 26, SKY)
    c.rect(bx + 62, by + 52, 20, 28, INK)
    # two interlocking rings above the dome (rotation offer)
    c.circle(x + w // 2 - 24, y + 34, 22, NAVY, fill=False)
    c.circle(x + w // 2 + 24, y + 34, 22, RED, fill=False)


# ---------------------------------------------------------------- stories ---
STORIES = [
    ("SPAIN VOTES TODAY",
     "SNAP ELECTION: 38.7M VOTERS, 350 SEATS AT STAKE",
     scene_spain),
    ("TAIWAN VOTES",
     "KMT WINS 11 OF 22 LOCAL RACES; NUCLEAR VOTE PASSES 62%",
     scene_taiwan),
    ("SCHOOL BLAST IN AFGHANISTAN",
     "10 KILLED, 110 HURT IN KUNAR, MOSTLY CHILDREN",
     scene_afghanistan),
    ("QUAKE SHAKES LOS ANGELES",
     "MAGNITUDE 5.0 OFF CALIFORNIA COAST, NO MAJOR DAMAGE",
     scene_quake),
    ("SPAIN INTO DAVIS CUP FINAL",
     "ALCARAZ LEADS 2-0 WIN OVER GREAT BRITAIN",
     scene_davis_cup),
    ("ISRAEL UNITY OFFER",
     "NETANYAHU OFFERS RIVAL EISENKOT FIRST TURN AS PM",
     scene_israel),
]


def draw_image():
    c = Canvas(WIDTH, HEIGHT, PAPER)

    # --- header -----------------------------------------------------------
    c.rect(0, 0, WIDTH, 152, NAVY)
    c.rect(0, 152, WIDTH, 6, GOLD)
    # small globe mark at the left of the title
    gx, gy = 78, 76
    c.circle(gx, gy, 34, GOLD, fill=False)
    c.ellipse(gx, gy, 34, 14, GOLD, fill=False)
    c.line(gx, gy - 34, gx, gy + 34, GOLD, thick=2)
    c.line(gx - 34, gy, gx + 34, gy, GOLD, thick=2)
    c.draw_text_centered(WIDTH // 2 + 24, 34, "THE WORLD TODAY", 6, WHITE)
    c.draw_text_centered(WIDTH // 2 + 24, 104,
                         "SUNDAY, 29 NOVEMBER 2026", 4, GOLD)

    # --- story panels ------------------------------------------------------
    margin = 16
    gap = 12
    top = 170
    panel_w = (WIDTH - 2 * margin - 2 * gap) // 3
    panel_h = 398
    scene_h = 186
    for idx, (headline, detail, scene) in enumerate(STORIES):
        row, col = divmod(idx, 3)
        px = margin + col * (panel_w + gap)
        py = top + row * (panel_h + gap)
        c.rect(px, py, panel_w, panel_h, PANEL)
        # panel border
        c.rect(px, py, panel_w, 2, PANEL_LINE)
        c.rect(px, py + panel_h - 2, panel_w, 2, PANEL_LINE)
        c.rect(px, py, 2, panel_h, PANEL_LINE)
        c.rect(px + panel_w - 2, py, 2, panel_h, PANEL_LINE)
        # scene
        scene(c, px + 2, py + 2, panel_w - 4, scene_h)
        # tag chip
        tag = "POLITICS" if idx in (0, 1, 5) else (
            "TRAGEDY" if idx == 2 else ("DISASTER" if idx == 3 else "SPORT"))
        c.rect(px + 14, py + scene_h + 14, text_width(tag, 2) + 16, 26, NAVY)
        c.draw_text(px + 22, py + scene_h + 20, tag, 2, WHITE)
        # headline + detail
        ty = py + scene_h + 52
        ty = c.draw_block(px + 14, ty, panel_w - 28, headline, 3, INK)
        c.draw_block(px + 14, ty + 6, panel_w - 28, detail, 2, MUTED)

    # --- footer ------------------------------------------------------------
    fy = top + 2 * panel_h + gap + 12
    c.rect(0, fy - 2, WIDTH, 2, GOLD)
    c.draw_text_centered(
        WIDTH // 2, fy + 12,
        "SIX STORIES FROM AROUND THE WORLD - REPORTED ON 29 NOVEMBER 2026",
        2, MUTED)
    return c


# ---------------------------------------------------------------- PNG -------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(draw_image())
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
