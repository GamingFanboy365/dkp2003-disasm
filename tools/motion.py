#!/usr/bin/env python3
"""
Front-end sprite animations stored as blocks of per-frame tables: each table
holds one channel (x, y, angle, scale ...) of one sprite group, one signed
halfword per frame, and the tables follow each other in ROM.

title_logo_motion (0x086535B0, 25 tables of 120 frames)
    The title screen logo: DIDDY from the left, KONG from the right, PILOT
    up from the bottom, then the two wings from the top corners, all coming
    to rest at the centre of the screen (120, 80). Five tables per group: x,
    y, a third channel, x scale and y scale (256 = normal size; the hardware
    gets 256*256/scale). fe_title_draw (its part at 0x080150D6) copies entry
    t of 16 of them into gTitleLogoX/Y/ScaleX/ScaleY on frames t = 1..119.
    Entry 0 is never read (fe_title_init sets the starting positions), nor
    are the third channels (all 0) or the wings' scales (all 256). PILOT's
    group stores y before x.

podium_motion (0x08654D20, 25 tables of 430 frames)
    The cup podium (fe_cups_win): the 2nd-place racer, the winner and the
    3rd-place racer, then two sprites that drift down from the top right.
    Five tables per sprite: x, y, angle (16-bit, -16384 = upright), x scale
    and y scale (256 = normal size, 0 = shrunk to nothing, i.e. hidden).
    fe_cups_win_draw_spin draws entry t of each on frame t; the racers'
    tables hang off their records at 0x0202D370 (fe_cups_win_init), the
    drifting sprites' off gUnk_08051838. The frame counter runs on to 499,
    so on frames 430-499 each table is read past its end, into the first
    70 entries of the next one. Each sprite's tables hold its own motion
    only for its span (3rd place 0-200, 2nd 126-280, the winner 252-429,
    the drifting sprites 0-340 and 40-230); the other entries repeat the
    table stored before, so each racer leaves its step when its span ends
    and the podium is empty from frame 430 (docs/debug_menu.md).

Text form (assets/frontend/<name>.txt): one line per frame with the values
of all the tables in ROM order. Columns marked * are never read.
"""
import struct

LAYOUTS = {
    'title_logo_motion': dict(
        frames=120,
        title='the title screen logo animation',
        notes=['entry 0 is never read; x/y: position of the group\'s centre on screen; sx/sy: scale, 256 = normal size'],
        columns=['diddy_x', 'diddy_y', 'diddy_3', 'diddy_sx', 'diddy_sy',
                 'kong_x', 'kong_y', 'kong_3', 'kong_sx', 'kong_sy',
                 'pilot_y', 'pilot_x', 'pilot_3', 'pilot_sx', 'pilot_sy',
                 'wingl_x', 'wingl_y', 'wingl_3', 'wingl_sx', 'wingl_sy',
                 'wingr_x', 'wingr_y', 'wingr_3', 'wingr_sx', 'wingr_sy'],
        unused={'diddy_3', 'kong_3', 'pilot_3', 'wingl_3', 'wingl_sx', 'wingl_sy', 'wingr_3', 'wingr_sx', 'wingr_sy'}),
    'podium_motion': dict(
        frames=430,
        title='the cup podium animation (fe_cups_win)',
        notes=['x/y: sprite position (y is drawn 12 lower); ang: 16-bit angle, -16384 upright; sx/sy: scale, 256 = normal, 0 = hidden',
               'the game reads frames 0..499: frames 430..499 of a column are the first 70 entries of the next column'],
        columns=['2nd_x', '2nd_y', '2nd_ang', '2nd_sx', '2nd_sy',
                 '1st_x', '1st_y', '1st_ang', '1st_sx', '1st_sy',
                 '3rd_x', '3rd_y', '3rd_ang', '3rd_sx', '3rd_sy',
                 'drift1_x', 'drift1_y', 'drift1_ang', 'drift1_sx', 'drift1_sy',
                 'drift2_x', 'drift2_y', 'drift2_ang', 'drift2_sx', 'drift2_sy'],
        unused=set()),
}


def layout(name):
    return LAYOUTS[name.split('/')[-1]]


def size(name):
    L = layout(name)
    return 2 * L['frames'] * len(L['columns'])


def to_text(rom, off, name):
    L = layout(name)
    n, cols = L['frames'], L['columns']
    data = [struct.unpack_from('<%dh' % n, rom, off + 2 * n * k) for k in range(len(cols))]
    out = ['# %s: %s (tools/motion.py)' % (name, L['title']),
           '# one line per frame; columns in ROM order, one %d-entry table each' % n]
    out += ['# ' + t for t in L['notes']]
    if L['unused']:
        out.append('# columns marked * are never read by the game')
    out += ['', '#   ' + ' '.join('%8s' % (c + ('*' if c in L['unused'] else '')) for c in cols)]
    for f in range(n):
        out.append('%3d ' % f + ' '.join('%8d' % data[k][f] for k in range(len(cols))))
    return '\n'.join(out) + '\n'


def from_text(text, name, path=None):
    L = layout(name)
    n, ncol = L['frames'], len(L['columns'])
    path = path or name
    rows = []
    for ln, line in enumerate(text.split('\n'), 1):
        p = line.split('#')[0].split()
        if not p:
            continue
        if len(p) != ncol + 1:
            raise SystemExit('%s:%d: expected the frame number and %d values' % (path, ln, ncol))
        try:
            vals = [int(v) for v in p[1:]]
        except ValueError:
            raise SystemExit('%s:%d: not a number' % (path, ln))
        for v in vals:
            if not -0x8000 <= v <= 0xFFFF:
                raise SystemExit('%s:%d: %d does not fit in a halfword' % (path, ln, v))
        rows.append(vals)
    if len(rows) != n:
        raise SystemExit('%s: expected %d frames, found %d' % (path, n, len(rows)))
    return b''.join(struct.pack('<%dH' % n, *(rows[f][k] & 0xFFFF for f in range(n))) for k in range(ncol))
