# Characters

Nine characters can race. `gCharInfo` (`0x0884DF24`) holds a pointer to each
one's 0x84-byte record; `gCharNames` (`0x0805179C`) gives each its front-end
name. `make extract` writes them to `assets/characters/<n>_<name>/`:
`record.s` (one commented `.4byte` per field), `accel_curve.txt`,
`drag_curve.txt` (33 numbers each) and two 32-byte palettes. Edit and run
`make` (checked in mGBA: with Diddy's `top_speed` doubled, his top speed in a
race went from 855 to 1602).

| | Klap Trap | Dixie | Diddy | Kritter | Funky | Donkey Kong | Klump | K. Rool | Cranky |
|---|---|---|---|---|---|---|---|---|---|
| turn speed | 250 | 230 | 176 | 176 | 176 | 176 | 160 | 150 | 281 |
| turn response | 40 | 25 | 20 | 30 | 20 | 20 | 15 | 12 | 22 |
| top speed | 950 | 960 | 960 | 960 | 980 | 980 | 990 | 1000 | 1326 |
| acceleration | 32512 | 32512 | 32512 | 32512 | 32512 | 32512 | 32512 | 32512 | 32512 |
| top climb speed | 140 | 130 | 120 | 120 | 120 | 110 | 100 | 80 | 120 |
| top dive speed | 130 | 140 | 150 | 150 | 150 | 160 | 170 | 190 | 150 |
| +0x24 (`f24`) | 80 | 128 | 256 | 256 | 320 | 384 | 384 | 512 | 256 |
| +0x28 (`f28`) | 3 | 3 | 3 | 3 | 4 | 4 | 4 | 5 | 3 |

Cranky turns hardest and is by far the fastest. Klap Trap is the lightest
(`f24`) and the next best at turning; K. Rool is the heaviest, turns
slowest and climbs slowest, but dives fastest.

## How the fields were worked out

1. `dkprun`'s `rlog` command records every CPU read of a range of memory
   (instruction, address, size). Logging the records from character select
   to the race shows that `racer_init_character`, `init_player` and
   `init_comp_player` read them once and copy them into the racer data
   (`gRacerData`, 0x208 bytes per racer); comparing the record with the
   player's racer data in a saved race gives where each field goes.
2. Logging the racer data while flying shows which function reads each copy
   (`plane_turn`, `plane_bank`, `planePlayer`, `plane_vertical_speed`, the
   engine sound).
3. From a saved race, each racer-data copy was doubled and the same inputs
   flown (turning, turning and letting go, diving, climbing, straight,
   braking, coasting), measuring heading, speed, vertical speed, bank and
   height every frame against an unchanged run.

## The record

| Offset | Field | Copied to | What it does |
|---|---|---|---|
| `+0x00` | `id` | | the character number |
| `+0x04` | `f04` | | read by `racer_init_character` (1–9, each once) |
| `+0x08` | `f08` | | |
| `+0x0C` | `f0c` | | read by `fe_charsel_draw_stats` |
| `+0x10` | `f10` | | read by `racer_init_character` |
| `+0x14` | `f14` | | read by `init_player` and `init_comp_player` |
| `+0x18` | `f18` | `pd+0x188` | no effect in the tests |
| `+0x1C` | `engine_sound` | `pd+0x1DC` | read by `player_engine_sound_local` and its volume callback |
| `+0x20` | `f20` | `pd+0x1E0` | no effect in the tests |
| `+0x24` | `f24` | racer `+0xEC`, and 0x10000 / value at `+0xF0` | `racer_init_character`; 80 (Klap Trap) to 512 (K. Rool, Cranky): probably the weight shown on the select screen |
| `+0x28` | `f28` | | `racer_init_character`, with the hitbox (3 to 5) |
| `+0x2C` | `turn_speed` | `pd+0x1E4` | turning rate: doubled, the heading changes 74% more in 50 frames (`plane_turn`) |
| `+0x30` | `turn_response` | `pd+0x1E8` | how fast the turn rate and bank build up (`plane_turn`, `plane_bank`) |
| `+0x34` | `f34` | `pd+0x1EC` | read by `plane_bank`; no effect in the tests |
| `+0x38` | `f38` | | 65536 for everyone |
| `+0x3C` | `top_speed` | `pd+0x1F4` | top speed (`planePlayer`, `plane_vertical_speed`) |
| `+0x40` | `accel_scale` | `pd+0x1F8` | acceleration: doubled, the speed after 60 frames rises from 822 to 960 (the same for everyone) |
| `+0x44` | `climb_c` | `pd+0x88` | climbing: doubled, twice the height gained and more speed lost |
| `+0x48` | `dive_c` | `pd+0x8C` | changes diving (exact role open) |
| `+0x4C` | `climb_max` | `pd+0xC0` | top climbing speed |
| `+0x50` | `climb_a` | `pd+0xC8` | changes climbing (exact role open) |
| `+0x54` | `dive_b` | `pd+0xD0` | changes diving (exact role open) |
| `+0x58` | `dive_max` | `pd+0xC4` | top diving speed |
| `+0x5C` | `dive_a` | `pd+0xCC` | changes diving (exact role open) |
| `+0x60` | `climb_b` | `pd+0xD4` | changes climbing (exact role open) |
| `+0x64` | `f64` | `pd+0x1F0` | no effect in the tests |
| `+0x68`, `+0x6C`, `+0x70` | `f68`, `f6c`, `f70` | | `f70` is 0–7 |
| `+0x74` | `accel_curve` | `pd+0x200` | 33 values: speed gained per frame with A held |
| `+0x78` | `drag_curve` | `pd+0x204` | 33 values: speed lost per frame with A released |
| `+0x7C`, `+0x80` | `palette_a`, `palette_b` | | 16-colour palettes (`racer_init_character`: the palette pulse) |

`pd` is the racer data. Fields with no effect in the tests may matter in
situations the tests did not cover (items, hits, boosts, multiplayer).

## The speed curves

`planePlayer` (the player) and `aiPlayerForward` (CPU racers) take an index
from 0 to 32 from the current speed against the top speed (asserting it is
at most 32) and read entry *index* of `accel_curve` while A is held, of
`drag_curve` otherwise. So `accel_curve` is the acceleration profile (Diddy:
196 at a standstill, a peak of 655 at entry 15, 0 at top speed) and
`drag_curve` the slowing down (Diddy: -131 to -655).

## The front-end record and the idle animations

Besides the handling record, each character has a 0x38-byte front-end
record in `gFeCharacters` (`0x080511B4`, same order):

| Offset | Meaning |
|---|---|
| `+0x00`, `+0x04` | the character select sprite and its palette |
| `+0x08`, `+0x0C` | the sprite and palette used on the (unused) cup podium |
| `+0x10`, `+0x14` | the list of idle animations and how many there are |
| `+0x1C`..`+0x24` | three consecutive sound IDs (`+0x24` is played by `act_race_monitor`) |
| `+0x28`..`+0x34` | small ratings, 1–5 (K. Rool: 5, 1, 5, 2) |

On the character select screen, `fe_characterselect_process` plays the
idle animations: a sequence is `{unused, delay, step, ..., 0}`, each step
being a frame of the select sprite plus one, shown for `delay` frames. When
one ends, the character holds still for 40–71 frames (random) and then
plays another of its sequences, picked at random. Dixie and Diddy have one
sequence, Funky and Klump two, Klap Trap, Kritter and Donkey Kong three,
K. Rool and Cranky four. `make extract` writes them as
`characters/<n>_<name>/anim_<k>.txt` ([`tools/charanim.py`](../tools/charanim.py)).
The first word (0–4) is not read by any code found.

