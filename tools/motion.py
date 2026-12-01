#!/usr/bin/env python3
"""
The title screen's logo animation (0x086535B0, 6000 bytes): 25 tables of
120 halfwords, one per frame. The logo is five sprite groups that fly in
and settle at the centre of the screen (120, 80): DIDDY from the left,
KONG from the right, PILOT up from the bottom, then the two wings from the
top corners. Each group has five tables in a row: x, y, a third channel,
x scale and y scale (256 = normal size; the hardware gets 256*256/scale).

fe_title_draw (its part at 0x080150D6) reads entry t of each table on
frames t = 1..119 of the title screen into the x and y arrays
(0x02024108, 0x0202411C) and the scale arrays (0x02024130, 0x02024144).
Entry 0 is never read (fe_title_init sets the starting positions). Nine
tables are never read: every third channel (all 0) and the wings' scales
(all 256). PILOT's group stores y before x.

Text form (assets/frontend/title_logo_motion.txt): one line per frame with
the 25 values in ROM order, as signed numbers (the code reads them as
halfwords; negative x and y are off the left or top edge).
"""
import struct

FRAMES = 120
COLUMNS = ['diddy_x', 'diddy_y', 'diddy_3', 'diddy_sx', 'diddy_sy',
           'kong_x', 'kong_y', 'kong_3', 'kong_sx', 'kong_sy',
           'pilot_y', 'pilot_x', 'pilot_3', 'pilot_sx', 'pilot_sy',
           'wingl_x', 'wingl_y', 'wingl_3', 'wingl_sx', 'wingl_sy',
           'wingr_x', 'wingr_y', 'wingr_3', 'wingr_sx', 'wingr_sy']
UNUSED = {'diddy_3', 'kong_3', 'pilot_3', 'wingl_3', 'wingr_3', 'wingl_sx', 'wingl_sy', 'wingr_sx', 'wingr_sy'}
SIZE = 2 * FRAMES * len(COLUMNS)


def to_text(rom, off, name):
    cols = [struct.unpack_from('<%dh' % FRAMES, rom, off + 2 * FRAMES * k) for k in range(len(COLUMNS))]
    out = ['# %s: the title screen logo animation (tools/motion.py)' % name,
           '# one line per frame (entry 0 is never read); columns in ROM order, one 120-entry table each.',
           '# x/y: position of the group\'s centre on screen; sx/sy: scale, 256 = normal size.',
           '# Columns marked * are never read by the game.', '',
           '#   ' + ' '.join('%8s' % (c + ('*' if c in UNUSED else '')) for c in COLUMNS)]
    for f in range(FRAMES):
        out.append('%3d ' % f + ' '.join('%8d' % cols[k][f] for k in range(len(COLUMNS))))
    return '\n'.join(out) + '\n'


def from_text(text, path='title_logo_motion'):
    rows = []
    for ln, line in enumerate(text.split('\n'), 1):
        p = line.split('#')[0].split()
        if not p:
            continue
        if len(p) != len(COLUMNS) + 1:
            raise SystemExit('%s:%d: expected the frame number and %d values' % (path, ln, len(COLUMNS)))
        try:
            vals = [int(v) for v in p[1:]]
        except ValueError:
            raise SystemExit('%s:%d: not a number' % (path, ln))
        for v in vals:
            if not -0x8000 <= v <= 0xFFFF:
                raise SystemExit('%s:%d: %d does not fit in a halfword' % (path, ln, v))
        rows.append(vals)
    if len(rows) != FRAMES:
        raise SystemExit('%s: expected %d frames, found %d' % (path, FRAMES, len(rows)))
    return b''.join(struct.pack('<%dH' % FRAMES, *(rows[f][k] & 0xFFFF for f in range(FRAMES)))
                    for k in range(len(COLUMNS)))
