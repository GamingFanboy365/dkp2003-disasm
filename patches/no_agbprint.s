@ Hardware fix: disable the AGBPrint debug-print library.
@ Build: tools/make_patch.py baserom.gba patches/no_agbprint.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ The game prints debug messages through Nintendo's AGBPrint library all the
@ time. The library writes its buffer into cartridge space at 0x09FExxxx and,
@ when a message is waiting, calls a routine at 0x09FE209D that only exists
@ on the development hardware. Emulators handle that; on a flash cart the
@ GBA jumps into whatever the cart's memory holds there and crashes.
@ Fix: every entry point returns at once (bx lr), as in the patched 2001
@ build. No entry point has pushed anything yet at its first instruction.
	.org 0x3222C	@ AGBPrintInit
	bx lr
	.org 0x323A0	@ AGBPutc
	bx lr
	.org 0x32400	@ AGBPrint
	bx lr
	.org 0x3245C	@ AGBPrintf
	bx lr
	.org 0x32578	@ AGBPrintFlush1Block
	bx lr
	.org 0x32588	@ AGBPrintFlush
	bx lr
