# Patches

Every patch here is for the original ROM (SHA1
`0cb385781742c25bf9d4cbeae8e83f7750af48db`) and changes different bytes from
the others, so they can be applied alone or together, in any order
(`debug_menu.ips` and `debug_menu_select.ips` are alternatives: use one).
`make patch` rebuilds them all.

| Patch | In the repo | What it does |
|---|---|---|
| `fix_sound_loop.ips` | yes | bug fix: endless zinger buzz |
| `no_agbprint.ips` | yes | boots on flash carts |
| `fix_tied_places.ips` | yes | bug fix: two racers with the same time no longer share a place after a race |
| `dkp2003_fixes.ips` | yes | the three above in one patch (result SHA1 `3e44039671e91eb2b0f112d6f6f9f34990e729a2`) |
| `debug_menu_select.ips` | yes | hold SELECT while booting for the hidden debug menu |
| `no_version_number.ips` | yes | removes the "22" from the options and language screens |
| `podium_tiles.ips` | yes | the unused cup podium's picture comes out right |
| `debug_menu.ips` | yes | always boots into the debug menu (for study) |
| `pause_menu.ips` | built locally | readable pause menu: title and options (holds game graphics) |
| `restore_code.ips` | yes | the fuller restore's new code: a working options menu, a Time Trial clock, the podium's place after a cup, the debug menu's Level item (below) |
| `podium_motion.ips` | built locally | the podium's racers stay on their steps (holds game data) |
| `accent_glyphs.ips` | built locally | the letters ç and ñ for the menu fonts (holds game graphics; needs `restore_code.ips`) |
| **`dkp2003_restore_conservative.ips`** | built locally | **the conservative restore** (below) |
| **`dkp2003_restore_fuller.ips`** | built locally | **the fuller restore** (below) |
| `overhead_camera.ips` | yes | the race camera looks down from above, as in the 2001 build |
| `barrel_roll.ips` | yes | the barrel roll is a steady sideways dodge, as in the 2001 build |
| `wide_courses.ips` | built locally | the courses' invisible walls moved outward (holds game data) |
| `auto_return.ips` | yes | a plane that hits the edge of the course is flown back onto it, as in the 2001 build |
| **`dkp2003_2001style.ips`** | built locally | **the 2001-style races hack** (below; separate from the restores) |

## The conservative restore

`dkp2003_restore_conservative.ips` is one patch with everything that fixes
or reconnects what the ROM already contains, and changes nothing else:

1. `fix_sound_loop`: the endless zinger buzz;
2. `no_agbprint`: boots on flash carts;
3. `pause_menu`: the pause menu's title and options are readable;
4. `debug_menu_select`: the complete but unreachable debug menu opens when
   SELECT is held during boot;
5. `no_version_number`: no "22" build stamp on the options screens;
6. `podium_tiles`: the unused cup podium, which the debug menu's Cup Win
   item opens, is no longer garbled.

Result SHA1: `67975319c69be83aec5635003ba26842a3eac4fd`. Checked in mGBA:
from power-on through the menus into a race the screens are the same as
with the fixes alone, except for the missing "22"; saving still works.
It is not committed because it contains `pause_menu.ips`.

## The fuller restore

`dkp2003_restore_fuller.ips` is the conservative restore plus new work that
finishes what the prototype left unfinished. Most of the new work is one
patch, `restore_code.ips`: this project's own code (`restore/`), compiled
for the GBA and appended to the end of the ROM by `tools/build_restore.py`,
with hooks from the game's code (`restore/hooks.s`). It also removes the
"22" (so `no_version_number` is not part of the fuller restore). The other
pieces are `accent_glyphs.ips`, `podium_tiles.ips` and `podium_motion.ips`.
Result SHA1: `d7fa21f24d1921a2c8a22e9128ec9a446181572e`; the ROM grows by about 60 KB (the new
code, then two font copies and the podium's tables at fixed offsets).

The initials screen keeps its 32 symbols (A to Z and 0 to 5): the save
stores each initial in 5 bits.

### A working options menu

In the original, most options entries are test wiring: Sound opens the
initials screen, Multiplayer Weapons the YOU WIN screen and Ghost the
credits ([`docs/frontend_states.md`](../docs/frontend_states.md)). The game
has what real versions need but never built the screens. This patch does:

| Entry | Now |
|---|---|
| Sound | a SOUND screen: Music and Effects, 0 to 16 each, changed with LEFT/RIGHT and heard at once |
| Multiplayer Weapons | On / Off, toggled in the list (A, LEFT or RIGHT). Off: barrels give no items in the multiplayer modes |
| Ghost | On / Off. Off: Time Trial records and shows no ghost |
| Clear Scores | asks first: a CLEAR SCORES screen with No (selected) and Yes |
| initials screen | once three initials are entered, the prompt reads "A: OK   B: Delete" |
| Language, Secret | unchanged |

How it is built: `restore/options.c` is new code, compiled for the GBA and
appended to the end of the ROM (`tools/build_restore.py`); `restore/hooks.s`
connects it. It reuses the game's list screen by adding two modes to its
mode table, replaces `fe_get_text` with a version that also knows the new
strings, and runs a hook each frame where the "22" was drawn. The Music and
Effects levels drive the engine's own master volume and balance
(`sound_set_master`, which nothing called). The four settings are kept in
unused bytes of the save image (`0x20`: `A5`, music, effects, flags), so they
are saved, loaded and checksummed with the rest of the save; a save without
them gets the defaults (16, 16, both On). Three small stubs sit in
`fe_text_draw_font`, which nothing calls: the boot hook that applies the
saved levels, the Ghost test in `ghost_start`, and the weapons test in
`weaponAllocate`.

Checked in mGBA: every entry; the levels reach the engine (Music 11 and
Effects 13 give master 13, balance 2) and survive a power cycle; Ghost Off
stops the Time Trial recorder; Clear Scores "No" keeps and "Yes" clears what
the original cleared; from power-on into a race the screens match the
conservative restore. **Not tested:** real multiplayer. The weapons switch
was only checked by setting the game's mode value during a single-player
race (items stopped with the switch off, and single-player modes were not
affected), and none of this has run on hardware yet.

### A clock in Time Trial

The original shows no time during a time trial; the times only appear on
the sheet afterwards. The game does keep the time: the race monitor object
counts frames at `+0xA8` from GO and stores it at the end of each lap
(`gGameSetup + 0xB0`, 10 words per racer), and the sheet's Race time is the
third of those marks. But the HUD has no object for it, and no sprite set
with all ten digits (the position sprite has 1-8, the lap counter 1-3).

`restore/timer.c` adds the clock, `M:SS.HH` at the top right, in Time Trial
only. The menus' medium font is stored in the same sprite format the race
engine draws, so the clock is seven ordinary HUD objects, each pointed at
one glyph of that font and its palette. They are objects of the crosshair
HUD class, whose per-frame function is empty, created from
`init_race_monitor` and updated from `act_race_monitor`. Once the race is
over (the racer's lap byte `+0x11F` reads 4) the clock shows the final lap
mark, the same number the time sheet prints, instead of the counter, which
runs on.

Checked in mGBA: the clock starts at GO and matches the counter (the
picture trails it by about four frames); with a finished race simulated in
memory it freezes on the final time; a restarted race starts from zero
although the old marks stay in memory; and cup races are unaffected. A full
three-lap time trial was not flown in the test.

### The letters ç and ñ

The language list shows "Fran ais" and "Espa ol": the text has both
letters (codes `0x4B`, `0x4C`), but the fonts' glyph tables give them no
glyph. A font's sprite container cannot grow where it is, so
`accent_glyphs.ips` (`tools/glyph_patch.py`) appends a copy of the medium and
of the small font in which the frame of `c` has a cedilla and the frame of
`n` a tilde, drawn in the font's own colours, and gives the two codes the
frame numbers `0xF0` and `0xF1` in each glyph table, with the widths of `c`
and `n`. `restore/glyphs.c` draws those two frames from the copies. It
hooks `fe_spr_draw`, which draws a text into a sprite once: that is how the
language list is made, and the list holds the game's only ç and ñ. Text
drawn glyph by glyph each frame (`fe_text_draw`) still skips the two codes.

The patch is built from your ROM and not committed, because the copies are
the game's font graphics; only the added marks are new. Checked in mGBA:
the list reads "Français" and "Español".

### The cup podium

The game has a complete podium scene that only the debug menu opens
([`docs/debug_menu.md`](../docs/debug_menu.md)). Three things kept it from
being shown, and the fuller restore deals with each:

1. **The picture is garbled** in the game. `podium_tiles.ips` (also in the
   conservative restore): `fe_cups_win_init` copies its tiles from 2 bytes
   too far along; the patch corrects the address and the step back to the
   tile count. The graphics themselves were always complete.
2. **The racers leave their steps.** `podium_motion.ips`
   (`tools/podium_patch.py`): each sprite's motion tables only cover part of
   the scene, and the frame counter runs past their end. The patch appends
   25 longer tables (512 frames) and points the scene at them. Every
   original frame is kept. After a racer's last original frame it keeps its
   place and its rocking dies away to upright, a continuation that is new;
   sprites that are not on stage are parked off-screen.
3. **Nothing leads to it.** `restore/podium.c` (in `restore_code.ips`) gives
   it a place in the cup flow: FINISHED banner, podium, trophy screen. The
   podium already ended the way the trophy screen does, with A.

Checked in mGBA: the scene from the debug menu, and the flow from the end of
the FINISHED banner (set up in memory) through the podium to the trophy
screen and the credits picture. A whole cup was not played in the test.

## The 2001-style races hack

`dkp2003_2001style.ips` is a separate hack, not a restore: it makes the
2003 races look and play more like the 2001 build's. It is
`dkp2003_fixes.ips` (all three bug fixes) + the pieces below, for the original ROM.
None of them uses anything from the 2001 build except measurements
([`docs/style_2001.md`](../docs/style_2001.md) compares the two builds).
Result SHA1: `b80c894e3da087d9d1b893dc4db3d8c3f968a9cc`.

It changes different bytes from both restores, so it can be merged with
one: `python3 tools/merge_ips.py out.ips patches/dkp2003_restore_fuller.ips
patches/overhead_camera.ips --rom baserom.gba out.gba`.

### `overhead_camera.ips`: the camera looks down on the plane

The 2003 chase camera sits low behind the plane and looks almost level, so
the screen is mostly horizon and the plane is near the bottom. The 2001
build's camera is higher and looks down: the ground fills the screen, the
horizon is near the top and the plane is in the middle
([`docs/levels.md`](../docs/levels.md#chase-camera) has both measured).

* `init_camera`: pitch 2560 instead of 844 (about 14° down instead of
  4.6°), height 3104 instead of 3328 (see the next point);
* `camera_chase`: the pitch limit goes from ±2000 to ±4000, and the
  camera's height now follows three quarters of the plane's altitude
  (two stubs in `race_shutdown`, which nothing calls). Looking down from a
  fixed height, a plane that climbs would leave the top of the screen; now
  it stays in view, and a climb still shows as the ground falls away. At a
  usual altitude the camera is about 2700 above the plane, as in 2001.

* the background art: looking down, the horizon is about 20 lines from
  the top of the screen, and the art above it (up to three layers, each 80
  lines tall with its bottom on the horizon) showed only its bottom edge:
  tree tops and hills, no sky. Every layer's art now starts 40 lines lower
  (`ovl_a_horizon_lines` and the two other layers' code in `ovl_a_render`,
  in the overlay's ROM copy), and its bottom goes under the ground, so the
  strip shows sky above the scenery. The ground and the horizon line do not
  move. The extra instruction fits because max(x, 0) is now one `bic`
  instead of a compare and two moves.

The distance behind the plane is unchanged (9000, the same as 2001's).
The values are this project's tuning.

Checked in mGBA, all on Steamy Swoop unless named: a Time Trial from the
menus; from the debug menu, the flyby, the race-start swing, diving and
climbing, L and R, the pause menu, Boss Bother and Boss Brawl, and a race
finish (the last lap set in memory). Other courses were only seen while
tuning, with an earlier version of the values. The background art was
checked at the start of a race on all 16 courses, and climbing and diving
on two of them. Unchanged from the original: the
close view of the plane at GO and the plane drifting to the screen's edge
in hard turns in the boss races. Not tested on hardware.

### `barrel_roll.ips`: the barrel roll is a quick sideways dodge

The 2003 roll (L + LEFT/RIGHT, `plane_roll`) speeds up and slows down over
about 42 frames, and the plane keeps steering while it rolls. The 2001
roll turns at one steady speed for about 30 frames and the heading does not
change until it is over.

* the roll starts at a steady 2048 (`pd+0x5C`, 4096 of a full turn every
  game step: 32 frames) and its change (`pd+0x58`) is 0, so the sideways
  slide, 1/8 of the roll speed, is steady too;
* `plane_turn` and `plane_bank` are called through two stubs in
  `race_shutdown` (after `overhead_camera`'s) that skip them during a
  roll, so the stick does not turn or bank the plane; the invisible walls'
  push (`pd+0x14`) is still added to the heading, or a rolling plane could
  fly through a wall;
* the wobble at the end, from the square of the roll speed, is scaled with
  `>> 13` instead of `>> 5`, about the size it was;
* the boss races' copy (`player_boss_roll`, `act_player_boss`) gets the
  same start and wobble but keeps its steering.

The button stays L with a direction (the 2001 build wants L or R pressed
twice quickly). Checked in mGBA: rolls both ways in a race, the wobble
after them, Boss Bother and Boss Brawl, and a cup race with random input.

### `wide_courses.ips`: the courses' walls moved outward (built locally)

**Not in the repository:** the new walls are made from the game's own, so
`make patch` builds it from your `baserom.gba` with
`tools/widen_walls.py`; it is part of the 2001-style ROM. On each of the 16
race courses, in both directions:

* the outside wall moves outward and the island's wall inward by up to 96
  units, less where an island or strip would get narrower than 128, where
  the outside wall would come within 112 of the map's edge, or where an
  edge would get too shallow;
* the play area (hit-polygon header) grows to the ground map less 32 on
  each side, with the polygons' grid masks rebuilt;
* each edge's line constant is computed from the rounded normal the game
  uses, so the lines meet exactly at the corners (the original lines miss
  them by up to 16 units, which lets planes through in the stock game too);
* two tests in `player_track_edges`: at `0x08005B48` a wall of the first
  list also catches a plane whose last position was up to 16 units past
  its line (a plane crossing next to a corner was missed), and at
  `0x0800590A` a wall of the second list only catches a plane less than 64
  units past its line (a far edge across a bay of an island could catch
  the plane and steer it into the island).

Checked in mGBA with a random-flight test on all 16 courses both ways,
four seeds: planes got at most 34 to 70 units past a wall, where the stock
game reaches 34 to 98 when it does not escape (and escaped by thousands of
units on two courses); with the whole 2001-style hack, 34 to 49. The
computer racers completed at least as many laps as in the stock game on
every course, both ways. Details in
[`docs/style_2001.md`](../docs/style_2001.md#course-width).

### `auto_return.ips`: a plane at the edge of the course is flown back

In the 2001 build, a plane that flies into the edge of the course is turned
back towards the course by the game. In this build the invisible walls
turn a plane gently, along the wall and a little way in, and harder the
deeper it is, so a player who holds the stick outwards slides along the
wall. With this patch, a plane past a wall is turned towards the computer
racers' path (the node after the nearest path node) by at least a quarter
of the difference each frame, more than the stick can turn it the other
way; once it is back inside the wall, the player steers again. It uses
the wall's own heading, at the same strength, when the path's node is not
on the inside of the wall or is more than a quarter turn from the wall's
heading, and in boss races and battles, which have no path. The routine
is added past the end of the ROM (at `0x08BE0000`, clear of the fuller
restore's code); the two push blocks of `player_track_edges` call it
through their `ram_atan2` pointers.

Checked in mGBA with a pilot that always steers away from the path, on all
16 courses both ways for 1200 frames: planes got at most 3 to 34 units
past a wall (24 to 58 without the patch) and spent a third to a quarter
as long outside. In the random-flight test (three seeds) the furthest a
plane got past a wall was 43 to 54 units per seed, against 34 to 49
without the patch: the 54 is a barrel roll into the corner of an island,
which went 48 units in without the patch from the same moment, still
short of the 64 at which an island lets go. Details in
[`docs/style_2001.md`](../docs/style_2001.md#the-edge-of-the-course).

## `fix_sound_loop.ips`: endless zinger buzz after a zipper

Apply to the original ROM (SHA1 `0cb385781742c25bf9d4cbeae8e83f7750af48db`).
Result SHA1: `9afa37da01126426461207ab3833116da865020f`.

**Symptom:** a CPU racer's purple zinger gets you around the moment you fly
through a zipper, and a buzzing noise loops for the rest of the race.

**Cause:** a purple zinger (class 22, `act_red_zinger.c`) that is stuck to a
racer runs this every frame (`ROM 0x29A2C`, inside `sub_0802931C`):

```
if (victim.flags & 0x01000000)        // victim went through a zipper
    zinger_destroy(zinger, 0);        // stops the zinger's sounds, state = dying
                                      // BUG: falls through
if (zinger.buzz_handle == -1 && victim is the local player)
    zinger.buzz_handle = play(0xDD);  // "zinger on your plane" loop
```

The destroy call has just set the buzz handle to -1, so the code right after
it starts the loop again. The zinger is already dying, so nothing ever stops
that handle and it buzzes forever. It only happens to the local player,
because only they hear this buzz. The order doesn't matter: the zinger can
latch on first and you then take a zipper, or it can latch on while the
zipper flag is still set.

The blue zinger has the same check but exits after destroying itself, so it
is not affected.

**Fix (24 bytes at `0x29A2C`):** branch past the buzz-start code after the
destroy call. The `== -1` test is shortened to `adds r6,#1; beq` to make
room for the extra branch. No other behaviour changes.

**Verified** in mGBA with scripted input. On the original ROM the orphaned
sound 0xDD (221) was still playing 2,277 frames (about 38 seconds) after the
zinger was gone, when the run ended. On the patched ROM, with identical
inputs, it never starts, and normal zinger buzzes later in the run still play
and stop.

Rebuild: `make patch` (needs `baserom.gba`).

### Not included

While looking for this bug by reading the code, I found one more real defect
that is not patched here, because I could not show it causing anything
audible. In the gamesfx update (`ROM 0x1F3AE`), when a queued sound request
times out, its end callback is called with the context of hardware voice #3
(`ldr r0,[r6,#0x2c]`) instead of the request's own context
(`ldr r0,[r4,#0x3c]`).

## `debug_menu.ips`: boot into the hidden debug menu

Apply to the original ROM. Result SHA1:
`e7db2654a0b2dbf5c014e1f5bc45a7e4469ed4c6`. It can be combined with
`fix_sound_loop.ips`, because the two patches change different bytes.

The game still contains a working debug menu that nothing calls (see
[`docs/debug_menu.md`](../docs/debug_menu.md)). After the logos, the boot
code calls `fe_options_init(1)`, the language screen, with a `bl` at ROM
`0x1EE14`. The patch points that `bl` at `debug_menu_init` instead. The
menu's **New Frontend** item opens the normal title screen, so the rest of
the game stays reachable. Only the language screen is skipped at boot.

Tested in mGBA: it boots to the menu, and every item opens its screen.

## `fix_tied_places.ips`: tied places after a race

Apply to the original ROM. Part of `dkp2003_fixes.ips` and the 2001-style
hack; not in the two restores, which keep the original rules.

**Symptom:** on the FINAL TIMES screen after a cup race, two racers with
the same time both read "2nd" (the next one "4th"), and both get 2nd
place's points.

**Cause:** `fe_cups_scoreboard_init` sorts the racers by their finishing
position (`gGameSetup+0xA0`), then gives each row the row number as its
place (`0x0202D310`), or the row above's place when the two race times
(`gGameSetup+0xBC + racer * 0x28`) are equal. `fe_cups_scoreboard_process`
gives the points by that place (9, 6, 3 and 1 for 1st to 4th,
`gUnk_080517E0`). The finishing position has already put one racer ahead.

**Fix:** the branch for equal times (`0x0801A39C`) becomes a no-op, so every
row gets its own place, in finishing order. The standings by points still
share a place when the points are equal.

Checked in mGBA: a cup from the menus, replayed with and without the fix.
In the first race Funky Kong and Diddy Kong both finished at +01.36; with
the fix Diddy Kong reads 3rd and gets 3 points instead of 6, and the races
are otherwise the same.

## `no_agbprint.ips`: boot on flash carts

Apply to the original ROM. Result SHA1:
`b2c209b07a66cad0039d3b7d9e86c54eb5f5f244`. With `fix_sound_loop.ips` as
well (either order): `340c69771894bded9e753a7889ca07e0fc5c4c34`. It can
also be combined with `debug_menu.ips`; the three patches change different
bytes.

**Symptom:** the ROM runs in emulators but does not boot on real hardware
from a flash cart (reported on an EZ-Flash Omega).

**Cause:** the build still prints debug messages through Nintendo's
AGBPrint library, on every screen change and race start. The library keeps
its buffer in cartridge space at `0x09FE20F8` (protect register
`0x09FE2FFE`) and, when a message is waiting, `AGBPrintFlush` calls a
routine at `0x09FE209D` that only exists on the development hardware.
Emulators handle that area; on a flash cart the writes land in the cart's
own memory and register range, and the call jumps into whatever bytes are
there.

**Fix (12 bytes):** `bx lr` at the start of `AGBPrintInit`, `AGBPutc`,
`AGBPrint`, `AGBPrintf`, `AGBPrintFlush1Block` and `AGBPrintFlush`, so the
messages are dropped. A circulating "updated" dump of the September 2001
build has exactly this change to the same six functions, and boots on the
same cart.

**Checked** in mGBA: the patched ROM plays through the language screen,
title, menus and the flyby into a race. The screens match the unpatched ROM
apart from small timing shifts (the prints took CPU time). Confirmed on an
EZ-Flash Omega: the patched ROM boots and plays there. The build keeps two other debug-only paths that it never
takes in normal play: semihosting calls (`svc 0xAB`, newlib's
`initialise_monitor_handles` and file I/O) and the `0xEFFF` trap after a
failed assert.

The game saves to EEPROM (`EEPROM_V122`); set the cart to EEPROM if it
does not pick it.

## `pause_menu.ips`: readable pause menu (built locally)

**Not in the repository:** its bytes are recoloured game graphics, so
`make patch` builds it from your `baserom.gba` with
`tools/pause_menu_patch.py`. Apply it to the original ROM, alone or with
the other patches (it changes different bytes).

**Symptom:** in a race, the pause menu's "PAUSE OPTIONS" title is drawn in
grey and white with a thin yellow edge, and the unselected options are
yellow with a slightly darker yellow edge, hard to read on sand.

**Cause:** the pause menu (sprite set 44, `act_pause`) has no palette of
its own; it is drawn with OBJ palette 0, the race HUD's. The title's
letters use slots 13-15, which hold the light grey, dark grey and white of
the course map.

**Fix:** only the sprite's pixels change, with colours already in that
palette; the HUD palette is not touched, so the map and counters keep their
colours.

* Title: slots 13-15, which only the title uses, become the palette's
  oranges (13 -> 4, 14 -> 3, 15 -> 7).
* Options (pixel rows 29 and below): unselected items become white (15)
  with a dark grey edge (14) instead of yellow on yellow, and the selected
  item solid bright yellow (11) with the same grey edge instead of red with
  a dark brown core.

The container is re-encoded in place and comes out at its original size
(0x1280 bytes). Checked in mGBA with each option selected; Continue,
Restart and Quit work as before.

### The debug menu's Level item

In the game the debug menu's Level item sets the level but not the course,
and the course is where the palette, the sky and the name card come from.
So every level comes out in Steamy Swoop's colours, and the last four
entries, which reach the boss levels, show garbage
([`docs/debug_menu.md`](../docs/debug_menu.md)).

`restore/debug.c` (in `restore_code.ips`) runs before the menu's
`game_init` call, which Level's START, Flyby and Edit Flyby share:

* it looks up the course that runs the chosen level in the chosen Play Mode
  (Normal or Reverse) and stores it, as the game's own race starts do;
* for the boss levels (entries 16–19) it sets what `mcp_process` sets for a
  boss race: mode 3, two racers, and the cup whose boss it is. Reverse is
  ignored there, as the bosses have no reverse course;
* the four entries' labels, `20 - Newtest` … `23 - Newtest`, become
  `16 - Boss Bother`, `17 - Boss Bash`, `18 - Boss Bop` and `19 - Boss
  Brawl`. The other 16 keep their older titles.

Checked in mGBA: all 20 entries from power-on (flyby card and race start),
entries 00, 05 and 16 in Reverse, the Flyby and Edit Flyby items, and a
normal Time Trial start. The races were not played to the end.

## `debug_menu_select.ips`: the debug menu on SELECT

Hold SELECT while the game boots, through the logos, and the hidden debug
menu ([`docs/debug_menu.md`](../docs/debug_menu.md)) opens instead of the
language screen or title. Without SELECT nothing changes.

When the logo movie ends, `mcp_process` (state `0x32`) already has a hidden
key check of its own: holding L forces the language screen even with a
save. The patch adds its check there. Its 68-byte stub sits in `AGBAssert`,
which nothing calls. With SELECT held it sets what a normal boot leaves at
the title (English if no language is saved, flow state `0x64`) and starts
`debug_menu_init`; so the menu's **New Frontend** item leads into the normal
game, and quitting a race started from the menu lands on the mode menu.
(SELECT on the title screen itself could not be used: there it moves the
cursor.)

Checked in mGBA: a normal boot, the L check, the SELECT path, New Frontend
→ title → mode menu, and a race from the Level item with Quit from the pause
menu.

## `no_version_number.ips`: no "22" on the options screens

`fe_options_process` draws a build version stamp in the corner of the
options and language screens every frame: the constant `0x16` (22, the same
number as the save format's version byte), through `fe_text_number` and
`fe_text_draw`. The patch replaces the draw call at `0x0801C186` with no-ops.

