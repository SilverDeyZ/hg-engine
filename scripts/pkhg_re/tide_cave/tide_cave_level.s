// Native type2/first-input-frame dispatch. Matches tested Clair migration.
// Script IDs one-based, normal Squirtle export1 unchanged.
.include "asm/include/vars.inc"
.data
    .byte 2
    .hword 2, 0
    .byte 1
    .word tide_guard_table-.-4
    .byte 0
tide_guard_table:
    .hword VAR_TEMP_x4004, 1, 3
    .hword 0
    .balign 4
