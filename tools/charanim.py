#!/usr/bin/env python3
"""
The characters' idle animations on the character select screen.

Each character's front-end record (gFeCharacters, 9 x 0x38 bytes) points at
+0x10 to a list of +0x14 animation sequences. A sequence is s32 words:
{unused, delay, step, step, ..., 0}: each step is a frame of the
character's select-screen sprite (record +0) plus one, and 0 ends it.
fe_characterselect_process shows each step for `delay` frames; at the end
it holds the last frame for 40-71 frames (random) and then plays another
of the character's sequences, picked at random. The first word (0-4) is
not read by any code found.

Text form (assets/characters/<n>_<name>/anim_<k>.txt):
    unused <n>
    delay <n>
    frames <f> <f> ...     (sprite frame numbers, 0-based)
"""
import struct


def size(rom, off):
    k = 2
    while struct.unpack_from('<i', rom, off + 4 * k)[0] != 0:
        k += 1
    return 4 * (k + 1)


def sequences(rom, rec):
    lst, n = struct.unpack_from('<2I', rom, rec + 0x10)
    return [struct.unpack_from('<I', rom, lst - 0x08000000 + 4 * k)[0] - 0x08000000 for k in range(n)]


def to_text(rom, off, name):
    n = size(rom, off) // 4
    v = struct.unpack_from('<%di' % n, rom, off)
    return ('# %s: an idle animation on the character select screen (tools/charanim.py)\n'
            '# delay: frames per step; frames: the steps, as frames of the character\'s select-screen sprite\n\n'
            'unused %d\ndelay %d\nframes %s\n') % (name, v[0], v[1], ' '.join(str(x - 1) for x in v[2:-1]))


def from_text(text, path='anim'):
    got = {}
    for ln, line in enumerate(text.split('\n'), 1):
        p = line.split('#')[0].split()
        if not p:
            continue
        if p[0] not in ('unused', 'delay', 'frames') or p[0] in got:
            raise SystemExit('%s:%d: expected one line each of unused, delay and frames' % (path, ln))
        try:
            got[p[0]] = [int(x) for x in p[1:]]
        except ValueError:
            raise SystemExit('%s:%d: not a number' % (path, ln))
    if set(got) != {'unused', 'delay', 'frames'} or len(got['unused']) != 1 or len(got['delay']) != 1 or not got['frames']:
        raise SystemExit('%s: needs "unused N", "delay N" and "frames F F ..."' % path)
    if min(got['frames']) < 0:
        raise SystemExit('%s: frame numbers start at 0' % path)
    v = got['unused'] + got['delay'] + [f + 1 for f in got['frames']] + [0]
    return struct.pack('<%di' % len(v), *v)
