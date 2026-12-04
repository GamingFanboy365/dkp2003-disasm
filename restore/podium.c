/*
 * Fuller restore: the cup podium after a cup win.
 *
 * The game has a complete podium scene (fe_cups_win_init) that nothing but
 * the debug menu opens; when a cup is won it goes from the FINISHED banner
 * (flow state 0xD6) straight to the trophy screen (0x85D). The podium ends
 * the way the trophy screen does, with mcp_process(0), so it was made for a
 * place in that flow. Here it gets one: between the banner and the trophy.
 *
 * mcp_process, for state 0xD6, stores state 0x85D and calls
 * fe_cups_trophy_init; that call now comes here. The first time, the state
 * goes back to 0xD6 and the podium starts; when the podium finishes,
 * mcp_process arrives here again and the trophy screen follows. One bit
 * remembers which pass this is (cleared at boot, in case the power went in
 * between).
 */
#include "game.h"

#define fe_cups_win_init     FN(0x0801A8A8, void, (void))
#define fe_cups_trophy_init  FN(0x08022548, void, (void))
#define gMcpState            (*(volatile u32 *)0x0202DEC8)
enum { MCP_FINISHED_BANNER = 0xD6 };

void cup_won_next(void)
{
    u8 *s = settings();
    if (!(s[S_FLAGS] & FLAG_PODIUM_SHOWN)) {
        s[S_FLAGS] |= FLAG_PODIUM_SHOWN;
        gMcpState = MCP_FINISHED_BANNER;
        fe_cups_win_init();
    } else {
        s[S_FLAGS] &= ~FLAG_PODIUM_SHOWN;
        fe_cups_trophy_init();
    }
}
