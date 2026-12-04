'''Diddy Kong''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Kong]].

== In the game ==
The game's title character and the default pick on the select screen. Diddy is the all-rounder of [[Team Kong]]: average speed and acceleration, a light frame, and turning that is neither sharp nor sluggish. He is the natural choice for learning the courses.

On the character select screen, Diddy Kong is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★☆☆ || ★★★☆☆ || ★★☆☆☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Diddy Kong's is record 2 (character number 2), at ROM address <code>0x0884DB88</code>.

{| class="wikitable"
! Value !! Diddy Kong !! Notes
|-
| Top speed || 960 || 6th of the nine racers
|-
| Turn speed || 176 || how fast the heading changes while steering
|-
| Turn response || 20 || how quickly turning and banking build up
|-
| Top climbing speed || 120 || vertical speed limit going up
|-
| Top diving speed || 150 || vertical speed limit going down
|-
| Weight value || 256 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Diddy Kong gains 196 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Diddy Kong is animated: a single idle animation repeats, with a pause of about a second between plays.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Kong]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
