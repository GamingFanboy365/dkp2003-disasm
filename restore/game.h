/* Fuller restore: what the new code needs to know about the game.
 * Addresses come from config/symbols.txt and config/ram_symbols.txt. */
#ifndef GAME_H
#define GAME_H

typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

/* The game's functions are Thumb code, so their pointers have bit 0 set. */
#define FN(addr, ret, args) ((ret (*) args)((addr) | 1))

#define gGameSetup    ((u8 *)0x0202D74C)
#define gFontMediumSprites ((const void *)0x086453B0)   /* Rare sprite container: font_medium */
#define gFontMediumPalette ((const void *)0x0863FD80)

/* The restore's own state: 4 bytes in the game's save image (+0x20), which
 * the game never uses. settings() gives them defaults when they are not
 * there yet. hooks.s tests the ghost and weapons bits too. */
enum { S_MAGIC, S_MUSIC, S_EFFECTS, S_FLAGS };
enum { MAGIC = 0xA5, FLAG_GHOST_OFF = 1, FLAG_WEAPONS_OFF = 2, FLAG_PODIUM_SHOWN = 4 };
u8 *settings(void);

#endif
