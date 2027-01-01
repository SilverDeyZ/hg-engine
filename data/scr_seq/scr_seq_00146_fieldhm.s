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


// text archive to grab from: 211.txt

.data


scrdef scr_seq_fieldhm_000
scrdef scr_seq_fieldhm_001
scrdef scr_seq_fieldhm_002
scrdef scr_seq_fieldhm_003
scrdef scr_seq_fieldhm_004
scrdef scr_seq_fieldhm_005
scrdef scr_seq_fieldhm_006
scrdef scr_seq_fieldhm_007
scrdef scr_seq_fieldhm_008
scrdef scr_seq_fieldhm_009
scrdef scr_seq_fieldhm_010
scrdef scr_seq_fieldhm_011
scrdef scr_seq_fieldhm_012
scrdef scr_seq_fieldhm_013
scrdef scr_seq_fieldhm_014
scrdef scr_seq_fieldhm_015
scrdef scr_seq_fieldhm_016
scrdef scr_seq_fieldhm_017
scrdef scr_seq_fieldhm_018
scrdef_end

scr_seq_fieldhm_000: // A on cuttable tree
    play_se SEQ_SE_DP_SELECT
    lockall
    faceplayer
    check_badge BADGE_HIVE, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_cut_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    npc_msg 0
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne _R4_cancel
    closemsg
    goto _R4_cut_effect

scr_seq_fieldhm_007: // Known move from party menu
    scrcmd_609
    lockall
    check_badge BADGE_HIVE, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_cut_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
_R4_cut_effect:
    npc_msg 1
    closemsg
    // Player-side native effect; no Pokemon presentation or follower dependency.
    scrcmd_560 0, VAR_SPECIAL_x8005
    wait 7, VAR_SPECIAL_RESULT
    hide_person VAR_SPECIAL_LAST_TALKED
_R4_cut_wait:
    wait 1, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_x8005, 0
    goto_if_eq _R4_cut_wait
    goto _093D
_R4_cut_denied:
    npc_msg 2
    wait_button
    closemsg
    goto _093D

scr_seq_fieldhm_001: // A on breakable rock
    play_se SEQ_SE_DP_SELECT
    lockall
    faceplayer
    check_badge BADGE_ZEPHYR, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_smash_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    npc_msg 3
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne _R4_cancel
    closemsg
    goto _R4_smash_effect

scr_seq_fieldhm_008:
    scrcmd_609
    lockall
    check_badge BADGE_ZEPHYR, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_smash_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
_R4_smash_effect:
    npc_msg 5
    closemsg
    // Preserve the old optional +5 loot odds when the active follower
    // knows Rock Smash. Knowing it is never an access requirement.
    setvar VAR_SPECIAL_x8007, 0
    get_player_state VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 2
    goto_if_eq _R4_smash_anim
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq _R4_smash_anim
    scrcmd_730 VAR_SPECIAL_x8006
    compare VAR_SPECIAL_x8006, 1
    goto_if_eq _R4_smash_anim
    get_party_slot_with_move VAR_SPECIAL_RESULT, MOVE_ROCK_SMASH
    compare VAR_SPECIAL_RESULT, 6
    goto_if_eq _R4_smash_anim
    get_follow_poke_party_index VAR_SPECIAL_x8004
    compare VAR_SPECIAL_x8004, VAR_SPECIAL_RESULT
    goto_if_ne _R4_smash_anim
    setvar VAR_SPECIAL_x8007, 1
_R4_smash_anim:
    scrcmd_560 1, VAR_SPECIAL_x8005
    wait 10, VAR_SPECIAL_RESULT
    hide_person VAR_SPECIAL_LAST_TALKED
_R4_smash_wait:
    wait 1, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_x8005, 0
    goto_if_eq _R4_smash_wait
    releaseall
    scrcmd_rock_smash_item_check VAR_SPECIAL_x8007, VAR_SPECIAL_RESULT, VAR_SPECIAL_x8006
    goto _0CEB
_R4_smash_denied:
    npc_msg 4
    wait_button
    closemsg
    goto _093D

scr_seq_fieldhm_002:
    play_se SEQ_SE_DP_SELECT
    lockall
    faceplayer
    check_badge BADGE_GLACIER, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_strength_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    strength_flag_action 2, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq _R4_strength_active
    npc_msg 7
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne _R4_cancel
    closemsg
    goto _R4_strength_enable

scr_seq_fieldhm_009:
    scrcmd_609
    lockall
    check_badge BADGE_GLACIER, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_strength_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    strength_flag_action 2, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq _R4_strength_active
_R4_strength_enable:
    strength_flag_action 1, 0
    npc_msg 11
    closemsg
    npc_msg 12
    wait_button
    closemsg
    goto _093D
_R4_strength_active:
    npc_msg 10
    wait_button
    closemsg
    goto _093D
_R4_strength_denied:
    npc_msg 9
    wait_button
    closemsg
    goto _093D

_R4_alive:
    count_alive_mons VAR_SPECIAL_RESULT, 6
    return
_R4_no_party:
    npc_msg 35
    wait_button
    closemsg
    goto _093D
_R4_cancel:
    closemsg
    goto _093D

scr_seq_fieldhm_015:
	play_se SEQ_SE_GS_IWAOTOSHI01
	wait 12, VAR_SPECIAL_RESULT
	play_se SEQ_SE_GS_IWAOTOSHI02
	screen_shake 0, 4, 2, 8
	screen_shake 0, 2, 1, 8
	wait_se SEQ_SE_GS_IWAOTOSHI02
	npc_msg 13
	wait_button
	closemsg
	end

_0715:
	scrcmd_733 0, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0733
	scrcmd_734 2
	scrcmd_732 1
	goto _0736

_0733:
	scrcmd_734 1
_0736:
	return

scr_seq_fieldhm_003:
    play_se SEQ_SE_DP_SELECT
    lockall
    check_badge BADGE_PLAIN, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_climb_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    check_escort_mode VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq _R4_climb_escort
    npc_msg 20
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne _R4_cancel
    closemsg
    goto _R4_climb_use
scr_seq_fieldhm_010:
    scrcmd_609
    lockall
    check_badge BADGE_PLAIN, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_climb_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    check_escort_mode VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq _R4_climb_escort
_R4_climb_use:
    get_party_lead_alive VAR_SPECIAL_x8004
    npc_msg 21
    closemsg
    rock_climb VAR_SPECIAL_x8004
    goto _0941
_R4_climb_denied:
    npc_msg 22
    wait_button
    closemsg
    goto _0941
_R4_climb_escort:
    npc_msg 23
    wait_button
    closemsg
    goto _0941

scr_seq_fieldhm_004:
    play_se SEQ_SE_DP_SELECT
    lockall
    check_badge BADGE_FOG, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_surf_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    check_escort_mode VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq _R4_surf_escort
    npc_msg 14
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne _R4_cancel
    closemsg
    get_party_lead_alive VAR_SPECIAL_x8004
    npc_msg 15
    closemsg
    surf VAR_SPECIAL_x8004
    goto _0941

scr_seq_fieldhm_011:
    scrcmd_609
    lockall
    check_badge BADGE_FOG, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_surf_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    check_escort_mode VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq _R4_surf_escort
    get_party_lead_alive VAR_SPECIAL_x8004
    npc_msg 15
    closemsg
    release obj_player
    surf VAR_SPECIAL_x8004
    lock obj_player
    releaseall
    end
_R4_surf_denied:
    npc_msg 36
    wait_button
    closemsg
    goto _0941
_R4_surf_escort:
    npc_msg 16
    wait_button
    closemsg
    goto _0941

scr_seq_fieldhm_013:
	scrcmd_609
	lockall
	bufferpartymonnick 0, VAR_SPECIAL_x8000
	npc_msg 28
	closemsg
	get_follow_poke_party_index VAR_SPECIAL_x8005
	get_player_state VAR_SPECIAL_RESULT
	scrcmd_730 VAR_SPECIAL_x8006
	compare VAR_SPECIAL_RESULT, 2
	goto_if_ne _08A4
	scrcmd_183 VAR_SPECIAL_x8000
	goto _0909

_08A4:
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _08BB
	scrcmd_183 VAR_SPECIAL_x8000
	goto _0909

_08BB:
	compare VAR_SPECIAL_x8000, VAR_SPECIAL_x8005
	goto_if_eq _08D2
	scrcmd_183 VAR_SPECIAL_x8000
	goto _0909

_08D2:
	compare VAR_SPECIAL_x8006, 1
	goto_if_ne _08E9
	scrcmd_183 VAR_SPECIAL_x8000
	goto _0909

_08E9:
	get_party_lead_alive VAR_TEMP_x4000
	get_partymon_species VAR_TEMP_x4000, VAR_TEMP_x4000
	call _091A
	play_cry VAR_TEMP_x4000, 0
	wait_cry
	scrcmd_728 16, 2
	scrcmd_728 16, 2
_0909:
	flash_action 1, 0
	flash_effect
	wait 42, VAR_SPECIAL_RESULT
	goto _0945

_091A:
	scrcmd_733 14, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0938
	scrcmd_734 2
	scrcmd_732 1
	goto _093B

_0938:
	scrcmd_734 1
_093B:
	return

_093D:
	releaseall
	end

_0941:
	releaseall
	end

_0945:
	releaseall
	end

scr_seq_fieldhm_005:
    play_se SEQ_SE_DP_SELECT
    lockall
    check_badge BADGE_RISING, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_waterfall_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    npc_msg 24
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne _R4_cancel
    closemsg
    get_party_lead_alive VAR_SPECIAL_x8004
    npc_msg 25
    closemsg
    waterfall VAR_SPECIAL_x8004
    goto _0941

scr_seq_fieldhm_012:
    scrcmd_609
    lockall
    check_badge BADGE_RISING, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_waterfall_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    get_party_lead_alive VAR_SPECIAL_x8004
    npc_msg 25
    closemsg
    release obj_player
    waterfall VAR_SPECIAL_x8004
    lock obj_player
    releaseall
    end
_R4_waterfall_denied:
    npc_msg 26
    wait_button
    closemsg
    goto _0941

scr_seq_fieldhm_016:
    play_se SEQ_SE_DP_SELECT
    lockall
    check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_whirlpool_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    npc_msg 29
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne _R4_cancel
    closemsg
    get_party_lead_alive VAR_SPECIAL_x8004
    npc_msg 30
    closemsg
    whirlpool VAR_SPECIAL_x8004
    goto _0941

scr_seq_fieldhm_017:
    scrcmd_609
    lockall
    check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_whirlpool_denied
    call _R4_alive
    compare VAR_SPECIAL_RESULT, 0
    goto_if_eq _R4_no_party
    get_party_lead_alive VAR_SPECIAL_x8004
    npc_msg 30
    closemsg
    release obj_player
    whirlpool VAR_SPECIAL_x8004
    lock obj_player
    releaseall
    end
_R4_whirlpool_denied:
    npc_msg 31
    wait_button
    closemsg
    goto _0941

scr_seq_fieldhm_006:
	end

scr_seq_fieldhm_014:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	get_party_slot_with_move VAR_SPECIAL_RESULT, MOVE_HEADBUTT
	compare VAR_SPECIAL_RESULT, 6
	goto_if_eq _0AC2
	npc_msg 32
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _0AD1
	closemsg
	goto _093D

	.byte 0x02, 0x00
_0AC2:
	npc_msg 34
	wait_button
	closemsg
	goto _093D

	.byte 0x02
	.byte 0x00
_0AD1:
	get_party_slot_with_move VAR_SPECIAL_RESULT, MOVE_HEADBUTT
	copyvar VAR_SPECIAL_x8004, VAR_SPECIAL_RESULT
	get_follow_poke_party_index VAR_SPECIAL_x8005
	bufferpartymonnick 0, VAR_SPECIAL_RESULT
	npc_msg 33
	closemsg
	get_player_state VAR_SPECIAL_RESULT
	scrcmd_730 VAR_SPECIAL_x8006
	compare VAR_SPECIAL_RESULT, 2
	goto_if_ne _0B10
	scrcmd_183 VAR_SPECIAL_x8004
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0BAE

_0B10:
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0B2D
	scrcmd_183 VAR_SPECIAL_x8004
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0BAE

_0B2D:
	compare VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	goto_if_eq _0B4A
	scrcmd_183 VAR_SPECIAL_x8004
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0BAE

_0B4A:
	compare VAR_SPECIAL_x8006, 1
	goto_if_ne _0B67
	scrcmd_183 VAR_SPECIAL_x8004
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0BAE

_0B67:
	scrcmd_829 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0BA0
	scrcmd_598 1
	get_party_lead_alive VAR_TEMP_x4000
	get_partymon_species VAR_TEMP_x4000, VAR_TEMP_x4000
	call _0CC5
	play_cry VAR_TEMP_x4000, 0
	wait_cry
	scrcmd_560 5, VAR_SPECIAL_x8005
	goto _0BAE

_0BA0:
	scrcmd_600
	scrcmd_606
	scrcmd_183 VAR_SPECIAL_x8004
	scrcmd_560 4, VAR_SPECIAL_x8005
_0BAE:
	wait 7, VAR_SPECIAL_RESULT
_0BB4:
	wait 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_x8005, 0
	goto_if_eq _0BB4
	releaseall
	try_headbutt_encounter VAR_SPECIAL_RESULT
	end

scr_seq_fieldhm_018:
	scrcmd_609
	lockall
	bufferpartymonnick 0, VAR_SPECIAL_x8000
	npc_msg 33
	closemsg
	get_follow_poke_party_index VAR_SPECIAL_x8004
	get_player_state VAR_SPECIAL_RESULT
	scrcmd_730 VAR_SPECIAL_x8006
	compare VAR_SPECIAL_RESULT, 2
	goto_if_ne _0C06
	scrcmd_183 VAR_SPECIAL_x8000
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0CA4

_0C06:
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0C23
	scrcmd_183 VAR_SPECIAL_x8000
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0CA4

_0C23:
	compare VAR_SPECIAL_x8000, VAR_SPECIAL_x8004
	goto_if_eq _0C40
	scrcmd_183 VAR_SPECIAL_x8000
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0CA4

_0C40:
	compare VAR_SPECIAL_x8006, 1
	goto_if_ne _0C5D
	scrcmd_183 VAR_SPECIAL_x8004
	scrcmd_560 4, VAR_SPECIAL_x8005
	goto _0CA4

_0C5D:
	scrcmd_829 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0C96
	scrcmd_598 1
	get_party_lead_alive VAR_TEMP_x4000
	get_partymon_species VAR_TEMP_x4000, VAR_TEMP_x4000
	call _0CC5
	play_cry VAR_TEMP_x4000, 0
	wait_cry
	scrcmd_560 5, VAR_SPECIAL_x8005
	goto _0CA4

_0C96:
	scrcmd_600
	scrcmd_606
	scrcmd_183 VAR_SPECIAL_x8004
	scrcmd_560 4, VAR_SPECIAL_x8005
_0CA4:
	wait 7, VAR_SPECIAL_RESULT
_0CAA:
	wait 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_x8005, 0
	goto_if_eq _0CAA
	releaseall
	try_headbutt_encounter VAR_SPECIAL_RESULT
	end

_0CC5:
	scrcmd_732 20
	scrcmd_733 0, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0CE6
	scrcmd_734 2
	scrcmd_732 1
	goto _0CE9

_0CE6:
	scrcmd_734 1
_0CE9:
	return

_0CEB:
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _0D2A
	copyvar VAR_SPECIAL_x8004, VAR_SPECIAL_x8006
	setvar VAR_SPECIAL_x8005, 1
	buffer_item_name_indef 1, VAR_SPECIAL_x8004
	capitalize 1
	npc_msg 6
	hasspaceforitem VAR_SPECIAL_x8004, VAR_SPECIAL_x8005, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _0D2C
	callstd std_obtain_item_verbose
	closemsg
_0D2A:
	end

_0D2C:
	callstd std_bag_is_full
	closemsg
	end
	.balign 4
