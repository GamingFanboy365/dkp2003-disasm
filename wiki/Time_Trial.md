'''Time Trial''' is a game mode in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]''.

== In the game ==
A solo race against the clock on any course. The best times are saved, and the player can enter initials for a record. In this prototype no clock is shown during the race: the lap and race times only appear on the time sheet afterwards. Initials are three characters from A to Z and 0 to 5; A enters one and, after the third, confirms, and B deletes one.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Character select, track select, race, time sheet and name entry. The race monitor object counts frames from GO and stores the count at the end of each lap; the time sheet prints the first mark as Lap 1, the differences as Laps 2 and 3, and the third mark as the Race time. The race HUD has no object that shows the count, and no sprite set with all ten digits. The game also records the player's inputs during a time trial, one byte per frame for up to three minutes, to replay the best run as a ghost. The initials screen offers 32 symbols because the three initials are stored in 5 bits each.

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) modes]]
