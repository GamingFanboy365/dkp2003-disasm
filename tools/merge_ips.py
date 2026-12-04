#!/usr/bin/env python3
"""
Merge IPS patches for the same ROM into one, refusing overlaps.

Usage: merge_ips.py out.ips in1.ips in2.ips ... [--rom baserom.gba patched.gba]

Every input must change different bytes (two patches writing the same byte
is an error, even with the same value, so that a clash never goes
unnoticed). With --rom, the merged patch is also applied to the ROM.
"""
import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_patch import ips


def records(path):
    p = open(path, 'rb').read()
    if p[:5] != b'PATCH':
        raise SystemExit('%s: not an IPS file' % path)
    i, out = 5, []
    while p[i:i + 3] != b'EOF':
        off = int.from_bytes(p[i:i + 3], 'big')
        n = int.from_bytes(p[i + 3:i + 5], 'big')
        i += 5
        if n == 0:                                    # RLE record
            n = int.from_bytes(p[i:i + 2], 'big')
            out.append((off, p[i + 2:i + 3] * n))
            i += 3
        else:
            out.append((off, p[i:i + n]))
            i += n
    return out


def main():
    args = sys.argv[1:]
    rom_args = None
    if '--rom' in args:
        k = args.index('--rom')
        rom_args, args = args[k + 1:k + 3], args[:k]
    out, inputs = args[0], args[1:]
    owner, merged = {}, []
    for path in inputs:
        for off, data in records(path):
            for a in range(off, off + len(data)):
                if a in owner:
                    raise SystemExit('%s and %s both change ROM 0x%06X' % (owner[a], path, a))
                owner[a] = path
            merged.append((off, data))
    merged.sort()
    open(out, 'wb').write(ips(merged))
    print('%s: %d bytes in %d records from %d patches' % (out, len(owner), len(merged), len(inputs)))
    if rom_args:
        rom = bytearray(open(rom_args[0], 'rb').read())
        for off, data in merged:
            if off + len(data) > len(rom):          # a patch may append to the ROM
                rom += bytes(off + len(data) - len(rom))
            rom[off:off + len(data)] = data
        open(rom_args[1], 'wb').write(rom)
        print('%s: SHA1 %s' % (rom_args[1], hashlib.sha1(rom).hexdigest()))


if __name__ == '__main__':
    main()
