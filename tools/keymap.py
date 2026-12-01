#!/usr/bin/env python3
"""
Note maps of the music instruments that are keyboard splits (record type
0x23) or the drum kit (0x22): 256 bytes at the record's +0x1C, note number
-> index into the record's sample list at +0x20 (0xFF = no sound). All
eight splits share one list of 27 one-sample records (gSplitSamples); the
drum kit has its own list of 35 (gDrumSamples). Songs only play notes
0-127; the rest of each map is never read.

Text form (assets/audio/keymaps/instrument_NN.txt): one line per run of
notes with the same entry, "first last index" ('-' = no sound); the runs
must cover notes 0-255 in order.
"""

SIZE = 256
NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def note_name(n):
    return '%s%d' % (NOTES[n % 12], n // 12 - 1) if n < 128 else ''


def to_text(rom, off, name, what):
    m = rom[off:off + SIZE]
    runs = []
    for n, v in enumerate(m):
        if runs and runs[-1][2] == v:
            runs[-1][1] = n
        else:
            runs.append([n, n, v])
    out = ['# %s: note map of %s (tools/keymap.py)' % (name, what),
           '# first last index: notes first..last play sample record `index` of the list (- = no sound)', '']
    for a, b, v in runs:
        if a >= 128:
            label = 'never played'
        elif b >= 128:
            label = '%s..G9 (and the unplayed notes above)' % note_name(a)
        else:
            label = note_name(a) + ('..' + note_name(b) if b != a else '')
        out.append('%3d %3d %3s   # %s' % (a, b, '-' if v == 0xFF else v, label))
    return '\n'.join(out) + '\n'


def from_text(text, path='keymap'):
    out = bytearray()
    for ln, line in enumerate(text.split('\n'), 1):
        p = line.split('#')[0].split()
        if not p:
            continue
        if len(p) != 3:
            raise SystemExit('%s:%d: expected "first last index"' % (path, ln))
        try:
            a, b = int(p[0]), int(p[1])
            v = 0xFF if p[2] == '-' else int(p[2])
        except ValueError:
            raise SystemExit('%s:%d: not a number' % (path, ln))
        if a != len(out) or b < a or b >= SIZE or not 0 <= v <= 0xFF:
            raise SystemExit('%s:%d: runs must follow each other from note 0 to 255 (next is %d)' % (path, ln, len(out)))
        out += bytes([v]) * (b - a + 1)
    if len(out) != SIZE:
        raise SystemExit('%s: the runs end at note %d, not 255' % (path, len(out) - 1))
    return bytes(out)
