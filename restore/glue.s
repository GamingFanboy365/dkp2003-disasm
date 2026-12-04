@ Fuller restore: entry points reached from the options list's jump table
@ (fe_options_process, 0x0801C3B4). They run inside that function's frame,
@ after the fade-out, and leave through its normal exit at 0x0801C272.
	.syntax unified
	.cpu arm7tdmi
	.thumb
	.text

	.global enter_sound
	.thumb_func
enter_sound:
	movs r0, #2			@ MODE_SOUND
	b 1f
	.global enter_clear
	.thumb_func
enter_clear:
	movs r0, #3			@ MODE_CLEAR
1:	bl enter_mode
	ldr r0, 2f
	bx r0
	.balign 4
2:	.4byte 0x0801C273
