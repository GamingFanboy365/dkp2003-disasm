''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'', being a prototype, has a few bugs.

== Endless buzzing ==
If a racer gets a zipper boost (from a [[Zipper]] or a [[TNT Barrel]]) while a [[Pink Buzz]] is attached to them, the buzz is destroyed but its "attached" sound starts again and never stops, so the buzzing plays for the rest of the race.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

The Pink Buzz code (object class 22) destroys itself when its victim's zipper flag (<code>0x01000000</code>, also set by the TNT Barrel's boost) is set, but then falls through to the code that restarts the buzz sound when no sound is playing. Returning after the destroy call fixes it.

[[Category:Diddy Kong Pilot (2003)]]
