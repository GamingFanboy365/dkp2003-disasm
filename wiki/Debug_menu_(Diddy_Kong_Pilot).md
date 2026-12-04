''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' still contains a '''debug menu''' from its development. Nothing in the finished flow of the game opens it, so it cannot be reached by playing; it has to be started with a patch or from an emulator's memory editor.

The menu is drawn as plain text over a picture that appears nowhere else in the game: a beach with the winged ''Diddy Kong Pilot'' logo. Up and Down move a square cursor through nine lines:

{| class="wikitable"
! Line !! What it does
|-
| Level || Chooses one of 20 entries with A and B, and starts a race with Start. The list uses older course names (for example "Jungle Rush"), and its last four entries are placeholders called "Newtest". It sets only the level and not the course, and the colours, the sky and the name card belong to the course, so every level is drawn in Steamy Swoop's colours under its name card. The last four entries reach the four boss levels but start them as ordinary races, which shows garbage.
|-
| Player || Changes the player's character among all nine.
|-
| Cups scoreboard || Opens the "FINAL TIMES" table shown after a cup.
|-
| Flyby || Plays the camera flight over the current course.
|-
| Edit Flyby || Starts the course in an editor mode for those camera flights.
|-
| New Frontend || Opens the normal title screen. The name suggests the debug menu was the game's earlier front end.
|-
| Cup Win || Opens an unused cup podium scene (see [[Unused content in Diddy Kong Pilot (2003)]]).
|-
| Volume || Sets the volume from -4 to 4 with Left and Right and plays a test sound.
|-
| Play Mode || Switches between Normal and Reverse.
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

The menu is <code>debug_menu_init</code> at <code>0x0800271C</code> with its per-frame function <code>debug_menu_process</code>; no code or data in the ROM refers to either. Writing the address <code>0x0800271D</code> to the variable that holds the current screen's function (<code>0x03005670</code>) starts it. It loads its own palette, an 8-bit background and a 32 by 20 tile map, and prints with a debug font from Nintendo's development kit. The game's start-up code has a related leftover of its own: after the logo movie it checks the L button, and holding L forces the language screen even when a language is already saved.

[[Category:Diddy Kong Pilot (2003)]]
