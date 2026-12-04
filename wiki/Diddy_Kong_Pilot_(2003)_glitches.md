''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'', being a prototype, has a few bugs.

== Endless buzzing ==
If a racer gets a zipper boost (from a [[Zipper]] or a [[TNT Barrel]]) while a [[Pink Buzz]] is attached to them, the buzz is destroyed but its "attached" sound starts again and never stops, so the buzzing plays for the rest of the race.

== Washed-out pause title ==
When a race is paused, the "PAUSE OPTIONS" heading is drawn in grey and white with a thin yellow edge, while the three choices below it are red and yellow.

== Missing letters in the language menu ==
In the language menu (Options, then Language), "Français" is shown as "Fran ais" and "Español" as "Espa ol": the letters ç and ñ are left blank.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

The Pink Buzz code (object class 22) destroys itself when its victim's zipper flag (<code>0x01000000</code>, also set by the TNT Barrel's boost) is set, but then falls through to the code that restarts the buzz sound when no sound is playing. Returning after the destroy call fixes it.

The menu text uses the game's own character codes, and each font has a glyph table giving the sprite frame and width of every code. The text does encode ç and ñ (codes <code>0x4B</code> and <code>0x4C</code>), but in the fonts' glyph tables both codes have frame <code>0xFF</code>, which the drawing routine (<code>fe_text_draw</code>) skips while still advancing by the letter's width; the fonts have no ç or ñ glyph at all.

The pause menu has no palette of its own. It is drawn with the palette of the race display (the lap counter and position number), whose last three colours are the white and greys of the course map; the heading's letters use exactly those three.

[[Category:Diddy Kong Pilot (2003)]]
