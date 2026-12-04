@ 2001-style races: a plane that hits the edge of the course is flown back
@ onto it.
@ Build: tools/make_patch.py baserom.gba patches/auto_return.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ The invisible walls (player_track_edges) push a plane that is past one
@ by turning it: the push, racer+0x14, is a change of heading that
@ plane_turn adds every frame. The heading the wall turns the plane
@ towards is along the wall and a little way in (ram_atan2 of the wall's
@ direction plus half its inward normal), and the deeper the plane is, the
@ harder it turns: (-depth * difference) >> 15, the depth limited to
@ 32767 (128 units). Just past a wall the turn is gentle, so a player who
@ holds the stick outwards slides along the wall.
@
@ In the 2001 build a plane that runs into the edge of the course is turned
@ back towards the course by the game, whatever the player holds. This
@ patch does the same: past a wall, the heading the plane is turned towards
@ is the CPU racers' path (the node after the path node nearest the
@ plane), and the turn is at least a quarter of the difference each frame,
@ so the stick cannot hold the plane out. Once the plane is back inside the
@ wall the push stops and the player steers again. If the path's next node
@ is not on the inside of the wall (on a course that bends back on itself
@ the nearest node can be on the far side of a wall), or is more than a
@ quarter turn from the wall's own heading (the plane would go on into the
@ wall while it turned that far), the wall's own heading is used, with the
@ same strength. Boss races and battles have no
@ path, and there the walls work as before.
@ The values are this project's tuning, not data from either build.

	.set NODES, 0x020234A0		@ gAiPathNodes; +4 gAiPathLinks; +0xA the count
	.set SETUP, 0x0202D74C		@ gGameSetup; +0 the mode: 3 boss, 6 battle
	.set ATAN2, 0x030001E8		@ ram_atan2 (ARM, in IWRAM)
	.set DEPTH, -8192		@ the least depth: a quarter of the turn a frame

@ Both of the wall's push blocks (the first list's at 0x08005A1C, the second
@ list's at 0x08005808) call ram_atan2 through a pointer in the literal
@ pool, with r0, r1 = the wall's aim (x, z). Point them at return_aim.
	.org 0x59E8
	.4byte return_aim + 0x08000000 + 1
	.org 0x5BC8
	.4byte return_aim + 0x08000000 + 1

@ Appended past the end of the ROM, well past the fuller restore's code.
	.org 0xBE0000
return_aim:				@ in: r0, r1 = the wall's aim, r4, r5 = its inward
					@ normal (256 = 1), r6 = the depth (<= 0),
					@ sb, fp = the plane's x, z (8.8)
					@ out: r0 = the heading to turn to, r6 = the depth
	push {r4, r5, r6, r7, lr}
	sub sp, #8
	str r0, [sp]
	str r1, [sp, #4]
	ldr r3, =SETUP			@ boss races and battles load no path
	movs r2, #0			@ (aiPlayerInit), and the pointer is left
	ldrsh r2, [r3, r2]		@ from an earlier race
	cmp r2, #3
	beq 8f
	cmp r2, #6
	beq 8f
	ldr r3, =NODES
	ldr r7, [r3]
	cmp r7, #0
	beq 8f
	movs r2, #0xa
	ldrsh r2, [r3, r2]
	cmp r2, #0
	ble 8f
	mov r0, sb
	asrs r0, r0, #8			@ the plane's x
	mov r1, fp
	asrs r1, r1, #8			@ the plane's z
	ldr r3, =0x7fffffff
	mov ip, r3
	movs r3, #0
1:	movs r6, #0			@ the nearest node
	ldrsh r4, [r7, r6]
	movs r6, #4
	ldrsh r5, [r7, r6]
	subs r4, r4, r0
	asrs r6, r4, #2
	asrs r4, r4, #2
	muls r6, r4, r6			@ (distinct registers: same-register
	subs r5, r5, r1			@  muls is unpredictable on ARMv4)
	asrs r4, r5, #2
	asrs r5, r5, #2
	muls r4, r5, r4
	adds r4, r4, r6
	cmp r4, ip
	bge 2f
	mov ip, r4
	adds r3, r7, #0
2:	adds r7, #0x2c
	subs r2, #1
	bne 1b
	ldrh r2, [r3, #8]		@ its links
	cmp r2, #0
	beq 3f
	ldrh r2, [r3, #6]		@ the first one's node
	ldr r6, =NODES
	ldr r7, [r6, #4]
	lsls r2, r2, #2
	ldrh r2, [r7, r2]
	movs r7, #0x2c
	muls r2, r7, r2
	ldr r3, [r6]
	adds r3, r3, r2
3:	movs r6, #0
	ldrsh r4, [r3, r6]
	subs r0, r4, r0			@ the aim: that node minus the plane
	movs r6, #4
	ldrsh r5, [r3, r6]
	subs r1, r5, r1
	ldr r4, [sp, #8]		@ is it on the inside of the wall?
	muls r4, r0, r4
	ldr r5, [sp, #12]
	muls r5, r1, r5
	adds r4, r4, r5
	cmp r4, #0
	ble 7f
	ldr r4, [sp]			@ and within a quarter turn of the wall's
	muls r4, r0, r4			@ aim? (a bigger turn would carry the
	ldr r5, [sp, #4]		@  plane on into the wall while it turns)
	muls r5, r1, r5
	adds r4, r4, r5
	cmp r4, #0
	ble 7f
	lsls r0, r0, #4
	lsls r1, r1, #4
	b 9f
7:	ldr r0, [sp]			@ no: the wall's own aim
	ldr r1, [sp, #4]
9:	ldr r3, [sp, #16]		@ the depth, at least DEPTH
	ldr r2, =DEPTH
	cmp r3, r2
	ble 4f
	str r2, [sp, #16]
4:	ldr r2, =ATAN2
	bl 5f
	add sp, #8
	pop {r4, r5, r6, r7}
	pop {r3}
	bx r3
8:	ldr r0, [sp]			@ no path: the wall, as before
	ldr r1, [sp, #4]
	ldr r2, =ATAN2
	bl 5f
	add sp, #8
	pop {r4, r5, r6, r7}
	pop {r3}
	bx r3
5:	bx r2
	.ltorg
