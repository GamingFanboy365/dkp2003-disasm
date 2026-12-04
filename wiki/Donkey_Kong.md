'''Donkey Kong''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Kong]].

== In the game ==
The heavyweight of [[Team Kong]]. Donkey Kong has a high top speed and solid acceleration, and his weight lets him hold his line when other racers bump into him, though he turns no faster than Diddy.

On the character select screen, Donkey Kong is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★★☆ || ★★★☆☆ || ★★★★☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Donkey Kong's is record 5 (character number 5), at ROM address <code>0x0884DD98</code>.

{| class="wikitable"
! Value !! Donkey Kong !! Notes
|-
| Top speed || 980 || 4th of the nine racers
|-
| Turn speed || 176 || how fast the heading changes while steering
|-
| Turn response || 20 || how quickly turning and banking build up
|-
| Top climbing speed || 110 || vertical speed limit going up
|-
| Top diving speed || 160 || vertical speed limit going down
|-
| Weight value || 384 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Donkey Kong gains 163 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Donkey Kong is animated: one of three idle animations plays at a time, picked at random, with a pause of about a second in between.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Kong]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
