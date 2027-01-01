.nds
.thumb

// Exact vanilla menu callback badge arguments. Leave context checks and
// Fly's badge callback untouched.
.open "base/arm9.bin", 0x02000000
.org 0x020681D8
    mov r1, #6 // Strength: Glacier
.org 0x020683E8
    mov r1, #2 // Rock Climb: Plain
.org 0x02068884
    mov r1, #5 // Whirlpool: Mineral

// Restore the stock fishing call on every build before linking its precise
// bridge-only predicate; direct Surf continues to call the original.
.org 0x0206510C
    bl 0x0205B778
.close

.open "base/overlay/overlay_0001.bin", 0x021E5900

// Field control: after actual SurfableWater and Fog Badge checks, dispatch
// the normal A-button script, which separately checks for a viable lead.
.org 0x021E753C
    b 0x021E754C
    nop
    nop
    nop
    nop
    nop
    nop
    nop

// Waterfall automatic downward traversal: use actual Rising Badge instead
// of finding a party move. Retain the existing movement/context flag path.
.org 0x021E6BB6
    ldr r0, [r4, #0xC] // fieldSystem->saveData
    bl 0x02028E9C      // Save_PlayerData_GetProfile
    mov r1, #7
    bl 0x02028F98      // PlayerProfile_TestBadgeFlag
    cmp r0, #0

// Skip only the standalone Pokemon popup allocation + completion poll.
// All native task initializers, state indexes, follower cleanup, sounds,
// avatar movement and map-object/terrain transitions remain in place.
// Surf
.org 0x021F219E
    nop
    nop
.org 0x021F2214
    mov r0, #1
    nop
// Rock Climb
.org 0x021F269E
    nop
    nop
.org 0x021F26B2
    mov r0, #1
    nop
// Waterfall, both task direction tables
.org 0x021F29A8
    nop
    nop
.org 0x021F29C6
    mov r0, #1
    nop
.org 0x021F2B90
    nop
    nop
.org 0x021F2BAA
    mov r0, #1
    nop
// Whirlpool
.org 0x021F2E12
    nop
    nop
.org 0x021F2E26
    mov r0, #1
    nop
.close
