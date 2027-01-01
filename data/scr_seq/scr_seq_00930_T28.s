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

.include "data/scr_seq/include/event_T28.inc"


// text archive to grab from: 620.txt

.data


scrdef scr_seq_T28_000
scrdef scr_seq_T28_001
scrdef scr_seq_T28_002
scrdef scr_seq_T28_003
scrdef scr_seq_T28_004
scrdef scr_seq_T28_005
scrdef scr_seq_T28_006
scrdef scr_seq_T28_007
scrdef scr_seq_T28_008
scrdef_end

scr_seq_T28_005:
	setvar VAR_SCENE_ROCKET_TAKEOVER, 2
	setflag FLAG_UNK_0C5
	setflag FLAG_ROCKET_TAKEOVER_ACTIVE
	compare VAR_UNK_40F8, 0
	goto_if_ne _0047
	setvar VAR_UNK_40F8, 2
_0047:
	setvar VAR_SPECIAL_x8004, 1
	setvar VAR_SPECIAL_x8005, 2
	setvar VAR_SPECIAL_x8006, 2
	callstd std_phone_call
	setvar VAR_MIDGAME_BADGES, 5
	end

scr_seq_T28_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	compare VAR_SCENE_ROCKET_TAKEOVER, 5
	goto_if_eq _0117
	goto_if_set FLAG_GOT_RAGECANDYBAR, _010C
	npc_msg 0
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _009D
	goto _0101
_009D:
	hasenoughmoneyimmediate VAR_SPECIAL_RESULT, 200
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _00EC
	goto_if_no_item_space ITEM_RAGE_CANDY_BAR, 1, _00F7
	callstd std_give_item_verbose
	submoneyimmediate 200
	npc_msg 5
	wait_button
	setflag FLAG_GOT_RAGECANDYBAR
	goto _014C

_00EC:
	npc_msg 7
	wait_button
	goto _014C

_00F7:
	callstd std_bag_is_full
	goto _014C

_0101:
	npc_msg 9
	wait_button
	goto _014C

_010C:
	npc_msg 1
	wait_button
	goto _014C

_0117:
	goto_if_set FLAG_GOT_RAGECANDYBAR, _0147
	npc_msg 3
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _009D
	goto _0101
_0147:
	npc_msg 4
	wait_button
_014C:
	closemsg
	releaseall
	end

// Removed the old automatic salesman/pushback scene.
scr_seq_T28_001:
    end

scr_seq_T28_002:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_GOT_RED_SCALE, _02FA
	npc_msg 14
	wait_button
	closemsg
	releaseall
	end

_02FA:
	npc_msg 15
	wait_button
	closemsg
	releaseall
	end

scr_seq_T28_003:
	simple_npc_msg 16
	end

scr_seq_T28_004:
	simple_npc_msg 13
	end

scr_seq_T28_006:
	direction_signpost 17, 0, 19, VAR_SPECIAL_RESULT
	scrcmd_057 3
	scrcmd_058
	scrcmd_060 VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T28_007:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 18, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T28_008:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 19, VAR_SPECIAL_RESULT
	callstd std_signpost
	end
	.balign 4
