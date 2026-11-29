#!/usr/bin/env python3
"""THE WORLD TODAY -- one-page poster for Saturday 28 November 2026.

A tiny newspaper front page (1024x1024 PNG) that sums up six news
stories verified from AP / Reuters / AFP reporting of 28 November
2026: the Kunar school blast leads, then Ukraine, Taiwan, Victoria,
Gaza and Kenya, with a footer of three more headlines.

Everything is drawn from scratch with the Python 3.13 standard
library alone -- no network, no system fonts, no image files. Letter
shapes come from a 5x7 bitmap alphabet defined below, panel pictures
are geometric icons, and the PNG file is assembled by hand (zlib
compression, CRC-checked chunks), which makes the output fully
deterministic: the same code always writes the same bytes.

Usage:
    python3 main.py [output-path]     # default: /output/entry.png

The destination folder is created when missing but never deleted,
because the judging harness mounts it. The file is written mode 0644.
"""

import math
import os
import struct
import sys
import zlib
from binascii import crc32

# ------------------------------------------------------------- alphabet

# One entry per printable character: seven rows of five cells, "1" is
# ink and "0" is paper. The poster is set entirely in capitals, so
# the table holds capitals, digits and the punctuation the copy uses.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}

# ------------------------------------------------------------- the sheet

W, H = 1024, 1024
PAPER = (247, 243, 232)   # warm newsprint
INK = (26, 26, 26)
RED = (178, 34, 34)
NAVY = (31, 58, 95)
TEAL = (14, 94, 86)
GOLD = (176, 132, 24)
SLATE = (84, 84, 84)
WHITE = (255, 255, 255)
BAND = (232, 226, 208)    # pale wash behind each panel picture


def blank_sheet():
    """A fresh sheet of newsprint as a flat RGB bytearray."""
    sheet = bytearray(W * H * 3)
    for i in range(0, len(sheet), 3):
        sheet[i:i + 3] = bytes(PAPER)
    return sheet


def put_pixel(sheet, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        sheet[i] = color[0]
        sheet[i + 1] = color[1]
        sheet[i + 2] = color[2]


def paint_rect(sheet, x, y, w, h, color):
    """Fill an axis-aligned rectangle, clipped to the sheet."""
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            sheet[i] = color[0]
            sheet[i + 1] = color[1]
            sheet[i + 2] = color[2]


def paint_bar(sheet, x, y, w, h, color):
    """A solid bar; a rule is a bar one or two pixels thick."""
    paint_rect(sheet, x, y, w, h, color)


def paint_frame(sheet, x, y, w, h, color, thick=2):
    paint_bar(sheet, x, y, w, thick, color)
    paint_bar(sheet, x, y + h - thick, w, thick, color)
    paint_bar(sheet, x, y, thick, h, color)
    paint_bar(sheet, x + w - thick, y, thick, h, color)


def paint_line(sheet, x0, y0, x1, y1, color, thick=1):
    """Bresenham line with a small square brush for thickness."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        paint_rect(sheet, x - thick // 2, y - thick // 2,
                   thick, thick, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def paint_disc(sheet, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dx = int((r * r - (yy - cy) ** 2) ** 0.5)
        paint_rect(sheet, cx - dx, yy, 2 * dx + 1, 1, color)


def paint_ring(sheet, cx, cy, r, color, thick=3):
    for k in range(thick):
        rr = r - k
        for yy in range(cy - rr, cy + rr + 1):
            dx = int((rr * rr - (yy - cy) ** 2) ** 0.5)
            put_pixel(sheet, cx - dx, yy, color)
            put_pixel(sheet, cx + dx, yy, color)


# ------------------------------------------------------------- typesetting

def glyph_step(scale):
    """Horizontal advance of one character at the given scale."""
    return 5 * scale + scale


def measure(text, scale):
    if not text:
        return 0
    return len(text) * glyph_step(scale) - scale


def stamp_glyph(sheet, x, y, ch, scale, color):
    rows = FONT.get(ch)
    if rows is None:
        raise ValueError("no glyph for %r" % ch)
    for row, bits in enumerate(rows):
        for col, bit in enumerate(bits):
            if bit == "1":
                paint_rect(sheet, x + col * scale, y + row * scale,
                           scale, scale, color)


def typeset(sheet, x, y, text, scale, color):
    cx = x
    for ch in text:
        stamp_glyph(sheet, cx, y, ch, scale, color)
        cx += glyph_step(scale)
    return cx


def typeset_centered(sheet, cx, y, text, scale, color):
    typeset(sheet, cx - measure(text, scale) // 2, y, text, scale, color)


def fold_lines(text, max_w, scale):
    """Greedy word wrap; a single overlong word is hard-split."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if measure(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                while measure(word, scale) > max_w:
                    cut = max_w // glyph_step(scale)
                    lines.append(word[:cut])
                    word = word[cut:]
                cur = word
        if cur or not lines:
            lines.append(cur)
    return lines


def typeset_block(sheet, x, y, text, max_w, scale, color, line_h,
                  max_lines):
    lines = fold_lines(text, max_w, scale)
    if len(lines) > max_lines:
        raise ValueError("text overflows %d lines: %r -> %d lines"
                         % (max_lines, text[:40], len(lines)))
    for i, ln in enumerate(lines):
        typeset(sheet, x, y + i * line_h, ln, scale, color)
    return lines

# ------------------------------------------------------------- pictures

def icon_blast(sheet, x, y, w, h, accent):
    """Starburst explosion for the lead story."""
    cx, cy = x + w // 2, y + h // 2
    paint_disc(sheet, cx, cy, 26, GOLD)
    paint_disc(sheet, cx, cy, 16, RED)
    paint_disc(sheet, cx, cy, 7, WHITE)
    for k in range(12):
        ang = k * math.pi / 6
        r1 = 30
        r2 = 52 if k % 2 == 0 else 40
        paint_line(sheet,
                   cx + int(r1 * math.cos(ang)), cy + int(r1 * math.sin(ang)),
                   cx + int(r2 * math.cos(ang)), cy + int(r2 * math.sin(ang)),
                   accent, 4)
    for k in range(6):
        ang = k * math.pi / 3 + 0.5
        paint_disc(sheet, cx + int(66 * math.cos(ang)),
                   cy + int(66 * math.sin(ang)), 5, accent)


def icon_drone(sheet, x, y, w, h, accent):
    """Quadcopter drone for the Ukraine story."""
    cx, cy = x + w // 2, y + h // 2
    for dx, dy in ((-34, -20), (34, -20), (-34, 20), (34, 20)):
        paint_line(sheet, cx, cy, cx + dx, cy + dy, INK, 3)
        paint_disc(sheet, cx + dx, cy + dy, 9, accent)
        paint_bar(sheet, cx + dx - 13, cy + dy - 11, 26, 2, INK)
    paint_rect(sheet, cx - 22, cy - 9, 44, 18, INK)
    paint_rect(sheet, cx - 8, cy - 3, 16, 6, accent)
    paint_disc(sheet, cx, cy + 16, 4, RED)


def icon_ballot(sheet, x, y, w, h, accent):
    """Ballot box with a ticked slip for the Taiwan story."""
    cx, cy = x + w // 2, y + h // 2
    paint_rect(sheet, cx - 34, cy - 26, 30, 40, WHITE)
    paint_frame(sheet, cx - 34, cy - 26, 30, 40, INK, 2)
    paint_line(sheet, cx - 28, cy - 8, cx - 22, cy - 1, RED, 3)
    paint_line(sheet, cx - 22, cy - 1, cx - 10, cy - 18, RED, 3)
    paint_rect(sheet, cx - 34, cy + 16, 68, 8, INK)
    paint_rect(sheet, cx - 42, cy + 24, 84, 26, accent)
    paint_frame(sheet, cx - 42, cy + 24, 84, 26, INK, 2)
    paint_bar(sheet, cx - 20, cy + 36, 40, 3, WHITE)


def icon_columns(sheet, x, y, w, h, accent):
    """Parliament columns for the Victoria story."""
    cx, cy = x + w // 2, y + h // 2
    paint_line(sheet, cx - 40, cy - 22, cx, cy - 38, INK, 3)
    paint_line(sheet, cx, cy - 38, cx + 40, cy - 22, INK, 3)
    paint_bar(sheet, cx - 44, cy - 22, 88, 3, INK)
    for dx in (-32, 0, 32):
        paint_rect(sheet, cx + dx - 5, cy - 18, 10, 40, accent)
    paint_bar(sheet, cx - 44, cy + 24, 88, 4, INK)
    paint_bar(sheet, cx - 48, cy + 30, 96, 3, INK)


def icon_cross(sheet, x, y, w, h, accent):
    """Medical cross in a ring for the Gaza story."""
    cx, cy = x + w // 2, y + h // 2
    paint_ring(sheet, cx, cy, 40, accent, 4)
    paint_rect(sheet, cx - 9, cy - 26, 18, 52, RED)
    paint_rect(sheet, cx - 26, cy - 9, 52, 18, RED)


def icon_gavel(sheet, x, y, w, h, accent):
    """Judge's gavel for the Kenya story."""
    cx, cy = x + w // 2, y + h // 2
    paint_line(sheet, cx - 34, cy + 30, cx + 26, cy - 26, INK, 6)
    paint_line(sheet, cx + 14, cy - 34, cx + 38, cy - 10, accent, 10)
    paint_line(sheet, cx + 6, cy - 26, cx + 30, cy - 2, accent, 10)
    paint_bar(sheet, cx - 44, cy + 34, 88, 4, INK)


ICONS = {
    "blast": icon_blast,
    "drone": icon_drone,
    "ballot": icon_ballot,
    "columns": icon_columns,
    "cross": icon_cross,
    "gavel": icon_gavel,
}

# ------------------------------------------------------------- the copy

# One table drives the whole page. "slot" places each story: the lead
# spans the top, three stories fill the middle row, two the bottom.
# Copy is unchanged from the first draft -- only its shape moved here.
STORIES = [
    {
        "slot": "lead",
        "tag": "AFGHANISTAN - LEAD",
        "headline": "BLAST BESIDE SCHOOL KILLS 7 IN KUNAR",
        "body": ("AN EXPLOSION AT A DEPOT HOLDING MINING EXPLOSIVES BESIDE A "
                 "MIDDLE SCHOOL IN ASADABAD KILLED AT LEAST 7 STUDENTS AND "
                 "HURT ABOUT 100 PEOPLE ON SATURDAY MORNING. OFFICIALS "
                 "BLAME NEGLIGENCE AT THE DEPOT; THE TOLL MAY RISE."),
        "icon": "blast",
        "accent": RED,
    },
    {
        "slot": "top",
        "tag": "UKRAINE WAR",
        "headline": "RECORD DRONE NIGHT",
        "body": ("MOSCOW CLAIMS 1,246 UKRAINIAN DRONES DOWNED OVERNIGHT, A "
                 "RECORD. KYIV SAYS 9 CIVILIANS DIED AS RUSSIA LAUNCHED "
                 "162."),
        "icon": "drone",
        "accent": NAVY,
    },
    {
        "slot": "top",
        "tag": "TAIWAN",
        "headline": "OPPOSITION HOLDS TAIPEI",
        "body": ("THE KUOMINTANG HELD TAIPEI AND NEW TAIPEI IN LOCAL "
                 "ELECTIONS AS CHINA SENT 33 WARPLANES AND 8 WARSHIPS "
                 "NEARBY."),
        "icon": "ballot",
        "accent": TEAL,
    },
    {
        "slot": "top",
        "tag": "AUSTRALIA",
        "headline": "LABOR LOSES VICTORIA",
        "body": ("COALITION WINS LANDSLIDE, ENDING 12 YEARS OF LABOR RULE. "
                 "JESS WILSON TO BE PREMIER."),
        "icon": "columns",
        "accent": GOLD,
    },
    {
        "slot": "bottom",
        "tag": "GAZA",
        "headline": "STRIKE KILLS TWO MSF STAFF OUTSIDE CLINIC",
        "body": ("AN ISRAELI STRIKE KILLED TWO MSF STAFF OUTSIDE A CLINIC "
                 "IN GAZA CITY LATE ON FRIDAY, BRINGING ITS STAFF KILLED "
                 "IN GAZA TO 17."),
        "icon": "cross",
        "accent": RED,
    },
    {
        "slot": "bottom",
        "tag": "KENYA",
        "headline": "CULT LEADER GUILTY OVER 123 STARVATION DEATHS",
        "body": ("A COURT IN MOMBASA FOUND CULT LEADER PAUL MACKENZIE "
                 "GUILTY OF THE MANSLAUGHTER OF 123 FOLLOWERS HE TOLD TO "
                 "FAST TO DEATH IN SHAKAHOLA FOREST."),
        "icon": "gavel",
        "accent": NAVY,
    },
]

FOOTER_ALSO = ("ALSO: SPAIN VOTES SUNDAY AS THE RIGHT LEADS POLLS - GERMANY "
               "PASSES A RECORD 556 BILLION EURO BUDGET - MYANMAR WEDDING "
               "STRIKE KILLS ABOUT 20")
FOOTER_SRC = "SOURCES: AP - REUTERS - AFP - 28 NOVEMBER 2026"

# ------------------------------------------------------------- the page

MARGIN = 24
RIGHT = W - MARGIN


def paint_masthead(sheet):
    typeset_centered(sheet, W // 2, 28, "THE WORLD TODAY", 8, INK)
    paint_bar(sheet, MARGIN, 96, RIGHT - MARGIN, 4, RED)
    typeset_centered(sheet, W // 2, 108, "SATURDAY 28 NOVEMBER 2026", 3,
                     RED)
    paint_bar(sheet, MARGIN, 136, RIGHT - MARGIN, 2, INK)


def paint_lead(sheet, story):
    y, h = 148, 264
    paint_frame(sheet, MARGIN, y, RIGHT - MARGIN, h, INK, 3)
    ax, aw = MARGIN + 3, 320
    paint_rect(sheet, ax, y + 3, aw, h - 6, BAND)
    ICONS[story["icon"]](sheet, ax, y + 3, aw, h - 6, story["accent"])
    paint_bar(sheet, ax + aw, y + 3, 2, h - 6, INK)
    tx = ax + aw + 24
    tw = RIGHT - 16 - tx
    typeset(sheet, tx, y + 16, story["tag"], 2, story["accent"])
    typeset_block(sheet, tx, y + 44, story["headline"], tw, 4, INK, 34, 2)
    typeset_block(sheet, tx, y + 124, story["body"], tw, 2, INK, 17, 7)


def paint_panel(sheet, x, y, w, h, story, art_h, max_head):
    paint_frame(sheet, x, y, w, h, INK, 2)
    paint_rect(sheet, x + 2, y + 2, w - 4, art_h, BAND)
    ICONS[story["icon"]](sheet, x + 2, y + 2, w - 4, art_h,
                         story["accent"])
    paint_bar(sheet, x + 2, y + 2 + art_h, w - 4, 2, INK)
    px = x + 14
    pw = w - 28
    ty = y + art_h + 12
    typeset(sheet, px, ty, story["tag"], 2, story["accent"])
    typeset_block(sheet, px, ty + 24, story["headline"], pw, 3, INK, 22,
                  max_head)
    head_lines = len(fold_lines(story["headline"], pw, 3))
    body_y = ty + 24 + head_lines * 22 + 8
    # The body takes whatever lines still fit above the bottom edge.
    max_body = (y + h - 8 - body_y) // 15
    if max_body < 1:
        raise ValueError("no room for body in panel %r" % story["tag"])
    typeset_block(sheet, px, body_y, story["body"], pw, 2, INK, 15,
                  max_body)


def paint_footer(sheet):
    paint_bar(sheet, MARGIN, 952, RIGHT - MARGIN, 2, INK)
    typeset_block(sheet, MARGIN, 962, FOOTER_ALSO, RIGHT - MARGIN, 2,
                  SLATE, 15, 2)
    typeset_centered(sheet, W // 2, 996, FOOTER_SRC, 2, SLATE)


def compose():
    """Lay out masthead, lead, two panel rows and footer on one sheet."""
    sheet = blank_sheet()
    paint_masthead(sheet)
    lead = [s for s in STORIES if s["slot"] == "lead"][0]
    paint_lead(sheet, lead)
    top = [s for s in STORIES if s["slot"] == "top"]
    for i, story in enumerate(top):
        paint_panel(sheet, MARGIN + i * 330, 428, 314, 272, story, 80, 3)
    bottom = [s for s in STORIES if s["slot"] == "bottom"]
    for i, story in enumerate(bottom):
        paint_panel(sheet, MARGIN + i * 496, 716, 480, 220, story, 64, 2)
    paint_footer(sheet)
    return sheet

# ------------------------------------------------------------- png file


def png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", crc32(kind + data) & 0xFFFFFFFF)
    return out


def render_png(sheet):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += sheet[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += png_chunk(b"IHDR", ihdr)
    blob += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += png_chunk(b"IEND", b"")
    return blob


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    data = render_png(compose())
    with open(out, "wb") as fh:
        fh.write(data)
    os.chmod(out, 0o644)
    print("wrote %s (%d bytes)" % (out, len(data)))


if __name__ == "__main__":
    main(sys.argv)
