#!/usr/bin/env python3
"""
Build patches/accent_glyphs.ips: the letters ç and ñ for the menu fonts.

The game's text has ç and ñ (codes 0x4B and 0x4C: "Français", "Español" in
the language list), but the fonts' glyph tables give both codes no glyph
(frame 0xFF), so the list shows "Fran ais" and "Espa ol".

A font's sprite container cannot grow where it is, so this patch appends a
copy of the medium and of the small font to the ROM, in which the frame of
'c' has a cedilla added and the frame of 'n' a tilde, and sets the two
codes' entries in each glyph table to the frames 0xF0 and 0xF1 with the
widths of 'c' and 'n'. The restore code (restore/glyphs.c) draws frames
0xF0 and 0xF1 from the copy; without it the two entries are simply skipped.

  medium copy  ROM 0xBB8000    small copy  ROM 0xBBB000

The patch holds the game's font graphics, so it is built from the user's
ROM (make patch) and not committed. Only the added marks below are new.

Usage: glyph_patch.py baserom.gba out.ips [patched.gba] [--preview out.png]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rare_sprite, fetext
from make_patch import ips

CODE_CEDILLA, CODE_TILDE = 0x4B, 0x4C
FRAME_CEDILLA, FRAME_TILDE = 0xF0, 0xF1
# name, container, glyph table, where the copy goes, fill colour, outline colour (None: the font has none)
FONTS = [('medium', 0x6453B0, 0x63FEA4, 0xBB8000, 1, 15),
         ('small', 0x6438A0, 0x63FF40, 0xBBB000, 1, None)]
# The added marks, as (x, y) pixels of the glyph: a medium glyph is two 8 x 8
# tiles, one above the other (y 0..15); a small glyph is one tile.
MARKS = {
    ('medium', 'n'): {'fill': [(2, 1), (3, 1), (6, 1), (1, 2), (4, 2), (5, 2)], 'rows': (0, 2)},
    ('medium', 'c'): {'fill': [(4, 11), (4, 12), (3, 13), (4, 13)], 'rows': (11, 15)},
    # small 'n': the letter loses one row of its stems to make room for a one-row tilde and a gap
    ('small', 'n'): {'clear_rows': (0, 2), 'fill': [(2, 0), (3, 0), (5, 0), (2, 2), (3, 2), (4, 2)], 'rows': (0, 2)},
    ('small', 'c'): {'fill': [(4, 6), (3, 7)], 'rows': (6, 7)},
}


def get(tiles, x, y):
    b = tiles[(y // 8) * 32 + (y % 8) * 4 + x // 2]
    return (b >> 4) if x & 1 else (b & 15)


def put(tiles, x, y, v):
    o = (y // 8) * 32 + (y % 8) * 4 + x // 2
    tiles[o] = (tiles[o] & 0x0F) | (v << 4) if x & 1 else (tiles[o] & 0xF0) | v


def add_mark(tiles, spec, fill, outline):
    t = bytearray(tiles)
    h = len(t) // 4
    lo, hi = spec['rows']
    if 'clear_rows' in spec:
        for y in range(spec['clear_rows'][0], spec['clear_rows'][1] + 1):
            for x in range(8):
                put(t, x, y, 0)
    for x, y in spec['fill']:
        put(t, x, y, fill)
    if outline is not None:                      # an edge round the mark, inside its rows, on empty pixels only
        for x, y in spec['fill']:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    X, Y = x + dx, y + dy
                    if 0 <= X < 8 and lo <= Y <= hi and Y < h and get(t, X, Y) == 0:
                        put(t, X, Y, outline)
    return bytes(t)


def build(rom):
    records, previews = [], []
    for name, off, table, dest, fill, outline in FONTS:
        meta, frames, size = rare_sprite.parse(bytes(rom[off:off + 0x8000]))
        for f in meta['frames']:
            f.pop('runs', None)
        frames = list(frames)
        for ch, code, marker in (('c', CODE_CEDILLA, FRAME_CEDILLA), ('n', CODE_TILDE, FRAME_TILDE)):
            src = fetext.CODES[ch]
            frame, width = rom[table + 2 * src], rom[table + 2 * src + 1]
            assert frame == {'c': 66, 'n': 77}[ch], 'restore/glyphs.c expects these frames'
            old = frames[frame]
            frames[frame] = add_mark(old, MARKS[name, ch], fill, outline)
            previews.append((name, ch, old, frames[frame]))
            records.append((table + 2 * code, bytes([marker, width])))
        copy = rare_sprite.build(meta, frames)
        assert rare_sprite.parse(copy)[1] == frames
        records.append((dest, copy))
    return sorted(records), previews


def main():
    args = sys.argv[1:]
    preview = None
    if '--preview' in args:
        k = args.index('--preview')
        preview = args[k + 1]
        del args[k:k + 2]
    rom = bytearray(open(args[0], 'rb').read())
    records, previews = build(rom)
    open(args[1], 'wb').write(ips(records))
    print('%s: %d bytes in %d records' % (args[1], sum(len(d) for o, d in records), len(records)))
    for off, data in records:
        if off + len(data) > len(rom):
            rom += bytes(off + len(data) - len(rom))
        rom[off:off + len(data)] = data
    if len(args) > 2:
        open(args[2], 'wb').write(rom)
    if preview:
        from PIL import Image
        im = Image.new('RGB', (len(previews) * 2 * 10 * 12, 16 * 12), (0, 96, 200))
        col = {0: (0, 96, 200), 1: (248, 248, 32), 15: (0, 0, 64)}
        for k, (name, ch, old, new) in enumerate(previews):
            for j, t in enumerate((old, new)):
                for y in range(len(t) // 4):
                    for x in range(8):
                        c = col.get(get(t, x, y), (200, 200, 60))
                        for dy in range(12):
                            for dx in range(12):
                                im.putpixel(((k * 2 + j) * 120 + x * 12 + dx, y * 12 + dy), c)
        im.save(preview)


if __name__ == '__main__':
    main()
