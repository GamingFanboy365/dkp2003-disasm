# Objects

Everything that moves in a race is an object: the racers, items, zingers,
boosters, trackside props, HUD elements, cameras. The code is `object.c`
(`asm/object.s`) and one `act_*.c` file per class.

## Memory

`obj_reset_all` (at the start of each race) clears object RAM and sets up
fixed 0x140-byte objects:

* `gRacerObjects[0..7]`: the 8 racers, in fixed slots at `gObjRacerPool`
  (`0x0200438C`);
* 246 more on `gObjFreeList`, linked through `+0x04`.

`obj_new(class)` pops a free object and stores the class; it prints
"failed to allocate object, class=%i" when none are left.
`obj_spawn_level_object` creates the objects of a level's object list.
`obj_free` queues an object on `gObjDeleteList` ("object delete list
full"); `obj_flush_deletes` frees the queued objects every frame, and
`obj_free_all` frees everything at the end of a race.
Live objects are kept on lists: `gObjProcessList` (updated every frame,
`obj_add_process`/`obj_remove_process`), two draw lists (`gObjDrawList`, `gObjDrawList2`; `obj_add_draw`,
`obj_remove_draw`), drawn by `obj_draw_all` in IWRAM, and the hit lists (`obj_add_static_hit`,
`obj_add_vector_hit`, `gObjStaticHitList`).

## Sprites

`obj_setup_sprite(obj, sprite, flags)` gives an object a sprite slot in
`gSprites` (256 slots of 0x18 bytes, `spr_init`) and stores its number in
`obj+0x5A`. The slot gets the graphics (a Rare sprite container) and the
palette of entry `sprite` of the sprite table (`0x08713650`). With flag 0x10
a second slot is chained to it through `gSpriteNext`: the object's shadow,
sprite table entry 43, a flat grey oval, marked with 0x80 in `+0x06`.
`spr_set_shadow_size` makes the shadow 3/4 of the sprite's size, and
`spr_hide_shadow` removes it (collected Kong letters and silver coins).
`spr_free_chain` returns the slots, and `spr_release_anim` drops the
slot's animation player.

Animations run in `gAnims`, 128 players of 0x20 bytes: a script pointer
(`+0x00`), the current frame (`+0x08`), a timer (`+0x0C`), the position in
the script (`+0x10`), the frame delay (`+0x14`) and a user count (`+0x1C`).
`anims_update` counts each timer down; when it runs out, the next script
byte is either a frame number or 0xFF followed by a command (0–4). In
double-speed mode the delays are halved. `anims_clear` empties the table and
`anim_get(slot, owner, script)` gives a sprite slot a player (sprites of
the same object running the same script share one). The script comes from
the sprite table's third word; 40 of the 152 entries have one.

Script bytes (`tools/anim.py`, `make extract` writes them to
`assets/graphics/sprites/anims.s` with the `anim_*` macros):

| Bytes | Macro | Meaning |
|---|---|---|
| `n` (< 0xFF) | `anim_frames n` | show frame n for the current delay |
| `FF 00 s16` | `anim_goto label` | continue at the address of the s16 plus s16 |
| `FF 01 n` | `anim_delay n` | frames per animation frame |
| `FF 02` | `anim_stop` | stop |
| `FF 03` | `anim_done` | set flag bit 0 (before a held last frame) |
| `FF 04` | `anim_restart` | clear flag bit 1 (set by `anim_stop`) |

A typical script plays frames 0–4, marks itself done and loops on frame 5.
Three scripts in the block are not used by any sprite. The object then goes
on one of the two draw lists, linked through `obj+0x0C`/`+0x10`.

## Particles

Sparks and debris are not objects but particles: `gParticles`, 64 entries
of 0x20 bytes (`x, y, z, vx, vy, vz, life, flags`). `particle_new` takes a
free one; `particles_update` (every other frame, from `game_process`) moves
them, counts their life down by 2 and frees them when it runs out. Flag
0x400 adds gravity and 0x800 makes them bounce off the ground. Their
graphics are sprite table entry 42, small sparks, debris and stars in
several colours. The pellet, the zingers and the player make them.

## Classes

The class table at `0x08713FD0` has 16 bytes per class:
`{ init, act, react, free }` (Thumb function pointers). Class numbers go
up to 0x39 (`CLASS_NUM`; `obj_new` asserts `c < CLASS_NUM`). `init_*` runs
once when the object is created; `act_*` runs every frame; `react_*` runs
when something hits it (`obj_check_hits`); and `free_*` runs when it is
freed. Their names come from the debug strings and the class table
(`tools/class_table.py`).

## Fields

Established from the code (the asserts name some of them):

| Offset | Size | Meaning | Evidence |
|---|---|---|---|
| `+0x00` | u16 | flags (`OV_FLAGS`): `0x10` = `OF_DRAW` | `obj_add_draw` asserts `~OV_FLAGS(o) & OF_DRAW` and tests bit 0x10 |
| `+0x02` | u8 | class | `obj_new` |
| `+0x04` | ptr | next object in a list (free list, process list) | `obj_reset_all`, `obj_new` |
| `+0x24`, `+0x28`, `+0x2C` | s32 | position x, y, z, with 8 fraction bits | `obj_spawn_level_object` stores the object list's x, y, z shifted left by 8 |
| `+0x30`, `+0x34`, `+0x38` | s32 | a second position (follows `+0x24`..), probably last frame's | moves with the position |
| `+0x3C`, `+0x40`, `+0x44` | s32 | velocity x, y, z | `ai_update` writes them from `sin_fx`/`cos_fx`; `planePlayer` for the player |
| `+0x50` | s32 | speed | A (accelerate) raises it; written by `planePlayer` |
| `+0x54` | s32 | heading in the top 16 bits, pitch in the bottom 16 (16-bit angles) | LEFT/RIGHT change the top half, UP/DOWN the bottom; written by `planeControl` |
| `+0x6C`..`+0x80` | s32 | bounding box: x, y, z each minus and plus the hitbox size | `obj_set_hitbox`; moves with the position |
| `+0x84`, `+0x88`, `+0x8C` | s32 | position before this frame's move | `obj_update_sweep_box` and the swept hit tests (`hit_test_spheres`, `hit_test_cylinders`, `hit_test_vectors`) go from here to `+0x24` |
| `+0x64`, `+0x68` | u32 | which of 32 x and 32 z grid cells the swept box covers | `obj_update_sweep_box`; a quick reject before the hit tests |
| `+0x5C`, `+0x5E` | u16 | hitbox radius and height | `obj_set_hitbox`, `hit_test_cylinders` |
| `+0x4C` | s32 | vertical speed | −0x28 diving (UP), +0x28 climbing (DOWN); written by `plane_vertical_speed` |
| `+0xB0` | s32 | turn rate | LEFT/RIGHT; written by `plane_turn` |
| `+0xB8` | s32 | bank | +0x1F turning left, −0x21 right; written by `plane_bank` |
| `+0xF4` | s32 | roll (lean) of the plane model, also copied to the low half of `+0x58`; eases toward the `gBankSteps` value | doubling `gBankSteps` raised its peak in a held turn from 8960 to 14080 |
| `+0x0C`, `+0x10` | ptr | draw list links | `obj_setup_sprite` |
| `+0x5A` | u16 | sprite slot in `gSprites` | `obj_setup_sprite` |
| `+0x9C` | ptr | the class info record it was made from | `obj_spawn_level_object` |
| `+0xA0` | u32 | racer flags; bit 0 = holds a weapon; `0x80` hit; `0x1000` invincible (`racer_start_invincible`; hits are ignored while `0x1180` is set); `0x8000` finished (`racer_finish`); `0x40000` out of a battle; `0x2000`, `0x100`, `0x200000` switch `ai_wobble`/`plane_wobble` and `ai_ease_offsets`/`plane_ease_offsets`; `0x800000` on autopilot (`plane_autopilot`); `0x01000000` = went through a zipper | the zinger-buzz reproduction and fix, `ai_wobble`, `ai_ease_offsets` |
| `+0xA8` | u32 | racer state: 2 = finished | `racer_finish`; `act_player` then calls `racer_ai_drive` |
| `+0xFE` | u16 | invincibility timer: 300 frames and more with the item level | `racer_start_invincible` |
| `+0x108` | u32 | racer weapon slot; weapon type in bits 16+ (3 = red zinger) | the zinger-buzz reproduction |

CPU racers also have a 0x158-byte AI state each (`gAiRacers`, 8 of them),
passed with the object: `ai_update(obj, ai)`. A breakpoint in mGBA shows
racer 2 as `obj = 0x0200460C` (`gObjRacerPool + 2 * 0x140`) with
`ai = 0x0202375C` (`gAiRacers + 2 * 0x158`).

The player's fields were found by holding each button from a saved race
state, comparing the object with a run without input, and then running
`watch <address>` in `tools/emu/dkprun` to find the instruction that writes
the field. UP dives and DOWN climbs (`+0x28` falls with UP), A accelerates,
and B fires.
`tools/emu/stepprof.py` does the same per function: it stops at the
function during a race with a button held and prints what the call
changes.

## The race clock and laps

The race monitor (class 6, `act_race_monitor`) owns the clock: its `+0xA8`
counts frames, 2 per game tick, whenever the race phase `gGameSetup + 0x8C`
is above 6 (from GO on, and it keeps counting after the finish). Each racer
object has the lap it is flying at `+0x11F` (1 to 3, then 4). When a racer
completes lap *n*, `race_update_progress` stores the clock, corrected for
how far past the line the racer is, in `gGameSetup + 0xB0 + (racer × 10 + n)
× 4`; entry 0 is the first crossing of the start line. The time sheet
(`fe_timesheet_draw`) prints entry 1 as Lap 1, the differences as Laps 2 and
3, and entry 3 as the Race time. The marks are not cleared when a race is
restarted. Nothing in the HUD shows the clock during a race.

## Stunts and boosts

The player's racer data (`gRacerData`, 0x208 bytes per racer, passed to
`planeControl`/`planePlayer` as the second argument) has two state fields,
mapped by holding buttons in mGBA from a saved race (screenshots of each):

| `pd+0x54` | Stunt | Started by | Handler |
|---|---|---|---|
| 0 | none | | `plane_vertical_speed` |
| 1 | barrel roll | L + LEFT/RIGHT | `plane_roll` (`+0x58` roll speed, `+0x5C` angle; about 40 frames) |
| 2 | loop | L + DOWN | `plane_loop` |
| 3 | knocked down | `player_hit` | `plane_hit_tumble` |
| 4 | spin | `player_hit_spin` | `plane_spin` |
| 5 | automatic stunt | a blue booster (`+0x78`) during boost stage 2 | `plane_booster_stunt` |

L + UP and R with a direction do nothing in this build.
The 2001 build starts its roll and loop with L or R pressed twice quickly
and a direction held; `barrel_roll.ips` makes the 2003 roll steady and
locks the heading during it, as in 2001
([`style_2001.md`](style_2001.md#barrel-roll)).

`pd+0x24` is the boost (`plane_boost_update`): 1 through the booster ring,
2, 3 with the flame trail (the `turbo` object, class 0x25), 4 at the end.

The input block (`0x02004224`) holds the keys at `+0` (held) and `+2`
(new), the steering at `+4` (−0x100 left, 0x100 right) and the pitch at `+8`
(0x100 down).

## Steering

LEFT/RIGHT do not turn the plane directly. The racer data holds a
steering amount at `pd+0x98` (16.16, ±1.0 at full lock) that moves toward
the stick by the character's `turn_response` (`pd+0x1E8`) every frame;
holding LEFT from straight flight it reaches 65535 after about 20 frames.
Two 156-byte step tables then turn that amount into motion. Each has 13
entries of `{low, high, value}` covering −1.5..+1.5 in bands, with an
exact-zero entry in the middle; the code scans all 13 and keeps the
value of the band the amount falls in:

| Table | Read by | Values | Effect |
|---|---|---|---|
| `gTurnSteps` (`assets/handling/turn_steps.txt`) | `plane_turn` | ±96..±384 | heading change per frame |
| `gBankSteps` (`assets/handling/bank_steps.txt`) | `plane_bank` | ±1706..±10240 | bank target, kept in `pd+0xA8`; the roll at `+0xF4` eases toward it |
| `gBossPlayerSteps` (`assets/handling/boss_player_steps.txt`) | `player_boss_advance`, `_bank`, `_pitch` | ±170..±1024 | the same for the player in boss levels |

Checked by building ROMs with one table doubled and holding A+LEFT in
both: doubling `gTurnSteps` doubled the turn over 40 frames (8102 →
16217 heading units) and left the roll alone; doubling `gBankSteps` left
the heading alone and only deepened the lean. `plane_bank` also compares
the target with exact table values (±10240, ±6824) to pick its easing
cases, so edited values should keep the same set of numbers.

## Items

A racer's item slot is `+0x108` (weapon type in bits 16 and up); B uses it
(`weaponManager`). Barrels pick the type with `weaponAllocate`
(`weaponbossAllocate` in boss levels) from a table of weights by the racer's
*item level*, which is its current race position (`gGameSetup+0x98+racer`,
0 = leader). Each table has 9 rows (item type 0–8) and 8 columns (positions)
of s32 percentages: the code rolls a random number and walks down the
racer's column adding `weight * 65536 / 100`, so every column adds up to 100
(both versions assert that an item came out). `weaponInit` picks the table
for the mode (`gItemOdds`) and prints which one; `weaponbossInit` picks one by
the cup's boss (`gBossItemOdds`). `make extract` writes them as
`assets/items/odds_*.txt`, one line per item with each column's total
([`tools/odds.py`](../tools/odds.py)):

| Table | Used for | Notes |
|---|---|---|
| `gItemOddsSingleCup`, `MultiCup`, `Versus2P`/`3P`/`4P` | cups and versus races | five identical copies (below) |
| `gItemOddsCranky` | Cranky Challenge | 2 positions; Blue Buzz 10 % for the leader, 35 % behind |
| `gItemOddsBattle2P`/`3P`/`4P` | battles | no Blue Buzz; no lightning with 2 players |
| `gBossItemOddsKlapTrapDixie`, `KritterDiddy`, `KlumpFunky`, `KRoolDK` | boss races | four identical copies: the leader gets Zingers, three Zingers, invincibility or lightning (25 % each); the one behind gets Pink Buzz, three Pink Buzzes, TNT, invincibility or lightning (20 % each) |

In boss levels `weaponbossManager` uses the same type numbers, but Blue Buzz
(8) does nothing, invincibility and lightning only work for the player, and
type 11 is the boss's own shot (`weaponboss_fire`). The shot's speed is twice
`gBossShotSpeed[character +0x70][difficulty]` (`items/boss_shot_speed.txt`):
1300 at difficulty 0, 1100–1200 at 1, 1000 at 2.

Checked in mGBA by putting each type in the
player's slot in a saved race and pressing B:

| Type | Item | What happened |
|---|---|---|
| 1 / 2 | Zinger, three Zingers (`weapon_fire_yellow_zinger`, class 0x15) | a Zinger about 10 units behind the plane; 2 counts down 2 → 9 → 1 |
| 3 / 4 | Pink Buzz, three Pink Buzzes (`weapon_fire_red_zinger`, class 0x16) | fired ahead at the racer in front; 4 counts down 4 → 10 → 3 |
| 5 | TNT Barrel (`weapon_drop_tnt_barrel`, class 0x22) | thrown about 20 units ahead; about 30 frames later the user is boosted (speed about 820 → 1790) and gets the zipper flag `0x01000000` |
| 6 | invincibility (`racer_start_invincible`) | invincible flag, speed 811 → 956 at once |
| 7 | lightning (`weapon_cast_lightning`) | a lightning object (class 0x24) at a racer far ahead |
| 8 | Blue Buzz (`weapon_fire_blue_zinger`, class 0x17) | overtook the 4th, 3rd and 2nd placed racers and reached the leader in about 160 frames |

Cup and versus weights (1st to 8th place): Zinger 30 15 5; three Zingers 20 5; Pink Buzz
25 20 10 5; three Pink Buzzes 15 15 20 20 10; TNT 10 10 30 30 30 20 20 10;
invincibility 0 0 10 30 40 70 60 50; lightning 0 0 0 0 5 10 20 40; Blue Buzz
0 35 25 15 15. See also [`wiki/Barrel.md`](../wiki/Barrel.md).
