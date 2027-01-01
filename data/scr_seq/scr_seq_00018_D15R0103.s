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

.include "data/scr_seq/include/event_D15R0103.inc"


// text archive to grab from: 056.txt

.data


scrdef scr_seq_D15R0103_000
scrdef scr_seq_D15R0103_001
scrdef scr_seq_D15R0103_002
scrdef scr_seq_D15R0103_003
scrdef_end

scr_seq_D15R0103_000:
	clearflag FLAG_UNK_1A3
	goto_if_set FLAG_UNK_078, _001F
	end

_001F:
	setflag FLAG_UNK_1A3
	end

scr_seq_D15R0103_001:
	scrcmd_609
	lockall
	setvar VAR_UNK_40A4, 1
	apply_movement obj_player, _00B4
	wait_movement
	get_player_coords VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	scrcmd_102 VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	apply_movement 241, _00C0
	wait_movement
	apply_movement obj_D15R0103_chourou, _00D0
	wait_movement
	npc_msg 0
	closemsg
	wait 15, VAR_SPECIAL_RESULT
	callstd std_play_rival_outro_music
	buffer_rivals_name 0
	apply_movement obj_D15R0103_gsrivel, _00D8
	wait_movement
	npc_msg 1
	closemsg
	wait 15, VAR_SPECIAL_RESULT
	buffer_rivals_name 0
	npc_msg 2
	wait_ab_press
	closemsg
	play_se SEQ_SE_DP_KAIDAN2
	apply_movement obj_D15R0103_gsrivel, _00E0
	wait_movement
	hide_person obj_D15R0103_gsrivel
	setflag FLAG_UNK_078
	callstd std_fade_end_rival_outro_music
	apply_movement 241, _00C8
	wait_movement
	scrcmd_103
	releaseall
	end

	.balign 4
_00B4:

	step 75, 1
	step 63, 1
	step_end
	.balign 4
_00C0:

	step 12, 5
	step_end
	.balign 4
_00C8:

	step 13, 5
	step_end
	.balign 4
_00D0:

	step 33, 2
	step_end
	.balign 4
_00D8:

	step 13, 1
	step_end
	.balign 4
_00E0:

	step 2, 4
	step 0, 4
	step 3, 4
	step 1, 4
	step 2, 2
	step 0, 2
	step 3, 2
	step 1, 2
	step 2, 2
	step 0, 2
	step 3, 2
	step 1, 2
	step 2, 1
	step 0, 1
	step 3, 1
	step 1, 1
	step 2, 1
	step 0, 1
	step 3, 1
	step 1, 1
	step 2, 1
	step 0, 1
	step_end
// Keep the story victory flag independent from the optional stone gift.
.equ FLAG_PKHG_RE_LI_STONE, 1044
.equ FLAG_PKHG_RE_TM70, 1045

scr_seq_D15R0103_002:
    play_se SEQ_SE_DP_SELECT
    lockall
    faceplayer
    goto_if_set FLAG_UNK_076, pkhg_re_li_reward
    npc_msg 3
    closemsg
    trainer_battle TRAINER_ELDER_LI, 0, 0, 0
    check_battle_won VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq pkhg_re_li_loss
    setflag FLAG_UNK_076
    setflag FLAG_HIDE_VIOLET_GYM_GYM_GUY_AFTER_SPROUT
    clearflag FLAG_HIDE_VIOLET_GYM_GYM_GUY_BEFORE_SPROUT
    npc_msg 4
    goto pkhg_re_li_prompt

pkhg_re_li_reward:
    goto_if_set FLAG_PKHG_RE_LI_STONE, pkhg_re_li_finished
pkhg_re_li_prompt:
    npc_msg 9
// Two short menus avoid clipping the eight choices on the DS screen.
pkhg_re_li_page1:
    touchscreen_menu_hide
    menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
    menu_item_add 10, 255, 10
    menu_item_add 11, 255, 11
    menu_item_add 12, 255, 12
    menu_item_add 13, 255, 13
    menu_item_add 18, 255, 1
    menu_item_add 20, 255, 0
    menu_exec
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_re_li_page2
    compare VAR_SPECIAL_RESULT, 10
    goto_if_eq pkhg_re_li_give_water
    compare VAR_SPECIAL_RESULT, 11
    goto_if_eq pkhg_re_li_give_thunder
    compare VAR_SPECIAL_RESULT, 12
    goto_if_eq pkhg_re_li_give_fire
    compare VAR_SPECIAL_RESULT, 13
    goto_if_eq pkhg_re_li_give_sun
    goto pkhg_re_li_cancel

pkhg_re_li_page2:
    touchscreen_menu_hide
    menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
    menu_item_add 14, 255, 14
    menu_item_add 15, 255, 15
    menu_item_add 16, 255, 16
    menu_item_add 17, 255, 17
    menu_item_add 19, 255, 2
    menu_item_add 20, 255, 0
    menu_exec
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 2
    goto_if_eq pkhg_re_li_page1
    compare VAR_SPECIAL_RESULT, 14
    goto_if_eq pkhg_re_li_give_moon
    compare VAR_SPECIAL_RESULT, 15
    goto_if_eq pkhg_re_li_give_leaf
    compare VAR_SPECIAL_RESULT, 16
    goto_if_eq pkhg_re_li_give_ice
    compare VAR_SPECIAL_RESULT, 17
    goto_if_eq pkhg_re_li_give_shiny
    goto pkhg_re_li_cancel

pkhg_re_li_give_water:
    setvar VAR_TEMP_x4000, ITEM_WATER_STONE
    goto pkhg_re_li_give
pkhg_re_li_give_thunder:
    setvar VAR_TEMP_x4000, ITEM_THUNDER_STONE
    goto pkhg_re_li_give
pkhg_re_li_give_fire:
    setvar VAR_TEMP_x4000, ITEM_FIRE_STONE
    goto pkhg_re_li_give
pkhg_re_li_give_sun:
    setvar VAR_TEMP_x4000, ITEM_SUN_STONE
    goto pkhg_re_li_give
pkhg_re_li_give_moon:
    setvar VAR_TEMP_x4000, ITEM_MOON_STONE
    goto pkhg_re_li_give
pkhg_re_li_give_leaf:
    setvar VAR_TEMP_x4000, ITEM_LEAF_STONE
    goto pkhg_re_li_give
pkhg_re_li_give_ice:
    setvar VAR_TEMP_x4000, ITEM_ICE_STONE
    goto pkhg_re_li_give
pkhg_re_li_give_shiny:
    setvar VAR_TEMP_x4000, ITEM_SHINY_STONE
    goto pkhg_re_li_give

pkhg_re_li_give:
    goto_if_no_item_space VAR_TEMP_x4000, 1, pkhg_re_li_full
    giveitem_no_check VAR_TEMP_x4000, 1
    setflag FLAG_PKHG_RE_LI_STONE
    npc_msg 5
    goto pkhg_re_li_end

pkhg_re_li_finished:
    npc_msg 6
    goto pkhg_re_li_end
pkhg_re_li_cancel:
    npc_msg 21
    goto pkhg_re_li_end
pkhg_re_li_full:
    npc_msg 22
pkhg_re_li_end:
    wait_button
    closemsg
    releaseall
    end

pkhg_re_li_loss:
    white_out
    releaseall
    end

// Item ball: on an older save, don't hand out a second reusable Flash TM.
scr_seq_D15R0103_003:
    play_se SEQ_SE_DP_SELECT
    lockall
    hasitem ITEM_TM070, 1, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_re_tm70_owned
    goto_if_no_item_space ITEM_TM070, 1, pkhg_re_li_full
    giveitem_no_check ITEM_TM070, 1
    goto pkhg_re_tm70_finish
pkhg_re_tm70_owned:
    npc_msg 23
pkhg_re_tm70_finish:
    wait_button
    closemsg
    setflag FLAG_PKHG_RE_TM70
    hide_person obj_D15R0103_tm70
    releaseall
    end
    .balign 4
