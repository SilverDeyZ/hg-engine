.nds
.thumb

// Hatch cycles are a separate byte counter from daycare egg production.
// Native HandleDaycareStep (0206CD1C) keeps the existing Flame Body/Magma
// Armor decrement and its ordinary hatch/animation path. 32/29 steps are
// nearly 8x faster than vanilla 255/230; retain special-calendar discount.
// Compare >= instead of equality so native saves with an older 0..255
// counter normalize immediately rather than wrapping past the new target.
.open "base/arm9.bin", 0x02000000
.org 0x0206CCF8
    mov r0, #32
.org 0x0206CD06
    mov r0, #29
.org 0x0206CD12
    mov r0, #32
.org 0x0206CDBC
    bcc 0x0206CE3A
.close
