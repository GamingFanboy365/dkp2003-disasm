/*
 * Fuller restore: a running clock in Time Trial.
 *
 * New code. The game times a time trial (the race monitor object counts
 * frames at +0xA8 once the race starts, and stores it at each lap for the
 * time sheet) but its HUD has no object that shows the clock, and no sprite
 * set with all ten digits. The menus' medium font is stored in the same
 * sprite format the race engine draws, so the clock is seven ordinary HUD
 * objects, "M:SS.HH", each pointed at one glyph of that font.
 *
 * The carrier objects are of the crosshair HUD class (42), whose per-frame
 * function does nothing; they are marked in their private byte +0xA0 so that
 * timer_frame finds them again without any memory of its own.
 */
#include "game.h"

#define obj_new         FN(0x08001F58, u8 *, (int class))
#define obj_initialise  FN(0x0800202C, void, (u8 *obj, int arg))

#define gObjProcessList (*(u8 *volatile *)0x02004374)   /* objects, linked through +0x04 */
#define gSprites        ((u8 *)0x02018F34)              /* slots of 0x18 bytes */
#define gRacerObjects   ((u8 *volatile *)0x0200434C)
#define gLocalPlayerIndex (*(volatile int *)0x0202DE58)

enum { MODE_TIME_TRIAL = 1 };
enum { CLASS_HUD_CROSSHAIR = 42, HUD_INIT_ARG = 8 };    /* as init_race_monitor creates its HUD objects */
enum { OBJ_CLASS = 0x02, OBJ_NEXT = 0x04, OBJ_X = 0x24, OBJ_Y = 0x28, OBJ_SPRITE = 0x5A, OBJ_PRIVATE = 0xA0 };
enum { SPR_FRAME = 0x08, SPR_PALETTE = 0x10, SPR_GRAPHICS = 0x14, SPR_SIZE = 0x18 };
enum { MARK = 0x80 };
enum { RACER_LAP = 0x11F, LAPS = 3 };                   /* the lap being flown, 1..3; 4 once the race is over */
enum { LAP_MARKS = 0xB0 };                              /* gGameSetup: per racer 10 words, [n] = the clock at the end of lap n */

/* font_medium frames (gFontMediumGlyphs): digits 15..24, ':' 25, '.' 13 */
enum { GLYPH_0 = 15, GLYPH_COLON = 25, GLYPH_DOT = 13 };
enum { CLOCK_GLYPHS = 7, CLOCK_Y = 14 };
static const u8 clock_x[CLOCK_GLYPHS] = { 178, 187, 192, 202, 211, 216, 226 };   /* M : S S . H H */

static u8 *sprite_of(u8 *obj)
{
    return gSprites + *(u16 *)(obj + OBJ_SPRITE) * SPR_SIZE;
}

/* From init_race_monitor, before it creates the HUD. */
void timer_init(void)
{
    int i;
    if (*(short *)gGameSetup != MODE_TIME_TRIAL)
        return;
    for (i = 0; i < CLOCK_GLYPHS; i++) {
        u8 *obj = obj_new(CLASS_HUD_CROSSHAIR), *spr;
        if (!obj)
            return;
        obj_initialise(obj, HUD_INIT_ARG);          /* a screen-space sprite, like the other HUD objects */
        obj[OBJ_PRIVATE] = MARK | i;
        *(int *)(obj + OBJ_X) = clock_x[i] << 8;
        *(int *)(obj + OBJ_Y) = CLOCK_Y << 8;
        spr = sprite_of(obj);
        *(const void **)(spr + SPR_GRAPHICS) = gFontMediumSprites;
        *(const void **)(spr + SPR_PALETTE) = gFontMediumPalette;
        *(u16 *)(spr + SPR_FRAME) = i == 1 ? GLYPH_COLON : i == 4 ? GLYPH_DOT : GLYPH_0;
    }
}

/* From act_race_monitor, every frame. */
void timer_frame(u8 *monitor)
{
    u32 frames, digits[CLOCK_GLYPHS];
    u8 *obj;
    if (*(short *)gGameSetup != MODE_TIME_TRIAL)
        return;
    frames = *(u32 *)(monitor + 0xA8);              /* it runs on after the finish, so then show the */
    obj = gRacerObjects[gLocalPlayerIndex];         /* final mark: the time sheet's Race time. (The */
    if (obj && (signed char)obj[RACER_LAP] > LAPS)  /* marks are not cleared when a race restarts.) */
        frames = *(u32 *)(gGameSetup + LAP_MARKS + (gLocalPlayerIndex * 10 + LAPS) * 4);
    if (frames > 9 * 3600 + 59 * 60 + 59)           /* 9:59.98 is all the clock can show */
        frames = 9 * 3600 + 59 * 60 + 59;
    digits[0] = frames / 3600;
    digits[2] = frames / 60 % 60 / 10;
    digits[3] = frames / 60 % 10;
    digits[5] = frames % 60 * 100 / 60 / 10;        /* hundredths, as fe_text_time works them out */
    digits[6] = frames % 60 * 100 / 60 % 10;
    for (obj = gObjProcessList; obj; obj = *(u8 **)(obj + OBJ_NEXT)) {
        int i = obj[OBJ_PRIVATE] ^ MARK;
        if (obj[OBJ_CLASS] == CLASS_HUD_CROSSHAIR && i < CLOCK_GLYPHS && i != 1 && i != 4)
            *(u16 *)(sprite_of(obj) + SPR_FRAME) = GLYPH_0 + digits[i];
    }
}
