/*
 * Fuller restore: a working options menu for Diddy Kong Pilot (2003).
 *
 * New code, not recovered game code. It is compiled for the GBA, appended to
 * the end of the ROM and reached through the hooks in hooks.s. The game's
 * own options screen (fe_options_init / fe_options_process) is a list menu
 * driven by a table of modes {title text, item texts, count}; this adds two
 * modes to that table and a per-frame hook, and reuses everything else.
 *
 *   Sound                 mode 2: Music and Effects, 0..16, LEFT/RIGHT
 *   Multiplayer Weapons   On/Off, toggled in the list
 *   Ghost                 On/Off, toggled in the list
 *   Clear Scores          mode 3: No / Yes
 *   NAME screen           a hint once three initials are entered
 *
 * The four settings live in bytes 0x20..0x23 of the game's save image, which
 * the game never uses: they are written to the EEPROM and read back with the
 * rest of the save, and the save's checksum already covers them.
 */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

/* ---- the game (addresses from config/symbols.txt and ram_symbols.txt;
 *      functions are Thumb, so their pointers have bit 0 set) ---- */
#define FN(addr, ret, args) ((ret (*) args)((addr) | 1))
#define fe_options_init   FN(0x0801BEE0, void, (int mode))
#define fe_text_draw      FN(0x08018B10, void, (const u8 *str, const void *font, const void *pal, int x, int y))
#define fe_text_number    FN(0x08018750, void, (u8 *buf, int n))
#define snd_play          FN(0x0802F11E, int, (int id, int vol, int pitch))
#define sound_set_master  FN(0x0801E014, void, (int level))
#define save_defaults     FN(0x0801D4EC, void, (void))
#define save_write        FN(0x0801D698, void, (void))
#define eeprom_load       FN(0x0801D55C, void, (void))

#define gKeysNew      (*(volatile u16 *)0x0300565E)
#define gModeFlags    (*(volatile u32 *)0x0300566C)
#define gMcpState     (*(volatile u32 *)0x0202DEC8)
#define gGameSetup    ((u8 *)0x0202D74C)
#define gSoundVolume  ((volatile int *)0x0202DEA8)     /* {master 0..16, balance -16..16, ...} */
#define gFontMedium   ((const void *)0x0863FDE8)
#define gFeTextTables ((const u16 *const *const *)0x0863FDC0)
#define gSaveImage    ((u8 *)0x0202DC48)
#define gStateFunc    (*(volatile u32 *)0x03005670)
#define gNameCount    (*(volatile u8 *)0x0202D723)     /* initials entered on the NAME screen */
#define FE_NAME_PROCESS 0x0801CB55

struct OptionsState { int cursor, top, mode, phase; };  /* phase: 0 choosing, 1 confirmed, 2 cancelled */
#define gOptions ((struct OptionsState *)0x0202D6F4)

enum { KEY_A = 1, KEY_B = 2, KEY_SELECT = 4, KEY_START = 8, KEY_RIGHT = 0x10, KEY_LEFT = 0x20 };
enum { FADE_DONE = 0x800 };                 /* gModeFlags */
enum { SND_CURSOR = 0xC0 };
enum { MCP_OPTIONS_SUB = 0x191 };           /* a screen opened from the options: any exit returns to them */

/* ---- settings (save image + 0x20) ---- */
enum { S_MAGIC, S_MUSIC, S_EFFECTS, S_FLAGS };
enum { MAGIC = 0xA5, FLAG_GHOST_OFF = 1, FLAG_WEAPONS_OFF = 2 };  /* hooks.s tests the same bits */
enum { VOLUME_MAX = 16 };

static u8 *settings(void)
{
    u8 *s = gSaveImage + 0x20;
    if (s[S_MAGIC] != MAGIC || s[S_MUSIC] > VOLUME_MAX || s[S_EFFECTS] > VOLUME_MAX) {
        s[S_MAGIC] = MAGIC;                 /* no settings saved yet: the game's own defaults */
        s[S_MUSIC] = VOLUME_MAX;
        s[S_EFFECTS] = VOLUME_MAX;
        s[S_FLAGS] = 0;
    }
    return s;
}

static int div_round(int a, int b)          /* small positive numbers; no library division */
{
    int q = 0;
    a += b >> 1;
    while (a >= b) {
        a -= b;
        q++;
    }
    return q;
}

/* The engine has a master level and a balance (above 0 turns the music
 * down, below 0 the effects; sound_set_master applies both). Two independent
 * levels map onto that exactly: the louder one is the master. */
static void apply_sound(void)
{
    u8 *s = settings();
    int m = s[S_MUSIC], e = s[S_EFFECTS];
    int master = m > e ? m : e, balance = 0;
    if (m < e)
        balance = 16 - div_round(16 * m, e);
    else if (e < m)
        balance = -(16 - div_round(16 * e, m));
    gSoundVolume[1] = balance;
    sound_set_master(master);
}

/* ---- text ---- */
#include "strings.h"                        /* generated: the new strings in the game's character codes */

/* Replaces fe_get_text: ids from NEW_TEXT_BASE are the strings above. The
 * NAME screen's prompt ("Enter Your Initials", id 0x8E) becomes a hint once
 * all three initials are in: A confirms and B deletes, which nothing on the
 * screen said. */
enum { TEXT_ENTER_INITIALS = 0x8E };
const u8 *get_text(int id, int line)
{
    const u16 *s;
    if (id == TEXT_ENTER_INITIALS && gStateFunc == FE_NAME_PROCESS && gNameCount == 3)
        id = TEXT_NAME_DONE;
    if (id >= NEW_TEXT_BASE)
        s = new_text[id - NEW_TEXT_BASE];
    else
        s = gFeTextTables[*(short *)(gGameSetup + 0x18)][id];
    return (const u8 *)s + (line > 0 ? s[line] : s[0] * 2);
}

/* ---- the options screen ---- */
static const int items_options[] = { 0x44, 0x3F, 0x40, 0x41, 0x42, 0x43 };  /* the game's own lists */
static const int items_language[] = { 0x45, 0x46, 0x47, 0x48, 0x49 };
static const int items_sound[] = { TEXT_MUSIC, TEXT_EFFECTS };
static const int items_clear[] = { TEXT_NO, TEXT_YES };
enum { MODE_OPTIONS, MODE_LANGUAGE, MODE_SOUND, MODE_CLEAR };
enum { ITEM_SOUND = 1, ITEM_WEAPONS = 3, ITEM_GHOST = 4, ITEM_CLEAR = 5 };

const struct { int title; const int *items; int count; } mode_table[] = {
    { 0x3E, items_options, 6 },
    { 0x4A, items_language, 5 },
    { TEXT_SOUND, items_sound, 2 },
    { TEXT_CLEAR_SCORES, items_clear, 2 },
};

/* From the options list's jump table (through glue.s): open a sub-screen
 * the way the game opens the language list. */
void enter_mode(int mode)
{
    gMcpState = MCP_OPTIONS_SUB;
    fe_options_init(mode);
}

/* The list shows 7 rows, with the selected item on row 3; an item is centred
 * on x = 120, and its value is drawn to the right of the labels. */
enum { VALUE_X_OPTIONS = 196, VALUE_X_SOUND = 164, VALUE_Y = 0x28 };
static void draw_value(int item, const u8 *str, int x)
{
    int row = item - gOptions->cursor + 3;
    if (row >= 0 && row <= 6)
        fe_text_draw(str, gFontMedium, 0, x, VALUE_Y + 16 * row);
}

/* Called every frame from fe_options_process, where it drew the "22". */
void frame_hook(void)
{
    struct OptionsState *o = gOptions;
    u8 *s = settings();
    int keys = gKeysNew;
    u8 buf[8];

    if (o->phase == 0) {
        if (o->mode == MODE_OPTIONS && (o->cursor == ITEM_WEAPONS || o->cursor == ITEM_GHOST) &&
                (keys & (KEY_A | KEY_START | KEY_LEFT | KEY_RIGHT))) {
            s[S_FLAGS] ^= o->cursor == ITEM_GHOST ? FLAG_GHOST_OFF : FLAG_WEAPONS_OFF;
            snd_play(SND_CURSOR, 0x7F, 0x10000);
            gKeysNew = keys & ~(KEY_A | KEY_START);   /* a toggle, not a screen to open */
        } else if (o->mode == MODE_SOUND && (keys & (KEY_LEFT | KEY_RIGHT))) {
            u8 *v = &s[S_MUSIC + o->cursor];
            if ((keys & KEY_RIGHT) && *v < VOLUME_MAX)
                ++*v;
            else if ((keys & KEY_LEFT) && *v > 0)
                --*v;
            apply_sound();
            snd_play(SND_CURSOR, 0x7F, 0x10000);
        }
    } else if (o->phase == 1 && o->mode == MODE_CLEAR && o->cursor == 1 && (gModeFlags & FADE_DONE)) {
        save_defaults();                    /* "Yes": what Clear Scores did at once before */
        save_write();
    }

    if (o->mode == MODE_OPTIONS) {
        draw_value(ITEM_WEAPONS, s[S_FLAGS] & FLAG_WEAPONS_OFF ? text_off : text_on, VALUE_X_OPTIONS);
        draw_value(ITEM_GHOST, s[S_FLAGS] & FLAG_GHOST_OFF ? text_off : text_on, VALUE_X_OPTIONS);
    } else if (o->mode == MODE_SOUND) {
        fe_text_number(buf, s[S_MUSIC]);
        draw_value(0, buf, VALUE_X_SOUND);
        fe_text_number(buf, s[S_EFFECTS]);
        draw_value(1, buf, VALUE_X_SOUND);
    }
}

/* Replaces the call to eeprom_load at boot: the saved levels apply at once. */
void boot_hook(void)
{
    eeprom_load();
    apply_sound();
}
