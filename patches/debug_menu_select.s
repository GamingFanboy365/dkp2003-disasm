@ Restore: reach the hidden debug menu without replacing anything.
@ Build: tools/make_patch.py baserom.gba patches/debug_menu_select.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ The game still contains a complete debug menu that nothing calls
@ (docs/debug_menu.md). With this patch, holding SELECT while the game
@ boots (keep it held through the logos) opens the debug menu instead of the
@ language screen or title. Without SELECT nothing changes.
@
@ When the logo movie ends, mcp_process (state 0x32, at 0x0801E6D4) already
@ has a hidden key check: holding L forces the language screen. Its first
@ two instructions (ldr r0, =gLocalPlayerIndex; ldr r1, [r0]) are replaced
@ by a call to a stub in AGBAssert (72 bytes at 0x08032598 that nothing
@ calls). The stub reads the key register: SELECT is bit 2, 0 while held.
@ Held: it leaves things as a normal boot would have them at the title
@ (language English if none is saved yet, flow state 0x64), so the menu's
@ "New Frontend" item leads into the normal game, and tail-calls
@ debug_menu_init so that it returns through mcp_process_return. Not held:
@ it does the two replaced instructions and returns.
	.org 0x1E6D4
	bl . + (0x08032598 - 0x0801E6D4)

	.org 0x32598
	ldr r1, 2f			@ REG_KEYINPUT
	ldrh r1, [r1]
	lsls r1, r1, #29		@ SELECT -> sign bit
	bmi 1f				@ set = not held
	ldr r0, 7f			@ gGameSetup
	movs r1, #0x18
	ldrsh r1, [r0, r1]		@ language
	cmp r1, #0
	bge 0f
	movs r1, #0			@ none saved yet: English
	strh r1, [r0, #0x18]
0:	ldr r0, 3f			@ gMcpState = 0x64 (title)
	movs r1, #0x64
	str r1, [r0]
	ldr r0, 4f			@ return through mcp_process_return
	mov lr, r0
	ldr r1, 5f			@ debug_menu_init
	bx r1
1:	ldr r0, 6f			@ the replaced instructions
	ldr r1, [r0]
	bx lr
	.balign 4, 0
2:	.4byte 0x04000130
3:	.4byte 0x0202DEC8
4:	.4byte 0x0801E605
5:	.4byte 0x0800271D
6:	.4byte 0x0202DE58
7:	.4byte 0x0202D74C
