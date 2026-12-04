'''Cranky Kong''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Cranky]].

== In the game ==
Cranky is the only member of [[Team Cranky]], the expert team. He is the opponent in [[Cranky Challenge]], and he comments on the player's progress between races. As a racer he is by far the fastest plane in the game and turns the sharpest, while staying light.

On the character select screen, Cranky Kong is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★★★ || ★★★★☆ || ★★☆☆☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Cranky Kong's is record 8 (character number 8), at ROM address <code>0x0884DEA0</code>.

{| class="wikitable"
! Value !! Cranky Kong !! Notes
|-
| Top speed || 1326 || fastest of the nine racers
|-
| Turn speed || 281 || how fast the heading changes while steering
|-
| Turn response || 22 || how quickly turning and banking build up
|-
| Top climbing speed || 120 || vertical speed limit going up
|-
| Top diving speed || 150 || vertical speed limit going down
|-
| Weight value || 256 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Cranky Kong gains 163 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Cranky Kong is animated: one of four idle animations plays at a time, picked at random, with a pause of about a second in between.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Cranky]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
