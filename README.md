# Diddy Kong Pilot (2003 build) — disassembly

A matching disassembly of the 2003 prototype build of Rare's *Diddy Kong Pilot*
for the Game Boy Advance.  `make compare` rebuilds a ROM that is byte-identical
to the original.

**Status:** byte-identical and shiftable build; all 903 function entries
named; 99.9% of the ROM identified (code, 1968 assets and named tables; the
13.6 KB left raw is named or explained). Still open: what many table fields
mean (the characters' are in [`docs/characters.md`](docs/characters.md)). Details under [Status / TODO](#status--todo).

This repository holds only our own work: the analyzer and generator, the names
and notes, the documentation and the patches. The assembly itself (`asm/*.s`,
`data/`, `ld_script.ld`, `objects.mk`) is a translation of the game, so it is
not committed: the build generates it from your own copy of the ROM.

| | |
|---|---|
| Header title / code / maker | `DK-PILOT` / `RARE` / `01` (logo area is not the Nintendo logo — prototype) |
| Size | 12,277,472 bytes |
| SHA1 | `0cb385781742c25bf9d4cbeae8e83f7750af48db` |

## Building

You need GNU binutils for ARM (`arm-none-eabi-as`, `-ld`, `-objcopy`; on
Debian/Ubuntu: `apt install binutils-arm-none-eabi`), Python 3 and your own
copy of the ROM. Generating the asm needs `pip install capstone`, and
`tools/fcall.py` needs `pip install unicorn`.

```sh
cp /path/to/your/rom.gba baserom.gba   # never committed (see .gitignore)
make extract                           # once: writes the game's assets into assets/
make compare                           # generates asm/ and data/ on first use -> dkp.gba: OK
```

The first `make` runs `tools/regen.sh`, which writes `asm/*.s`, `data/*.s`,
`ld_script.ld` and `objects.mk` from `baserom.gba` (about a minute). Run it
again after changing anything in `config/` or `tools/`.

`make extract` writes graphics, palettes, level data and audio samples into `assets/` as
editable files (below). Like the ROM, they are generated locally and never
committed. Message strings (asserts, debug prints) are written into the
generated `data/*.s` as `.ascii` text; the remaining non-code bytes are still
pulled from `baserom.gba` with `.incbin`.

## Assets: graphics, levels and audio

`config/assets.txt` lists 1968 assets (about 12.0 MB, 97% of the ROM)
found from the game's own tables: the level headers at `0x087146C0`, the track
records at `0x08051D40`, the sprite table at `0x08713650`, the instrument
definitions of the sound bank, and front-end graphics found with an mGBA DMA
survey. `tools/find_assets.py` builds the list; it holds only
offsets, sizes and types.

| Type | Files | Format |
|---|---|---|
| Palettes (171) | `*.pal` | JASC-PAL (RGB), editable in most graphics editors |
| Tilesets (34) | `*.png` | indexed PNG, 16 tiles per row; pixel value = colour index. 256-colour level tilesets are shown in their level palette |
| Object lists (22) | `levels/NN/objects.s` | one `level_object x, y, z, classinfo` per object, with the class name, then `level_objects_end` |
| AI paths (53) | `levels/NN/ai_path*.s` | the CPU racers' path: one `ai_node` per gate across the track and the `ai_link` branch table ([`docs/levels.md`](docs/levels.md)); editable, the CPU racers follow the edits |
| Checkpoints (42) | `levels/NN/checkpoints*.s` | the lines that count laps, one `checkpoint x, z, next, prev, nx, nz, d` each |
| Hit polygons (21) | `levels/NN/hits.txt` | the ground's polygons as text: the play area, then `poly <drag> <kind>` and the vertices; the build computes boxes, grid masks and edge deltas |
| Track edges (84) | `levels/NN/edges_*.s` | the inside and outside walls of each track, one `track_edge` per segment |
| Horizon blocks (1) | `levels/horizon_blocks.txt` | the 370 blocks of 4 × 4 BG map entries the horizon maps are built from (`gHorizonBlocks`) |
| Animated tiles (1) | `levels/02/bg_b_frames.png` | Jungle Jostle's animated water: 8 frames of 20 tiles (level header `+0x08`) |
| Ground blocks (1) | `levels/ground_blocks.txt` | the 42134 blocks of 4 × 4 tiles the ground maps are built from (`gGroundBlocks`), one per line ([`tools/blocks.py`](tools/blocks.py)) |
| Ground and horizon maps (52) | `levels/NN/ground.txt`, `horizon_*.txt`, `ground_preview.png` | text grids; the ground in 4 × 4-tile blocks of `gGroundBlocks`, with a preview of the whole course from above |
| Flyby camera paths (42) | `levels/NN/flyby*.s` | the course flyby's camera, one `flyby_point x, y, z, pitch, yaw, speed` per point |
| Race-start camera (1) | `camera/race_start.txt` | the camera swing from in front of the plane to behind it at the start of every race, one `x y z pitch yaw third` point per line ([`docs/levels.md`](docs/levels.md)) |
| Camera and autopilot points (84) | `levels/NN/camera*.s`, `autopilot*.s` | one `path_point x, y, z, next, a, b` per point |
| Tables (4) | `*.s` | level headers, track records, sprite table, with symbolic pointers |
| Sprites (420) | `*.png` + `*.json` | Rare's sprite containers, decoded (below): one indexed PNG sprite sheet per set, colour 0 transparent, in the set's palette; two outside the sprite table: the menus' arrows (`graphics/frontend/menu_arrows`) and the boss life meter (`graphics/hud/life_meter`) |
| Music tracks (215) | `audio/songs/song_NN_track_TT.txt` | every track of the 28 songs, one sequencer command per line (`tempo`, `wait`, `on`, `off`, `ctrl`, `prog`, `bend`, `end`; [`tools/music.py`](tools/music.py)); `audio/music/*.mid` are a listen-only view |
| Note maps (9) | `audio/keymaps/instrument_NN.txt` | which sample each note plays on the eight keyboard-split instruments and the drum kit, one line per run of notes ([`docs/audio.md`](docs/audio.md)) |
| Audio samples (343) | `*.wav` | 8-bit mono PCM at the sample's own rate (8000–48000 Hz) |
| Animation scripts (1) | `graphics/sprites/anims.s` | every sprite animation, written with `anim_*` macros (frames, delay, goto, stop); three of them are unused |
| Front-end text (1) | `text/frontend.txt` | all menu and dialogue text, one string per line, plus the six language tables (below) |
| Tilemaps (2) | `*.bin` | front-end BG tilemaps |
| Fonts (3) | `graphics/fonts/*.png` + `*.json`, `*_glyphs.txt`, `*_palette.pal` | the front end's small and medium fonts (a blank frame, then ASCII `!` to `~` without `*`) and the NAME screen's big letters; each font's glyph table gives the sprite frame and width of every text code ([`tools/glyphs.py`](tools/glyphs.py)) |
| Tables (18) | `tables/<user>/<offset>.txt`, `tables/<name>.txt` | every other pointer-free data block, as hex, named after the code that uses it (or its symbol); the header lists all its users. The field meanings of most are not worked out |
| Characters (9) | `characters/<n>_<name>/record.s`, `accel_curve.txt`, `drag_curve.txt`, `palette_*.pal`, `anim_*.txt` | each character's handling: turn speed, top speed, climb and dive, the speed curves, with the fields named, and their idle animations on the character select screen ([`docs/characters.md`](docs/characters.md)) |
| Intro movies (2) | `movies/*.png` + `*.json` | the boot movies (below): every frame of 240 × 160, one below the other, in the movie's palette |
| Track-select icons (24) | `levels/tracks/NN_icons.s` | where each course's theme icons sit on the track-select map, one `map_icon x, y` each |
| Steering tables (3) | `handling/*_steps.txt` | the bands that turn the steering amount into a turn rate and a bank angle, one `low high value` per line ([`docs/objects.md`](docs/objects.md), Steering) |
| Item odds (14) | `items/odds_*.txt`, `items/boss_shot_speed.txt` | the item barrels' odds for each mode, one line per item with a percentage per race position and the column totals; the boss shot speeds ([`docs/objects.md`](docs/objects.md), Items) |
| Front-end animations (2) | `frontend/title_logo_motion.txt`, `podium_motion.txt` | the title logo flying in and the unused cup podium: position, angle and scale of each sprite group, one line per frame ([`tools/motion.py`](tools/motion.py)) |

Layout:
```
assets/levels/NN/            33 levels: palette.pal, bg_a/bg_c/bg_d.png (tilesets),
                             objects.s, ai_path.s, checkpoints.s, hits.txt, edges_*.s, flyby*.s, camera*.s,
                             autopilot*.s, ... (docs/levels.md: which code reads each),
                             ground.txt + ground_preview.png, horizon_*.txt
assets/levels/tracks/        48 track records: sky gradients, palettes, map/theme sprites (PNG)
assets/levels/level_headers.s, track_records.s
assets/graphics/sprites/     sprite sheets NNN.png + NNN.json (sprite table entry NNN),
                             NNN_2.png, NNN_3.png, … (sets stored right after it: the
                             smaller level-of-detail versions), NNN_palette.pal,
                             sprite_table.s
assets/graphics/frontend/    one folder per full-screen picture (credits, Cranky, logos, menu
                             backgrounds, boss win): tiles, tilemap(s), palette and preview.png
assets/audio/samples/        NNN_<rate>hz.wav, in ROM order
assets/levels/ground_blocks.txt   the ground blocks
assets/movies/               intro_nintendo, intro_rareware (PNG + JSON)
```

Edit a file and run `make`: `tools/assets.py build` converts the changed
assets into `build/assets/*.bin`, and the data files `.incbin` or `.include`
them. Because the build is shiftable (below), assets can also change size.
Object lists can grow, for example. Level 05 is Steamy Swoop, and adding

```
	level_object    712,      8,    700, gUnk_087C6524   @ class 20 booster
```

to `assets/levels/05/objects.s` puts an extra zipper on the start straight.
This was tested in mGBA: it appears and boosts the plane. When adding tiles
or palette entries, update the asset's size in `config/assets.txt` too.

### Intro movies

The boot sequence (`fe_movie_process`) plays two pre-rendered movies in BG
mode 4 (240 × 160, 256 colours): the Nintendo logo with Diddy's plane diving
through it (40 frames) and the turning Rareware logo (59 frames). Each is a
frame count, a palette and a stream of 16-bit fill / copy / skip codes per
frame, decoded straight into VRAM by `fe_movie_decode`; a skip keeps the
previous frame's pixels ([`tools/movie.py`](tools/movie.py)). The `.json`
holds the palette and each frame's original run layout, so an unchanged movie
rebuilds byte for byte; edited frames are encoded afresh.

### Rare's sprite format

Every sprite in the game uses one container format: the character planes and
their smaller level-of-detail versions, items, zingers, the zippers, trackside
objects, HUD portraits and the track minimaps. It is decoded at run time by
`rspr_queue_frame`/`rspr_upload_frames` in IWRAM, straight into sprite VRAM with DMA.
`tools/rare_sprite.py` documents it:

* a header (frame-table offset, `0x16`, size/16, bounding boxes, animation
  data), then a table of frame offsets in 16-byte units, ending with 0;
* frames, each 16-byte aligned: a `u16` tile count (bit 15 = stored raw), then
  RLE over 16-bit units: `0x80|n-1` copies n halfwords, `(b<<8)|n-1` fills n
  halfwords with byte b, `0` ends;
* the result is 4bpp tiles in 1D sprite order.

Rare's encoder is greedy: a run of 2 or more equal halfwords whose two bytes
are equal becomes a fill, of up to 128; everything else is copied. Re-encoding
with that rule reproduces all 418 containers byte for byte, so the PNGs are
the real source and edits rebuild correctly. Each sheet holds 16 frames per
row; a frame is drawn from its tile count (64 tiles = 64×64, 16 = 32×32, …).
Frames made of several hardware sprites (for example 72 = 64 + 4 + 4 tiles)
show their extra pieces beside the main one. The `.json` keeps the header
bytes and per-frame tile counts, which the PNG must match.

Tested in mGBA: swapping two colours in `graphics/sprites/051.png` (the
zipper) gives a recoloured zipper in the race.

### Audio samples

Rare's sound bank describes each instrument with a 0x44-byte record that holds
the sample rate, the base note (60), and the sample's start pointer, its
length and its last byte. The 343 samples these records point at are 8-bit
signed PCM. They are extracted as unsigned 8-bit WAV files, which any audio
editor opens. A sample can be replaced with one of a different length (mono,
8-bit PCM; resample to the rate in its file name): the record's start, length
and end fields are symbols (`<label>` and `<label>_len`), so they follow.
Tested by halving the length of `000_11025hz.wav`. The record's fields
changed to match (length 7375 → 3687) and the ROM still built.

The music is decoded too: [`docs/audio.md`](docs/audio.md) describes
Rare's sequence format (MIDI events in its own encoding), and `make extract`
converts the 28 songs to standard MIDI files in `assets/audio/music/`,
with a SoundFont made from the game's own instruments (`dkp.sf2`) to play
them with.

### Front-end text

All of the front end's text, including the big menu titles, Cranky's
dialogue and the credits, is in one block at `0x63FFDC`. It holds six
language tables of 183 entries, then the strings. `make extract` writes it to
`assets/text/frontend.txt`, one string per line:

```
000: CHARACTERS
145: ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:.-
```

`\n` starts a new line and `\p` a new page (Cranky's speeches have several).
`{XX}` is a code with no plain character: `{48}` and `{49}` are drawn as
braces (the credits' `{48}KP{49}` spacer shows as "{KP}"), and `{00}`,
`{4A}`, `{4D}` have no glyph. The codes cover A–Z, a–z, 0–9,
`! ' + , - . : ; ?`, ç, ñ and space, but the fonts' glyph tables give ç and ñ
no glyph either, so the language menu shows "Fran ais" and "Espa ol". Each `[table]` lists the string number of each
entry; in this build most entries of all six languages point at the English
strings. Strings can change length: the page offsets, padding and table
pointers are recomputed (`tools/fetext.py`). Tested in mGBA: renaming
"CHARACTERS" to "KHARAKTERS" and "Diddy Kong" to "Diddy Kong Jr" changes the
character-select screen.

### Modding: the build is shiftable

Code and data can grow or shrink: the linker places every file right after
the previous one (no fixed addresses), and references are symbols rather than
numbers:
* branches, calls, jump tables and literal pools point at labels;
* ROM data referenced by code has a `gUnk_08XXXXXX` label;
* pointers stored inside data (function tables, string tables, level object
  lists, sprite tables, sound-bank samples and lengths, newlib data) are emitted as
  `.4byte symbol`;
* known RAM variables are named (`config/ram_symbols.txt`);
* code copied to RAM (`text32`, the audio engine and the two ARM overlays) is
  assembled at its run address in its own section. The copy code uses the
  linker symbols `__<name>_lma` and `__audio_size`, and calls between ROM,
  `text32` and the overlays are symbolic;
* data files keep their original alignment, which the intro movie and the
  sine table rely on, and each asset is followed by `.balign` to the
  alignment the next item had, so an asset that grows by one byte does not
  misalign the pointer table after it (tested by lengthening an animation
  script: identical boot and race).

This is checked in mGBA with `tools/emu/shift_test.sh`. It inserts padding
into an asm file and requires the shifted ROM to play exactly like the
original: identical screens from power-on through the menus to the race start,
then an identical 40-second gameplay run (racing, CPU items, zipper, sound).
It passes for 4 bytes after `act_hud.s`, 12 bytes after `object.s` and 52
bytes after `game.s`.

## Layout

```
asm/            Code, split per original source file (names from __FILE__ strings;
                generated, not committed, except the hand-written macros.inc)
data/           Non-code regions (generated, not committed)
config/dkp.cfg  Analyzer hints: memory map, entry points, code/data areas
config/symbols.txt  Function names (address name)
config/files.txt    Source-file split points (ROM offset, file)
config/assets.txt   Asset manifest (offset, size, type, name)
assets/             Extracted graphics/levels (generated by make extract; not committed)
tools/          analyzer + asm generator (Python 3 + capstone)
ld_script.ld, objects.mk   generated (not committed): place every object at its original address
```

### What's in the ROM

| ROM offset | Address | Contents |
|---|---|---|
| `0x000000` | `0x08000000` | `crt0`: ARM start-up, IWRAM veneers (`asm/crt0.s`) |
| `0x000114` | `0x08000114` | Game code, Thumb, gcc (`main.c`, `game.c`, `object.c`, about 55 `act_*.c` actors, `fe_*` front end, `weapon*.c`, …) |
| `0x02D834` | **`0x03006498`** | Rare's audio engine, hand-written ARM MIDI/sample driver (`asm/audio_arm.s`). The audio init copies it to IWRAM; its size word sits just before it (`__audio_size`) |
| `0x02EAE0` | `0x0802EAE0` | Thumb glue for the audio engine (`asm/audio.s`) |
| `0x02F4A4` | `0x0802F4A4` | Audio rodata (tables, "AUDIO ERROR…" messages) |
| `0x03222C` | `0x0803222C` | Nintendo AGBPrint debug library (`AGBPrintInit`, `AGBPrintf`, `AGBAssert`, …) |
| `0x0325DC` | `0x080325DC` | newlib libc (`vsprintf`, …) |
| `0x0385FC` | **`0x03000000`** | `text32`: ARM code copied to IWRAM at boot (`IntrMain`, fast division, …), 0x3FC8 bytes (`asm/iwram.s`) |
| `0x03C5C4` | **`0x03003FC8`** | two ARM overlays that `game_init` copies to IWRAM right after `text32`: `ovl_a` (`asm/ovl_a.s`, `0x3C5C4`–`0x3DC1C`, normal races) or `ovl_b` (`asm/ovl_b.s`, `0x3DC1C`–`0x3EA90`, when bit 13 of the mode flags at `0x0300566C` is set). They run at the same address, so their labels carry the overlay name (`sub_ovl_b_03003FC8`). `ovl_a` ends exactly at `0x03005620`, where IWRAM variables begin (the IRQ handler pointer), so it cannot grow |
| `0x03EA90` | `0x0803EA90` | rodata (sine table, strings, tables) followed by graphics, level, movie and audio data (`data/`) |

Boot order (from `AgbMain`): DMA-clear RAM, copy `text32` to IWRAM, install
the IRQ handler at `0x03007FFC`, `AGBPrintInit`, then print
`Diddy Kong Pilot - %i` and the section sizes.  The build still contains
asserts (`ASSERTION FAILED FILE=[%s] FUNC=[%s] LINE=[%i] EXP=[%s]`) that
print through AGBPrint and then hit an undefined-instruction trap
(`0xEFFF` in Thumb, `0xE7FFFFFF` in ARM).  These traps are marked
`@ debug trap` in the asm.

### Names

903 function entries are disassembled (including parts of functions reached by `bl` used as a long branch) and all have real names:
* most were recovered automatically from the `__FUNCTION__` strings passed to
  asserts and debug prints (`tools/find_names.py`), e.g. `AgbMain`,
  `game_process`, `obj_add_process`, `planeControl`, `init_banana`,
  `react_booster`, `weaponManager`;
* the remaining `act_*`/`react_*`/`free_*` handlers come from the object class
  table at `0x08713FD0` (`tools/class_table.py`);
* the rest were identified by hand: the `gamesfx_*` sound API, the
  engine-sound state machines, zinger functions, the debug menu, the
  front-end screens' `*_process` functions and their flow controller
  `mcp_process`;
* the C runtime: newlib's semihosting layer (`_read`, `_write`, `_sbrk`, …)
  from the ARM semihosting operation numbers; stdio, `printf`, `_dtoa_r`,
  malloc and the string functions from the call graph; and libgcc's integer
  division and software floating point (`fp-bit.c`). The compare functions
  confirm the order: they return 1, 1, −1, −1, 1, 1 for NaN, which is
  `eq, ne, gt, ge, lt, le`;
* Nintendo's EEPROM library, version `EEPROM_V122` (its version string sits
  in the ROM next to its type tables), and the link-cable code. These are
  named from the hardware registers they use;
* the whole audio engine (ARM mixer and sequencer, and its Thumb glue), from
  its error messages, the sequence commands and the voice records
  ([`docs/audio.md`](docs/audio.md));
* the fixed-point maths in IWRAM (`sin_fx`, `cos_fx`, `tan_fx`, `ram_atan2`,
  `isqrt`, `ram_divide`, `umod`). These were identified by calling them in a CPU
  emulator with `tools/fcall.py`, which runs any game function on chosen
  arguments, with RAM taken from an mGBA snapshot.

* the remaining racer, CPU and boss code by running it: holding buttons from
  a saved race and diffing what each function changes (`tools/emu/stepprof.py`),
  coverage of a boss race, and instruction-by-instruction comparison with
  functions already named (the boss levels reuse the plane code almost
  unchanged).

Every function now has a name. Names are as good as the evidence in their
comment in `config/symbols.txt`: where a function was not seen running, the
comment says so.

File boundaries are taken from the first function in each region that
references a given `src/*.c` string, so a few functions near a boundary may
be in the neighbouring file.  `frontend.s` and `eeprom.s` cover code with no
`__FILE__` references, and are named after the functions they contain.

## Regenerating

The asm is produced by a recursive-descent analyzer:

```sh
tools/regen.sh      # analyze -> name -> generate (overwrites asm/ and data/)
make compare
```

* `tools/analyze.py` traces Thumb and ARM code from the entry points.  It
  follows branches, `bl` calls, `ldr`+`bx` veneers, agbcc jump tables and far
  jumps (`bl` back into the same function).  It validates speculative function
  candidates (pointer tables, `push {…, lr}` prologues) and rolls them back if
  they decode badly.
* `tools/gen_asm.py` emits GNU as sources.  Every distinct instruction text is
  re-assembled once and compared with the original bytes; the few that gas
  encodes differently are emitted as raw `.2byte`/`.4byte` with the
  disassembly in a comment.

Hints such as new entry points or data ranges go in `config/dkp.cfg`, names
in `config/symbols.txt` (functions, code labels and data), and file splits in
`config/files.txt`. The two race overlays run at the same address, so their
code is named as `ovl_a:0x03003FC8 name` / `ovl_b:0x03003FC8 name`.

Some large functions reach parts of themselves with `bl` used as a long
branch, and the analyzer takes each such target for a function. Those parts
are named `<function>_<address>` (`fe_title_draw`, `ai_forward`,
`act_player_boss`, parts of `mcp_process`), so the function count includes
them.

Code that is only reached through computed jumps (mostly in the ARM audio
engine) is found by running the game. `tools/emu/cover_hints.py` reads mGBA
coverage files (see `tools/emu/README.md`). It prints a `code <address>` line
for each place that ran but was not decoded, and `dkp.cfg` keeps those lines.
The analyzer traces each one as part of the function around it. With the
current hints, every instruction that ran in the test sessions (boot, menus,
a race, and each debug-menu screen) is decoded.

## Unused content

[`docs/unused.txt`](docs/unused.txt) lists everything in the ROM that the game
never uses, with offsets, sizes and names only. `tools/unused.py` generates it.
It walks a reference graph of the whole ROM from the entry point. The graph
counts calls, branches, literal pools, pointers in data, raw branch
encodings in undecoded bytes, and the RAM overlays. The result is checked
against an mGBA run that records every executed instruction. Highlights:

* a debug menu (Level, Player, Cups scoreboard, Flyby, Edit Flyby, New
  Frontend, Cup Win, Volume, Play Mode). Its track list uses older track names
  plus four `Newtest` placeholders. It draws over a title background that
  nothing else loads: a beach with the winged logo, extracted to
  `assets/graphics/debug_menu/` (`beach_preview.png` is the whole screen).
  It still works: `patches/debug_menu.ips` boots into it, and
  [`docs/debug_menu.md`](docs/debug_menu.md) describes every item;
* level 25: a header with palette, tilesets, data and an object list, but no
  track data. A stub track record for it (id 0) follows the 48 real ones;
* the credits screen, a cup-win screen and a second "spot screen", which
  nothing calls;
* actors with no class-table entry: an intro sequence (plane, Diddy, Kong,
  pilot), a banana and a null actor;
* 88 functions in all (about 11.5 KB, many from newlib) and about 110 KB of
  data.

```sh
python3 tools/unused.py baserom.gba build/db.json config/dkp.cfg \
    --cover build/emu/cover_race.bin > docs/unused.txt
python3 tools/unused.py baserom.gba build/db.json config/dkp.cfg --why 0x4FA64
```

The coverage file comes from `DKP_COVER=build/emu/cover_race.bin python3
tools/emu/repro_zinger_buzz.py`. `--why` explains why a block counts as
used or unused.

## Objects

[`docs/objects.md`](docs/objects.md) describes the object system: the
0x140-byte objects (8 racer slots plus 246 others), their lists, the class
table and the fields established so far.

## Front-end flow

[`docs/frontend_states.md`](docs/frontend_states.md) maps the front end's
state machine (`mcp_process`, `gMcpState`). It lists every screen state and
where each screen's result leads, as `tools/mcp_map.py` reads them from the
code.

## Patches and play-testing

`patches/` has IPS patches for the original ROM
([`patches/README.md`](patches/README.md)): a fix for the endless zinger buzz
you get when a CPU racer's purple zinger hits you as you take a zipper;
`no_agbprint.ips`, which turns off the leftover debug printing so the ROM
boots on flash carts; two ways into the hidden debug menu; and two
"restores" that `make patch` builds from your ROM. The **conservative
restore** only fixes and reconnects what the ROM already contains. The
**fuller restore** adds new work on top: a working options menu, a
running clock in Time Trial, the cup podium after a cup win and a debug
menu whose Level item works (`restore/`, C code compiled and appended to
the ROM). A separate hack, **2001-style races**
(`dkp2003_2001style.ips`), changes the races to look more like the 2001
build's; so far its camera looks down on the plane from above. `tools/emu/` has
the headless mGBA harness that reproduces the zinger bug from power-on and
verifies the fixes.

## Status / TODO

Where the disassembly stands (measured; `make compare` is the reference):

| | |
|---|---|
| Matching build | byte-identical (`dkp.gba: OK`), and shiftable |
| Functions | all 903 entries found and named (some names are still guesses); no branch is left as raw bytes |
| ROM identified | 99.9%: 0.24 MB of code, 11.95 MB in 1968 assets (including the named tables), the rest symbolic data; 13.6 KB left raw, all named or explained (the SDK debug font `gDebugFont`, the audio error strings, zero fill and the header's logo area) |
| Field meanings | open for most of the `tables/` blocks and a few level fields |
| C decompilation | not a goal: the assembly, names and docs are the reference |

* Data pointers are found with heuristics, because 8bpp graphics are full of
  words that look like ROM addresses. The test covers the boot movie, the menus
  and one track (Steamy Swoop) including items and sound; other tracks, boss
  and battle modes, and the credits have not been played in a shifted build
  yet. If something breaks there, `tools/where.py <addr>` shows how a ROM
  address is emitted, and the `trace` command in `tools/emu/dkprun` finds the
  first instruction where two builds diverge.
* A few areas are still emitted as bytes: undecoded parts of the ARM audio
  engine (computed `sub pc, pc, #imm` dispatch) and some small gaps.
* Every level data block is decoded, but some fields' meanings are still open
  (`horizon_c`, the boss levels' horizon cells, a few AI path and point
  values; see [`docs/levels.md`](docs/levels.md)).

## Wiki articles

[`wiki/`](wiki/) holds MediaWiki articles on the game's characters, teams,
items, courses, cups and modes (one per file, with a general and a technical
section), written from this research for reuse on game wikis.

## License

Everything in this repository is released under CC0 1.0 Universal (public
domain dedication); see [`LICENSE`](LICENSE). That covers our own work only.
*Diddy Kong Pilot* and everything generated from the ROM (the assembly, the
extracted assets, any built ROM) belong to their owners and are not part of
this repository.
