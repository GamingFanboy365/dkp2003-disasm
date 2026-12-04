'''Klap Trap''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Krem]].

== In the game ==
The smallest Kremling and the lightest racer in the game. Klap Trap has the best acceleration on the select screen and turns very sharply, but its top speed is the lowest of the cast, so it relies on clean lines through corners.

On the character select screen, Klap Trap is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★☆☆☆ || ★★★★★ || ★☆☆☆☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Klap Trap's is record 0 (character number 0), at ROM address <code>0x0884DA80</code>.

{| class="wikitable"
! Value !! Klap Trap !! Notes
|-
| Top speed || 950 || 9th of the nine racers
|-
| Turn speed || 250 || how fast the heading changes while steering
|-
| Turn response || 40 || how quickly turning and banking build up
|-
| Top climbing speed || 140 || vertical speed limit going up
|-
| Top diving speed || 130 || vertical speed limit going down
|-
| Weight value || 80 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Klap Trap gains 163 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Klap Trap is animated: one of three idle animations plays at a time, picked at random, with a pause of about a second in between.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Krem]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
