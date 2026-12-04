# The 2001 and 2003 builds compared

The 2001-style races hack ([`patches/README.md`](../patches/README.md#the-2001-style-races-hack))
was tuned against measurements of the September 2001 build, taken in mGBA
in the same units as this build. The ROM measured was a bugfix build of
2001 (SHA1 `5a366900b039e5b4124657972bbcebe46c4a84a6`). Nothing from it is
in this repository: the numbers below are this project's own readings, and
every value in the patches is this project's tuning.

Units: positions in world units (a ground block is 32), angles with 65536
for a full turn. Racer fields are the 2001 build's object fields or this
build's racer data (`gRacerData`, `pd`).

## Summary

| | 2001 build | 2003 build | 2001-style hack |
|---|---|---|---|
| Camera | about 9000 behind, 2700 above, pitched about 2550 (14°) down | 9000 behind, 1280 above, pitched 844 (4.6°) down | about 9000 behind, about 2700 above, 2560 down; its height follows the plane (`overhead_camera.ips`) |
| Lean in a held turn | roll about 10200 | roll about 9240 | unchanged |
| Barrel roll | L or R pressed twice quickly with LEFT/RIGHT; steady speed, about 30 frames, heading locked | L + LEFT/RIGHT; speeds up and slows down, about 42 frames, keeps steering | L + LEFT/RIGHT; steady, 32 frames, heading locked (`barrel_roll.ips`) |
| Loop | L or R twice with UP/DOWN | L + DOWN | unchanged |
| Course walls | | corridors along the track | walls moved out by up to 96 (`wide_courses.ips`) |
| At the edge of the course | the game turns the plane back towards the course | the wall turns the plane gently along itself; the stick can hold it there | the plane is turned towards the computer racers' path until it is back inside (`auto_return.ips`) |
| Background art | | sky and scenery above a low horizon | with the camera looking down, the art is moved down 40 lines so the strip at the top shows sky (`overhead_camera.ips`) |

## Camera

The 2003 chase camera sits low behind the plane and looks almost level:
the screen is mostly horizon and the plane is near the bottom. The 2001
camera is higher and looks down, so the ground fills the screen and the
plane is in the middle. Both are measured in
[`levels.md`](levels.md#chase-camera).

`overhead_camera.ips` moves the 2003 camera to the 2001 position and lets
its height follow three quarters of the plane's altitude, so a plane that
climbs stays in view. The distance behind (9000) was already the same.

Looking down, the horizon is about 20 lines from the top of the screen.
The background art above it is 80 lines tall per layer, with its bottom on
the horizon, so only its bottom edge showed: tree tops and hills, no sky.
The patch moves every layer's art 40 lines down and lets its bottom go
under the ground, so the strip shows the sky and the tops of the scenery.
The horizon line and the ground stay where they were
([`levels.md`](levels.md#ground-and-horizon-maps-ground-horizon_ac)).

## Turning and lean

In the 2001 build, with LEFT or RIGHT held, the plane's roll (object
`+64`) settles at about 10200 and its heading (`+60`) changes by about 190
a frame. Holding R as well rolls it further, to about 14000, and turns it
faster. The plane sprite leans visibly in both.

The 2003 plane's bank settles at about 9240 in the same held turn: a little
less than 2001's, not more. So the 2001 build does not keep the plane level
in turns, and no banking patch was made. The 2003 steering is unchanged by
the hack. R with a direction does nothing in this build
([`objects.md`](objects.md#stunts-and-boosts)).

## Barrel roll

2001: L or R pressed twice quickly (the joypad's repeat delays) with LEFT or
RIGHT held starts a barrel roll (state 1 left, 2 right, object `+120`). The
roll turns at one steady speed, about 6144 every 3 frames, for about 30
frames. The heading does not change while it rolls, and the plane slides
about 27 units (7000 in 8.8 fixed point) to the side. With UP or DOWN the
same input starts a loop (states 3 and 4).

2003: L with LEFT or RIGHT starts `plane_roll` (`pd+0x54` = 1). The roll
speeds up to the half-way point and slows down again, about 42 frames in
all, and the plane keeps steering, so with the direction still held it
also turns. At the end the plane wobbles by an amount taken from the square
of the roll speed.

`barrel_roll.ips` gives the 2003 roll the 2001 shape: a steady 4096 every
game step (2 frames), 32 frames in all, a steady sideways slide of about 32
units, and no turning or banking from the stick until the roll is over
(`plane_turn` and `plane_bank` are skipped while `pd+0x54` is 1; only the
invisible walls' push, `pd+0x14`, is still added to the heading). The end wobble is scaled
down so it is about the size it was. The button stays L with a direction;
the 2001 double press was not copied. The boss races' copy of the roll
(`player_boss_roll`) gets the same speed and wobble but keeps its steering,
as the plane follows the boss there.

Checked in mGBA: rolls both ways in a race (heading unchanged, about 30
units to the side), the wobble after the roll, Boss Bother and Boss Brawl,
and a cup race with random input.

## Course width

The 2003 courses are corridors: each race level has two wall outlines per
direction, one around the outside of the track and one around the island
in its middle ([`levels.md`](levels.md#track-edges-edges_in-edges_out-edges_in_rev-edges_out_rev)),
and `player_track_edges` turns a plane back when it crosses one. The 2001
courses play as open areas. Their walls were not measured in numbers; how
far the walls move here is this project's choice.

`wide_courses.ips` (built by `tools/widen_walls.py`) changes:

* **The walls.** Every edge of an outside wall moves outward and every edge
  of an island's wall inward, along its normal, by up to 96 units. An edge
  moves less where an island or strip would get narrower than 128 units,
  where the outside wall would come within 112 units of the edge of the
  map, or where an edge would get too shallow. Edges keep their
  directions and their number; the new records are written over the old.
* **The play area.** The game only tests walls and ground polygons inside
  the play area in the hit-polygon header. It now covers the whole ground
  map less 32 on each side, and the hit polygons' grid masks are rebuilt
  for it.
* **The lines.** Each edge record holds its line as a normal (of length
  256, rounded) and a constant. The original records take the constant
  from the exact normal, but the game tests positions with the rounded
  one, so at coordinates of a few thousand the lines miss their corners by
  up to 16 units. Small gaps at the corners let planes through. This
  happens in the stock game too: in the random-flight test below, the
  stock ROM let planes go 2911 units past the wall on 6 Reverse and 3116 on
  7 Reverse. The new records take the constant from the rounded normal, so
  each line passes exactly through its corners.
* **Two tests in `player_track_edges`.** A wall of the first list only
  catches a plane that crossed its line since the last game step. Next to a
  corner that points into the track, a plane can cross one edge's line
  while still in the other edge's sector, and then neither edge catches it.
  At `0x08005B48` the test now accepts a last position up to 16 units past
  the line. The second list has no such test, so after letting go of one
  edge the game could catch the plane with an edge across a bay of the
  island, about 150 units away, which then steered it into the island. At
  `0x0800590A` that catch is limited to planes less than 64 units past the
  line. Both changes fit in the original instructions.

Nothing else changes: the ground off the track's polygons already slows a
racer down, the checkpoints are whole lines, and the computer racers fly
their own path.

Tested in mGBA with a random-flight test: from the debug menu, a race on
each of the 16 courses in both directions, 2400 frames of random steering
and barrel rolls, with the distance past the nearest wall sampled every 8 frames.
Over four random seeds the furthest any plane got past a wall was 34 to 70
units; the stock game reaches 34 to 98 in the same test when it does not
escape. The planes overshoot because a wall turns them back rather than
stopping them; the largest readings came from planes flying the wrong way
along a wall, which the game turns round slowly. With the whole hack
(camera, barrel roll and walls together) two seeds gave 34 to 49. 16
Reverse reads 157 on every seed: that is the plane's starting spot, which
is outside the walls in the stock game too.

Computer racers: in a race on each course in both directions, holding A
for 8000 frames, every computer racer completed at least as many laps as
in the stock game, and on several Reverse courses (3, 7, 10, 11, 13) more:
they run into the walls less.

## The edge of the course

2001: a plane that flies into the edge of the course is turned back
towards the course by the game, whatever the stick does. This was seen in
play, not measured in numbers.

2003: `player_track_edges` turns a plane that is past a wall towards a
heading along the wall and a little way in (`ram_atan2` of the wall's
direction plus half its inward normal). The turn is the difference times
the depth, `(-depth * difference) >> 15`, with the depth limited to 32767
(128 units), so just past a wall it is gentle and a player who holds the
stick outwards slides along the wall.

`auto_return.ips` changes the heading and the strength. Past a wall, the
plane is turned towards the computer racers' path: the node after the path
node nearest the plane (`gAiPathNodes`, `gAiPathLinks`). The depth counts
as at least 8192, so the plane turns by at least a quarter of the
difference each frame, more than the stick turns it the other way. When
the plane is back inside the wall the push stops and the player steers
again. The wall's own heading is kept, at the same strength, when the path
node is not on the inside of the wall (on a course that bends back on
itself the nearest node can be across a wall), when it is more than a
quarter turn from the wall's heading (the plane would carry on into the
wall while it turned that far), and in boss races and battles, which load
no path (`gAiPathNodes` would be left from an earlier race).

Tested in mGBA with a pilot that holds A and always steers away from the
path's next node, for 1200 frames on all 16 courses both ways, sampled
every 4 frames:

| | without `auto_return.ips` | with it |
|---|---|---|
| furthest past a wall, per course and direction | 24 to 58 units | 3 to 34 units |
| samples outside a wall (of 300) | 94 to 205 | 18 to 110 |

The pilot steers out again as soon as it has control, so the plane keeps
coming back to the wall; a player who lets go is left heading along the
course. 16 Reverse is left out of both columns: its starting spot is
outside the walls in the stock game too.

In the random-flight test (above) the furthest a plane got past a wall was
43 to 54 units per seed over three seeds, against 34 to 49 without the
patch. The 54 is a barrel roll into the corner of an island on 9 Reverse:
replayed from the same moment without the patch, the plane went 48 units
in. Both are short of the 64 units at which an island lets go of a plane.
