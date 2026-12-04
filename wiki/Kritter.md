'''Kritter''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Krem]].

== In the game ==
Kritter is the [[Team Krem]] counterpart of Diddy: middle-of-the-road speed, a good acceleration rating and a light build, and it turns exactly like Diddy.

On the character select screen, Kritter is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★☆☆ || ★★★★☆ || ★★☆☆☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Kritter's is record 3 (character number 3), at ROM address <code>0x0884DC0C</code>.

{| class="wikitable"
! Value !! Kritter !! Notes
|-
| Top speed || 960 || 6th of the nine racers
|-
| Turn speed || 176 || how fast the heading changes while steering
|-
| Turn response || 30 || how quickly turning and banking build up
|-
| Top climbing speed || 120 || vertical speed limit going up
|-
| Top diving speed || 150 || vertical speed limit going down
|-
| Weight value || 256 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Kritter gains 163 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Kritter is animated: one of three idle animations plays at a time, picked at random, with a pause of about a second in between.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Krem]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
