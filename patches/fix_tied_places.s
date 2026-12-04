@ Fix: two racers with the same time no longer share a place after a race.
@ Build: tools/make_patch.py baserom.gba patches/fix_tied_places.s out.ips
@ (.org values are ROM offsets.)
	.syntax unified
	.cpu arm7tdmi
	.thumb

@ After each race of a cup, fe_cups_scoreboard_init sorts the eight racers
@ by their finishing position (gGameSetup+0xA0 + racer) and then gives
@ each row its place (0x0202D310): the row's number, or the row above's
@ place when the two race times (gGameSetup+0xBC + racer * 0x28) are equal.
@ So two racers who finish with the same recorded time (it happens in close
@ finishes) both read "2nd" on the FINAL TIMES screen, the next one "4th", and
@ both get 2nd place's points (9, 6, 3 and 1 for 1st to 4th, gUnk_080517E0,
@ which fe_cups_scoreboard_process gives by this place).
@ The finishing position already puts one of them first, so the fix gives
@ every row its own place: the branch for equal times becomes a no-op. The
@ standings by points (0x0801A72E) still share a place on equal points.
	.org 0x1A39C
	mov r8, r8			@ was beq _0801A3F2 (equal times: the same place)
