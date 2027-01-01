// R10 Tide Cave metadata reference, encoded by checked postbuild CLI.
// Verified existing Squirtle follower tag2507; no new native assets.
.include "asm/include/interop_macros.inc"
.include "asm/include/scriptmacros.inc"
.include "asm/include/flags.inc"
.include "asm/include/vars.inc"
.include "asm/include/soundeffects.inc"
#include "constants/species.h"

.equ FLAG_PKHG_RE_TIDE_SQUIRTLE_GONE, 1039
.equ obj_TideCave_squirtle, 0
.data
scrdef scr_seq_TideCave_000
scrdef tide_guard_init
scrdef tide_guard_frame
scrdef_end
scr_seq_TideCave_000:
    play_se SEQ_SE_DP_SELECT
    lockall
    goto_if_set FLAG_PKHG_RE_TIDE_SQUIRTLE_GONE, tide_return
    faceplayer
    play_cry SPECIES_SQUIRTLE, 0
    wait_cry
    wild_battle SPECIES_SQUIRTLE, 10, 0
    get_static_encounter_outcome VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq tide_done
    compare VAR_SPECIAL_RESULT, 4
    goto_if_eq tide_done
    compare VAR_SPECIAL_RESULT, 2
    goto_if_eq tide_loss
    compare VAR_SPECIAL_RESULT, 3
    goto_if_eq tide_loss
    goto tide_return
tide_done:
    setflag FLAG_PKHG_RE_TIDE_SQUIRTLE_GONE
    hide_person obj_TideCave_squirtle
    goto tide_return
tide_loss:
    white_out
tide_return:
    releaseall
    end
    .balign 4

// Map transition init, before player/avatar creation.
tide_guard_init:
    setvar VAR_TEMP_x4004, 0
    check_badge BADGE_ZEPHYR, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq tide_init_end
    setvar VAR_TEMP_x4004, 1
tide_init_end:
    end

// First frame after avatar initialization, before accepting user movement.
// Native old saves may cache Cherrygrove object events and miss the new rock.
// Always recheck badge, no prompt to avoid a locked field state.
tide_guard_frame:
    setvar VAR_TEMP_x4004, 0
    check_badge BADGE_ZEPHYR, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq tide_frame_end
    lockall
    fade_screen 6, 1, 0, RGB_BLACK
    wait_fade
    warp 67, 0, 539, 394, DIR_SOUTH
    fade_screen 6, 1, 1, RGB_BLACK
    wait_fade
    releaseall
tide_frame_end:
    end
    .balign 4
