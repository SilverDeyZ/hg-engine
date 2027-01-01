.include "asm/include/interop_macros.inc"
.include "asm/include/scriptmacros.inc"
.include "asm/include/vars.inc"

.data

// Existing type 2 transition callback and type 1 frame table.
    .byte 2
    .hword 6, 0
    .byte 1
    .word scr_seq_T30_map_scripts_2-.-4
    .byte 0

scr_seq_T30_map_scripts_2:
    // The safety check must precede ordinary input and the existing call.
    .hword VAR_TEMP_x4004, 1, 18
    .hword VAR_UNK_407B, 1, 8
    .hword 0
    .balign 4
