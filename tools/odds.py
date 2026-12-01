#!/usr/bin/env python3
"""
Item odds (weaponInit, weaponbossInit) and the boss shot speeds.

Item odds: 9 rows (item type 0..8) x 8 columns (the racer's item level, its
race position: 0 = leader) of s32 weights. weaponAllocate (weaponbossAllocate
in boss levels) rolls a 16-bit random number and walks down the column of
the racer's position, adding weight * 65536 / 100 until the sum passes the
roll, so the weights of a column are percentages and should add up to 100
(a column that falls short can give no item, which both versions assert
against: "weapon != 0"). Columns past the number of racers are 0.

Text form (assets/items/odds_*.txt): one line per item type, "name w1 .. w8"
(name for reading only; the line order is the type); a '# total' line shows
each column's sum.

Boss shot speeds (weaponboss_fire): 8 rows x 3 s32, row = the firing
character's +0x70 field (0-7), column = difficulty (gGameSetup+0x14); the
shot's speed is twice the value. Text form: "row v0 v1 v2".
"""
import struct

ITEMS = ['none', 'zinger', 'zinger_x3', 'pink_buzz', 'pink_buzz_x3', 'tnt_barrel', 'rambi', 'wrench_barrel', 'blue_buzz']
ITEM_NOTES = {'none': 'never given', 'rambi': 'invincibility', 'wrench_barrel': 'lightning',
              'zinger_x3': 'three Zingers', 'pink_buzz_x3': 'three Pink Buzzes'}
# item odds tables: offset, name (weaponInit prints which one is in use)
ODDS_TABLES = [(0x84F05C, 'single_cup'), (0x84F17C, 'multi_cup'), (0x84F29C, 'versus_2p'), (0x84F3BC, 'versus_3p'),
               (0x84F4DC, 'versus_4p'), (0x84F5FC, 'cranky_challenge'), (0x84F71C, 'battle_2p'), (0x84F83C, 'battle_3p'),
               (0x84F95C, 'battle_4p'), (0x84FA7C, 'boss_klap_trap_dixie'), (0x84FB9C, 'boss_kritter_diddy'),
               (0x84FCBC, 'boss_klump_funky'), (0x84FDDC, 'boss_k_rool_dk')]
ODDS_WHAT = {'single_cup': 'single-player cups', 'multi_cup': 'multiplayer cups', 'versus_2p': '2-player versus',
             'versus_3p': '3-player versus', 'versus_4p': '4-player versus', 'cranky_challenge': 'Cranky Challenge',
             'battle_2p': '2-player battle', 'battle_3p': '3-player battle', 'battle_4p': '4-player battle',
             'boss_klap_trap_dixie': 'boss races against Klap Trap or Dixie', 'boss_kritter_diddy': 'boss races against Kritter or Diddy',
             'boss_klump_funky': 'boss races against Klump or Funky', 'boss_k_rool_dk': 'boss races against K. Rool or Donkey Kong'}
ROWS, COLS = 9, 8
ODDS_SIZE = 4 * ROWS * COLS
SHOT_ROWS, SHOT_COLS = 8, 3
SHOT_SIZE = 4 * SHOT_ROWS * SHOT_COLS


def odds_to_text(rom, off, name, what):
    v = struct.unpack_from('<%di' % (ROWS * COLS), rom, off)
    out = ['# %s: item odds, %s (tools/odds.py)' % (name, what),
           '# weights in percent by race position (1st .. 8th); each column should add up to 100',
           '# rows in item-type order (0..8); the name is only a label', '',
           '#%-14s' % ' item' + ''.join('%6s' % ('%d.' % (c + 1)) for c in range(COLS))]
    for r in range(ROWS):
        note = ITEM_NOTES.get(ITEMS[r])
        out.append('%-15s' % ITEMS[r] + ''.join('%6d' % v[r * COLS + c] for c in range(COLS)) + ('   # ' + note if note else ''))
    out.append('# %-13s' % 'total' + ''.join('%6d' % sum(v[r * COLS + c] for r in range(ROWS)) for c in range(COLS)))
    return '\n'.join(out) + '\n'


def _numbers(text, path, width, count):
    rows = []
    for ln, line in enumerate(text.split('\n'), 1):
        p = line.split('#')[0].split()
        if not p:
            continue
        if len(p) != width + 1:
            raise SystemExit('%s:%d: expected a label and %d numbers' % (path, ln, width))
        try:
            rows.append([int(x) for x in p[1:]])
        except ValueError:
            raise SystemExit('%s:%d: not a number' % (path, ln))
    if len(rows) != count:
        raise SystemExit('%s: expected %d lines, found %d' % (path, count, len(rows)))
    return [x for row in rows for x in row]


def odds_from_text(text, path='odds'):
    v = _numbers(text, path, COLS, ROWS)
    return struct.pack('<%di' % len(v), *v)


def shot_to_text(rom, off, name):
    v = struct.unpack_from('<%di' % (SHOT_ROWS * SHOT_COLS), rom, off)
    out = ['# %s: boss shot speed (weaponboss_fire; tools/odds.py)' % name,
           '# row = the firing character\'s +0x70 field (dixie and cranky 0, klap_trap 1, klump 2,',
           '# kritter 3, k_rool 4, donkey_kong 5, funky 6, diddy 7); columns = difficulty 0, 1, 2',
           '# (gGameSetup+0x14); the shot moves at twice the value', '']
    for r in range(SHOT_ROWS):
        out.append('%d ' % r + ''.join('%6d' % v[r * SHOT_COLS + c] for c in range(SHOT_COLS)))
    return '\n'.join(out) + '\n'


def shot_from_text(text, path='boss_shot_speed'):
    v = _numbers(text, path, SHOT_COLS, SHOT_ROWS)
    return struct.pack('<%di' % len(v), *v)
