@ Restore: remove the "22" in the corner of the options and language screens.
@ Build: tools/make_patch.py baserom.gba patches/no_version_number.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ fe_options_process draws a build version stamp every frame: it formats
@ the constant 0x16 (22, the same number as the save format's version byte)
@ with fe_text_number and draws it at (0, 0) in the medium font. The patch
@ replaces the call to fe_text_draw at 0x0801C186 with two no-ops.
	.org 0x1C186
	mov r8, r8
	mov r8, r8
