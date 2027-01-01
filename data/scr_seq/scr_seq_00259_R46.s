.include "asm/include/interop_macros.inc"

.include "asm/include/scriptmacros.inc"
.include "asm/include/flags.inc"
.include "asm/include/soundeffects.inc"
.include "asm/include/vars.inc"

.include "asm/include/events.inc"
.include "asm/include/game_stats.inc"
.include "asm/include/maps.inc"
.include "asm/include/map_sections.inc"
.include "asm/include/movements.inc"
.include "asm/include/rankings.inc"
.include "asm/include/spawns.inc"
.include "asm/include/std_scripts.inc"
.include "asm/include/trainers.inc"

#include "constants/item.h"
#include "constants/moves.h"
#include "constants/species.h"

.include "data/scr_seq/include/event_R46.inc"


// text archive to grab from: 406.txt

.data


scrdef scr_seq_R46_000
scrdef scr_seq_R46_001
scrdef scr_seq_R46_002
scrdef scr_seq_R46_003
scrdef scr_seq_R46_004
scrdef_end

scr_seq_R46_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_UNK_079, _002C
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

_002C:
	npc_msg 3
	wait_button
	closemsg
	releaseall
	end

scr_seq_R46_001:
	direction_signpost 0, 1, 3, VAR_SPECIAL_RESULT
	scrcmd_057 3
	scrcmd_058
	scrcmd_060 VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_R46_002:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 1, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

// Native item-ball routine with explicit item and quantity.
// The stock routine checks bag capacity and hides LAST_TALKED only on grant.
scr_seq_R46_003:
    setvar VAR_SPECIAL_x8008, ITEM_HARD_STONE
    setvar VAR_SPECIAL_x8009, 1
    callstd std_itemball_variadic
    end

// The existing east-west Rock Climb is the sole route to this isolated
// elevated shelf. No artificial trainer gate. Consume on catch/KO; a player
// loss or fled battle leaves the encounter available on the next visit.
scr_seq_R46_004:
    play_se SEQ_SE_DP_SELECT
    lockall
    goto_if_set FLAG_PKHG_RE_R7_AXEW_GONE, pkhg_r7_axew_return
    faceplayer
    play_cry SPECIES_AXEW, 0
    wait_cry
    wild_battle SPECIES_AXEW, 27, 0
    get_static_encounter_outcome VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_r7_axew_done
    compare VAR_SPECIAL_RESULT, 4
    goto_if_eq pkhg_r7_axew_done
    compare VAR_SPECIAL_RESULT, 2
    goto_if_eq pkhg_r7_axew_loss
    compare VAR_SPECIAL_RESULT, 3
    goto_if_eq pkhg_r7_axew_loss
    goto pkhg_r7_axew_return

pkhg_r7_axew_done:
    setflag FLAG_PKHG_RE_R7_AXEW_GONE
    hide_person obj_R46_pkhg_r7_axew
    goto pkhg_r7_axew_return
pkhg_r7_axew_loss:
    white_out
pkhg_r7_axew_return:
    releaseall
    end
    .balign 4
