#!/usr/bin/env python3
"""
Build the asset manifest (config/assets.txt) from the game's own tables.

The manifest only lists offsets, sizes and types -- no game content.  The
assets themselves are written by `tools/assets.py extract` (make extract)
from the user's baserom.gba.

Sources:
  * level headers     0x087146C0, 34 x 0x94  (palette, tilesets, objects, data)
  * track records     0x08051D40, 48 x 0x2C  (palettes, sky gradient, map, theme)
  * sprite table      0x08713650, 152 x 0x10 ({gfx, palette, 0, type})
  * hints from an mGBA DMA survey (front-end tilesets/tilemaps, palettes)

Asset types:
  pal       BGR555 palette                    -> assets/<name>.pal (JASC-PAL)
  tiles4/8  u16 tile count + 4bpp/8bpp tiles  -> assets/<name>.png (indexed)
  objects   level object list {x,y,z,info*}   -> assets/<name>.s
  sdata     table containing pointers         -> assets/<name>.s
  rsprite   Rare sprite container (sprite sets, track maps/themes)
                                              -> assets/<name>.png + .json
  sample    8-bit signed PCM audio sample     -> assets/<name>.wav
  text      front-end strings + language tables -> assets/<name>.txt
  anim      sprite animation scripts           -> assets/<name>.s (anim_* macros)
  gfx       other pointer-free graphics (tilemaps)
                                              -> assets/<name>.bin
  bin       anything else                     -> assets/<name>.bin

pal/tiles/gfx assets are known to contain no pointers; tools/gen_asm.py
skips them when it looks for pointers in data (graphics produce many
0x08xxxxxx look-alikes).

Usage: find_assets.py baserom.gba build/db.json config/dkp.cfg > config/assets.txt
"""
import sys, os, struct, json, io, contextlib, bisect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_asm  # noqa: E402
import aipath  # noqa: E402
import blocks  # noqa: E402
import movie  # noqa: E402
import checkpoints  # noqa: E402
import hits  # noqa: E402
import edges  # noqa: E402
import points  # noqa: E402
import flyby  # noqa: E402
import grid  # noqa: E402
from analyze import parse_cfg, ROM, ROM_BASE  # noqa: E402

LEVELS = 0x7146C0
LEVEL_SIZE = 0x94
NLEVELS = 34
TRACKS = 0x51D40
TRACK_SIZE = 0x2C
NTRACKS = 48
SPRITES = 0x713650
NSPRITES = 152

# level header fields: offset -> (name, type)
LEVEL_FIELDS = {0x00: ('palette', 'pal'), 0x04: ('bg_a', 'tiles8'), 0x08: ('bg_b', 'bin'),
                0x0C: ('bg_c', 'tiles4'), 0x10: ('bg_d', 'tiles8'), 0x14: ('data_14', 'bin'),
                0x1C: ('data_1c', 'bin'), 0x20: ('data_20', 'bin'), 0x24: ('data_24', 'bin'),
                0x34: ('objects', 'objects')}
for off in range(0x38, 0x74, 4):
    LEVEL_FIELDS[off] = ('data_%02x' % off, 'bin')
# what reads each field (docs/levels.md); normal / reverse-direction pairs
for off, name in {0x38: 'ai_path', 0x3C: 'ai_path_rev', 0x40: 'hits', 0x44: 'edges_in', 0x48: 'edges_out',
                  0x4C: 'edges_in_rev', 0x50: 'edges_out_rev', 0x54: 'flyby', 0x58: 'flyby_rev',
                  0x5C: 'checkpoints', 0x60: 'checkpoints_rev', 0x64: 'camera', 0x68: 'camera_rev',
                  0x6C: 'autopilot', 0x70: 'autopilot_rev'}.items():
    LEVEL_FIELDS[off] = (name, LEVEL_FIELDS[off][1])
LEVEL_FIELDS[0x38] = ('ai_path', 'aipath')
LEVEL_FIELDS[0x3C] = ('ai_path_rev', 'aipath')
LEVEL_FIELDS[0x40] = ('hits', 'hits')
for off, nm in ((0x44, 'edges_in'), (0x48, 'edges_out'), (0x4C, 'edges_in_rev'), (0x50, 'edges_out_rev')):
    LEVEL_FIELDS[off] = (nm, 'edges')
LEVEL_FIELDS[0x14] = ('ground', 'grid')
LEVEL_FIELDS[0x1C] = ('horizon_a', 'grid')
LEVEL_FIELDS[0x20] = ('horizon_b', 'grid')
LEVEL_FIELDS[0x24] = ('horizon_c', 'grid')
LEVEL_FIELDS[0x54] = ('flyby', 'flyby')
LEVEL_FIELDS[0x58] = ('flyby_rev', 'flyby')
for off, nm in ((0x64, 'camera'), (0x68, 'camera_rev'), (0x6C, 'autopilot'), (0x70, 'autopilot_rev')):
    LEVEL_FIELDS[off] = (nm, 'points')
LEVEL_FIELDS[0x5C] = ('checkpoints', 'checkpoints')
LEVEL_FIELDS[0x60] = ('checkpoints_rev', 'checkpoints')

# track record fields
TRACK_FIELDS = {0x0C: ('palette', 'pal'), 0x10: ('sky', 'pal'), 0x14: ('map', 'rsprite'),
                0x18: ('pal16', 'pal'), 0x1C: ('theme', 'rsprite'), 0x20: ('theme_pal', 'pal'),
                0x28: ('icons', 'icons')}

# from the DMA survey (tools/emu): front-end tilesets (offset of the u16 count)
FRONTEND_TILESETS = []
# full-screen front-end pictures, from the code that loads them (pal_load,
# and DMA of a tileset whose u16 tile count precedes it and of 32 x 20 maps
# with a u16 width, height header): name, tileset (at its count), bpp,
# tilemaps (at their header), palette (256 colours)
FRONTEND_SCREENS = [
    ('credits_kongs', 0x08CB86, 8, [0x1B9260], 0x054850),     # fe_credits_screen, by team
    ('credits_cranky', 0x085C04, 8, [0x1B8D5C], 0x054650),
    ('credits_krem', 0x093308, 8, [0x1B9764], 0x054A50),
    ('cranky', 0x081D02, 4, [0x1B8858], 0x054450),            # fe_cranky (his cabin)
    ('logo_nintendo', 0x0E1ADE, 4, [0x2934F4], 0x05A650),     # fe_credits (the unused logo intro)
    ('logo_rare', 0x0E2AC0, 4, [0x2939F8], 0x05A850),
    ('boss_win', 0x104D56, 8, [0x1BC700, 0x1BCC04], 0x055450),  # fe_boss_win, fe_cups_win2: sky layers
    ('menu_leaves', 0x0AFD52, 8, [0x1BEF10], 0x055C50),       # fe_load_bg_palettes
    ('menu_girders', 0x0B4D54, 8, [0x1BF414], 0x055E50),
    ('menu_lava', 0x0B9D16, 8, [0x1BF918], 0x056050),
    ('podium', 0x09950A, 4, [0x1B9C68, 0x1BA16C, 0x1BA670], 0x054C50),  # fe_cups_win (whose code loads the tiles 2 bytes off)
    ('spotscreen', 0x09E9AC, 4, [0x1BAB74], 0x055050),        # fe_spotscreen: team select (the code
                                                               # points at this tileset's count)
    ('spotscreen2', 0x0A698E, 4, [0x1BB4D8], 0x055050),       # fe_spotscreen2: the same picture
    ('spotscreen_palm', 0x0AE810, 4, [0x1BBE3C], 0x055050),   # fe_spotscreen: the palm-tree column
    ('cups_win2', 0x102A54, 8, [0x1BD108, 0x1BE50C], 0x055450),  # fe_cups_win2: FINISHED banner, clouds
]
# palettes in the front-end palette area that nothing points to
FRONTEND_UNREFERENCED_PALETTES = ([0x055650 + 0x200 * k for k in range(3)] + [0x056250 + 0x200 * k for k in range(9)] +
                                  [0x05AA50 + 0x200 * k for k in range(9)] + [0x05BE50 + 0x200 * k for k in range(3)] + [0x054E50, 0x055250, 0x059450])
# the unused debug menu (dbg_setup_screen, from its DMA transfers in mGBA):
# the beach title background (8bpp, BG1) with its palette and 32x20 map.
# The game copies 0x800 bytes of map (0x300 past its end) and 8 KB of font
# from 0x3062A, of which only 224 glyphs (up to 0x3222C) are font data; the
# rest is AGBPrint code, so the font stays raw data.
DEBUG_MENU = [(0x053850, 'palette', 'pal', 0x200), (0x05F692, 'beach_tiles', 'tiles8', None),
              (0x1B8044, 'beach_tilemap', 'gfx', 0x500)]

POINTER_FREE = ('pal', 'tiles4', 'tiles8', 'gfx', 'rsprite', 'sample', 'blocks', 'movie', 'track', 'tiles8n', 'hblocks', 'table', 's32list', 'steps', 'motion', 'odds', 'bossshot', 'startcam', 'glyphs', 'charanim', 'keymap')
SAMPLE_RATES = (8000, 11025, 12000, 13379, 14000, 16000, 22050, 32000, 44100, 48000)


def main():
    rom_path, db_path, cfg_path = sys.argv[1:4]
    data = open(rom_path, 'rb').read()
    cfg = parse_cfg(cfg_path)
    rom = ROM(data, cfg)
    db = json.load(open(db_path))
    # pass 1 without exclusions, pass 2 with the pointer-free assets of pass 1
    out = None
    for _ in range(2):
        noptr = [(o, o + s) for o, s, t, n in out if t in POINTER_FREE] if out else []
        with contextlib.redirect_stderr(io.StringIO()):
            g = gen_asm.Gen(rom, db, cfg, set(), {}, [], {}, noptr=noptr)
        out = collect(g, data)
    out += tables(g, data, out)
    write(sorted(out))


def tables(g, data, out):
    """Everything else in the data area that holds no pointer: one 'table'
    asset per piece between labels and assets, named after the code that
    uses it (through its literal pools, or one data table in between).
    Pure fill (0x00 / 0xFF) and pieces under 16 bytes stay as they are."""
    spaces = {}                                        # None (ROM, IWRAM, audio) / 'ovl_a' / 'ovl_b'
    for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config', 'symbols.txt')):
        p = line.split('#')[0].split()
        if len(p) >= 2:
            sp, _, a = p[0].rpartition(':')
            if a.startswith('0x'):
                spaces.setdefault(sp or None, {})[int(a, 16)] = p[1]
    names = spaces.get(None, {})
    sorted_sp = {k: sorted(v) for k, v in spaces.items()}

    def func_at(loc):
        sp, a = None, loc + ROM_BASE
        for oname, lo, hi, vma in g.cfg['overlays']:
            if lo <= loc < hi:
                sp, a = (oname if oname in spaces else None), vma + loc - lo
        keys = sorted_sp.get(sp, [])
        k = bisect.bisect_right(keys, a) - 1
        return spaces[sp][keys[k]] if k >= 0 else None

    pool_users = {}
    for loc, v in g.pools.items():
        pool_users.setdefault(v, set()).add(func_at(loc))
    data_users = {}
    for o, (kind, t) in g.dptr.items():
        data_users.setdefault(t, set()).add(o)
    dl = sorted(g.dlabel)

    def users(off, depth=0):
        u = {x for x in pool_users.get(off + ROM_BASE, ()) if x}
        if u or depth > 1:
            return u
        for o in data_users.get(off, ()):
            k = bisect.bisect_right(dl, o) - 1
            if k >= 0:
                u |= users(dl[k], depth + 1)
        return u

    covered = sorted((o, o + s) for o, s, t, n in out)
    asset_starts = {o + ROM_BASE for o, s, t, n in out}
    cuts = sorted(set(dl) | {a for a, b in covered} | {b for a, b in covered} | {len(data)})
    ptrs = sorted(g.dptr)
    res = []
    for a, b in zip(cuts, cuts[1:]):
        if a < g.code_end or b - a <= gen_asm.SMALL_DATA:
            continue
        k = bisect.bisect_right(covered, (a, len(data) + 1)) - 1
        if k >= 0 and covered[k][0] <= a < covered[k][1]:
            continue                                   # inside an asset
        if not (a <= 0x1E00000):
            continue
        i = bisect.bisect_left(ptrs, a - 3)
        if i < len(ptrs) and ptrs[i] < b:
            continue                                   # holds pointers: stays symbolic
        piece = data[a:b]
        if any(w in asset_starts for w in struct.unpack_from('<%dI' % ((b - (a + 3 & ~3)) // 4), data, a + 3 & ~3)):
            continue                                   # points at an asset (e.g. a sample definition): stays symbolic
        if piece.count(0) + piece.count(0xFF) == len(piece):
            continue                                   # fill
        text = piece.rstrip(b'\0')
        if text and b'\0' not in text and all(32 <= c < 127 or c == 10 for c in text):
            continue                                   # a message string (assert, debug print): stays as code text
        u = sorted(users(a))
        sym = names.get(a + ROM_BASE, '')
        if sym and not sym.startswith('gUnk'):
            name, u = 'tables/%s' % sym, ['see config/symbols.txt']   # (ARM code shares literal pools)
        elif 0x850948 <= a < 0x857000:
            name = 'audio/tables/%06x' % a
        elif u:
            name = 'tables/%s/%06x' % (u[0], a)
        else:
            name = 'tables/unreferenced/%06x' % a
        TABLE_USERS[name] = u
        res.append((a, b - a, 'table', name))
    return res


TABLE_USERS = {}


def collect(g, data):
    u32 = lambda o: struct.unpack_from('<I', data, o)[0]  # noqa: E731
    u16 = lambda o: struct.unpack_from('<H', data, o)[0]  # noqa: E731

    assets = {}          # offset -> [name, size, type]

    def add(off, name, typ, size=None):
        if off in assets:
            return assets[off][0]
        assets[off] = [name, size, typ]
        return name

    def ptr(o):
        v = u32(o)
        return v - ROM_BASE if ROM_BASE <= v < ROM_BASE + len(data) else None

    # --- tables themselves (emitted as .s with symbols) ---
    add(LEVELS, 'levels/level_headers', 'sdata', NLEVELS * LEVEL_SIZE)
    add(TRACKS, 'levels/track_records', 'sdata', NTRACKS * TRACK_SIZE)
    add(SPRITES, 'graphics/sprites/sprite_table', 'sdata', NSPRITES * 16)

    # --- levels ---
    for L in range(1, NLEVELS):
        base = LEVELS + L * LEVEL_SIZE
        for off, (fname, typ) in sorted(LEVEL_FIELDS.items()):
            p = ptr(base + off)
            if p is None:
                continue
            if typ == 'pal':
                add(p, 'levels/%02d/%s' % (L, fname), 'pal', 0x200)
            elif typ in ('tiles4', 'tiles8'):
                n = u16(p)
                add(p, 'levels/%02d/%s' % (L, fname), typ, 2 + n * (32 if typ == 'tiles4' else 64))
            elif typ == 'aipath':
                add(p, 'levels/%02d/%s' % (L, fname), typ, aipath.size(data, p))
            elif typ == 'checkpoints':
                add(p, 'levels/%02d/%s' % (L, fname), typ, checkpoints.size(data, p))
            elif typ == 'hits':
                add(p, 'levels/%02d/%s' % (L, fname), typ, hits.size(data, p))
            elif typ == 'edges':
                add(p, 'levels/%02d/%s' % (L, fname), typ, edges.size(data, p))
            elif typ == 'points':
                add(p, 'levels/%02d/%s' % (L, fname), typ, points.size(data, p))
            elif typ == 'flyby':
                add(p, 'levels/%02d/%s' % (L, fname), typ, flyby.size(data, p))
            elif typ == 'grid':
                add(p, 'levels/%02d/%s' % (L, fname), typ, grid.size(data, p))
            else:
                add(p, 'levels/%02d/%s' % (L, fname), typ)
    # animated ground tiles (level header +0x08, only level 02 has them):
    # {u32 count, descriptor*}; descriptor {u16 ?, u16 tiles per frame,
    # u16 frames, u16 delay, frame*[frames]}; the frames are 8bpp tiles
    for L in range(1, NLEVELS):
        p = ptr(LEVELS + L * LEVEL_SIZE + 0x08)
        if p is None or u32(p) != 1:
            continue
        dsc = u32(p + 4) - ROM_BASE
        per, nf = u16(dsc + 2), u16(dsc + 4)
        frames = [u32(dsc + 8 + 4 * k) - ROM_BASE for k in range(nf)]
        if frames == [frames[0] + 64 * per * k for k in range(nf)]:
            add(frames[0], 'levels/%02d/bg_b_frames' % L, 'tiles8n', 64 * per * nf)
    # the boss levels (17-20, 26-33) all use one set of checkpoints, edges,
    # flyby and camera paths (0x819AF4, named under level 17); the ROM also
    # holds 11 identical copies of that set that nothing points to
    set_lo = 0x819AF4
    parts = sorted((o, n, t) for o, (n, s, t) in assets.items() if n.startswith('levels/17/') and o >= set_lo
                   and t in ('aipath', 'checkpoints', 'edges', 'flyby', 'points'))
    sizes = {o: {'aipath': aipath.size, 'checkpoints': checkpoints.size, 'edges': edges.size, 'flyby': flyby.size,
                 'points': points.size}[t](data, o) for o, n, t in parts}
    set_hi = max(o + sizes[o] for o, n, t in parts)
    k = data.find(data[set_lo:set_hi])
    while k >= 0:
        if k != set_lo:
            for o, n, t in parts:
                add(k + o - set_lo, 'levels/boss_unused_copies/%06x/%s' % (k, n.split('/')[-1]), t, sizes[o])
        k = data.find(data[set_lo:set_hi], k + 1)
    # the 4 x 4-tile blocks the ground maps are made of (tools/blocks.py)
    grounds = [o for o, (n, s, t) in assets.items() if n.endswith('/ground') and t == 'grid']
    add(0x1136E0, 'levels/ground_blocks', 'blocks', blocks.size(data, grounds))
    # the horizon blocks (tools/blocks.py), from 0x1108A0 up to the ground blocks
    add(0x1108A0, 'levels/horizon_blocks', 'hblocks', 0x1136E0 - 0x1108A0)
    # --- tracks ---
    for t in range(NTRACKS):
        base = TRACKS + t * TRACK_SIZE
        tid = u32(base)
        if tid == 0:
            break
        for off, (fname, typ) in sorted(TRACK_FIELDS.items()):
            p = ptr(base + off)
            if p is None:
                continue
            size = {'palette': 0x200, 'sky': 0x100, 'pal16': 0x20, 'theme_pal': 0x20}.get(fname)
            if typ == 'icons':
                size = 8 * u32(base + 0x24)          # the record's icon count
            add(p, 'levels/tracks/%02x_%s' % (tid, fname), typ, size)
    # --- sprites ---
    for k in range(1, NSPRITES):
        e = SPRITES + 16 * k
        gp, pp = ptr(e), ptr(e + 4)
        if gp is not None:
            add(gp, 'graphics/sprites/%03d' % k, 'rsprite')
        if pp is not None:
            add(pp, 'graphics/sprites/%03d_palette' % k, 'pal', 0x20)
    # --- front end ---
    for off, bpp in FRONTEND_TILESETS:
        n = u16(off)
        add(off, 'graphics/frontend/tiles_%06x' % off, 'tiles%d' % bpp, 2 + n * 32 * (bpp // 4))
    for name, toff, bpp, maps, pal in FRONTEND_SCREENS:
        d = 'graphics/frontend/%s/' % name
        if toff is not None:
            add(toff, d + 'tiles', 'tiles%d' % bpp, 2 + u16(toff) * 32 * (bpp // 4))
        for k, m in enumerate(maps):
            add(m, d + 'tilemap' + ('_%d' % (k + 1) if k else ''), 'gfx', 4 + 2 * u16(m) * u16(m + 2))
        add(pal, d + 'palette', 'pal', 0x200)
    # per-scanline colour gradients (160 colours, one per line; HBlank)
    for off, name in ((0x63BBE0, 'title_gradient_1'), (0x63BD20, 'title_gradient_2'), (0x63BE60, 'title_gradient_3'),
                      (0x63BFA0, 'cranky/gradient'), (0x63C0E0, 'boss_win/gradient')):
        add(off, 'graphics/frontend/' + name, 'pal', 0x140)
    # item odds per mode (weaponInit, weaponbossInit) and boss shot speeds (tools/odds.py)
    import odds
    for off, name in odds.ODDS_TABLES:
        add(off, 'items/odds_' + name, 'odds', odds.ODDS_SIZE)
    add(0x85003C, 'items/boss_shot_speed', 'bossshot', odds.SHOT_SIZE)
    # note maps of the keyboard-split and drum-kit music instruments (tools/keymap.py)
    import keymap
    for k in range(41):
        rec = u32(0x85010C + 4 * k) - ROM_BASE
        if u32(rec) in (0x22, 0x23):
            add(u32(rec + 0x1C) - ROM_BASE, 'audio/keymaps/instrument_%02d' % k, 'keymap', keymap.SIZE)
    # the camera swing at the start of a race (tools/startcam.py)
    import startcam
    add(0x84E25C, 'camera/race_start', 'startcam', startcam.SIZE)
    # front-end animations stored as per-frame tables (tools/motion.py)
    import motion
    add(0x6535B0, 'frontend/title_logo_motion', 'motion', motion.size('title_logo_motion'))
    add(0x654D20, 'frontend/podium_motion', 'motion', motion.size('podium_motion'))
    # steering step tables (tools/steps.py)
    for off, name in ((0x84E0B4, 'turn_steps'), (0x84E150, 'bank_steps'), (0x84EF50, 'boss_player_steps')):
        add(off, 'handling/' + name, 'steps', 0x9C)
    # the nine characters: records, speed curves and palettes (tools/characters.py)
    import characters
    for k, rec in enumerate(characters.records(data)):
        d = 'characters/%d_%s/' % (k, characters.NAMES[k])
        add(rec, d + 'record', 'charinfo', 0x84)
        a, b, pa, pb = struct.unpack_from('<4I', data, rec + 0x74)
        add(a - ROM_BASE, d + 'accel_curve', 's32list', 0x84)
        add(b - ROM_BASE, d + 'drag_curve', 's32list', 0x84)
        add(pa - ROM_BASE, d + 'palette_a', 'pal', 0x20)
        add(pb - ROM_BASE, d + 'palette_b', 'pal', 0x20)
        # their idle animations on the character select screen (tools/charanim.py)
        import charanim
        for j, s in enumerate(charanim.sequences(data, 0x511B4 + 0x38 * k)):
            add(s, d + 'anim_%d' % j, 'charanim', charanim.size(data, s))
    # act_tideanim's palette frames (6 x 256 colours, table at 0x0884E334)
    for k in range(6):
        add(u32(0x84E334 + 4 * k) - ROM_BASE, 'levels/tide_palettes/%d' % k, 'pal', 0x200)
    for off in FRONTEND_UNREFERENCED_PALETTES:
        add(off, 'graphics/frontend/unreferenced_palettes/%06x' % off, 'pal', 0x200)
    # the music: every track of the 28 songs (tools/music.py)
    import music
    for k in range(u32(music.SONG_COUNT)):
        rec = u32(music.SONG_TABLE + 4 * k) - ROM_BASE
        ntracks, _, tlist = struct.unpack_from('<3I', data, rec)
        for t in range(ntracks):
            o = u32(tlist - ROM_BASE + 4 * t) - ROM_BASE
            add(o, 'audio/songs/song_%02d_track_%02d' % (k, t), 'track', music.track_size(data, o))
    # the menus' up/down arrows (2 frames), just before sprite 049: nothing in the sprite table points at it
    add(0x294DF0, 'graphics/frontend/menu_arrows', 'rsprite')
    # the boss levels' life meter (init_life_meter): 9 one-tile frames, also outside the sprite table
    add(0x639220, 'graphics/hud/life_meter', 'rsprite')
    # front-end fonts: Rare sprite containers with one frame per character
    # (ASCII 33..126 for the first two; the NAME screen's big letters, each
    # followed by its shadow, for the third)
    for off, name in ((0x6438A0, 'font_small'), (0x6453B0, 'font_medium'), (0x648360, 'font_name_entry')):
        add(off, 'graphics/fonts/' + name, 'rsprite')
    # their font records (gFontBig/Medium/Small): palette and glyph table (tools/glyphs.py)
    import glyphs
    for pal, tab, name in ((0x63FDA0, 0x63FE08, 'font_name_entry'), (0x63FD80, 0x63FEA4, 'font_medium'), (0x63FD60, 0x63FF40, 'font_small')):
        add(pal, 'graphics/fonts/%s_palette' % name, 'pal', 0x20)
        add(tab, 'graphics/fonts/%s_glyphs' % name, 'glyphs', glyphs.SIZE)
    # the intro movies (tools/movie.py)
    for off, name in movie.MOVIES:
        add(off, 'movies/' + name, 'movie', movie.parse(data[off:])[3])
    # sprite animation scripts (tools/anim.py), up to the level headers
    add(0x71446B, 'graphics/sprites/anims', 'anim', LEVELS - 0x71446B)
    # front-end text: six language tables and the strings (tools/fetext.py)
    add(0x63FFDC, 'text/frontend', 'text', 0x64378A - 0x63FFDC)
    for off, name, typ, size in DEBUG_MENU:
        if typ in ('tiles4', 'tiles8'):
            size = 2 + u16(off) * (32 if typ == 'tiles4' else 64)
        add(off, 'graphics/debug_menu/' + name, typ, size)

    # --- audio samples, from the instrument definitions of the sound bank:
    #     {type, rate, base note, start*, length, end* (inclusive), ...} ---
    W = struct.unpack_from('<%dI' % (len(data) // 4), data)
    ranges = {}
    for i in range(3, len(W) - 3):
        s, e = W[i], W[i + 2]
        if (ROM_BASE <= s < ROM_BASE + len(data) and ROM_BASE <= e < ROM_BASE + len(data) and
                0 < e - s < 0x40000 and W[i - 2] in SAMPLE_RATES and W[i - 1] < 128 and W[i - 3] < 8):
            ranges.setdefault(s - ROM_BASE, (e + 1 - ROM_BASE, W[i - 2]))
    for k, s in enumerate(sorted(ranges)):
        e, rate = ranges[s]
        add(s, 'audio/samples/%03d_%dhz' % (k, rate), 'sample', e - s)

    # --- Rare sprite containers have an exact size; drop assets inside them ---
    import rare_sprite
    for off in sorted(assets):
        if off in assets and assets[off][2] == 'rsprite':
            try:
                size = rare_sprite.parse(data[off:off + 0x100000])[2]
            except ValueError:
                assets[off][2] = 'gfx'
                continue
            assets[off][1] = size
            for o in [a for a in assets if off < a < off + size]:
                print('note: %s (0x%06X) lies inside sprite container %s; dropped' % (
                    assets[o][0], o, assets[off][0]), file=sys.stderr)
                del assets[o]
            # more containers often follow directly (sets the sprite table does
            # not reference); take them while they decode and re-encode exactly
            e, k = off + size, 2
            while e not in assets and e < len(data) - 4:
                nxt = min([a for a in assets if a > e] + [len(data)])
                try:
                    meta, frames, csize = rare_sprite.parse(data[e:min(nxt, e + 0x100000)])
                except (ValueError, struct.error, IndexError):
                    break
                if e + csize > nxt or rare_sprite.build(meta, frames) != data[e:e + csize]:
                    break
                assets[e] = ['%s_%d' % (assets[off][0], k), csize, 'rsprite']
                e += csize
                k += 1

    # --- resolve sizes: an asset ends at the next asset start or data label ---
    bounds = sorted(set(assets) | set(g.dlabel) | {g.code_end, len(data)} |
                    {s for s in range(0x100000, len(data), 0x100000)})
    out = []
    for off in sorted(assets):
        name, size, typ = assets[off]
        k = bisect.bisect_right(bounds, off)
        nxt = bounds[k] if k < len(bounds) else len(data)
        # never run into the next asset
        nxt_asset = min([a for a in assets if a > off] + [len(data)])
        if size is None:
            size = nxt - off
        if typ != 'rsprite':
            size = min(size, nxt_asset - off)
        if typ == 'objects':
            # {x, y, z, info*} records with a class byte behind info
            n = 0
            while off + 16 * (n + 1) <= nxt_asset:
                x, y, z, p = struct.unpack_from('<4I', data, off + 16 * n)
                if not (ROM_BASE <= p < ROM_BASE + len(data)) or not (1 <= data[p - ROM_BASE] <= 0x39):
                    break
                n += 1
            size = 16 * n
            if data[off + size:off + size + 16] == bytes(16):
                size += 16          # include the all-zero terminator record
        if off < g.code_end or size <= 0:
            continue
        # binary assets must not contain pointers (they would be frozen)
        has_ptr = any(o in g.dptr for o in range(off - off % 4, off + size, 4) if o >= off)
        if typ == 'bin' and has_ptr:
            typ = 'sdata'
        # palettes/tiles with bit patterns we cannot represent go to bin
        if typ == 'pal' and (size % 2 or any(struct.unpack_from('<H', data, off + 2 * i)[0] & 0x8000
                                             for i in range(size // 2))):
            typ = 'bin'
        if typ in ('tiles4', 'tiles8') and (size - 2) % (32 if typ == 'tiles4' else 64):
            typ = 'bin'
        out.append((off, size, typ, name))
    return out


def write(out):
    # names must be unique: append the offset to duplicates (shared data)
    seen = {}
    lines = ['# Asset manifest: <rom offset> <size> <type> <name>', '# generated by tools/find_assets.py', '']
    for off, size, typ, name in out:
        if name in seen:
            name = '%s_%06x' % (name, off)
        seen[name] = off
        note = ''
        if typ == 'table':
            u = TABLE_USERS.get(name.rsplit('_', 1)[0] if name not in TABLE_USERS else name)
            note = '   # used by: %s' % (', '.join(u) if u else 'nothing found')
        lines.append('0x%06X 0x%06X %-8s %s%s' % (off, size, typ, name, note))
    print('\n'.join(lines))
    tot = sum(s for o, s, t, n in out)
    by = {}
    for o, s, t, n in out:
        by[t] = by.get(t, 0) + s
    print('%d assets, %d bytes: %s' % (len(out), tot, ', '.join('%s %d' % kv for kv in sorted(by.items()))),
          file=sys.stderr)


if __name__ == '__main__':
    main()
