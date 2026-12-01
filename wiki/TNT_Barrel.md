'''TNT Barrel''' is an item or object in ''[[Diddy Kong Pilot (2003)|Diddy Kong Pilot]]''.

== In the game ==
A TNT Barrel thrown forward from the plane. About half a second later it sends the user surging forward at more than double speed, like a big [[Zipper]], while the barrel itself threatens the racers ahead. It is one of the most common items in the middle of the pack. In the [[Jungle Jig]] battle arena, TNT launchers also fire barrels on their own.

== Technical details ==
''This section is for readers interested in how the game works internally. Addresses are for the 2003 prototype ROM (SHA-1 <code>0cb385781742c25bf9d4cbeae8e83f7750af48db</code>).''

Weapon type 5 (<code>weapon_drop_tnt_barrel</code>, object class 0x22). Tested in mGBA: the barrel is about 20 units ahead of the plane a quarter of a second after use; about 30 frames after use the user's speed jumps from about 820 to about 1790 and the racer gets the same flag a zipper sets (<code>0x01000000</code> in racer flags <code>+0xA0</code>). Over two seconds the plane covered 703 units, against 370 without the item. Cups weights: 10 to 30 at every position. Battle arenas can also place ''tnt_launcher'' objects.

== See also ==
* [[Items in Diddy Kong Pilot (2003)]]

[[Category:Diddy Kong Pilot (2003)]]
[[Category:Diddy Kong Pilot (2003) items]]
