/* Fuller restore: new code appended to the ROM. BASE is the ROM's end. */
SECTIONS
{
    . = BASE;
    .text : { *(.text .text.*) *(.rodata .rodata.*) *(.glue_7 .glue_7t) }
    /* no writable data: all state lives in the game's save image */
    .data : { *(.data .data.*) }
    .bss : { *(.bss .bss.* COMMON) }
    ASSERT(SIZEOF(.data) == 0, "the restore code must not have initialised data")
    ASSERT(SIZEOF(.bss) == 0, "the restore code must not have static variables")
    /DISCARD/ : { *(.comment) *(.ARM.attributes) *(.note*) *(.ARM.exidx*) *(.ARM.extab*) }
}
