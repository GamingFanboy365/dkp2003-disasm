# Diddy Kong Pilot (2003 prototype build) disassembly

ROM      := dkp.gba
ELF      := $(ROM:.gba=.elf)
BASEROM  := baserom.gba

PREFIX   ?= arm-none-eabi-
AS       := $(PREFIX)as
LD       := $(PREFIX)ld
OBJCOPY  := $(PREFIX)objcopy

ASFLAGS  := -mcpu=arm7tdmi -I .
LDFLAGS  := -T ld_script.ld -Map $(ROM:.gba=.map) --no-warn-rwx-segments

.DEFAULT_GOAL := all
include objects.mk

# asm/*.s, data/*.s, ld_script.ld and objects.mk are generated from the ROM
# (tools/regen.sh); make runs it when they are missing.
objects.mk ld_script.ld &: | $(BASEROM)
	sh tools/regen.sh

$(BASEROM):
	@echo "$(BASEROM) is missing: copy your ROM here (SHA1 0cb385781742c25bf9d4cbeae8e83f7750af48db)"; exit 1

.PHONY: all compare clean extract assets
all: $(ROM)

# Game assets (graphics, palettes, levels): `make extract` writes assets/ from
# baserom.gba once; the build converts them to build/assets/*.bin.
ASSET_STAMP := build/assets/.stamp
ASSET_SRCS  := $(shell find assets -type f 2>/dev/null)

extract: $(BASEROM)
	python3 tools/assets.py extract $(BASEROM)

assets: $(ASSET_STAMP)
$(ASSET_STAMP): config/assets.txt tools/assets.py $(ASSET_SRCS)
	@test -d assets || { echo "assets/ is missing: run 'make extract' first"; exit 1; }
	python3 tools/assets.py build
	@touch $@

compare: $(ROM)
	@sha1sum -c dkp.sha1

$(ROM): $(ELF)
	$(OBJCOPY) -O binary $< $@

$(ELF): $(OBJS) ld_script.ld
	$(LD) $(LDFLAGS) -o $@ $(OBJS)

build/%.o: %.s asm/macros.inc $(BASEROM) $(ASSET_STAMP)
	@mkdir -p $(dir $@)
	$(AS) $(ASFLAGS) -o $@ $<

clean:
	rm -rf build $(ROM) $(ELF) $(ROM:.gba=.map)
# (assets/ is kept; delete it and run `make extract` to start over)

# IPS patches (see patches/README.md)
.PHONY: patch
patch: patches/fix_sound_loop.ips patches/debug_menu.ips patches/no_agbprint.ips patches/fix_tied_places.ips patches/dkp2003_fixes.ips patches/pause_menu.ips \
       patches/debug_menu_select.ips patches/no_version_number.ips patches/podium_tiles.ips patches/restore_code.ips \
       patches/dkp2003_restore_conservative.ips patches/dkp2003_restore_fuller.ips \
       patches/overhead_camera.ips patches/barrel_roll.ips patches/wide_courses.ips patches/auto_return.ips \
       patches/dkp2003_2001style.ips
patches/fix_sound_loop.ips: patches/fix_sound_loop.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@ dkp_fixed.gba
patches/debug_menu.ips: patches/debug_menu.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@ dkp_debug.gba
patches/fix_tied_places.ips: patches/fix_tied_places.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@
patches/no_agbprint.ips: patches/no_agbprint.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@ dkp_no_agbprint.gba
# both fixes in one patch: the sound loop and flash-cart booting
patches/dkp2003_fixes.ips: patches/fix_sound_loop.s patches/no_agbprint.s patches/fix_tied_places.s tools/make_patch.py $(BASEROM)
	mkdir -p build && cat patches/fix_tied_places.s patches/fix_sound_loop.s patches/no_agbprint.s > build/dkp2003_fixes.s
	python3 tools/make_patch.py $(BASEROM) build/dkp2003_fixes.s $@ dkp2003_fixes.gba
# recoloured pause menu: holds game graphics, so it is built here and not committed
patches/pause_menu.ips: tools/pause_menu_patch.py tools/rare_sprite.py $(BASEROM)
	python3 tools/pause_menu_patch.py $(BASEROM) $@ dkp_pause_menu.gba
patches/debug_menu_select.ips: patches/debug_menu_select.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@
patches/no_version_number.ips: patches/no_version_number.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@
patches/podium_tiles.ips: patches/podium_tiles.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@

# The conservative restore: the fixes, plus what the ROM already contains but
# never reaches. One patch for the original ROM. It includes pause_menu.ips
# (game graphics), so it is built here and not committed.
RESTORE_CONSERVATIVE := patches/fix_sound_loop.ips patches/no_agbprint.ips patches/pause_menu.ips \
                        patches/debug_menu_select.ips patches/no_version_number.ips patches/podium_tiles.ips
patches/dkp2003_restore_conservative.ips: $(RESTORE_CONSERVATIVE) tools/merge_ips.py $(BASEROM)
	python3 tools/merge_ips.py $@ $(RESTORE_CONSERVATIVE) --rom $(BASEROM) dkp2003_restore_conservative.gba

# The fuller restore: the conservative one plus new work. restore_code.ips is
# this project's own code (restore/: the options menu, the Time Trial clock,
# the podium's place in the cup flow, the debug menu's Level item),
# compiled and appended to the ROM; it replaces the code that drew the "22",
# so no_version_number is not needed.
patches/restore_code.ips: $(wildcard restore/*) tools/build_restore.py tools/make_patch.py tools/fetext.py $(BASEROM)
	python3 tools/build_restore.py $(BASEROM) $@
# the letters ç and ñ: copies of the game's fonts with the marks added, so built here and not committed
patches/accent_glyphs.ips: tools/glyph_patch.py tools/rare_sprite.py tools/fetext.py $(BASEROM)
	python3 tools/glyph_patch.py $(BASEROM) $@
# the cup podium's racers stay on their steps: longer copies of its motion tables, so built here too
patches/podium_motion.ips: tools/podium_patch.py $(BASEROM)
	python3 tools/podium_patch.py $(BASEROM) $@
RESTORE_FULLER := patches/fix_sound_loop.ips patches/no_agbprint.ips patches/pause_menu.ips \
                  patches/debug_menu_select.ips patches/restore_code.ips patches/accent_glyphs.ips \
                  patches/podium_tiles.ips patches/podium_motion.ips
patches/dkp2003_restore_fuller.ips: $(RESTORE_FULLER) tools/merge_ips.py $(BASEROM)
	python3 tools/merge_ips.py $@ $(RESTORE_FULLER) --rom $(BASEROM) dkp2003_restore_fuller.gba

# The 2001-style races: a separate hack, not part of the restores. Only this
# project's code and values, so it is committed. It changes different bytes
# from the restores, so it can also be merged with one of them.
patches/overhead_camera.ips: patches/overhead_camera.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@
patches/barrel_roll.ips: patches/barrel_roll.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@
patches/auto_return.ips: patches/auto_return.s tools/make_patch.py $(BASEROM)
	python3 tools/make_patch.py $(BASEROM) $< $@
# holds the courses' wall and hit data, so it is built here and not kept in git
patches/wide_courses.ips: tools/widen_walls.py tools/hits.py tools/make_patch.py $(BASEROM)
	python3 tools/widen_walls.py $(BASEROM) $@

STYLE2001 := patches/dkp2003_fixes.ips patches/overhead_camera.ips patches/barrel_roll.ips \
             patches/wide_courses.ips patches/auto_return.ips
patches/dkp2003_2001style.ips: $(STYLE2001) tools/merge_ips.py $(BASEROM)
	python3 tools/merge_ips.py $@ $(STYLE2001) --rom $(BASEROM) dkp2003_2001style.gba

