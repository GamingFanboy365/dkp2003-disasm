'''Barrel''' is an item or object in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]''.

== In the game ==
Item barrels float along every race course. Flying into one gives the racer a random item, shown in the corner of the screen until it is used. What comes out depends on the racer's current position: the leader mostly gets [[Zinger]]s and [[Pink Buzz]]es, racers from 2nd to 5th place can get a [[Blue Buzz]] to chase down the leader, and those at the back are likely to get [[Rambi]] or the [[Wrench Barrel]]. [[Battle]] mode never gives a Blue Buzz, and in a boss race the leader gets Zingers, Rambi or the Wrench Barrel while the racer behind gets Pink Buzzes, a TNT Barrel, Rambi or the Wrench Barrel.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Barrels are level objects of the ''powerup'' class. The item is chosen by <code>weaponAllocate</code> from a table of weights for the racer's ''item level'', which is its current race position (0 for the leader, 7 for last place). Each column is a set of percentages that adds up to 100. There are separate tables for each mode: single-player and multiplayer cups, Cranky Challenge, two- to four-player versus, two- to four-player battle, and one for each pair of bosses (all four boss tables are the same). The cup and versus tables are identical:

{| class="wikitable"
! Item !! 1st !! 2nd !! 3rd !! 4th !! 5th !! 6th !! 7th !! 8th
|-
| Zinger || 30 || 15 || 5 || 0 || 0 || 0 || 0 || 0
|-
| three Zingers || 20 || 5 || 0 || 0 || 0 || 0 || 0 || 0
|-
| Pink Buzz || 25 || 20 || 10 || 5 || 0 || 0 || 0 || 0
|-
| three Pink Buzzes || 15 || 15 || 20 || 20 || 10 || 0 || 0 || 0
|-
| TNT Barrel || 10 || 10 || 30 || 30 || 30 || 20 || 20 || 10
|-
| Rambi || 0 || 0 || 10 || 30 || 40 || 70 || 60 || 50
|-
| Wrench Barrel || 0 || 0 || 0 || 0 || 5 || 10 || 20 || 40
|-
| Blue Buzz || 0 || 35 || 25 || 15 || 15 || 0 || 0 || 0
|}

The weapon types in the racer's item slot (racer object <code>+0x108</code>, bits 16 and up) are: 1 Zinger, 2 three Zingers, 3 Pink Buzz, 4 three Pink Buzzes, 5 TNT Barrel, 6 Rambi, 7 Wrench Barrel, 8 Blue Buzz. A triple item counts down through internal types 9 and 10. The item is used with the B button.

== See also ==
* [[Items in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) items]]
