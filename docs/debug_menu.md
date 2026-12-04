# The hidden debug menu

The 2003 build still contains a debug menu. No code or data in the game
refers to it (see [`unused.txt`](unused.txt)), but it still works. Open it
by holding SELECT during boot with
[`patches/debug_menu_select.ips`](../patches/debug_menu_select.ips), boot
straight into it with [`patches/debug_menu.ips`](../patches/debug_menu.ips), or start it
from an emulator: at the language screen, write `0x0800271D` (Thumb address
of `debug_menu_init`) to `gStateFunc` at `0x03005670`. The main loop calls
whatever function that variable holds once per frame.

Unlike the rest of the front end, it draws over its own background: the
beach title screen with the winged logo. Nothing else in this build loads
that background. It also plays song 4.
`make extract` writes the background to `assets/graphics/debug_menu/`
(`beach_preview.png` shows the whole screen).

## Items

UP/DOWN move the cursor, a sprite square in the left column.

| Row | Item | Keys | What it does |
|---|---|---|---|
| 0 | **Level** *nn - name* | A / B | next / previous of 20 entries (wraps): levels 1–20, named by level − 1. The names are older track titles (`00 - Icy Passage` … `15 - Frantic Beach`; four differ from the final ones) plus four placeholders, `20 - Newtest` … `23 - Newtest` |
| | | START | `game_init`; with the last entry it first sets `gGameSetup.mode` to 6 (battle). The menu only sets the level (`gGameSetup + 0x86`), not the course (`+0x84`), which is where the palette, sky and name card come from. So the race comes out in the wrong colours (below) |
| 1 | **Player** *name* | A / B | changes the local player's character (`gGameSetup + 4 + 2 × player`), 9 names: Klap Trap, Dixie, Diddy, Kritter, Funky, DK, Klump, K. Rool, Cranky |
| 2 | **Cups scoreboard** | A, B or START | `fe_cups_scoreboard_init`: the FINAL TIMES table |
| 3 | **Flyby** | A, B or START | `game_init` with the current setup: a camera flyby of the track |
| 4 | **Edit Flyby** | A, B or START | sets the play mode to 3 (or 4 if Reverse), then `game_init`. This is presumably the editor for the flyby camera paths |
| 5 | **New Frontend** | A, B or START | `fe_title_init`: the normal front end, which suggests the debug menu was the "old" front end |
| 6 | **Cup Win** | A, B or START | `fe_cups_win_init`: a cup podium scene (the racers' planes on a podium under a banner). Nothing else calls it: when a cup is won, the game uses `fe_cups_win2_init` (a plane towing a FINISHED banner, then the racers flying past) and `fe_cups_trophy_init` (KONGRATULATIONS / You won) instead. The scene comes out garbled, because of a two-byte error in the address its tiles are copied from (see below) |
| 7 | **Volume** *n* | LEFT / RIGHT | −4 … 4. Sets the music and effect volumes from `gDbgVolumeTable` and plays test sound 0x4E |
| 8 | **Play Mode** *Normal/Reverse* | A / B | `gGameSetup + 2`: 0 Normal, 1 Reverse |

## Code and data

| Address | Name | |
|---|---|---|
| `0x0800271C` | `debug_menu_init` | stores `gStateFunc = debug_menu_process`, calls `dbg_setup_screen` and `music_play_if_changed(4)`, prints the item names |
| `0x080027F0` | `debug_menu_process` | once per frame: cursor, then the table above (a 9-way jump table on `gDbgMenuRow`) |
| `0x080025D8` | `dbg_setup_screen` | DMA: palette `0x053850`, background tiles `0x05F694` (8bpp, BG1), map `0x1B8044` (BG1), font `0x03062A` (4bpp, BG0) |
| `0x080023E8` | `dbg_putc` | one character into the BG0 map at (`gDbgCursorX`, `gDbgCursorY`); handles tab/backspace, wraps at 30 columns |
| `0x08002490` | `dbg_draw_values` | prints the current level, player, volume and play mode |
| `0x08002AE8` | `dbg_putnum` | prints a number (recursive) |
| `0x0884CF4C` | `gDbgMenuItems`, `gDbgMenuItemCount` | 9 item-name pointers, then the count |
| `0x0884CF74` | `gDbgTrackNames`, `gDbgTrackCount` | 20 track-name pointers, then the count |
| `0x0884CFC8` | `gDbgVolumeTable` | volume steps |
| `0x0884D00C` | `gDbgCharacterNames` | 9 character-name pointers |
| `0x020185A0` | `gDbgVolume`, `gDbgTestSound`, `gDbgMenuRow` | RAM |

Two of its loads read past the end of their data. The map DMA copies 0x800
bytes, but the map is 32×20 (0x500), so the last 0x300 bytes come from the
next block (level 06 data). They land off-screen. The font DMA copies 8 KB,
but only 224 glyphs (up to `0x3222C`) are stored there. The last 32 "glyphs"
are AGBPrint library code and are never drawn.

## The Level item draws levels in the wrong colours

The game always starts a race from a course: `cup_start`, `cup_next` and
`mcp_process` store the course number (`gGameSetup + 0x84`), copy the
course's level and reverse flag out of `gCourses`
([`levels.md`](levels.md)) into `+0x86` and `+0x02`, and call `game_init`.
The level header supplies the track, the course record the palette, the sky
and the name card. The debug menu is older than this arrangement: its Level
item changes only `+0x86`. The course stays what it was: 0 when the menu is opened at power-on, so
every level is drawn in Steamy Swoop's palette under a STEAMY SWOOP card,
and only entry 04, Steamy Swoop's own level 5, looks right.

The list is older than the final level numbers too:

* Entries 00–15 are the 16 race levels (1–16). Four carry earlier titles:
  `01 - Jungle Rush` (now Jungle Jostle), `04 - Steamy Jungle` (Steamy
  Swoop), `07 - Vine Shodown` (Vine Rush) and `13 - Speedy Showdown` (Speedy
  Show).
* Entries 16–19, the `Newtest` placeholders, step on to levels 17–20, which
  in this build are the four boss levels. The menu runs 17–19 as ordinary
  races and 20, through its `level > 19` test, as a battle (mode 6); a boss
  level needs mode 3 (`ai_boss_init_1/2`, the boss renderer), so all four
  show garbage. The labels `20`–`23` and the battle mode suggest the four
  once were the battle arenas, which are levels 21–24 now, out of the
  list's reach. (Started alone from this menu in mGBA, with the course set by hand, a
  battle arena did not run either: a black or garbled screen.)

The fuller restore ([`patches/README.md`](../patches/README.md),
`restore/debug.c`) makes the item work: before `game_init` it looks up the
course that runs the chosen level in the chosen Play Mode, and it starts
entries 16–19 as the boss races they point at, under the bosses' names.

## The podium scene is garbled by a two-byte error

The cup-win podium (`fe_cups_win_init`) draws its three background layers
straight from the ROM: 4bpp tiles and 32×32 maps from `0x1B9C6C`, `0x1BA170`
and `0x1BA674`. In the game the whole picture comes out garbled: every 8×8
tile is split down the middle, in the banner, the jungle and the podium.

The graphics are intact; the code loads them from the wrong place. A tile
set is stored as a 16-bit tile count followed by the tiles, and a screen's
code holds the address of the tiles and steps back 2 bytes for the count
(`fe_cranky_init`: `subs r5, #2`). The podium's set is at `0x0809950A`
(677 tiles), so its tiles start at `0x0809950C`. But `fe_cups_win_init`
holds `0x0809950E` (`gPodiumTilesWrong`) and steps back 4: it finds the
count, and copies the tiles from 2 bytes, 4 pixels, too far along. It looks
as if the set once had a 4-byte header. Read from the right address, the
scene is complete: a "CONGRATULATIONS" banner between two poles, a jungle
path and a red podium numbered 2, 1, 3 (`make extract` writes it to
`assets/graphics/frontend/podium/`, with a preview).
[`patches/podium_tiles.ips`](../patches/podium_tiles.s) fixes the two
instructions.

The scene could not have shipped in this state. That may be part of why
the game uses the FINISHED banner and the trophy screen instead, but nothing
in the ROM says so.

How a real cup ends: the front end's flow controller (`mcp_process`,
state in `gMcpState`; see [`frontend_states.md`](frontend_states.md)) goes to state `0xD6`,
`fe_cups_win2_init` (a plane towing a FINISHED banner). When that screen
finishes, it moves to state `0x85D`, `fe_cups_trophy_init` (KONGRATULATIONS /
You won). The podium has no state number, so the controller can never reach
it. The podium and the trophy screen end the same way: both wait for the
same key and then call `mcp_process(0)`. So the podium was written for the same
kind of slot. The source names, `fe_cups_win` for the podium and
`fe_cups_win2` for the banner screen, suggest the podium is the older of the
two.

## The podium animation

The podium runs on a frame counter (`gPodiumFrame`, `0x0202D3DC`) and five
sprites drawn by `fe_cups_win_draw_spin` with rotation and scale: the
three placed racers' planes (records at `gPodiumRacers`, `0x0202D370`, made by
`fe_cups_win_init` from the points in `gGameSetup+0x2C`) and two small
sprites that drift down from the top right, swaying (`gPodiumDrifters`,
`0x08051838`; their graphics are the sprite sets filed as
`levels/tracks/5f_theme_7` and `_8`). Each sprite reads five tables, one
signed halfword per frame: x, y, angle, x scale and y scale. A scale of 0
does not hide a sprite: the reciprocal table gives `0xFFFFFFFF` for 0, and
the sprite collapses onto its centre pixel, a solid block. The scene only
avoids that because its leftover positions (below) are off-screen. The 25
tables, 430 frames each, are one block at
`0x08654D20`. `make extract` writes the block to
`assets/frontend/podium_motion.txt`, one line per frame
([`tools/motion.py`](../tools/motion.py)).

Played through `debug_menu` → Cup Win (here with the points set for Diddy,
Donkey Kong and Dixie):

| Frames | What happens | Sound |
|---|---|---|
| 0–200 | the 3rd-place racer flies in from the left edge, growing as it nears, and lands on the 3rd step (151, 89) | its voice at frame 115 |
| 126–280 | the 2nd-place racer flies in and lands on the 2nd step (67, 92) | its voice at frame 205 |
| 252–429 | the winner flies in and lands on the top step (113, 77) | a voice at a per-character frame from 270 to 310 (`gPodiumVoiceFrame`), another at frame 372 |
| 0–340, 40–230 | the two drifting sprites | |

The voices come from `gCharVoices` (`0x08051B90`): 12 consecutive sound
IDs per character, also used by the boss win screen and
`gamesfx_play_voice`. Each pair of scale tables is identical, so the
sprites always keep their proportions.

**The racers don't stay on the podium.** Each sprite's tables hold its
own motion only for the frames in the table above. Outside them they repeat
the tables stored just before them, as if the tool that wrote the tables
reused its buffer without clearing it. So once a racer's span ends, it
leaves its step: Dixie (3rd in the test) jumps off-screen at frame 201 and
comes back as a small sprite at the top left around frame 260; Donkey Kong
(2nd) is gone after frame 280. The counter runs on to 499 and
stops there, and the screen then waits for A. But the tables are only 430
frames long, so from frame 430 each is read past its end, into the start of
the next table: the winner vanishes too, about seven seconds in, leaving
the podium empty until A is pressed. So the motion data was never finished,
even though the picture is.

The fuller restore ([`patches/README.md`](../patches/README.md)) completes
the scene: longer tables in which each racer stays on its step and its
rocking dies away, and a place in the cup flow between the FINISHED banner
and the trophy screen.
