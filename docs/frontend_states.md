# Front-end flow: the mcp state machine

Every front-end screen ends by calling `mcp_process(token)` (ROM
`0x0801E5A4`). The token is the screen's result, for example 0 = back and
1 = OK. `mcp_process` looks at the current state in `gMcpState`
(`0x0202DEC8`), stores the next state and calls the next screen's
`*_init`. That init installs its own `*_process` in `gStateFunc`.
`tools/mcp_map.py` reads the transitions out of the code: it walks
`mcp_process` with a small Thumb interpreter for every state and tokens 0–7.
Where a branch depends on game data (progress, settings), it follows both
ways and prints the condition. A few transitions it cannot resolve, such as
states set by code outside `mcp_process`, are shown as `?` or are missing.

## The states

| States | What they are |
|---|---|
| `0x00A`, `0x032` | boot: the logo movie (`fe_movie`), then the language screen |
| `0x064` | title screen (`fe_title`) |
| `0x190`, `0x19A` | language/options (`fe_options`), back to the title |
| `0x0C8` | the mode menu (`fe_spotscreen`): token 1 → cups, token 2 → time trial |
| `0x0D1`–`0x0DB` | **cups**: `0xD2` character select → `0xD3` cups → `0xD4` race → `0xD5` scoreboard → (cup won) `0xD6` FINISHED banner (`fe_cups_win2`). `0xDA` Cranky → `0xD9` boss race. `0xDB`/`0xD1` retry |
| `0x0DC`–`0x0E0` | **time trial**: character select → tracks → race → time sheet → name entry |
| `0x0E6`–`0x0EB` | another single-player path: character select → tracks → Cranky → race (`0xE8`, which has its own handler, `sub_0801F132`). No transition shown here leads into `0xE6`, so it is entered from elsewhere |
| `0x12C` | a second mode menu (another `fe_spotscreen`) with three choices (`0x136`, `0x140`, `0x14A`). This is probably multiplayer |
| `0x136`–`0x13A` | its cups path. Here the FINISHED banner (`0x13A`) goes straight back to the cups screen, with no trophy |
| `0x140`–`0x142`, `0x14A`–`0x14C` | its two other paths: character select → tracks → race |
| `0x85D`, `0x85E`, `0x87B`, `0x88F`, `0x890` | **endings**: `0x85D` trophy screen (`fe_cups_trophy`) → `0x85E` credits (`fe_credits_screen`) → `0xD8` Cranky → cups. `0x87B` boss win (`fe_boss_win`) → `0xD8`. `0x88F` → mode menu, `0x890` → title |
| `0xFFFF` | → title |

Winning a single-player cup therefore runs `0xD5` scoreboard → `0xD6`
FINISHED banner → `0x85D` trophy ("KONGRATULATIONS / You won") → `0x85E`
credits → `0xD8` Cranky → `0xD3` cups.

The numbers form groups: boot and title below `0x200`, single-player modes
from `0xC8` (200), the second mode menu from `0x12C` (300), and every reward
or ending screen at `0x85D` (2141) and above. So the trophy screen's number
is not an outlier; it is the first of the ending screens. The unused podium
(`fe_cups_win_init`) has no state at all. Only the debug menu can start it
(see [`debug_menu.md`](debug_menu.md)).

## Full table (`tools/mcp_map.py`)

```
States (the screen each one shows, from the init called on entering it):
  0x000  (no screen started)
  0x005  (no screen started)
  0x00A  (no screen started)
  0x032  (no screen started)
  0x064  fe_title_init
  0x0C8  fe_spotscreen_init
  0x0D1  fe_retry_init
  0x0D2  fe_characterselect_init
  0x0D3  fe_cups_init
  0x0D4  game_init
  0x0D5  fe_cups_scoreboard_init
  0x0D6  fe_cups_win2_init
  0x0D7  fe_cranky_init
  0x0D8  fe_cranky_init
  0x0D9  game_init
  0x0DA  fe_cranky_init
  0x0DB  fe_cranky_init
  0x0DC  fe_characterselect_init
  0x0DD  fe_tracks_init
  0x0DE  game_init
  0x0DF  fe_tracks_timesheet_init
  0x0E0  fe_name_init
  0x0E6  fe_characterselect_init
  0x0E7  fe_tracks_init
  0x0E8  game_init
  0x0EA  fe_cranky_init
  0x0EB  fe_cranky_init
  0x12C  fe_spotscreen_init
  0x136  fe_characterselect_init
  0x137  fe_cups_init
  0x138  (no screen started)
  0x139  fe_cups_scoreboard_init
  0x13A  fe_cups_win2_init
  0x140  fe_characterselect_init
  0x141  fe_tracks_init
  0x142  game_init
  0x14A  fe_characterselect_init
  0x14B  fe_tracks_init
  0x14C  game_init
  0x190  fe_options_init
  0x19A  (no screen started)
  0x85D  fe_cups_trophy_init
  0x85E  fe_credits_screen_init
  0x87B  fe_boss_win_init
  0x88F  (no screen started)
  0x890  (no screen started)
  0xFFFF  (no screen started)

Transitions: mcp_process(token) in a state -> new state, screen started
  0x00A  token any   -> ?      fe_movie_init                
  0x032  token any   -> 0x190  fe_options_init              
  0x064  token 1     -> 0x190  fe_options_init              
  0x0C8  token 1     -> 0x0D2  fe_characterselect_init      
  0x0C8  token 2     -> 0x0DC  fe_characterselect_init      
  0x0D1  token 0     -> 0x0C8  fe_spotscreen_init           
  0x0D1  token 1     -> 0x0D4  game_init                    AGBPrintf() vs #0 le
  0x0D1  token 1     -> 0x0D4  game_init                    AGBPrintf() vs #0 !le
  0x0D2  token 0     -> 0x0C8  fe_spotscreen_init           
  0x0D2  token 1     -> 0x0D3  fe_cups_init                 
  0x0D3  token 0     -> 0x0D2  fe_characterselect_init      
  0x0D3  token 1     -> 0x0D7  fe_cranky_init               r1 vs #1 eq
  0x0D3  token 1     -> 0x0D7  fe_cranky_init               r1 vs #1 !eq and r1 vs #0 eq
  0x0D3  token 1     -> 0x0D4  -                            r1 vs #1 !eq and r1 vs #0 !eq
  0x0D3  token 2     -> 0x0DA  fe_cranky_init               
  0x0D4  token 0     -> 0x0D3  fe_cups_init                 
  0x0D4  token 1     -> 0x0D5  fe_cups_scoreboard_init      
  0x0D4  token 2     -> ?      game_init                    AGBPrintf() vs #0 le
  0x0D4  token 2     -> ?      game_init                    AGBPrintf() vs #0 !le
  0x0D5  token 0     -> 0x0D6  fe_cups_win2_init            sub_0801E410() vs #1 eq
  0x0D5  token 0     -> 0x0D3  fe_cups_init                 sub_0801E410() vs #1 !eq and sub_0801E410() vs #1 gt and sub_0801E410() vs #2 eq
  0x0D5  token 0     -> 0x0D4  -                            sub_0801E410() vs #1 !eq and sub_0801E410() vs #1 !gt and sub_0801E410() vs #0 eq
  0x0D5  token 1     -> 0x0DB  fe_cranky_init               r3 vs #0 eq and r3 vs #0 eq
  0x0D5  token 1     -> 0x0DB  fe_cranky_init               r3 vs #0 eq and r3 vs #0 !eq
  0x0D5  token 1     -> 0x0DB  fe_cranky_init               r3 vs #0 !eq
  0x0D6  token any   -> 0x85D  fe_cups_trophy_init          
  0x0D7  token any   -> 0x0D4  -                            
  0x0D8  token any   -> 0x0D3  fe_cups_init                 
  0x0D9  token 0     -> 0x0D3  fe_cups_init                 
  0x0D9  token 1     -> 0x87B  fe_boss_win_init             
  0x0D9  token 2     -> ?      game_init                    
  0x0DA  token any   -> 0x0D9  game_init                    
  0x0DB  token any   -> 0x0D1  fe_retry_init                
  0x0DC  token 0     -> 0x0C8  fe_spotscreen_init           
  0x0DC  token 1     -> 0x0DD  fe_tracks_init               
  0x0DD  token 0     -> 0x0DC  fe_characterselect_init      
  0x0DD  token 1     -> 0x0DE  game_init                    
  0x0DE  token 0     -> 0x0DD  fe_tracks_init               
  0x0DE  token 1     -> 0x0DF  fe_tracks_timesheet_init     
  0x0DE  token 2     -> 0x0DE  game_init                    
  0x0DF  token 0     -> 0x0DD  fe_tracks_init               
  0x0DF  token 1     -> 0x0E0  fe_name_init                 
  0x0E0  token any   -> 0x0DD  fe_tracks_init               
  0x0E6  token 0     -> 0x0C8  fe_spotscreen_init           
  0x0E6  token 1     -> 0x0E7  fe_tracks_init               
  0x0E7  token 0     -> 0x0E6  fe_characterselect_init      
  0x0E7  token 1     -> 0x0EA  fe_cranky_init               
  0x0E8  token 0     -> 0x0E7  fe_tracks_init               
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 eq and [0x000000FA] vs #5 gt and [0x000000FA] vs #0 eq and [0x000000FA] vs r1 eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 eq and [0x000000FA] vs #5 gt and [0x000000FA] vs #0 eq and [0x000000FA] vs r1 !eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 eq and [0x000000FA] vs #5 gt and [0x000000FA] vs #0 !eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 eq and [0x000000FA] vs #5 !gt and [0x000000FA] vs #0 eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 eq and [0x000000FA] vs #5 !gt and [0x000000FA] vs #0 !eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 !eq and [0x000000FA] vs #5 gt and [0x000000FA] vs #0 eq and [0x000000FA] vs r1 eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 !eq and [0x000000FA] vs #5 gt and [0x000000FA] vs #0 eq and [0x000000FA] vs r1 !eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 !eq and [0x000000FA] vs #5 gt and [0x000000FA] vs #0 !eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 !eq and [0x000000FA] vs #5 !gt and [0x000000FA] vs #0 eq
  0x0E8  token 1     -> 0x0EB  fe_cranky_init               r2 vs #0 !eq and [0x000000FA] vs #5 !gt and [0x000000FA] vs #0 !eq
  0x0E8  token 2,3,4,5,6,7 -> ?      game_init                    
  0x0EA  token any   -> 0x0E8  game_init                    
  0x0EB  token any   -> 0x0E7  fe_tracks_init               
  0x12C  token 0     -> 0x064  fe_title_init                
  0x12C  token 1     -> 0x136  fe_characterselect_init      
  0x12C  token 2     -> 0x140  fe_characterselect_init      
  0x12C  token 3     -> 0x14A  fe_characterselect_init      
  0x136  token 0     -> 0x12C  fe_spotscreen_init           
  0x136  token 1     -> 0x137  fe_cups_init                 
  0x137  token 0     -> 0x136  fe_characterselect_init      
  0x137  token 1     -> 0x138  -                            
  0x138  token 0     -> 0x137  fe_cups_init                 
  0x138  token 1     -> 0x139  fe_cups_scoreboard_init      
  0x138  token 2     -> ?      game_init                    
  0x139  token any   -> 0x13A  fe_cups_win2_init            sub_0801E410() vs #1 eq
  0x139  token any   -> 0x137  fe_cups_init                 sub_0801E410() vs #1 !eq and sub_0801E410() vs #1 gt and sub_0801E410() vs #2 eq
  0x139  token any   -> 0x138  -                            sub_0801E410() vs #1 !eq and sub_0801E410() vs #1 !gt and sub_0801E410() vs #0 eq
  0x13A  token any   -> 0x137  fe_cups_init                 
  0x140  token 0     -> 0x12C  fe_spotscreen_init           
  0x140  token 1     -> 0x141  fe_tracks_init               
  0x141  token 0     -> 0x140  fe_characterselect_init      
  0x141  token 1     -> 0x142  game_init                    
  0x142  token 0,1   -> 0x141  fe_tracks_init               
  0x142  token 2     -> 0x142  game_init                    
  0x142  token 3,4,5,6,7 -> ?      game_init                    
  0x14A  token 0     -> 0x12C  fe_spotscreen_init           
  0x14A  token 1,2,3,4,5,6,7 -> 0x14B  fe_tracks_init               
  0x14B  token 0     -> 0x14A  fe_characterselect_init      
  0x14B  token 1     -> 0x14C  game_init                    
  0x14B  token 2,3,4,5,6,7 -> ?      game_init                    
  0x14C  token 0,1   -> 0x14B  fe_tracks_init               
  0x14C  token 2,3,4,5,6,7 -> ?      game_init                    
  0x190  token any   -> 0x064  fe_title_init                
  0x19A  token any   -> 0x064  fe_title_init                
  0x85D  token any   -> 0x85E  fe_credits_screen_init       
  0x85E  token any   -> 0x0D8  fe_cranky_init               
  0x87B  token any   -> 0x0D8  fe_cranky_init               
  0x88F  token any   -> 0x0C8  fe_spotscreen_init           
  0x890  token any   -> 0x064  fe_title_init                
  0xFFFF  token any   -> 0x064  fe_title_init                
```

## The options screen

`fe_options_init(mode)` and `fe_options_process` are one list screen with
two modes: 0, the options, and 1, the languages. `gOptionsModes` gives each
mode `{title text, list of item texts, count}` (6 and 5 items); the items'
texts are drawn into sprites once (`gOptionsItemSprites`), and seven rows are
shown with the selected item always on the fourth. `gOptionsState` holds the
cursor, the first row, the mode and a phase:

| Phase | What happens |
|---|---|
| 0 | UP/DOWN move the cursor; SELECT moves down and wraps; A or START → phase 1 and B → phase 2, both with `fade_to_black` |
| 1 | when the fade is done: mode 1 stores the cursor as the language (`gGameSetup + 0x18`) and calls `mcp_process(0)`; mode 0 jumps through a table of six addresses (below) |
| 2 | when the fade is done: `mcp_process(0)` |

In this build the options list is mostly test wiring. Every entry ends in
`mcp_process(token)` in state `0x190`, which starts a screen in state `0x191`
(any exit from that state returns to the options):

| Item | Code | Result |
|---|---|---|
| Language | token 1 | `fe_options_init(1)`, the language list |
| Sound | token 2 | `fe_name_init`, the initials screen |
| Secret | sets `gGameSetup + 0x6C..0x77` to 1, 2, 3, 4 in turn, the 12 bytes after them to 1 where 0, and bit `0x10` in `+0x21` and `+0x22`; token 3 | unlocks everything; back to the title, which now leads to the DIFFICULTY (team) screen |
| Multiplayer Weapons | token 4 | `fe_boss_win_init`, the YOU WIN screen |
| Ghost | token 5 | `fe_credits_screen_init`, the credits |
| Clear Scores | `save_defaults`, `save_write`; token 6 | back to the title |

Every frame the screen also draws a build stamp in the corner: the number
`0x16` (22), which is also the save format's version byte.

The screen's own code allows more modes: modes other than 0 and 1 simply
leave through `mcp_process(0)`. The fuller restore
([`patches/README.md`](../patches/README.md)) uses that to add a Sound screen
and a Clear Scores confirmation as modes 2 and 3.

The initials screen (`fe_name_init`, `fe_name_process`) offers 32 symbols, A
to Z and 0 to 5, because the three initials are packed 5 bits each into one
halfword of the save (`gGameSetup + 0x24`). A enters a letter and, after the
third, confirms; B deletes one. The count of letters entered is the byte at
`0x0202D723`.

## The save

`eeprom_load` reads 64 blocks of 8 bytes (a 4 kbit EEPROM, `EEPROM_V122`)
into `gSaveRead` and `gSaveImage`; a wrong ID or checksum gives
`save_defaults`. `save_write` packs the saved fields of `gGameSetup` into
`gSaveImage` (`save_pack`) and writes the blocks that changed. It is called
when a screen finishes (`mcp_process`), in the options, and after a cup.

| Offset | Contents |
|---|---|
| `0x00` | the ROM header's game code, `RARE` |
| `0x04` | `gGameSetup + 0x1C` (word) |
| `0x08`..`0x13` | 12 bytes: `+0x6C + i` in the low nibble, `+0x78 + i` in the high |
| `0x14` | `+0x16` in the low nibble, the language (`+0x18`) in the high |
| `0x16` | `+0x1F8` (halfword) |
| `0x18`..`0x1A` | `+0x20`..`+0x22` |
| `0x1B` | the version, `0x16` |
| `0x1C`, `0x1E` | `+0x24` (halfword: the initials), `+0x26` (byte) |
| `0x20`..`0xFD` | unused |
| `0xFE` | checksum: minus the sum of bytes `0x00`..`0xFD` |
| `0x100`..`0x1FF` | 256 bytes copied from `0x0202D948` (the records) |

## The title screen logo

When the title screen opens (state `0x064`), the logo builds itself in
about two seconds. `fe_title_draw` (its part at `0x080150D6`) steps a frame
counter from 1 to 119 and copies entry *t* of 16 halfword tables into
`gTitleLogoX`/`gTitleLogoY` (five groups) and `gTitleLogoScaleX`/`ScaleY`
(the first three):

| Group | Comes from | Frames | Tables |
|---|---|---|---|
| DIDDY | the left edge (x −60) | 0–23, a squash-and-stretch wobble until about 100 | `gTitleDiddyX`, `Y`, `ScaleX`, `ScaleY` |
| KONG | the right edge (x 300) | the same frames and the same scale curves (identical copies) | `gTitleKong*` |
| PILOT | the bottom (y 160): sinks to 169, then jumps up and overshoots to 77 by frame 56 | 0–60, wobbles twice | `gTitlePilot*` (y stored before x) |
| left and right wing | the top corners: pull back about 15 px off-screen, then sweep in between frames 70 and 80 | 0–80 | `gTitleWingLX`, `LY`, `RX`, `RY` |

Every group comes to rest at (120, 80), the centre of the screen, at scale
256 (normal size). The 25 tables are one 6000-byte block at `0x086535B0`:
five per group (x, y, a third channel, x scale, y scale). The game never
reads the third channels (all 0) or the wings' scale tables (all 256), so
the wings never stretch. `make extract` writes the block as
`assets/frontend/title_logo_motion.txt`, one line per frame
([`tools/motion.py`](../tools/motion.py)); raising PILOT's resting `y` from
80 to 60 there and rebuilding tucks it behind DIDDY KONG, as expected.

