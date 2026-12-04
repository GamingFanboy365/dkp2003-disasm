@ 2001-style races: the race camera looks down on the plane from above.
@ Build: tools/make_patch.py baserom.gba patches/overhead_camera.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ The chase camera (camera_chase, called every frame by act_camera) stays a
@ fixed distance behind the racer (9000, plus more with speed) at a fixed
@ height, gCamHeight (0x02023F70), and eases its pitch towards gCamPitch
@ (0x02023F6C) plus the racer's own pitch offset, limited to +-2000.
@ init_camera sets gCamPitch to 844 (about 4.6 degrees down) and gCamHeight
@ to 3328: the camera sits low, looks almost level, and the plane is near
@ the bottom of the screen with a lot of horizon above it.
@
@ This patch puts the camera where the 2001 build has its chase camera,
@ measured in mGBA in the same units: about 9000 behind, about 2700 above
@ the plane, pitched about 14 degrees down (2560). The ground fills the
@ screen, the horizon is near the top and the plane is in the middle.
@ The values are this project's tuning, not data from either build.

	.set PITCH, 2560		@ gCamPitch (65536 = a full turn); a multiple of 16
	.set HEIGHT, 3104		@ gCamHeight at altitude 0; a multiple of 16, at most 4080
	.set LIMIT, 4000		@ the pitch limit; a multiple of 16

@ The camera's height did not follow the plane: climbing (DOWN) took the
@ plane up past a camera that now looks down, off the top of the screen.
@ Now the camera follows three quarters of the plane's altitude, so a climb
@ still shows (the plane rises a little and the ground falls away) and the
@ plane stays in view. At a usual altitude of about 1600 the camera is
@ about 2700 above it.

@ The stubs, in race_shutdown (120 bytes at 0x08000A9C that nothing calls).
@ Both run inside camera_chase, where fp holds the racer being followed.
	.org 0xA9C
stub_racer:				@ in: r2 = racer+0xD4, r3 = gCamHeight + racer+0xC8, r7 = camera
	adds r0, r3, r2
	mov r1, fp
	ldr r2, [r1, #0x28]		@ the racer's y
	asrs r3, r2, #2
	subs r2, r2, r3
	adds r0, r0, r2			@ + 3/4 of it
	str r0, [r7, #0x28]
	bx lr
	.balign 4, 0
	.org 0xAB0
stub_boss:				@ out: r0 = gCamHeight + 3/4 of the plane's y
	ldr r2, 1f
	ldr r0, [r2]
	mov r1, fp
	ldr r2, [r1, #0x28]
	asrs r3, r2, #2
	subs r2, r2, r3
	adds r0, r0, r2
	bx lr
	.balign 4, 0
1:	.4byte 0x02023F70
	.org 0xB14			@ the end of race_shutdown

@ Boss races (the player's plane is class 0x32, the boss 0x35): the camera's
@ y was gCamHeight alone.
	.org 0xEA4E
	bl . + (0x08000AB0 - 0x0800EA4E)	@ stub_boss: r0 = the camera's y
	.org 0xEA52

@ The pitch limit, boss branch (the racer branch is below): movs r6, #LIMIT/16; lsls r3, r6, #4
@ (was #0xFA, #3: 2000).
	.org 0xEA68
	movs r6, #(LIMIT >> 4)
	lsls r3, r6, #4

@ Racers (player and computer): the camera's y was gCamHeight + racer+0xC8
@ + racer+0xD4 (two offsets that were 0 in every test); the stub adds 3/4
@ of the racer's y. r1 = racer + 0xA0, r3 = gCamHeight + racer+0xC8.
	.org 0xEBEE
	ldr r2, [r1, #0x34]
	bl . + (0x08000A9C - 0x0800EBF0)	@ stub_racer: stores the camera's y
	.org 0xEBF4

@ The pitch limit, racer branch, and the lower limit (one literal for both).
	.org 0xEC0E
	movs r6, #(LIMIT >> 4)
	lsls r3, r6, #4
	.org 0xEC1C
	.4byte -LIMIT

@ init_camera: gCamPitch = 0xD3 << 2 (844), gCamHeight = 0xD0 << 4 (3328).
	.org 0xF3D6
	movs r1, #(PITCH >> 4)
	.org 0xF3DC
	lsls r3, r1, #4
	.org 0xF3DE
	movs r1, #(HEIGHT >> 4)
	.org 0xF3E2
	lsls r3, r1, #4
