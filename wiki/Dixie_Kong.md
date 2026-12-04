'''Dixie Kong''' is one of the nine playable characters in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]'' and a member of [[Team Kong]].

== In the game ==
Dixie is the lightest of [[Team Kong]] and accelerates better than Diddy, which makes her quick to recover after being hit or slowed. She also turns more sharply than any other Kong, at the cost of being easily pushed around in a crowd.

On the character select screen, Dixie Kong is rated:
{| class="wikitable"
! Speed !! Acceleration !! Weight
|-
| ★★★☆☆ || ★★★★☆ || ★☆☆☆☆
|}

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Each character's handling comes from a 0x84-byte record. Dixie Kong's is record 1 (character number 1), at ROM address <code>0x0884DB04</code>.

{| class="wikitable"
! Value !! Dixie Kong !! Notes
|-
| Top speed || 960 || 6th of the nine racers
|-
| Turn speed || 230 || how fast the heading changes while steering
|-
| Turn response || 25 || how quickly turning and banking build up
|-
| Top climbing speed || 130 || vertical speed limit going up
|-
| Top diving speed || 140 || vertical speed limit going down
|-
| Weight value || 128 || the record field that most likely drives the Weight rating
|}

Two 33-entry curves set how quickly the plane speeds up and slows down at each speed, from standing still (entry 0) to top speed (entry 32): with the accelerate button held, Dixie Kong gains 163 per frame from a standstill and up to 655 at best; released, the plane slows by 131 to 655 per frame.

On the character select screen Dixie Kong is animated: a single idle animation repeats, with a pause of about a second between plays.

The select screen's ratings are a guide rather than a readout: they do not follow the record values exactly. For example, the game rates K. Rool's speed higher than Cranky's, but Cranky's actual top speed is far higher.

== See also ==
* [[Team Kong]]
* [[Characters in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) characters]]
