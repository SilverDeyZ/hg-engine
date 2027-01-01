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

.include "data/scr_seq/include/event_T21R0401.inc"


// text archive to grab from: 554.txt

.data


scrdef scr_seq_T21R0401_000
scrdef scr_seq_T21R0401_001
scrdef_end

scr_seq_T21R0401_000:
	end

scr_seq_T21R0401_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_GOT_OLD_ROD, pkhg_guide_home_advice
	hasitem ITEM_OLD_ROD, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq pkhg_guide_home_record
	npc_msg 1
	wait_button
	closemsg
	goto_if_no_item_space ITEM_OLD_ROD, 1, pkhg_guide_home_full
	// Local receipt: std_give_item_verbose replaces the obtained box
	// with its pocket message after the fanfare, before a button press.
	giveitem ITEM_OLD_ROD, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq pkhg_guide_home_full
	play_fanfare SEQ_ME_KEYITEM
	npc_msg 3
	wait_fanfare
	wait_button
	closemsg
pkhg_guide_home_record:
	setflag FLAG_GOT_OLD_ROD
pkhg_guide_home_advice:
	npc_msg 0
	wait_button
	closemsg
	releaseall
	end

pkhg_guide_home_full:
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end
	.balign 4
