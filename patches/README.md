# Patches

Want both fixes at once? Apply **`dkp2003_fixes.ips`** to the original ROM:
it is `fix_sound_loop.ips` and `no_agbprint.ips` in one patch (result SHA1
`340c69771894bded9e753a7889ca07e0fc5c4c34`, the same as applying the two
separately). `make patch` rebuilds every patch here.

## `fix_sound_loop.ips`: endless zinger buzz after a zipper

Apply to the original ROM (SHA1 `0cb385781742c25bf9d4cbeae8e83f7750af48db`).
Result SHA1: `9afa37da01126426461207ab3833116da865020f`.

**Symptom:** a CPU racer's purple zinger gets you around the moment you fly
through a zipper, and a buzzing noise loops for the rest of the race.

**Cause:** a purple zinger (class 22, `act_red_zinger.c`) that is stuck to a
racer runs this every frame (`ROM 0x29A2C`, inside `sub_0802931C`):

```
if (victim.flags & 0x01000000)        // victim went through a zipper
    zinger_destroy(zinger, 0);        // stops the zinger's sounds, state = dying
                                      // BUG: falls through
if (zinger.buzz_handle == -1 && victim is the local player)
    zinger.buzz_handle = play(0xDD);  // "zinger on your plane" loop
```

The destroy call has just set the buzz handle to -1, so the code right after
it starts the loop again. The zinger is already dying, so nothing ever stops
that handle and it buzzes forever. It only happens to the local player,
because only they hear this buzz. The order doesn't matter: the zinger can
latch on first and you then take a zipper, or it can latch on while the
zipper flag is still set.

The blue zinger has the same check but exits after destroying itself, so it
is not affected.

**Fix (24 bytes at `0x29A2C`):** branch past the buzz-start code after the
destroy call. The `== -1` test is shortened to `adds r6,#1; beq` to make
room for the extra branch. No other behaviour changes.

**Verified** in mGBA with scripted input. On the original ROM the orphaned
sound 0xDD (221) was still playing 2,277 frames (about 38 seconds) after the
zinger was gone, when the run ended. On the patched ROM, with identical
inputs, it never starts, and normal zinger buzzes later in the run still play
and stop.

Rebuild: `make patch` (needs `baserom.gba`).

### Not included

While looking for this bug by reading the code, I found one more real defect
that is not patched here, because I could not show it causing anything
audible. In the gamesfx update (`ROM 0x1F3AE`), when a queued sound request
times out, its end callback is called with the context of hardware voice #3
(`ldr r0,[r6,#0x2c]`) instead of the request's own context
(`ldr r0,[r4,#0x3c]`).

## `debug_menu.ips`: boot into the hidden debug menu

Apply to the original ROM. Result SHA1:
`e7db2654a0b2dbf5c014e1f5bc45a7e4469ed4c6`. It can be combined with
`fix_sound_loop.ips`, because the two patches change different bytes.

The game still contains a working debug menu that nothing calls (see
[`docs/debug_menu.md`](../docs/debug_menu.md)). After the logos, the boot
code calls `fe_options_init(1)`, the language screen, with a `bl` at ROM
`0x1EE14`. The patch points that `bl` at `debug_menu_init` instead. The
menu's **New Frontend** item opens the normal title screen, so the rest of
the game stays reachable. Only the language screen is skipped at boot.

Tested in mGBA: it boots to the menu, and every item opens its screen.

## `no_agbprint.ips`: boot on flash carts

Apply to the original ROM. Result SHA1:
`b2c209b07a66cad0039d3b7d9e86c54eb5f5f244`. With `fix_sound_loop.ips` as
well (either order): `340c69771894bded9e753a7889ca07e0fc5c4c34`. It can
also be combined with `debug_menu.ips`; the three patches change different
bytes.

**Symptom:** the ROM runs in emulators but does not boot on real hardware
from a flash cart (reported on an EZ-Flash Omega).

**Cause:** the build still prints debug messages through Nintendo's
AGBPrint library, on every screen change and race start. The library keeps
its buffer in cartridge space at `0x09FE20F8` (protect register
`0x09FE2FFE`) and, when a message is waiting, `AGBPrintFlush` calls a
routine at `0x09FE209D` that only exists on the development hardware.
Emulators handle that area; on a flash cart the writes land in the cart's
own memory and register range, and the call jumps into whatever bytes are
there.

**Fix (12 bytes):** `bx lr` at the start of `AGBPrintInit`, `AGBPutc`,
`AGBPrint`, `AGBPrintf`, `AGBPrintFlush1Block` and `AGBPrintFlush`, so the
messages are dropped. A circulating "updated" dump of the September 2001
build has exactly this change to the same six functions, and boots on the
same cart.

**Checked** in mGBA: the patched ROM plays through the language screen,
title, menus and the flyby into a race. The screens match the unpatched ROM
apart from small timing shifts (the prints took CPU time). Confirmed on an
EZ-Flash Omega: the patched ROM boots and plays there. The build keeps two other debug-only paths that it never
takes in normal play: semihosting calls (`svc 0xAB`, newlib's
`initialise_monitor_handles` and file I/O) and the `0xEFFF` trap after a
failed assert.

The game saves to EEPROM (`EEPROM_V122`); set the cart to EEPROM if it
does not pick it.

## `pause_title.ips`: readable pause-menu title (built locally)

**Not in the repository:** its bytes are recoloured game graphics, so
`make patch` builds it from your `baserom.gba` with
`tools/pause_title_patch.py`. Apply it to the original ROM, alone or after
the other patches (it changes different bytes).

**Symptom:** in a race, the pause menu's "PAUSE OPTIONS" title is drawn in
grey and white with a thin yellow edge, while CONTINUE / RESTART / QUIT
are red and yellow.

**Cause:** the pause menu (sprite set 44, `act_pause`) has no palette of
its own; it is drawn with OBJ palette 0, the race HUD's. The options use
that palette's reds and yellows, but the title's letters use slots 13-15,
which hold the light grey, dark grey and white of the course map.

**Fix:** slots 13-15 are only used by the title, so the patch remaps them
in the sprite's pixels to the HUD palette's oranges (13 -> 4, 14 -> 3,
15 -> 7) and re-encodes the container in place (it comes out at exactly its
original size, 0x1280 bytes). The HUD palette is not touched, so the map and
counters keep their colours. Checked in mGBA: the title is orange with its
yellow outline, and selecting the options works as before.

