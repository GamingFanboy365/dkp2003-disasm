#!/usr/bin/env python3
"""
The ground blocks (gGroundBlocks, 0x081136E0): every level's ground map
(level header +0x14, tools/grid.py) is made of 4 x 4-tile blocks, and a map
entry is a block number.  A block is 16 bytes, the tile numbers of its rows
top to bottom, left to right, in the level's 8bpp ground tile set (bg_a).
ovl_a_render draws them; tools/grid.py's ground_preview shows a map with
them.

The table has as many blocks as the highest number any ground map uses,
plus one (42134, up to 0x081B8040).

Text form (assets/levels/ground_blocks.txt), one block per line:

  <block>: t t t t  t t t t  t t t t  t t t t
"""


def size(rom, maps):
    """Table size in bytes, from the ground maps [(offset)] in rom."""
    import struct
    top = 0
    for off in maps:
        w, h = struct.unpack_from('<HH', rom, off)
        top = max(top, max(struct.unpack_from('<%dH' % (w * h), rom, off + 4)))
    return 16 * (top + 1)


def to_text(data, name):
    out = ['# %s: 4 x 4-tile ground blocks (tools/blocks.py describes the format)' % name,
           '# <block>: the tile numbers of rows 0..3, four per row', '']
    for k in range(len(data) // 16):
        b = data[16 * k:16 * k + 16]
        out.append('%5d: %s' % (k, '  '.join(' '.join('%3d' % t for t in b[r:r + 4]) for r in range(0, 16, 4))))
    return '\n'.join(out) + '\n'


def from_text(text, path='blocks'):
    out = bytearray()
    for ln, line in enumerate(text.split('\n'), 1):
        line = line.split('#')[0].strip()
        if not line:
            continue
        try:
            k, rest = line.split(':')
            vals = [int(v) for v in rest.split()]
            if int(k) != len(out) // 16:
                raise ValueError('block %s out of order (expected %d)' % (k, len(out) // 16))
            if len(vals) != 16 or not all(0 <= v < 256 for v in vals):
                raise ValueError('a block needs 16 tile numbers 0..255')
        except ValueError as e:
            raise SystemExit('%s:%d: %s' % (path, ln, e))
        out += bytes(vals)
    return bytes(out)


# --- horizon blocks (0x081108A0, up to the ground blocks): 4 x 4 text-BG
#     map entries (u16: tile, h/v flip, palette bank) per block; the cells
#     of horizon_a and horizon_b are block numbers (race_setup_ovl_a copies
#     the entries into the BG map at 0x06000180). Text form, one block per line:
#     <block>: e e e e  e e e e  e e e e  e e e e   (hex) ---
def hblocks_to_text(data, name):
    import struct
    out = ['# %s: 4 x 4 text-BG map entries per horizon block, in hex (tools/blocks.py)' % name,
           '# <block>: rows 0..3, four entries per row (bits 0-9 tile, 10 h-flip, 11 v-flip, 12-15 palette)', '']
    for k in range(len(data) // 32):
        e = struct.unpack_from('<16H', data, 32 * k)
        out.append('%4d: %s' % (k, '  '.join(' '.join('%04X' % v for v in e[r:r + 4]) for r in range(0, 16, 4))))
    return '\n'.join(out) + '\n'


def hblocks_from_text(text, path='hblocks'):
    import struct
    out = bytearray()
    for ln, line in enumerate(text.split('\n'), 1):
        line = line.split('#')[0].strip()
        if not line:
            continue
        try:
            k, rest = line.split(':')
            vals = [int(v, 16) for v in rest.split()]
            if int(k) != len(out) // 32:
                raise ValueError('block %s out of order (expected %d)' % (k, len(out) // 32))
            if len(vals) != 16 or not all(0 <= v < 0x10000 for v in vals):
                raise ValueError('a block needs 16 entries 0000..FFFF')
        except ValueError as e:
            raise SystemExit('%s:%d: %s' % (path, ln, e))
        out += struct.pack('<16H', *vals)
    return bytes(out)
