@ Restore: the unused cup podium's background (fe_cups_win_init).
@ Build: tools/make_patch.py baserom.gba patches/podium_tiles.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ A tile set is stored as a 16-bit tile count followed by the tiles, and a
@ screen's code holds the address of the tiles and steps back 2 bytes for
@ the count (fe_cranky_init: subs r5, #2). The podium's tile set is at
@ 0x0809950A (count 677), so its tiles start at 0x0809950C. But
@ fe_cups_win_init holds 0x0809950E and steps back 4: it finds the count,
@ and copies the tiles from 2 bytes too far along. Every 8 x 8 tile comes
@ out shifted by 4 pixels, which garbles the whole scene: banner, jungle and
@ podium. Fix: the right address, and step back 2.
	.org 0x1A92E
	subs r4, #2
	.org 0x1AA64
	.4byte 0x0809950C
