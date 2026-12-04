'''Funky Kong''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Kong]].

== In the game ==
Funky trades acceleration for top speed: he takes longer to get going, but once he is up to speed he is one of the faster Kongs. His medium weight keeps him steady in traffic.

On the character select screen, Funky Kong is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★★☆ || ★★☆☆☆ || ★★★☆☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Funky Kong's is record 4 (character number 4), at ROM address <code>0x0884DC90</code>.

{| class="wikitable"
! Value !! Funky Kong !! Notes
|-
| Top speed || 980 || 4th of the nine racers
|-
| Turn speed || 176 || how fast the heading changes while steering
|-
| Turn response || 20 || how quickly turning and banking build up
|-
| Top climbing speed || 120 || vertical speed limit going up
|-
| Top diving speed || 150 || vertical speed limit going down
|-
| Weight value || 320 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Funky Kong gains 163 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Funky Kong is animated: one of two idle animations plays at a time, picked at random, with a pause of about a second in between.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Kong]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
