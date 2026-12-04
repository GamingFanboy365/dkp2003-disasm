'''K. Rool''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Krem]].

== In the game ==
The leader of the Kremlings and the heaviest racer. The select screen rates K. Rool highest for speed and weight and lowest for acceleration. In flight he turns the slowest of anyone and climbs slowly, but no one dives faster.

On the character select screen, K. Rool is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★★★ || ★☆☆☆☆ || ★★★★★
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. K. Rool's is record 7 (character number 7), at ROM address <code>0x0884DE1C</code>.

{| class="wikitable"
! Value !! K. Rool !! Notes
|-
| Top speed || 1000 || 2nd of the nine racers
|-
| Turn speed || 150 || how fast the heading changes while steering
|-
| Turn response || 12 || how quickly turning and banking build up
|-
| Top climbing speed || 80 || vertical speed limit going up
|-
| Top diving speed || 190 || vertical speed limit going down
|-
| Weight value || 512 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, K. Rool gains 163 per frame from a standstill and up to 486 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen K. Rool is animated: one of four idle animations plays at a time, picked at random, with a pause of about a second in between.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Krem]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
