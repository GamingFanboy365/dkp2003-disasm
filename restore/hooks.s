@ Fuller restore: hooks from the game's code into the new code (options.c,
@ glue.s). Built by tools/build_restore.py, which defines the addresses of
@ the new code's symbols (ADDR_*) before this file. (.org values are ROM
@ offsets, in ascending order.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ Boot: eeprom_load -> boot_hook (eeprom_load, then the saved volumes).
	.org 0x278
	bl . + (0x08018BB4 - 0x08000278)

@ The debug menu's "bl game_init" (Level's START, Flyby, Edit Flyby): first
@ the course for the chosen level (debug.c), through a stub below.
	.org 0x2986
	bl . + (0x08002DCC - 0x08002986)

@ More near stubs, in particles_collect (252 bytes at 0x08002D7C that
@ nothing calls), for the Time Trial clock (timer.c).
	.org 0x2D7C
stub_timer_init:			@ 0x08002D7C: replaces bl obj_new (r0 = class) in init_race_monitor
	push {r0, lr}
	ldr r3, 1f
	bl . + (0x08036B68 - 0x08002D80)	@ _call_via_r3: timer_init()
	pop {r0, r3}
	mov lr, r3
	ldr r3, 2f
	bx r3				@ obj_new(class), returning to init_race_monitor
	.balign 4, 0
1:	.4byte ADDR_timer_init + 1
2:	.4byte 0x08001F59

	.org 0x2D98
stub_timer_frame:			@ 0x08002D98: replaces ldr r2, =gGameSetup; adds r4, r2, #0 in act_race_monitor (r5 = the monitor)
	push {lr}
	adds r0, r5, #0
	ldr r3, 1f
	bl . + (0x08036B68 - 0x08002D9E)	@ _call_via_r3: timer_frame(monitor)
	pop {r3}
	mov lr, r3
	ldr r2, 2f
	adds r4, r2, #0
	bx lr
	.balign 4, 0
1:	.4byte ADDR_timer_frame + 1
2:	.4byte 0x0202D74C

	.org 0x2DB4
stub_glyph:				@ 0x08002DB4: replaces bl fe_spr_draw_frame in fe_spr_draw; keeps r0-r3 and the stack
	push {r0}
	ldr r0, 1f
	mov ip, r0
	pop {r0}
	bx ip				@ draw_glyph_frame(...), returning to fe_spr_draw
	.balign 4, 0
1:	.4byte ADDR_draw_glyph_frame + 1

	.org 0x2DC4
stub_podium:				@ 0x08002DC4: replaces bl fe_cups_trophy_init in mcp_process (state 0xD6)
	ldr r3, 1f
	bx r3				@ cup_won_next(), returning to mcp_process
1:	.4byte ADDR_cup_won_next + 1

	.org 0x2DCC
stub_debug_start:			@ 0x08002DCC: replaces bl game_init in debug_menu_process
	ldr r3, 1f
	bx r3				@ debug_start(), which ends with game_init and returns to the menu
1:	.4byte ADDR_debug_start + 1
	.org 0x2E78			@ the end of particles_collect

@ ghost_start tests gModeFlags bit 10 and returns if it is set. The two
@ instructions that load the flags and the mask now also set the bit when
@ the Ghost setting is off.
	.org 0x42FA
	bl . + (0x08018BBC - 0x080042FA)

@ Time Trial clock: init_race_monitor's first obj_new and the start of
@ act_race_monitor go through the stubs above.
	.org 0x11ABE
	bl . + (0x08002D7C - 0x08011ABE)
	.org 0x11C30
	bl . + (0x08002D98 - 0x08011C30)

@ ç and ñ (glyphs.c): fe_spr_draw draws each glyph through the stub above.
	.org 0x189AA
	bl . + (0x08002DB4 - 0x080189AA)

@ fe_get_text(id, line) -> get_text: the same, plus the new text ids.
@ (r2 and r3 are free at a function's entry.)
	.org 0x189E4
	ldr r3, 1f
	bx r3
1:	.4byte ADDR_get_text + 1

@ fe_text_draw (text drawn glyph by glyph each frame) skipped a code whose
@ frame is 0xFF. It now skips every frame above 0xEF, so the two new frame
@ numbers (0xF0 ç, 0xF1 ñ) stay "no glyph" there: cmp r3, #0xFF; beq ->
@ cmp r3, #0xEF; bhi.
	.org 0x18B64
	cmp r3, #0xEF
	bhi . + (0x08018B7E - 0x08018B66)

@ Near stubs, in fe_text_draw_font (136 bytes at 0x08018BB4 that nothing
@ calls). The settings are 4 bytes at 0x0202DC68: magic 0xA5, music,
@ effects, flags (bit 0 ghost off, bit 1 weapons off).
	.org 0x18BB4
stub_boot:				@ 0x08018BB4
	ldr r3, 1f
	bx r3
1:	.4byte ADDR_boot_hook + 1

	.org 0x18BBC
stub_ghost:				@ 0x08018BBC: in: r0 = &gModeFlags; out: r4 = flags, r0 = 0x400
	ldr r4, [r0]
	movs r0, #0x80
	lsls r0, r0, #3
	ldr r1, 2f
	ldrb r2, [r1]
	cmp r2, #0xA5
	bne 1f
	ldrb r2, [r1, #3]
	lsrs r2, r2, #1			@ bit 0 -> carry
	bcc 1f
	orrs r4, r0
1:	bx lr
	.balign 4, 0
2:	.4byte 0x0202DC68

	.org 0x18BD8
stub_weapons:				@ 0x08018BD8: replaces ldr r3, =gGameSetup; movs r2, #0
	ldr r3, 3f
	movs r2, #0
	ldrsh r1, [r3, r2]		@ mode
	cmp r1, #4
	blt 1f
	ldr r1, 4f
	ldrb r2, [r1]
	cmp r2, #0xA5
	bne 0f
	ldrb r2, [r1, #3]
	lsrs r2, r2, #2			@ bit 1 -> carry
	bcc 0f
	sub sp, #4			@ weapons off: weaponAllocate returns 0 through its own exit
	movs r4, #0
	ldr r3, 5f
	bx r3
0:	movs r2, #0
1:	bx lr
	.balign 4, 0
3:	.4byte 0x0202D74C
4:	.4byte 0x0202DC68
5:	.4byte 0x0802C109
	.org 0x18C3C			@ the end of fe_text_draw_font (an error here: the stubs no longer fit)

@ The options screen's mode table: the three places that load its address
@ (fe_options_init twice, fe_options_process once, at 0x1C468 below).
	.org 0x1C038
	.4byte ADDR_mode_table
	.org 0x1C134
	.4byte ADDR_mode_table

@ fe_options_process drew a build stamp ("22") here every frame, with 26
@ bytes of code from 0x0801C170. Now: r5 = 0 (as that code left it), then
@ frame_hook() through the game's _call_via_r3.
	.org 0x1C170
	movs r5, #0
	ldr r3, 1f
	bl . + (0x08036B68 - 0x0801C174)
	b . + (0x0801C18A - 0x0801C178)
	.balign 4, 0
1:	.4byte ADDR_frame_hook + 1
	mov r8, r8
	mov r8, r8
	mov r8, r8
	mov r8, r8
	mov r8, r8

@ The options list's jump table (item -> code, after the fade-out): Sound
@ and Clear Scores open the new sub-screens; Multiplayer Weapons and Ghost
@ are toggled in frame_hook and never get here, so their old test
@ destinations (the YOU WIN screen and the credits) are replaced by the
@ plain exit.
	.org 0x1C3B8
	.4byte ADDR_enter_sound
	.org 0x1C3C0
	.4byte 0x0801C440
	.4byte 0x0801C440
	.4byte ADDR_enter_clear

	.org 0x1C468
	.4byte ADDR_mode_table

@ The cup podium (podium.c): when the FINISHED banner ends, mcp_process
@ (state 0xD6) calls fe_cups_trophy_init; now the stub in particles_collect.
	.org 0x1E82E
	bl . + (0x08002DC4 - 0x0801E82E)

@ weaponAllocate: with Multiplayer Weapons off, a barrel gives nothing in
@ the multiplayer modes (gGameSetup mode 4 multi cup, 5 versus, 6 battle).
	.org 0x2C0E8
	bl . + (0x08018BD8 - 0x0802C0E8)

@ The debug menu's level names 16-19 ("20 - Newtest" ... "23 - Newtest"):
@ the entries reach the boss levels 17-20, so they get the bosses' names.
	.org 0x84CFB4
	.4byte ADDR_debug_boss_names
	.4byte ADDR_debug_boss_names + 24
	.4byte ADDR_debug_boss_names + 48
	.4byte ADDR_debug_boss_names + 72
