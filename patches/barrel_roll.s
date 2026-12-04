@ 2001-style races: the barrel roll is a quick sideways dodge.
@ Build: tools/make_patch.py baserom.gba patches/barrel_roll.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ The barrel roll (plane_roll, stunt state 1 in racer+0x54; hold L and press
@ LEFT or RIGHT) turns the plane once around its length and slides it about
@ 32 units to the side. In this build the roll speeds up to the half-way
@ point and slows down again, about 42 frames in all, and the plane keeps
@ steering while it rolls: with the direction still held it also turns.
@
@ The 2001 build's roll (measured in mGBA) turns at one steady speed for 32
@ frames, slides about the same distance, and the plane's heading does not
@ change until the roll is over. This patch gives the 2003 roll that shape.
@ The button is still L with LEFT or RIGHT: the 2001 build wants L or R
@ pressed twice quickly with the direction held.
@ The values are this project's tuning, not data from either build.

@ The stubs, in race_shutdown (120 bytes at 0x08000A9C that nothing calls;
@ overhead_camera.s uses the first 40). planeControl calls plane_turn and
@ plane_bank through them: during a barrel roll neither runs, so the stick
@ does not turn or bank the plane until the roll is over. The invisible
@ walls' push (racer+0x14, a change of heading that plane_turn adds) is
@ still added, or a rolling plane could fly on through a wall.
	.org 0xAC4
stub_turn:				@ in: r0 = plane, r1 = racer, r2 = input
	ldr r3, [r1, #0x54]
	cmp r3, #1
	beq 8f
	ldr r3, 1f
	bx r3
8:	ldr r3, [r1, #0x14]		@ the walls' push
	adds r0, #0xa0
	ldrh r2, [r0, #0xe]		@ the heading, plane+0xAE
	adds r2, r2, r3
	strh r2, [r0, #0xe]
	bx lr
stub_bank:
	ldr r3, [r1, #0x54]
	cmp r3, #1
	beq 9f
	ldr r3, 2f
	bx r3
9:	bx lr
	.balign 4, 0
1:	.4byte 0x08005CE0 + 1		@ plane_turn
2:	.4byte 0x08005E3C + 1		@ plane_bank
	.org 0xAF0

@ The end of the roll gives the plane a wobble from the square of the roll
@ speed (racer+0x5C), which used to be nearly 0 by then. It is now 2048, so
@ the wobble is scaled down to about what it was: >> 13 where it was >> 5.
	.org 0x6960
	asrs r0, r7, #13
	.org 0x6992
	asrs r2, r1, #13

@ The start of the roll: racer+0x5C (the roll speed) was 0 and racer+0x58
@ (its change every game step) was -x/2, 128 for a full push. Now the speed
@ is -8x (2048, so 4096 of the 65536 in a full turn every game step: 16
@ steps, 32 frames) and it does not change. The sideways speed, 1/8 of the
@ roll speed, is steady too.
	.org 0x69AE
	movs r1, #1
	str r1, [r4, #0x54]
	ldr r2, [r0, #4]		@ the stick's x
	rsbs r1, r2, #0
	lsls r2, r1, #3
	str r2, [r4, #0x5c]
	movs r2, #0
	str r2, [r4, #0x58]
	.org 0x69BE

@ planeControl, when a stunt is running:
	.org 0x8AAE
	bl . + (0x08000AC4 - 0x08008AAE)	@ stub_turn
	.org 0x8AB8
	bl . + (0x08000ADA - 0x08008AB8)	@ stub_bank

@ Boss races have their own copy of the plane's code (player_boss_roll and
@ act_player_boss; the same fields are at racer+0xC8 to +0xD8). The same
@ two changes: the wobble's scale, and the start of the roll. The plane
@ follows the boss around its course there, so its steering is left alone.
	.org 0x2430A
	asrs r5, r6, #13
	.org 0x24340
	asrs r2, r6, #13
	.org 0x25700			@ r0 = &racer+0xC8, r2 = 1, r3 = &racer+0xD0, r5 = input
	str r2, [r0]
	ldr r1, [r5, #4]
	rsbs r0, r1, #0
	lsls r4, r0, #3
	str r4, [r3]
	movs r4, #0
	mov r2, fp
	adds r2, #0xcc
	str r4, [r2]
	ldr r1, [sp, #32]		@ unchanged: it keeps this file's last piece a multiple of 4 bytes
	.org 0x25714
