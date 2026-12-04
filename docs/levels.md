# Level data

## Level headers

`0x087146C0`, 34 entries of 0x94 bytes, indexed by level number
(`gGameSetup + 0x86`). The table below says which code reads each field;
the code was found by looking for the `level * 0x94 + field` pattern.
Fields from `+0x38` to `+0x70` mostly come in pairs: one for the normal
direction and one for Reverse (play mode 1). The track edges are two pairs:
inside and outside, then the same for Reverse. `make extract` names the files
`assets/levels/NN/<name>`.

| Field | Asset name | Read by | Contents |
|---|---|---|---|
| `+0x00` | `palette` | `race_setup_ovl_a`, … | 256-colour BG palette |
| `+0x04`–`+0x10` | `bg_a` … `bg_d` | race setup | tilesets |
| `+0x14` | `ground` (`.txt`, preview `.png`) | `race_setup_ovl_a` → `ovl_a_render` | the ground map, in blocks of 4 × 4 tiles (below) |
| `+0x1C`–`+0x24` | `horizon_a`, `horizon_b`, `horizon_c` (`.txt`) | `race_setup_ovl_a/b` → `ovl_a_stream_map` | three small maps scrolled with wrap-around as the camera turns: the horizon (below) |
| `+0x18` | | | a number (1) |
| `+0x34` | `objects` | `game_init` → `obj_spawn_level_object` | object list `{x, y, z, classinfo*}` |
| `+0x38` / `+0x3C` | `ai_path`, `ai_path_rev` (`.s`) | `aiPlayerInit`, `ai_boss_init_1/2`; then `ai_update`, `ai_choose_next_node` | the CPU racers' path of gates (below); in RAM `gAiPathNodes`, `gAiPathLinks`, `gAiPathCount` |
| `+0x40` | `hits` (`.txt`) | `hits_find_play_area` ("no hit polygons exist, so play area cannot be determined"), `hits_floor_type` | the ground's polygons, with a drag value (below) |
| `+0x44` / `+0x48` | `edges_in`, `edges_out` (`.s`) | `playerInit`, `player_track_edges` | the inside and outside walls of the track (below) |
| `+0x4C` / `+0x50` | `edges_in_rev`, `edges_out_rev` (`.s`) | the same in Reverse | |
| `+0x54` / `+0x58` | `flyby`, `flyby_rev` (`.s`) | `camera_op_set` → `cam_path_load` | the course flyby's camera path (below) |
| `+0x5C` / `+0x60` | `checkpoints`, `checkpoints_rev` (`.s`) | `init_race_monitor`, `race_check_checkpoint` | the checkpoint lines that count laps (below) |
| `+0x64` / `+0x68` | `camera`, `camera_rev` (`.s`) | `init_camera` | the race camera's points (below) |
| `+0x6C` / `+0x70` | `autopilot`, `autopilot_rev` (`.s`) | `player_touch_booster_autopilot`, `plane_autopilot` | the path the autopilot booster flies (below) |
| `+0x74`, `+0x78`, `+0x8C` | | race monitors, `act_hud_lapcounter` | numbers |
| `+0x7C` | | `init_hud_map` | a number (the map) |
| `+0x80`–`+0x88`, `+0x90` | | `sub_080033C4` (`+0x90`) | numbers |

## AI path (`ai_path`, `ai_path_rev`)

Read by `aiPlayerInit`; "No AI path found, no AI players will be created"
when it is missing. `make extract` writes it as assembly
(`assets/levels/NN/ai_path.s`, `tools/aipath.py`) with the `ai_node` and
`ai_link` macros; the build includes it, so nodes and links can be edited,
added or removed (the format is decoded exactly: every byte of all 53 paths
is accounted for).

```
u16  flags         0, or 0xFFFF in the boss levels
s16  count         number of nodes
     node[count]   0x2C bytes each
     link[...]     {u16 node, u16 weight}
```

Each node is a **gate** across the track:

| Offset | Field | Meaning |
|---|---|---|
| `+0x00` | `x, y, z` | a point on the track, in object-list units |
| `+0x06` | `first` | index of the node's first link |
| `+0x08` | `n` | number of links: more than 1 where the path branches |
| `+0x0A` | `angle` | direction of the track (16-bit angle) |
| `+0x0C` | `a, b, c` | three values 0–255, mostly 0, 50 or 255 (not known yet) |
| `+0x12` | `f0, f1` | flag bytes |
| `+0x14` | `ex, ez` | the other end of the gate |
| `+0x18` | `ox, oz` | offset from `x, z` to the far side of the track |
| `+0x1C` | `nx, nz` | the gate line's normal, length 256 |
| `+0x20` | `d` | `nx·x + nz·z + d = 0` on the gate (checked on every node: within about 10 units). A racer has passed the gate when the sum is negative (`comp_path_gates`, `boss_path_gates`) |
| `+0x24` | `bias` | 32768 plus or minus a multiple of 2500 (an offset; not known yet) |
| `+0x28` | `g0`–`g3` | flag bytes |

The links of node *i* are `link[first .. first + n − 1]`; there are as many
links as the nodes' `n` add up to. A link's weight is 255 when it is the
only way on. At a branch, `racer_ai_drive` picks a link at random with the
weights as odds (25, 55, 125, 200 occur).

The boss levels each have their own copy of a 188-node path, followed by
0x1B14 bytes that nothing points to. Those are copies of the boss levels'
shared data set: an empty reverse path, checkpoints, the four track edges,
flyby, camera and autopilot paths, byte-identical to the set at
`0x08819AF4` that all twelve boss level headers point to (named under
level 17). So each boss level was probably meant to have its own; `make
extract` writes the 11 unused copies to
`assets/levels/boss_unused_copies/<offset>/`.

Checked in mGBA: with every node of Steamy Swoop's path moved 300 units
along x, the CPU racers fly about 300 units off to the side, and the player,
who was 5th, is 1st after 20 seconds.

## Ground and horizon maps (`ground`, `horizon_a`–`c`)

All four are grids: `u16 width, height`, then `width × height` u16 cells.
`make extract` writes them as text (`size W H`, then one row of cells per
line; `tools/grid.py`), and the build converts them back. All 52 are exact,
which also gives level 4's and the boss levels' ground maps their full
size; before, they were cut at the next label.

The **ground** (`+0x14`, 32 × 32 to 256 × 256) is the terrain under the
track. A cell is the number of a block in `gGroundBlocks` (`0x081136E0`):
42,134 blocks of 4 × 4 one-byte tile numbers, shared by all levels; the
table ends exactly where the debug menu's map begins. `make extract` writes it as
`assets/levels/ground_blocks.txt`, one block per line (`tools/blocks.py`). `ovl_a_render`
copies the blocks around the camera into the affine BG map at
`0x06008000`, clamping at the edges. One block is 32 world units, so the
map lines up with the object, path and checkpoint coordinates.
`make extract` also draws each ground with the level's tileset (`bg_a`) and
palette as `ground_preview.png`: the whole course seen from above (a
preview; not read back). Checked in mGBA: with every cell of Steamy
Swoop's ground set to the grass block, the race is flown over grass.

The **horizon** maps (`+0x1C`, `+0x20`, `+0x24`; 16–32 × 3–5) are
scrolled with wrap-around as the camera turns (`ovl_a_stream_map`). In
`horizon_a` and `horizon_b` a cell is the number of a block in
`gHorizonBlocks` (`0x081108A0`, up to the ground blocks): 370 blocks of
4 × 4 text-BG map entries (tile, flips, palette bank), which
`race_setup_ovl_a` copies into the BG map at `0x06000180` (block × 16 +
row × 4 + column; read from the code). `make extract` writes the table as
`assets/levels/horizon_blocks.txt`. Two things are still open: the boss
levels' horizon cells start around 0x79C, past the table, and `horizon_c`
holds values up to 42132 (level 17's is 32 × 32), so it is probably not a
horizon of the same kind.

On screen, `ovl_a_render` places up to three layers of horizon art line by
line (`[0x020042A4+0x24]`, 0 to 2, picks the arrangement): the first
through `ovl_a_horizon_lines` (an affine layer: per-line reference points
in the buffer at `0x02000820`), the other two through per-line vertical
offsets. Each layer's art is 80 lines tall with its top at a line worked
out from the horizon's height (plus, in some arrangements, a term from a
camera angle), and its bottom on
the horizon, where the ground starts; above the art the first layer
repeats its top line. `overhead_camera.ips` moves the art down
([`patches/README.md`](../patches/README.md#overhead_cameraips-the-camera-looks-down-on-the-plane)).

## Hit polygons (`hits`)

The ground is divided into polygons; `hits_floor_type` finds the one under a
racer (a 32 × 32 grid of masks first, then `point_in_poly`).

```
u32 count
s32 min x, max x, min z, max z          the play area
polygon[count]:
  u8  drag, kind
  s16 x, z                              first vertex
  s16 min x, max x, min z, max z        box
  u16 n                                 vertices
  u32 xmask, zmask                      grid cells the box covers
  s16 dx, dz [n]                        next vertex = this one - (dx, dz)
```

The box, masks and deltas follow from the vertices: for all 1001 polygons
of the 21 lists, recomputing them gives the same bytes. So `make extract`
writes only what matters (`assets/levels/NN/hits.txt`, `tools/hits.py`):

```
area 512 2400 192 3040
poly 0 0  640,1920 632,1720 624,1528 744,1528 752,1712 760,1920
```

and the build computes the rest. `drag` slows a racer down while it flies
over the polygon: `act_player` lowers the top speed by
drag × (7 − item level) × a constant >> 8 during the race (values 0, 64,
80, 96, 120, 128, 160, 200 occur; most of the track is 0). `kind` (0–9) is
stored in obj+0x144. Levels 4 and 8 each have a polygon with a single
vertex, which can never contain a point.

## Track edges (`edges_in`, `edges_out`, `edges_in_rev`, `edges_out_rev`)

The walls that keep the planes on the track: `playerInit` takes the inside
and outside lists (`+0x44`/`+0x48`, or `+0x4C`/`+0x50` in Reverse) and
`player_track_edges` keeps the plane between them. It allows at most 99
inside edges ("not enough edge mask space for %d inside edges"). The battle
arenas have only an outside edge. `make extract` writes each list as
assembly with the `track_edge` macro (`tools/edges.py`); all 84 lists are
accounted for exactly.

```
u32 count
edge[count]   13 words:
  s32 nx, nz, d         the edge's line (normal of length 256)
  s32 cx, cz, cd        a second line, across the edge at its corner
  s32 x0, z0, x1, z1    the segment, << 8; each edge starts where the
                        previous one ended
  s32 dx, dz            its direction, 16.16
  u16 next, prev        neighbouring edges (the list is a loop)
```

The constants `d` and `cd` were computed from the exact normals, but the
game tests a position with the stored normals, which are rounded to whole
numbers. At coordinates of a few thousand that moves each line by up to 16
units, so the lines do not meet exactly at the corners, and in tests planes
sometimes slipped through the gaps (thousands of units, on 6 and 7 Reverse).
The 2001-style hack's `wide_courses.ips` recomputes them from the rounded
normals and moves the walls outward
([`style_2001.md`](style_2001.md#course-width)).

## Flyby camera path (`flyby`, `flyby_rev`)

The camera path of the course flyby before a race (and the debug menu's
Flyby). `camera_op_set(1)` passes it to `cam_path_load` (`+0x58` in Reverse
and in the flyby editor's mode 4), and `cam_path_eval` flies the camera
along it as a cubic spline. `make extract` writes it with the `flyby_point`
macro (`tools/flyby.py`); all 42 lists are exact.

```
s16 count
point[count]   s16 x, y, z; s16 pitch, yaw; s16 speed (128)     (12 bytes)
s16 0          padding
```

Checked in mGBA: with every point of Steamy Swoop's path raised by 150, the
flyby before the race looks down on the course from higher up.

## Chase camera

During a race the camera object (`gCamera`, `0x0200436C`, class 3) follows
the local player with `camera_chase`, every frame from `act_camera`:

* it stays 9000 behind the racer along its heading (`0x2328` in the literal
  pool, plus 9000 × racer `+0xCC` / 65536, which was 0 in every test), with
  a sideways lag that eases towards a quarter of the turn rate (`+0xB0`);
* its y is `gCamHeight` (`0x02023F70`) plus racer `+0xC8` and `+0xD4` (both
  0 in every test). It does not follow the plane's altitude: climbing (DOWN)
  lifts the plane up the screen, diving (UP) lowers it;
* its pitch eases (1/16 per frame) towards `gCamPitch` (`0x02023F6C`) plus
  racer `+0xD0`, limited to ±2000 (`movs r6, #0xFA; lsls r3, r6, #3`).

`init_camera` sets `gCamPitch` to 844 (about 4.6° down) and `gCamHeight`
to 3328. Measured in mGBA on Steamy Swoop: 9000 behind and 1280 above the
plane. The boss races use the first branch of `camera_chase` (the player's
`player_boss` plane, class `0x32`, or the boss, `0x35`): the same distance
and pitch, and `gCamHeight` alone for y.

For comparison, the 2001 build's chase camera (`set_camera_from_player`)
was measured in the same units at about 9000 behind and 2700 above the
plane, pitched about 2550 (14°) down. The 2001-style hack
([`patches/overhead_camera.s`](../patches/overhead_camera.s)) moves the
2003 camera there.

## Race-start camera swing (`camera/race_start`)

When the flyby ends (or START skips it), `camera_race_start` puts the camera
behind the player (`camera_chase`), clears the camera path and builds a new
one from 9 points shared by every course: positions from `gRaceStartCamPos`
(`0x0884E25C`) and view angles from `gRaceStartCamLook` (`0x0884E2C8`), both in
the player's own frame (x sideways, y up, z forward). Two more points come
from where the chase camera is at that moment, and `cam_path_start` flies
the spline. In the game the camera starts 32 units in front of the plane
looking back at it, holds there for the first five (identical) points,
then swings round the side and up into the normal view from behind, just
before GET READY. `make extract` writes the points to
`assets/camera/race_start.txt` ([`tools/startcam.py`](../tools/startcam.py));
raising the first five points' `y` from 256 to 2048 raises the camera in
the opening shot, as expected.

## Camera and autopilot points (`camera*`, `autopilot*`)

Both are lists of points, written by `make extract` with the `path_point`
macro (`tools/points.py`); all 84 lists are accounted for:

```
u32 count
point[count]   s16 x, y, z; s16 next; s16 a, b       (12 bytes)
```

The camera's lists loop (`next` of the last point is 0); an autopilot path
runs to its end. `a` takes small values (0–9) and `b` is almost always 0;
neither is known yet. Steamy Swoop's autopilot path is empty forwards and
has four points in Reverse; levels without an autopilot booster have none.

## Checkpoints (`checkpoints`, `checkpoints_rev`)

Laps are counted with checkpoint lines. `make extract` writes them as
assembly (`assets/levels/NN/checkpoints.s`, `tools/checkpoints.py`), one
`checkpoint` macro per line; every byte of the 42 lists is accounted for.

```
u32 count
checkpoint[count]   s16 x, z; s16 next, prev; s16 nx, nz; s32 d   (16 bytes)
```

`x, z` is a point on the line, `nx, nz` its normal (length 256) and
`nx·x + nz·z + d = 0` on the line (true for every entry). `next` and `prev`
link the checkpoints into a loop. Checkpoint 0 is the start/finish line.
`init_race_monitor` gives each racer checkpoint 0's `prev` as its last one
(obj+0x11A), so the first line it must cross is the finish.
`race_check_checkpoint` sees a racer cross the next line when the sign of
`nx·x + nz·z + d` changes between last frame's position and this frame's,
and `race_update_progress` counts laps from that. The four battle arenas
have no checkpoints (count 0). Steamy Swoop has 22.

## Cups and courses

`gCourses` (`0x08051D40`) has 48 course records of 0x2C bytes:

| Offset | Meaning |
|---|---|
| `+0x00` | name (front-end text number) |
| `+0x04` | level (the level header number, 1–33) |
| `+0x08` | 1 = the level is run in reverse |
| `+0x0C` | palette |
| `+0x10` | sky gradient |
| `+0x14`, `+0x18` | track map (Rare sprite) and its palette, for the track-select preview |
| `+0x1C`, `+0x20` | theme icon (Rare sprite) and its palette |
| `+0x24`, `+0x28` | number of icons, and their (x, y) positions on the map preview (0–64; `assets/levels/tracks/NN_icons.s`, `map_icon` macro) |

Courses 0–15 are the 16 race levels; 16–31 are the same levels in reverse,
under their own names (Steamy Swoop → Monkey Rift, Icy Passage → Tundra
Tumble, …); 32–35 are the battle arenas (levels 21–24); 36–47 are the four
boss courses three times, on levels 17–20, 26–29 and 30–33. Level 25 is in
no course (`docs/unused.txt`).

`gCups` (`0x08051654`) has 8 cups of 6 words: the name, the four course
numbers and a number from 0 to 7 (an order):

| Cup | Courses | Order |
|---|---|---|
| Klap Trap Kup | 0–3 | 0 |
| Kritter Kup | 4–7 | 3 |
| Klump Kup | 8–11 | 6 |
| K.Rool Kup | 12–15 | 7 |
| Dixie Cup | 16–19 | 1 |
| Diddy Cup | 20–23 | 2 |
| Funky Cup | 24–27 | 4 |
| Donkey Cup | 28–31 | 5 |

`cup_start` starts the first race of the cup in `gGameSetup+0x28`. It clears
the eight racers' points (`+0x2C`, 8 halfwords), stores the course
(`+0x84`), its level (`+0x86`) and the reverse flag (`+0x02`), then calls
`game_init`. After each race `cup_next` either starts the next of the four
races (`+0x2A` counts them) and returns 0, or ranks the racers by points.
A player in the top three gets a trophy, 3 − place (4 with 36 points),
kept as the cup's best in `+0x6C + cup`; a gold also sets `+0x78 + cup`.
The save is then written and `cup_next` returns 1. With no trophy it
returns 2.

## Boss races

`game_init` takes the boss branch when `gGameSetup+0` (the mode) is 3: it
calls `ai_boss_init_1` (the boss, class 0x35 `comp_boss`, AI state
`gBossAi`) and `ai_boss_init_2` (the player's plane, class 0x32
`player_boss`, `gPlayerBossAi`). To start one in mGBA from a saved race:
write 3 to `gGameSetup+0`, a boss course and its level to `+0x84`/`+0x86`
(course 36 and level 19 is Boss Bop), then `0x080004B9` (`game_init`) to
`gStateFunc`. START skips the flyby. The boss moves forward while weaving
(`boss_weave`) and bobbing (`boss_bob`) and fires orbs at the player.
