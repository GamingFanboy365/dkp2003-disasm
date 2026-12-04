/*
 * Fuller restore: the debug menu's Level item starts the level it names.
 *
 * The game always starts a race from a course: it stores the course number
 * (gGameSetup + 0x84), copies the course's level and reverse flag from
 * gCourses, and calls game_init. The level supplies the track; the course
 * supplies the palette, the sky and the name card. The debug menu is older
 * than that: its Level item changes only the level, so every level is
 * drawn in the colours of whatever course was set last, and its last four
 * entries, which reach the boss levels 17-20, run them as ordinary races
 * (the very last as a battle), which shows garbage.
 *
 * The menu's "bl game_init" (shared by Level's START, Flyby and Edit Flyby)
 * now comes here first. The course is looked up from the level and the
 * menu's Play Mode, and a boss level is set up the way mcp_process sets up
 * a boss race: mode 3, two racers, and the cup whose boss it is.
 *
 * The four entries were labelled "20 - Newtest" ... "23 - Newtest"; they
 * get the boss courses' names, numbered like the others (level - 1).
 */
#include "game.h"

#define game_init   FN(0x080004B8, void, (void))
#define gCourses    ((const u32 *)0x08051D40)       /* 48 records of 11 words */
enum { COURSES = 48, COURSE_WORDS = 11, COURSE_LEVEL = 1, COURSE_REVERSE = 2 };
enum { FIRST_BOSS_COURSE = 36 };                    /* mcp_process: a cup's boss is course 36 + cup */
/* gGameSetup, in halfwords */
enum { GS_MODE = 0x00 / 2, GS_PLAY_MODE = 0x02 / 2, GS_CUP = 0x28 / 2,
       GS_COURSE = 0x84 / 2, GS_LEVEL = 0x86 / 2, GS_RACERS = 0x88 / 2 };
enum { MODE_CUP = 0, MODE_BOSS = 3, MODE_BATTLE = 6 };
enum { PLAY_NORMAL = 0, PLAY_REVERSE = 1, PLAY_EDIT_FLYBY = 3, PLAY_EDIT_FLYBY_REVERSE = 4 };

const char debug_boss_names[4][24] = {              /* levels 17-20; 20 characters, like the game's own */
    "16 - Boss Bother    ",
    "17 - Boss Bash      ",
    "18 - Boss Bop       ",
    "19 - Boss Brawl     ",
};

void debug_start(void)
{
    short *gs = (short *)gGameSetup;
    int level = gs[GS_LEVEL], play = gs[GS_PLAY_MODE];
    int reverse = play == PLAY_REVERSE || play == PLAY_EDIT_FLYBY_REVERSE;
    int c, course = -1;

    for (c = 0; c < COURSES; c++) {
        const u32 *rec = gCourses + c * COURSE_WORDS;
        if (rec[COURSE_LEVEL] != (u32)level)
            continue;
        if (course < 0)
            course = c;                             /* the level's first course, if none runs it this way */
        if (rec[COURSE_REVERSE] == (u32)reverse) {
            course = c;
            break;
        }
    }
    if (course >= 0) {
        gs[GS_COURSE] = course;
        if (course >= FIRST_BOSS_COURSE) {
            gs[GS_MODE] = MODE_BOSS;
            gs[GS_RACERS] = 2;
            gs[GS_CUP] = course - FIRST_BOSS_COURSE;
            if (reverse)                            /* the boss levels have no reverse course */
                gs[GS_PLAY_MODE] = play - 1;
        } else if (gs[GS_MODE] == MODE_BOSS || gs[GS_MODE] == MODE_BATTLE) {
            gs[GS_MODE] = MODE_CUP;                 /* left over from a boss entry */
            gs[GS_RACERS] = 8;
        }
    }
    game_init();
}
