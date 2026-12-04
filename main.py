#!/usr/bin/env python3
"""Draw the front page of 'THE WORLD IN ONE DAY' for Friday 4 December 2026.

Reads news.json from the repository root and renders a 1024x1024 newspaper
front page (masthead, lead story, four story cards, an ALSO strip, footer)
as a PNG at $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Python 3.13 standard library only. No network, no timestamps, no random
numbers: the output bytes are fully deterministic.
"""

import binascii
import json
import math
import os
import struct
import sys
import zlib
from pathlib import Path

WIDTH = 1024
HEIGHT = 1024

PAPER = (246, 241, 229)
INK = (26, 26, 26)
NAVY = (20, 38, 78)
RED = (179, 39, 30)
TEAL = (14, 107, 98)
GOLD = (176, 125, 16)
SLATE = (90, 98, 112)
WHITE = (255, 255, 255)
BORDER = (196, 188, 172)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written as strings of
# '1' (ink) and '0' (blank). Uppercase only; input is uppercased before
# drawing and any character missing here renders blank, never smeared.
# ---------------------------------------------------------------------------
FONT = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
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
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "—": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "•": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    "°": ("01100", "10010", "10010", "01100", "00000", "00000", "00000"),
}

BLANK = FONT[" "]


def text_width(text, scale):
    """Pixel width of text at the given bitmap scale (no trailing gap)."""
    if not text:
        return 0
    return (len(text) * 6 - 1) * scale


def wrap(text, scale, max_width):
    """Greedy word wrap. Returns a list of lines that fit max_width.
    A single word wider than max_width is hard-split so no line can
    overflow its slot."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        while text_width(word, scale) > max_width:
            take = max_width // (6 * scale)
            lines.append(word[:take])
            word = word[take:]
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Canvas:
    """A plain RGB pixel buffer with rectangle, line and text drawing."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, colour)

    def hline(self, x0, x1, y, colour):
        for xx in range(x0, x1 + 1):
            self.put(xx, y, colour)

    def vline(self, x, y0, y1, colour):
        for yy in range(y0, y1 + 1):
            self.put(x, yy, colour)

    def circle(self, cx, cy, r, colour):
        steps = 360
        for k in range(steps):
            a = 2.0 * math.pi * k / steps
            self.put(cx + int(round(r * math.cos(a))),
                     cy + int(round(r * math.sin(a))), colour)

    def draw_text(self, x, y, text, colour, scale):
        """Draw one line of uppercased text, top-left at (x, y)."""
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, colour)
            cx += 6 * scale

    def draw_text_centred(self, cx, y, text, colour, scale):
        x = cx - text_width(text.upper(), scale) // 2
        self.draw_text(x, y, text, colour, scale)


def draw_globe(canvas, cx, cy, r, colour):
    """Small globe pictogram: circle, cross, and two chords."""
    canvas.circle(cx, cy, r, colour)
    canvas.vline(cx, cy - r, cy + r, colour)
    canvas.hline(cx - r, cx + r, cy, colour)
    for dy in (-r // 2, r // 2):
        half = int(round(math.sqrt(max(0, r * r - dy * dy))))
        canvas.hline(cx - half, cx + half, cy + dy, colour)


def draw_waves(canvas, x0, x1, y0, colour):
    """Three parallel teal sine waves."""
    for k in range(3):
        base = y0 + k * 8
        for x in range(x0, x1 + 1):
            y = base + int(round(5.0 * math.sin((x - x0) / 26.0)))
            canvas.put(x, y, colour)
            canvas.put(x, y + 1, colour)


# Text widths (px) of the slots, shared by check_fit() and draw().
LEAD_TEXT_W = 912   # lead card 968 wide, 28 px side padding
CARD_TEXT_W = 440   # story card 480 wide, 20 px side padding
ALSO_TEXT_W = 928   # also strip 968 wide, 20 px side padding


def check_fit(news):
    """Warn on stderr when any text overflows the slot it was given."""
    warnings = []

    def check(label, lines, limit):
        if len(lines) > limit:
            warnings.append(
                "fit: %s wraps to %d lines (limit %d)"
                % (label, len(lines), limit))

    lead = news["lead"]
    lead_head = wrap(lead["headline"].upper(), 4, LEAD_TEXT_W)
    check("lead headline", lead_head, 2)
    lead_sum = wrap(lead["summary"].upper(), 3, LEAD_TEXT_W)
    check("lead summary", lead_sum, 3)
    for i, story in enumerate(news["stories"]):
        head = wrap(story["headline"].upper(), 3, CARD_TEXT_W)
        check("card %d headline" % (i + 1), head, 3)
        summ = wrap(story["summary"].upper(), 3, CARD_TEXT_W)
        check("card %d summary" % (i + 1), summ, 2)
    also = wrap(news["also"].upper(), 3, ALSO_TEXT_W)
    check("also strip", also, 3)

    for warning in warnings:
        print(warning, file=sys.stderr)
    return warnings


def draw(news):
    canvas = Canvas(WIDTH, HEIGHT, PAPER)

    # --- Masthead: navy band, title, gold rule, date, globes, red rule ---
    canvas.rect(0, 0, WIDTH, 132, NAVY)
    canvas.draw_text_centred(WIDTH // 2, 24, news["masthead"], WHITE, 5)
    canvas.rect(WIDTH // 2 - 120, 70, 240, 4, GOLD)
    canvas.draw_text_centred(WIDTH // 2, 84, news["date"], GOLD, 4)
    draw_globe(canvas, 52, 66, 30, WHITE)
    draw_globe(canvas, 972, 66, 30, WHITE)
    canvas.rect(0, 132, WIDTH, 8, RED)

    # --- Lead story card ---
    lx, ly, lw, lh = 28, 156, 968, 268
    canvas.rect(lx, ly, lw, lh, WHITE)
    canvas.rect(lx, ly, lw, 1, BORDER)
    canvas.rect(lx, ly + lh - 1, lw, 1, BORDER)
    canvas.rect(lx, ly, 1, lh, BORDER)
    canvas.rect(lx + lw - 1, ly, 1, lh, BORDER)
    canvas.rect(lx, ly, 10, lh, RED)
    lead = news["lead"]
    canvas.draw_text(lx + 28, ly + 16, lead["kicker"], RED, 3)
    head_lines = wrap(lead["headline"].upper(), 4, LEAD_TEXT_W)
    for i, line in enumerate(head_lines):
        canvas.draw_text(lx + 28, ly + 48 + i * 34, line, INK, 4)
    sum_y = ly + 48 + len(head_lines) * 34 + 8
    sum_lines = wrap(lead["summary"].upper(), 3, LEAD_TEXT_W)
    for i, line in enumerate(sum_lines):
        canvas.draw_text(lx + 28, sum_y + i * 28, line, SLATE, 3)
    draw_waves(canvas, lx + 28, lx + lw - 28, ly + lh - 34, TEAL)

    # --- Four story cards ---
    colours = {"teal": TEAL, "navy": NAVY, "red": RED, "gold": GOLD}
    for i, story in enumerate(news["stories"]):
        cx = 28 + (i % 2) * 504
        cy = 440 + (i // 2) * 208
        colour = colours[story["color"]]
        canvas.rect(cx, cy, 480, 192, WHITE)
        canvas.rect(cx, cy, 480, 1, BORDER)
        canvas.rect(cx, cy + 191, 480, 1, BORDER)
        canvas.rect(cx, cy, 1, 192, BORDER)
        canvas.rect(cx + 479, cy, 1, 192, BORDER)
        canvas.rect(cx, cy, 480, 6, colour)
        canvas.draw_text(cx + 20, cy + 18, story["kicker"], colour, 3)
        head_lines = wrap(story["headline"].upper(), 3, CARD_TEXT_W)
        for j, line in enumerate(head_lines):
            canvas.draw_text(cx + 20, cy + 50 + j * 28, line, INK, 3)
        sum_y = cy + 50 + len(head_lines) * 28 + 6
        sum_lines = wrap(story["summary"].upper(), 3, CARD_TEXT_W)
        for j, line in enumerate(sum_lines):
            canvas.draw_text(cx + 20, sum_y + j * 28, line, SLATE, 3)

    # --- ALSO strip ---
    ax, ay, aw, ah = 28, 852, 968, 100
    canvas.rect(ax, ay, aw, ah, TEAL)
    also_lines = wrap(news["also"].upper(), 3, ALSO_TEXT_W)
    for i, line in enumerate(also_lines):
        canvas.draw_text(ax + 20, ay + 14 + i * 28, line, WHITE, 3)

    # --- Footer ---
    canvas.draw_text_centred(WIDTH // 2, 968, news["footer"], SLATE, 2)

    return canvas


def png_bytes(canvas):
    """Encode the canvas as an 8-bit RGB PNG (filter 0 per row)."""
    raw = bytearray()
    for y in range(canvas.height):
        raw.append(0)
        start = y * canvas.width * 3
        raw += canvas.pixels[start:start + canvas.width * 3]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    root = Path(__file__).resolve().parent
    with open(root / "news.json", "r", encoding="utf-8") as fh:
        news = json.load(fh)

    check_fit(news)
    canvas = draw(news)
    data = png_bytes(canvas)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    with open(out_path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes)" % (out_path, len(data)))


if __name__ == "__main__":
    main()
