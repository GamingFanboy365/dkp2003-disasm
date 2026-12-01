'''Rambi''' is an item or object in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]''.

== In the game ==
The Rambi item makes the racer invincible for a few seconds and gives an instant burst of speed: hits from other racers' weapons have no effect. It is mostly given to racers at the back, who also keep it for longer.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Weapon type 6. Tested in mGBA: the speed jumped from 811 to 956 on use. It calls <code>racer_start_invincible</code> (or <code>comp_start_invincible</code> for computer players), which sets the invincibility flag and a timer of 300 frames, extended by the racer's item level.

== See also ==
* [[Items in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) items]]
