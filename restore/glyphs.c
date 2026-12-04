/*
 * Fuller restore: the letters ç and ñ.
 *
 * New code. patches/accent_glyphs.ips (tools/glyph_patch.py) appends a copy
 * of the medium and of the small font in which 'c' carries a cedilla and
 * 'n' a tilde, and gives the text codes of ç and ñ the frame numbers 0xF0
 * and 0xF1 in the fonts' glyph tables. This draws those two "frames" from
 * the copies.
 *
 * It replaces the call to fe_spr_draw_frame in fe_spr_draw, which draws a
 * text into a sprite once (the way the options and language lists are
 * made); that is where the game's only ç and ñ are, in "Français" and
 * "Español". Text drawn glyph by glyph every frame (fe_text_draw) skips the
 * two codes as before: hooks.s makes it treat frames from 0xF0 as "none".
 */
#include "game.h"

#define fe_spr_draw_frame FN(0x08018304, void, (int x, int y, const void *container, int frame, void *dest, int w, int h))

#define FONT_MEDIUM      ((const void *)0x086453B0)
#define FONT_SMALL       ((const void *)0x086438A0)
#define FONT_MEDIUM_COPY ((const void *)0x08BB8000)     /* tools/glyph_patch.py puts them here */
#define FONT_SMALL_COPY  ((const void *)0x08BBB000)
enum { FRAME_CEDILLA = 0xF0, FRAME_TILDE = 0xF1, FRAME_C = 66, FRAME_N = 77 };

void draw_glyph_frame(int x, int y, const void *container, int frame, void *dest, int w, int h)
{
    if (frame >= FRAME_CEDILLA) {
        if (container == FONT_MEDIUM)
            container = FONT_MEDIUM_COPY;
        else if (container == FONT_SMALL)
            container = FONT_SMALL_COPY;
        else
            return;
        frame = frame == FRAME_CEDILLA ? FRAME_C : FRAME_N;
    }
    fe_spr_draw_frame(x, y, container, frame, dest, w, h);
}
