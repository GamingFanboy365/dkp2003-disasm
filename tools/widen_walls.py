#!/usr/bin/env python3
"""
Build patches/wide_courses.ips: the race courses' invisible walls moved
outward, so the courses are open areas and not corridors.

Each of the 16 race levels has two wall outlines for each direction (level
header +0x44/+0x48, and +0x4C/+0x50 for Reverse; tools/edges.py describes
the records): one around the outside of the track and one around the
island in its middle. Some levels have them the other way round, and a few
lists are empty. This tool finds out which is which from the records
themselves (a wall's normal points at the track) and moves every edge of
the outside wall outward and every edge of the island's wall inward, along
its normal, by up to WIDEN units. The edges keep their directions and
their number; the corners are where the moved edges meet. An edge moves
less where:

  * the wall would come closer than 2 * KEEP to another part of itself
    (an island, or a strip between two parts of the track, stays at least
    that wide, or as wide as it was if it was narrower);
  * the outside wall would come closer than INSET to the border of the
    level's play area: a wall does not stop a plane at once (it turns it
    back), so planes went 40 to 55 units past a wall in tests, and up to
    70 when flying the wrong way along it;
  * an edge's depth (see `depths`) would drop below DEPTH, or below what it
    was;
  * two neighbouring edges are nearly in line (they move the same amount,
    or their corner would run far along them).

The new records are written over the old ones (the lists keep their
length), with each line's constant taken from the rounded normal the game
tests with (see `records`). The play area (the box the hit polygons, +0x40,
are sorted into, and that the walls are tested in) is enlarged to the
level's ground map less MARGIN, and the hit polygons' masks are rebuilt for
it. Two tests in player_track_edges are changed so that walls catch planes
at corners and do not catch them from far away (CROSS_TEST, ISLAND_TEST).
Nothing else is changed: the ground outside the track's polygons already
slows a racer down (the level's default drag), the checkpoints are whole
lines, and the computer racers follow their own path.

The new outlines come from the game's own, so the patch is built from the
ROM and is not part of the repository.

Usage: widen_walls.py baserom.gba out.ips [patched.gba] [--png dir]
"""
import sys, os, struct, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patch import ips
import hits as hitpolys

WIDEN = 96        # the most a wall moves, in world units (a ground block is 32)
KEEP = 64         # half the narrowest width an island or strip is left with
INSET = 112       # the outside wall's least distance from the play area's border
DEPTH = 72        # the least depth of an edge (unless it was less before)
SLOPE = 0.5       # see `smooth`
MARGIN = 32       # the new play area: the ground map less this on each side
HEADERS = 0x7146C0
LEVELS = range(1, 17)
FIELDS = (0x44, 0x48, 0x4C, 0x50)


# ---- the records ---------------------------------------------------------

def pointer(rom, lv, field):
    v = struct.unpack_from('<I', rom, HEADERS + lv * 0x94 + field)[0]
    return v - 0x08000000 if v else None


def read_list(rom, off):
    n = struct.unpack_from('<I', rom, off)[0]
    return [struct.unpack_from('<12i2H', rom, off + 4 + 52 * i) for i in range(n)]


def records(pts, first):
    """The edge records of a closed outline. `first` is true for the list in
    the level header's first field of the pair. The normals and directions
    come out the same as in all 64 original lists. The originals take each
    line's constant from the exact normal, but the game tests positions
    with the normal rounded to 1/256, so their lines miss the corners by up
    to 16 units; at a moved corner such a gap let planes slip through. Here
    the constants come from the rounded normals, so each line passes
    through its corner exactly."""
    n = len(pts)
    s = 1 if first else -1
    dirs = []
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        ln = math.hypot(x1 - x0, z1 - z0)
        dirs.append((int((x1 - x0) / ln * 65536), int((z1 - z0) / ln * 65536)))
    out = b''
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        dx, dz = dirs[i]
        ex, ez = dirs[(i + 1) % n]
        bx, bz = -(dx + ex), -(dz + ez)
        bl = math.hypot(bx, bz) or 1.0
        cx, cz = bx / bl * 256, bz / bl * 256
        nx, nz, kx, kz = int(s * dz / 256), int(-s * dx / 256), int(cx), int(cz)
        out += struct.pack('<12i2H', nx, nz, -(nx * x0 + nz * z0),
                           kx, kz, -(kx * x1 + kz * z1),
                           x0 << 8, z0 << 8, x1 << 8, z1 << 8, dx, dz,
                           (i + 1) % n, (i - 1) % n)
    return out


# ---- geometry ------------------------------------------------------------

def area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
               for i in range(len(p)))


def inside(p, x, z):
    c = False
    for i in range(len(p)):
        (x0, z0), (x1, z1) = p[i], p[(i + 1) % len(p)]
        if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0):
            c = not c
    return c


def pt_seg(x, z, x0, z0, x1, z1):
    ux, uz = x1 - x0, z1 - z0
    t = ((x - x0) * ux + (z - z0) * uz) / ((ux * ux + uz * uz) or 1)
    t = min(1.0, max(0.0, t))
    return math.hypot(x - x0 - t * ux, z - z0 - t * uz)


def seg_dist(a, b, c, d):
    """Distance between segments a-b and c-d (0 if they cross)."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
        return 0.0
    return min(pt_seg(*a, *c, *d), pt_seg(*b, *c, *d), pt_seg(*c, *a, *b), pt_seg(*d, *a, *b))


def track_normals(p, island):
    """Unit direction and the unit normal towards the track, for each edge."""
    inward = 1 if area2(p) > 0 else -1
    if island:
        inward = -inward
    out = []
    for i in range(len(p)):
        (x0, z0), (x1, z1) = p[i], p[(i + 1) % len(p)]
        ln = math.hypot(x1 - x0, z1 - z0) or 1.0
        ux, uz = (x1 - x0) / ln, (z1 - z0) / ln
        out.append((ux, uz, -uz * inward, ux * inward))
    return out


def depths(p, tn):
    """For each edge, how far past the wall (on the side away from the track)
    the two corner lines at its ends meet. player_track_edges decides which
    edge a plane is at with those lines (the records' second line, at each
    corner, halfway between the two edges' directions); a plane further past
    the wall than this is taken for one at a neighbouring edge, can be on
    that edge's track side, and is let go. A wall does not stop a plane at
    once, so planes go up to about 50 units past it: walls with smaller
    depths let planes out in tests. The original lists' smallest depths are
    between 17 and 211 (islands' sharp tips have the small ones)."""
    n = len(p)
    corner = []
    for k in range(n):
        a, b = tn[k - 1], tn[k]
        cx, cz = -(a[0] + b[0]), -(a[1] + b[1])
        corner.append((cx, cz, -(cx * p[k][0] + cz * p[k][1])))
    out = []
    for i in range(n):
        a1, b1, c1 = corner[i]
        a2, b2, c2 = corner[(i + 1) % n]
        det = a1 * b2 - a2 * b1
        if abs(det) < 1e-9:
            out.append(1e9)
            continue
        x, z = (b1 * c2 - b2 * c1) / det, (a2 * c1 - a1 * c2) / det
        t = -((x - p[i][0]) * tn[i][2] + (z - p[i][1]) * tn[i][3])
        out.append(t if t > 0 else 1e9)
    return out


def offset(p, tn, d):
    """The outline with edge i moved d[i] away from the track."""
    n = len(p)
    q = []
    for k in range(n):
        a, b = tn[k - 1], tn[k]
        # lines: (X - p[k]) . n_a = -d[k-1], (X - p[k]) . n_b = -d[k]
        det = a[2] * b[3] - a[3] * b[2]
        if abs(det) < 0.05:
            m = (d[k - 1] + d[k]) / 2
            q.append((p[k][0] - (a[2] + b[2]) / 2 * m, p[k][1] - (a[3] + b[3]) / 2 * m))
            continue
        r1, r2 = -d[k - 1], -d[k]
        q.append((p[k][0] + (r1 * b[3] - r2 * a[3]) / det, p[k][1] + (r2 * a[2] - r1 * b[2]) / det))
    return q


def smooth(p, d):
    """Limit how fast the move changes along the outline: at most SLOPE units
    per unit of length, so the corners stay where the edges meet."""
    n = len(p)
    pos, t = [], 0.0
    for i in range(n):
        ln = math.hypot(p[(i + 1) % n][0] - p[i][0], p[(i + 1) % n][1] - p[i][1])
        pos.append(t + ln / 2)
        t += ln
    for i in sorted(range(n), key=lambda i: d[i]):
        for j in range(n):
            a = abs(pos[i] - pos[j])
            lim = d[i] + SLOPE * min(a, t - a)
            if d[j] > lim:
                d[j] = lim
    return d


def widen(p, island, area):
    """New corners for the wall `p`, and how far each edge moved."""
    n = len(p)
    tn = track_normals(p, island)
    dep0 = depths(p, tn)
    # pairs of edges far apart along the wall: the sides of an island or of
    # a strip between two parts of the track
    pos, t = [0.0], 0.0
    for i in range(n):
        t += math.hypot(p[(i + 1) % n][0] - p[i][0], p[(i + 1) % n][1] - p[i][1])
        pos.append(t)
    gap0 = {}
    for i in range(n):
        for j in range(i + 2, n):
            along = min(pos[j] - pos[i + 1], t - pos[j + 1] + pos[i])
            if along > 4 * KEEP:
                gap0[i, j] = seg_dist(p[i], p[(i + 1) % n], p[j], p[(j + 1) % n])
    x0, x1, z0, z1 = area
    border0 = [min(x - x0, x1 - x, z - z0, z1 - z) for x, z in p]
    # where the corner lines meet past the wall, moving the edge brings them
    # closer by as much
    d = [float(min(WIDEN, max(0.0, dep0[i] - DEPTH))) for i in range(n)]
    d = smooth(p, d)
    for _ in range(3000):
        bad = {}
        def worse(edges, near):
            for i in edges:
                i %= n
                # the edge itself, or its neighbours once it has stopped
                if d[i] > 0:
                    bad[i] = 1
                else:
                    for k in near:
                        if d[(i + k) % n] > 0:
                            bad[(i + k) % n] = 1
        for k in range(n):
            a, b = tn[k - 1], tn[k]
            if abs(a[2] * b[3] - a[3] * b[2]) < 0.05 and abs(d[k - 1] - d[k]) > 0.5:
                worse([max((k - 1, k), key=lambda i: d[i % n])], ())
        q = offset(p, tn, d)
        for k in range(n):
            if math.hypot(q[k][0] - p[k][0], q[k][1] - p[k][1]) > 3 * WIDEN:
                worse([k - 1, k], (-1, 1))
            if not island:
                x, z = q[k]
                if min(x - x0, x1 - x, z - z0, z1 - z) < min(INSET, border0[k]):
                    worse([k - 1, k], (-1, 1))
        dep = depths(q, tn)
        for i in range(n):
            if dep[i] < min(DEPTH, dep0[i]) - 0.5:
                worse([i], (-1, 1))
            # an edge must not turn round
            (ax, az), (bx, bz) = q[i], q[(i + 1) % n]
            if (bx - ax) * tn[i][0] + (bz - az) * tn[i][1] < 1:
                worse([i - 1, i + 1], (-1, 1))
        for (i, j), g in gap0.items():
            if seg_dist(q[i], q[(i + 1) % n], q[j], q[(j + 1) % n]) < min(g, 2 * KEEP) - 0.5:
                worse([i, j], (-1, 1))
        if not bad:
            break
        for i in bad:
            d[i] = max(0.0, d[i] - max(4.0, d[i] * 0.15))
        d = smooth(p, d)
    else:
        raise SystemExit('the walls did not settle')
    q = [(int(round(x)), int(round(z))) for x, z in offset(p, tn, d)]
    return q, d, min(depths(q, tn)), min(dep0)


def play_area(rom, lv):
    """The level's ground map, less MARGIN on each side: the new play area."""
    g = pointer(rom, lv, 0x14)
    w, h = struct.unpack_from('<HH', rom, g)
    return (MARGIN, w * 32 - MARGIN, MARGIN, h * 32 - MARGIN)


# player_track_edges, catching a plane that has just crossed a wall of the
# first list: the test "the last position was in front of the line"
#     08005B48  cmp r6,#0 / bgt miss / cmp r7,#0 / blt miss
# becomes "the last position was less than 16 units past the line"
#     08005B48  bgt miss / asrs r7,r7,#12 / adds r7,#1 / blt miss
# (the adds that made r6 already set the flags for bgt). Next to a corner
# that points into the track a plane can cross one edge's line while it is
# still in the other edge's sector; neither edge then counted as crossed
# and the plane flew on through the wall. The stock game does this too.
CROSS_TEST = (0x5B48, bytes.fromhex('002ee4dc002fe2db'), bytes.fromhex('e5dc3f130137e2db'))

# The same for the second list, which has no "just crossed" test at all:
# once a plane let go of one edge, any edge whose sector held it could catch
# it, even one across a bay of the island 150 units away, and that edge then
# steered the plane into the island. Now only a plane less than 64 units past
# the line is caught. To fit, the two products are added before the shift,
# which moves the result by at most 1/256 unit.
#     0800590A  mov r3,sb / muls r3,r4,r3 / mov r6,fp / muls r6,r5,r6
#               asrs r2,r3,#8 / asrs r3,r6,#8 / adds r6,r2,r3 / adds r3,r6,r1
#               cmp r3,#0 / bgt miss
# becomes       mov r3,sb / muls r3,r4,r3 / mov r6,fp / muls r6,r5,r6
#               adds r3,r3,r6 / asrs r3,r3,#8 / adds r3,r3,r1
#               asrs r3,r3,#14 / adds r3,#1 / bne miss
ISLAND_TEST = (0x590A, bytes.fromhex('4b4663435e466e431a123312d6187318002beedc'),
               bytes.fromhex('4b4663435e466e439b191b125b189b130133eed1'))


def build(rom, png=None):
    recs = []
    for off, old, new in (ISLAND_TEST, CROSS_TEST):
        assert rom[off:off + len(old)] == old
        recs.append((off, new))
    for lv in LEVELS:
        hits = pointer(rom, lv, 0x40)
        old_area, polys, _ = hitpolys.parse(rom, hits)
        area = play_area(rom, lv)
        assert all(a * s <= b * s for a, b, s in zip(area, old_area, (1, -1, 1, -1)))
        recs.append((hits, hitpolys.build(area, polys)))
        new = {}
        for f in FIELDS:
            off = pointer(rom, lv, f)
            old = read_list(rom, off) if off else []
            if not old:
                continue
            p = [(e[6] >> 8, e[7] >> 8) for e in old]
            # an island's normals point out of its outline, the outside wall's into it
            votes = 0
            for e in old:
                mx, mz = (e[6] + e[8]) / 512, (e[7] + e[9]) / 512
                votes += 1 if inside(p, mx + e[0] / 64, mz + e[1] / 64) else -1
            island = votes < 0
            q, d, dep, dep0 = widen(p, island, area)
            recs.append((off + 4, records(q, f in (0x44, 0x4C))))
            new[f] = (p, q, island)
            print('level %2d +0x%02X %-7s %2d edges moved %3d to %3d (mean %3d), least depth %3d (was %3d)'
                  % (lv, f, 'island' if island else 'outside', len(p), min(d), max(d),
                     sum(d) / len(d), min(dep, 999), min(dep0, 999)))
        if png:
            picture(lv, new, area, os.path.join(png, 'walls_%02d.png' % lv))
    return recs


def picture(lv, new, area, name):
    """Old (thin) and new (thick) walls on the level's ground picture, if
    make extract has written one."""
    from PIL import Image, ImageDraw
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    src = os.path.join(root, 'assets', 'levels', '%02d' % lv, 'ground_preview.png')
    if not os.path.exists(src):
        return
    im = Image.open(src).convert('RGB')
    dr = ImageDraw.Draw(im)
    dr.rectangle((area[0], area[2], area[1], area[3]), outline=(0, 255, 255))
    for f, (p, q, island) in new.items():
        col = ((255, 255, 255), (0, 0, 0))[f >= 0x4C]
        dr.line(p + [p[0]], fill=col, width=2)
        dr.line(q + [q[0]], fill=((255, 0, 255), (255, 0, 0))[f >= 0x4C], width=5)
    im.resize((im.width // 2, im.height // 2)).save(name)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    png = None
    if '--png' in sys.argv:
        png = sys.argv[sys.argv.index('--png') + 1]
        args.remove(png)
    rom = bytearray(open(args[0], 'rb').read())
    recs = sorted(build(rom, png))
    open(args[1], 'wb').write(ips(recs))
    print('%s: %d records, %d bytes' % (args[1], len(recs), sum(len(d) for _, d in recs)))
    if len(args) > 2:
        for off, data in recs:
            rom[off:off + len(data)] = data
        open(args[2], 'wb').write(rom)


if __name__ == '__main__':
    main()
