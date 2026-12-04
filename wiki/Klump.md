'''Klump''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Krem]].

== In the game ==
Klump is a heavy, fast Kremling with slow acceleration. Like Donkey Kong, its weight makes it hard to knock aside, and it turns more slowly than the lighter racers.

On the character select screen, Klump is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★★☆ || ★★☆☆☆ || ★★★★☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Klump's is record 6 (character number 6), at ROM address <code>0x0884DD14</code>.

{| class="wikitable"
! Value !! Klump !! Notes
|-
| Top speed || 990 || 3rd of the nine racers
|-
| Turn speed || 160 || how fast the heading changes while steering
|-
| Turn response || 15 || how quickly turning and banking build up
|-
| Top climbing speed || 100 || vertical speed limit going up
|-
| Top diving speed || 170 || vertical speed limit going down
|-
| Weight value || 384 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Klump gains 163 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Klump is animated: one of two idle animations plays at a time, picked at random, with a pause of about a second in between.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Krem]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
