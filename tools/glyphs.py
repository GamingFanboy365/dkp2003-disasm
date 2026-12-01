#!/usr/bin/env python3
"""
Front-end font glyph tables: 78 entries of {u8 frame, u8 width}, one per
front-end character code 0x00..0x4D (tools/fetext.py: 'A' = 0x14, ...).
Each font record (gFontBig, gFontMedium, gFontSmall) holds {sprite set,
palette, glyph table, u16 line height, u16 space width}; fe_text_draw
draws sprite frame `frame` of the font for a code and moves on by `width`
pixels, and fe_text_width adds up the widths (the space, code 0x4F, uses the
record's space width). Frame 0xFF draws nothing but still takes up `width`.

The small and medium fonts have one frame per printable ASCII character
from '!' to '~' except '*', after a blank frame 0. The big letters (the
NAME screen font) have each glyph followed by its shadow, and their
lowercase codes reuse the capitals.

Text form (assets/graphics/fonts/<font>_glyphs.txt): one line per code,
"code char frame width" (char is a label only; '-' as the frame = 0xFF).
"""
import fetext

CODES = 78
SIZE = 2 * CODES


def label(c):
    ch = fetext.CHARS.get(c)
    return ch if ch and ch != ' ' else '{%02X}' % c


def to_text(rom, off, name, what):
    out = ['# %s: glyph table of %s (tools/glyphs.py)' % (name, what),
           '# code (front-end charset), character, sprite frame (- = none: nothing is drawn), width in pixels', '']
    for c in range(CODES):
        f, w = rom[off + 2 * c], rom[off + 2 * c + 1]
        out.append('0x%02X %-5s %3s %3d' % (c, label(c), '-' if f == 0xFF else f, w))
    return '\n'.join(out) + '\n'


def from_text(text, path='glyphs'):
    out = bytearray()
    for ln, line in enumerate(text.split('\n'), 1):
        p = line.split('#')[0].split()
        if not p:
            continue
        if len(p) != 4:
            raise SystemExit('%s:%d: expected code, character, frame, width' % (path, ln))
        try:
            code = int(p[0], 16)
            f = 0xFF if p[2] == '-' else int(p[2])
            w = int(p[3])
        except ValueError:
            raise SystemExit('%s:%d: not a number' % (path, ln))
        if code != len(out) // 2:
            raise SystemExit('%s:%d: codes must run from 0x00 in order (expected 0x%02X)' % (path, ln, len(out) // 2))
        if not (0 <= f <= 0xFF and 0 <= w <= 0xFF):
            raise SystemExit('%s:%d: frame and width must fit in a byte' % (path, ln))
        out += bytes((f, w))
    if len(out) != SIZE:
        raise SystemExit('%s: expected %d codes, found %d' % (path, CODES, len(out) // 2))
    return bytes(out)
