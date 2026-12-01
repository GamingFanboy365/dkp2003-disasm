#!/usr/bin/env python3
"""
The race-start camera swing (camera_race_start): two tables of 9 x 3 s32 at
0x0884E25C, positions then view angles. After the course flyby,
camera_race_start puts the camera behind the player (camera_chase), clears
the camera path and appends these 9 points, then two more made from where
the chase camera is, and starts the path: the camera begins in front of the
plane looking back at it, holds there (the first five points are the same),
then swings round to the side and up into the normal view from behind.

The positions are in the player's own frame (x sideways, y up, z forward,
in world units with 8 fraction bits); the angles are 16-bit (pitch, yaw,
third), with yaw 32768 = looking back at the plane. Each point is a spline
key; cam_path_append gives every segment the same speed.

Text form (assets/camera/race_start.txt): one line per point,
"x y z pitch yaw third".
"""
import struct

POINTS = 9
SIZE = 2 * 4 * 3 * POINTS


def to_text(rom, off, name):
    pos = struct.unpack_from('<%di' % (3 * POINTS), rom, off)
    look = struct.unpack_from('<%di' % (3 * POINTS), rom, off + 12 * POINTS)
    out = ['# %s: the camera swing at the start of a race (camera_race_start; tools/startcam.py)' % name,
           '# position in the player\'s frame (x sideways, y up, z forward; 256 = 1 unit) and view angles',
           '# (65536 = a full turn; yaw 32768 = looking back at the plane); then the path goes on from',
           '# the chase camera\'s own position', '',
           '#      x      y      z    pitch    yaw  third']
    for k in range(POINTS):
        out.append(' %6d %6d %6d   %6d %6d %6d' % (pos[3 * k:3 * k + 3] + look[3 * k:3 * k + 3]))
    return '\n'.join(out) + '\n'


def from_text(text, path='race_start'):
    rows = []
    for ln, line in enumerate(text.split('\n'), 1):
        p = line.split('#')[0].split()
        if not p:
            continue
        if len(p) != 6:
            raise SystemExit('%s:%d: expected x y z pitch yaw third' % (path, ln))
        try:
            rows.append([int(x) for x in p])
        except ValueError:
            raise SystemExit('%s:%d: not a number' % (path, ln))
    if len(rows) != POINTS:
        raise SystemExit('%s: expected %d points, found %d' % (path, POINTS, len(rows)))
    pos = [v for r in rows for v in r[:3]]
    look = [v for r in rows for v in r[3:]]
    return struct.pack('<%di' % (6 * POINTS), *(pos + look))
