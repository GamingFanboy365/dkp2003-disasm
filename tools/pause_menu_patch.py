#!/usr/bin/env python3
"""
Build patches/pause_menu.ips: readable colours for the in-race pause menu.

The pause menu (sprite set 44, Rare container at ROM 0x755D00, shown by
act_pause) has no palette of its own: it is drawn with OBJ palette 0, the
race HUD's. Two things look wrong with it:

* the "PAUSE OPTIONS" title uses slots 13-15, which in that palette are the
  course map's light grey, dark grey and white, so it comes out washed out.
  Only the title uses those slots; they are remapped to the palette's
  oranges: 13 -> 4, 14 -> 3, 15 -> 7.
* the options (pixel rows 29 and below): unselected items are bright yellow
  (11) with a slightly darker yellow edge (9), hard to read on sand, and the
  selected item is red (edge 3, body 2, core 5, a few pixels of 4). There,
  unselected items become white (15) with a dark grey edge (14), and the
  selected item solid bright yellow (11) with the same grey edge.

The HUD palette itself is unchanged. Each frame is 64 x 64 pixels, 8 x 8
tiles in reading order, one frame per selected option.

The container is re-encoded with tools/rare_sprite.py and must not grow;
the IPS holds only the changed bytes. Because those bytes are game graphics,
the .ips is built from the user's ROM (make patch) and not committed.

Usage: pause_menu_patch.py baserom.gba out.ips [patched.gba]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rare_sprite
from make_patch import ips

OFF = 0x755D00
TITLE = {13: 4, 14: 3, 15: 7}        # everywhere (only the title uses these slots)
OPTIONS = {9: 14, 11: 15,            # pixel rows >= OPTIONS_TOP only: unselected items
           3: 14, 2: 11, 5: 11, 4: 11}  # ... and the selected one
OPTIONS_TOP = 29
BOTH = {**TITLE, **OPTIONS}


def recolour(tiles):
    """One frame: 64 tiles of 8 x 8 4bpp pixels, 8 tiles per row."""
    assert len(tiles) == 64 * 32
    b = bytearray(tiles)
    for i, v in enumerate(b):
        t, o = divmod(i, 32)
        row = (t // 8) * 8 + o // 4
        m = BOTH if row >= OPTIONS_TOP else TITLE
        lo, hi = v & 15, v >> 4
        b[i] = (m.get(hi, hi) << 4) | m.get(lo, lo)
    return bytes(b)


def main():
    rom_path, ips_path = sys.argv[1:3]
    rom = bytearray(open(rom_path, 'rb').read())
    meta, frames, size = rare_sprite.parse(bytes(rom[OFF:OFF + 0x4000]))
    for f in meta['frames']:
        f.pop('runs', None)                  # re-encode the recoloured frames from scratch
    new = rare_sprite.build(meta, [recolour(f) for f in frames])
    if len(new) > size:
        raise SystemExit('the recoloured sprite does not fit (%d > %d bytes)' % (len(new), size))
    new = new + bytes(rom[OFF + len(new):OFF + size])   # keep any spare bytes as they were
    check = rare_sprite.parse(new)
    assert [recolour(f) for f in frames] == check[1], 'round trip failed'
    records, i = [], 0
    while i < size:
        if new[i] != rom[OFF + i]:
            j = i
            while j < size and new[j] != rom[OFF + j]:
                j += 1
            records.append((OFF + i, new[i:j]))
            i = j
        else:
            i += 1
    rom[OFF:OFF + size] = new
    open(ips_path, 'wb').write(ips(records))
    print('%d bytes changed in %d records' % (sum(len(d) for o, d in records), len(records)))
    if len(sys.argv) > 3:
        open(sys.argv[3], 'wb').write(rom)


if __name__ == '__main__':
    main()
