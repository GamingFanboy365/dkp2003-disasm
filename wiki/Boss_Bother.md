'''Boss Bother''' is one of the four boss courses in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]''.

== In the game ==
After a good result in a cup, the player can take on the cup's boss in a one-on-one race on a dedicated course. The boss attacks with weapons of its own. Beating all four bosses completes the game for the chosen team.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

The course exists three times, as levels 17, 26, 30. All boss levels share one set of checkpoints, track edges and camera paths, and each has its own 188-node path for the boss and the player. The ROM also holds eleven unused copies of the shared set. Items come from boss tables of their own (<code>weaponbossInit</code>), one per pair of bosses and all four the same: whoever leads gets a [[Zinger]], three Zingers, [[Rambi]] or the [[Wrench Barrel]], and whoever is behind gets a [[Pink Buzz]], three of them, a [[TNT Barrel]], Rambi or the Wrench Barrel. Rambi and the Wrench Barrel only work for the player. The boss also fires a shot of its own, faster on the first difficulty setting than on the third.

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) courses]]
