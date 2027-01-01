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

.include "data/scr_seq/include/event_R32PC0101.inc"


// text archive to grab from: 381.txt

.data


scrdef scr_seq_R32PC0101_000
scrdef scr_seq_R32PC0101_001
scrdef scr_seq_R32PC0101_002
scrdef scr_seq_R32PC0101_003
scrdef_end

scr_seq_R32PC0101_000:
	setvar VAR_SPECIAL_x8007, 3
	callstd std_nurse_joy
	end

scr_seq_R32PC0101_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_PKHG_RE_R9_QWILFISH_MYSTIC_WATER, pkhg_r9_qwilfish_done
	// Native command632: destination variable first, species second;
	// counts only hatched party members (and does not remove anything).
	count_party_mons_of_species VAR_SPECIAL_RESULT, SPECIES_QWILFISH
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq pkhg_r9_qwilfish_request
	hasspaceforitem ITEM_MYSTIC_WATER, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne pkhg_r9_qwilfish_full
	npc_msg 12
	wait_button
	closemsg
	// Use the real give command result, not only the earlier space check.
	giveitem ITEM_MYSTIC_WATER, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne pkhg_r9_qwilfish_full
	setflag FLAG_PKHG_RE_R9_QWILFISH_MYSTIC_WATER
	play_fanfare SEQ_ME_ITEM
	npc_msg 13
	wait_fanfare
	goto pkhg_r9_qwilfish_finish

pkhg_r9_qwilfish_request:
	npc_msg 5
	goto pkhg_r9_qwilfish_finish

pkhg_r9_qwilfish_done:
	npc_msg 14
	goto pkhg_r9_qwilfish_finish

pkhg_r9_qwilfish_full:
	npc_msg 15

pkhg_r9_qwilfish_finish:
	wait_button
	closemsg
	releaseall
	end

scr_seq_R32PC0101_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_GOT_LURE_BALL_FROM_ROUTE_32_KURT_FAN, _0121
	npc_msg 7
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _00E0
	npc_msg 8
	goto _00E3

_00E0:
	npc_msg 9
_00E3:
	goto_if_no_item_space ITEM_LURE_BALL, 2, _0117
	callstd std_give_item_verbose
	npc_msg 10
	wait_button
	closemsg
	releaseall
	setflag FLAG_GOT_LURE_BALL_FROM_ROUTE_32_KURT_FAN
	end

_0117:
	callstd std_bag_is_full
	closemsg
	releaseall
	end

_0121:
	npc_msg 11
	wait_button
	closemsg
	releaseall
	end

scr_seq_R32PC0101_003:
	simple_npc_msg 6
	end
	.balign 4
