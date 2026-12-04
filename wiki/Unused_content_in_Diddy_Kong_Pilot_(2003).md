''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' is a prototype, and its ROM holds a good deal that the game never shows.

== Screens ==
* A '''[[Debug menu (Diddy Kong Pilot)|debug menu]]''' with its own beach title picture.
* A '''cup podium''': the top three racers fly in one after another and land on a podium under a "CONGRATULATIONS" banner while two small sprites drift down. Only the debug menu opens it. When a cup is won, the game instead shows a plane towing a "FINISHED" banner and then a trophy screen. In the game the whole scene is garbled, although its graphics are complete: the code copies them from two bytes too far along, which shifts every tile by four pixels. Its animation is unfinished as well: each racer leaves its step again a few seconds after landing, so the podium ends up empty.
* An earlier '''logo intro''' with still pictures of the Nintendo and Rare logos; the game plays two short movies instead.
* A second copy of the team select screen's code.

== Courses and objects ==
* '''Level 25''': a level with a palette, tile sets and an object list but no track, so it cannot be raced.
* Actors with no place in the game: a plane, Diddy, a Kong and a pilot for an '''intro sequence''', a banana, and an empty "null" actor.
* Three sprite animations that no sprite uses.
* Eleven spare copies of the data shared by the boss courses.

== Text ==
* A second, joking version of the '''credits''', which opens with "Some Senior People" in place of "Executive Producers".
* Old course names in the debug menu's level list.

== Options ==
Most entries of the [[Options (Diddy Kong Pilot)|options menu]] are placeholders, although the game has working parts for them: volume and balance functions, a [[Time Trial]] ghost recorder, and separate item tables for the multiplayer modes.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

A reference search over the whole ROM from its entry point (calls, branches, literal pools and pointers in data) finds 85 functions that nothing calls, about 11 KB, many of them from the C library, and about 109 KB of data that nothing refers to. The podium is <code>fe_cups_win_init</code>; its animation is a block of 25 tables of 430 frames (position, angle and scale for five sprites) at <code>0x08654D20</code>. Each racer's tables hold its own motion only for part of that time and repeat a neighbouring table for the rest, and the scene's frame counter runs to 499, past the end of the tables, which is why the racers leave the podium. The game also still prints debug messages through Nintendo's AGBPrint library on every screen change; emulators absorb them, but they keep the ROM from starting on flash cartridges.

[[Category:Diddy Kong Pilot (2003)]]
