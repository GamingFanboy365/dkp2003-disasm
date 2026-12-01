#!/usr/bin/env python3
"""
The nine characters (gCharInfo, 0x0884DF24: 9 pointers to 0x84-byte records;
names from gCharNames, 0x0805179C). See docs/characters.md for the fields.

Assets (make extract):
  assets/characters/<n>_<name>/record.s     the record, one commented .4byte per field
  assets/characters/<n>_<name>/accel_curve.txt, drag_curve.txt
                                            33 s32 values: speed change per
                                            frame by speed (0 = still, 32 = top
                                            speed) with A held / released
"""
import struct

CHAR_INFO = 0x84DF24
NAMES = ['klap_trap', 'dixie', 'diddy', 'kritter', 'funky', 'donkey_kong', 'klump', 'k_rool', 'cranky']
FIELDS = ['id', 'f04', 'f08', 'f0c', 'f10', 'f14', 'f18', 'engine_sound', 'f20', 'f24', 'f28', 'turn_speed',
          'turn_response', 'f34', 'f38', 'top_speed', 'accel_scale', 'climb_c', 'dive_c', 'climb_max', 'climb_a',
          'dive_b', 'dive_max', 'dive_a', 'climb_b', 'f64', 'f68', 'f6c', 'f70']


def records(rom):
    return [struct.unpack_from('<I', rom, CHAR_INFO + 4 * k)[0] - 0x08000000 for k in range(9)]


NOTES = {'id': 'character number', 'engine_sound': 'read by the engine sound', 'turn_speed': 'turning rate (measured)',
         'turn_response': 'how fast turning and banking build up (measured)', 'top_speed': 'top speed (measured)',
         'accel_scale': 'acceleration (measured)', 'climb_max': 'top climbing speed (measured)',
         'dive_max': 'top diving speed (measured)', 'climb_a': 'climbing (measured, exact role open)',
         'climb_b': 'climbing (measured, exact role open)', 'climb_c': 'climbing: more height, more speed lost (measured)',
         'dive_a': 'diving (measured, exact role open)', 'dive_b': 'diving (measured, exact role open)',
         'dive_c': 'diving (measured, exact role open)', 'f24': 'racer_init_character: +0xEC and 0x10000 / value',
         'f28': 'racer_init_character (hitbox)', 'f0c': 'read by fe_charsel_draw_stats',
         'accel_curve': 'with A held', 'drag_curve': 'with A released', 'palette_a': 'racer palette pulse',
         'palette_b': 'racer palette pulse'}


def to_asm(rom, off, name, ptr_expr):
    v = struct.unpack_from('<29i', rom, off)
    p = struct.unpack_from('<4I', rom, off + 0x74)
    out = ['@ %s: character record (tools/characters.py, docs/characters.md)' % name,
           '@ one word per field; unnamed fields (fNN) have no known role yet', '']
    for i, f in enumerate(FIELDS + ['accel_curve', 'drag_curve', 'palette_a', 'palette_b']):
        val = str(v[i]) if i < 29 else ptr_expr(p[i - 29])
        out.append('\t.4byte %-14s @ +0x%02X %-13s %s' % (val, 4 * i, f, NOTES.get(f, '')))
    return '\n'.join(l.rstrip() for l in out) + '\n'


def curve_to_text(rom, off, name):
    v = struct.unpack_from('<33i', rom, off)
    return ('# %s: 33 values, speed change per frame by current speed (entry 0 = still,\n'
            '# 32 = top speed); planePlayer and aiPlayerForward (tools/characters.py)\n\n' % name +
            '\n'.join(' '.join('%5d' % x for x in v[k:k + 11]) for k in range(0, 33, 11)) + '\n')


def curve_from_text(text, path='curve'):
    try:
        v = [int(x) for line in text.split('\n') for x in line.split('#')[0].split()]
    except ValueError as e:
        raise SystemExit('%s: %s' % (path, e))
    if len(v) != 33:
        raise SystemExit('%s: needs 33 values, has %d' % (path, len(v)))
    return struct.pack('<33i', *v)
