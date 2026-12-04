#!/usr/bin/env python3
"""
Build patches/podium_motion.ips: the cup podium's racers stay on their steps.

The podium scene (fe_cups_win) animates five sprites from 25 tables of 430
frames at ROM 0x654D20: x, y, angle, x scale, y scale for the 2nd-place
racer, the winner, the 3rd-place racer and two small drifting sprites
(tools/motion.py, docs/debug_menu.md). Each sprite's tables hold its own
motion only for a span of frames and repeat a neighbouring table elsewhere,
and the scene's frame counter runs to 499, past the tables' end. So each
racer lands on its step and then vanishes.

This patch leaves every original frame of every span untouched and adds
what is missing, in a new block of 25 tables of 512 frames appended to the
ROM (0xBBD000):

* before its span a sprite is parked off-screen at normal size. (A scale of
  0 does not hide a sprite: it collapses onto its centre pixel, a solid
  block; the original data only avoids that by its leftover positions.)
* after its span a racer keeps its last position and size, and its rocking
  (the angle) dies away to upright: a damped swing that continues from the
  last original value and slope. This continuation is new, a best guess at
  an ending the data does not have;
* after its span a drifting sprite is parked off-screen too.

The 25 pointers to the tables (15 in fe_cups_win_init's literal pool, 10 in
gPodiumDrifters) are moved to the new block, and the frame counter's limit
goes from 498 to 510 (it stops at 511, the last frame).

The block is game data plus the continuation, so the patch is built from the
user's ROM (make patch) and not committed.

Usage: podium_patch.py baserom.gba out.ips [patched.gba]
"""
import sys, os, struct, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patch import ips

OLD, OLD_FRAMES = 0x654D20, 430
NEW, NEW_FRAMES = 0xBBD000, 512
ROM_BASE = 0x08000000
UPRIGHT = -16384
HIDDEN = (-100, -100, UPRIGHT, 256, 256)      # off-screen, upright, normal size
# sprite: (first, last) frame of its own motion, racer?
SPANS = [('2nd', 126, 280, True), ('1st', 252, 429, True), ('3rd', 0, 200, True),
         ('drift1', 0, 340, False), ('drift2', 40, 230, False)]
PERIOD, DECAY = 48.0, 45.0            # frames: the rocking's period in the data, and how fast it dies away
LIMIT_INSN = 0x1ACCE                  # fe_cups_win_process: movs r2, #0xF9 (then lsls r5, r2, #1 = 498)


def rock(v0, slope, t, total):
    """A damped swing starting with value v0 and slope `slope`, zero at t = total."""
    w, k = 2 * math.pi / PERIOD, 1 / DECAY
    a = math.exp(-k * t) * (v0 * math.cos(w * t) + (slope + k * v0) / w * math.sin(w * t))
    return a * (1 - t / total)


def build(rom):
    old = [struct.unpack_from('<%dh' % OLD_FRAMES, rom, OLD + 2 * OLD_FRAMES * k) for k in range(25)]
    new = []
    for s, (name, first, last, racer) in enumerate(SPANS):
        x, y, ang, sx, sy = (list(old[5 * s + c]) for c in range(5))
        cols = [[0] * NEW_FRAMES for _ in range(5)]
        for f in range(NEW_FRAMES):
            if first <= f <= last:
                v = (x[f], y[f], ang[f], sx[f], sy[f])
            elif f > last and racer:
                t = f - last
                swing = rock(ang[last] - UPRIGHT, ang[last] - ang[last - 1], t, NEW_FRAMES - 1 - last)
                v = (x[last], y[last], UPRIGHT + int(round(swing)), sx[last], sy[last])
            else:
                v = HIDDEN
            for c in range(5):
                cols[c][f] = v[c]
        new += cols
    block = b''.join(struct.pack('<%dh' % NEW_FRAMES, *c) for c in new)
    records = [(NEW, block)]
    # the 25 pointers: 15 in fe_cups_win_init's literal pool, 10 in gPodiumDrifters
    moved = 0
    for lo, hi in ((0x1A8A8, 0x1AC7C), (0x51838, 0x51884)):
        for o in range(lo, hi, 4):
            v = struct.unpack_from('<I', rom, o)[0] - ROM_BASE
            if OLD <= v < OLD + 25 * 2 * OLD_FRAMES and (v - OLD) % (2 * OLD_FRAMES) == 0:
                k = (v - OLD) // (2 * OLD_FRAMES)
                records.append((o, struct.pack('<I', ROM_BASE + NEW + 2 * NEW_FRAMES * k)))
                moved += 1
    assert moved == 25, moved
    assert rom[LIMIT_INSN:LIMIT_INSN + 4] == bytes([0xF9, 0x22, 0x55, 0x00]), rom[LIMIT_INSN:LIMIT_INSN + 4].hex()
    records.append((LIMIT_INSN, bytes([0xFF])))            # movs r2, #0xFF: the counter stops at 511
    return sorted(records)


def main():
    rom = bytearray(open(sys.argv[1], 'rb').read())
    records = build(rom)
    open(sys.argv[2], 'wb').write(ips(records))
    print('%s: %d bytes in %d records' % (sys.argv[2], sum(len(d) for o, d in records), len(records)))
    if len(sys.argv) > 3:
        for off, data in records:
            if off + len(data) > len(rom):
                rom += bytes(off + len(data) - len(rom))
            rom[off:off + len(data)] = data
        open(sys.argv[3], 'wb').write(rom)


if __name__ == '__main__':
    main()
