#!/usr/bin/env python3
"""
Build patches/pause_title.ips: recolour the "PAUSE OPTIONS" title of the
in-race pause menu.

The pause menu (sprite set 44, Rare container at ROM 0x755D00, shown by
act_pause) has no palette of its own: it is drawn with OBJ palette 0, the
race HUD's. The options use its reds and yellows, but the title's letters
use slots 13-15, which in that palette are light grey, dark grey and white
(for the course map), so the title comes out washed out. This remaps those
three slots, which only the title uses, to the palette's oranges:
13 (light grey) -> 4, 14 (dark grey) -> 3, 15 (white) -> 7. The HUD
palette itself is unchanged.

The container is re-encoded with tools/rare_sprite.py and must not grow;
the IPS holds only the changed bytes. Because those bytes are game graphics,
the .ips is built from the user's ROM (make patch) and not committed.

Usage: pause_title_patch.py baserom.gba out.ips [patched.gba]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rare_sprite
from make_patch import ips

OFF = 0x755D00
REMAP = {13: 4, 14: 3, 15: 7}


def recolour(tiles):
    b = bytearray(tiles)
    for i, v in enumerate(b):
        lo, hi = v & 15, v >> 4
        b[i] = (REMAP.get(hi, hi) << 4) | REMAP.get(lo, lo)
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
