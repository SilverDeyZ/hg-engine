.include "asm/include/interop_macros.inc"
.include "asm/include/scriptmacros.inc"
.include "asm/include/soundeffects.inc"
.include "asm/include/vars.inc"
.include "asm/include/game_stats.inc"
#include "constants/item.h"

// Standard script 2800, member 150, text 023.
// Native tree animation still owns availability and daily cooldown.
// Command 380 draws gf_rand() % bound; 65536 is divisible by 4.
// Reject 3, then add 1: each harvest amount has exactly equal probability.
// Native command 625 checks capacity atomically, accepting variable quantity.

.data
scrdef scr_seq_apricorn_000
scrdef_end

scr_seq_apricorn_000:
    play_se SEQ_SE_DP_SELECT
    lockall
    faceplayer
    npc_msg 0
    closemsg
    hasitem ITEM_APRICORN_BOX, 1, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _no_box
    anim_apricorn_tree VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _empty
    apricorn_tree_get_apricorn VAR_SPECIAL_x8000

_roll:
    random VAR_SPECIAL_x8005, 4
    compare VAR_SPECIAL_x8005, 3
    goto_if_eq _roll
    addvar VAR_SPECIAL_x8005, 1
    buffer_players_name 0
    buffer_apricorn_name 1, VAR_SPECIAL_x8000
    npc_msg 1
    closemsg
    give_apricorn_from_tree VAR_SPECIAL_x8000, VAR_SPECIAL_x8005, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _full
    add_special_game_stat 1
    play_fanfare SEQ_ME_ITEM
    compare VAR_SPECIAL_x8005, 1
    goto_if_eq _one
    compare VAR_SPECIAL_x8005, 2
    goto_if_eq _two
    npc_msg 9
    goto _finish

_one:
    npc_msg 3
    goto _finish
_two:
    npc_msg 8
_finish:
    wait_fanfare
    npc_msg 4
    wait_button
    closemsg
    releaseall
    end

_full:
    npc_msg 6
    wait_button
    closemsg
    releaseall
    end

_empty:
    wait 15, VAR_SPECIAL_RESULT
    npc_msg 2
    wait_button
    closemsg
    releaseall
    end

_no_box:
    npc_msg 7
    wait_button
    closemsg
    releaseall
    end
    .balign 4
