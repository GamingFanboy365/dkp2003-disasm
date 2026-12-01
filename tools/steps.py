#!/usr/bin/env python3
"""
Step tables (13 x {s32 low, s32 high, s32 value}): plane_turn, plane_bank and
the boss-level player look up the plane's current steering amount (racer data
+0x98, 16.16 fixed point, about -1.5 to +1.5) and take the value of the band
it falls in; outside every band the value is 0 (a small dead zone around
the centre). docs/objects.md describes the steering.

Text form (assets/handling/*.txt): one band per line, "low high value".
"""
import struct

N = 13


def to_text(rom, off, name, what):
    v = struct.unpack_from('<%di' % (3 * N), rom, off)
    out = ['# %s: %s (tools/steps.py)' % (name, what),
           '# low high value: steering amount from low to high (16.16 fixed point) gives value', '']
    for k in range(N):
        lo, hi, val = v[3 * k:3 * k + 3]
        out.append('%7d %7d %7d   # %+.3f .. %+.3f' % (lo, hi, val, lo / 65536, hi / 65536))
    return '\n'.join(out) + '\n'


def from_text(text, path='steps'):
    vals = []
    for ln, line in enumerate(text.split('\n'), 1):
        line = line.split('#')[0].split()
        if not line:
            continue
        if len(line) != 3:
            raise SystemExit('%s:%d: needs "low high value"' % (path, ln))
        vals += [int(x) for x in line]
    if len(vals) != 3 * N:
        raise SystemExit('%s: needs %d bands, has %d' % (path, N, len(vals) // 3))
    return struct.pack('<%di' % (3 * N), *vals)
