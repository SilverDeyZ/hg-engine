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

.include "data/scr_seq/include/event_T03R0101.inc"


// text archive to grab from: 464.txt

.data


scrdef scr_seq_T03R0101_000
scrdef scr_seq_T03R0101_001
scrdef scr_seq_T03R0101_002
scrdef scr_seq_T03R0101_003
scrdef scr_seq_T03R0101_004
scrdef scr_seq_T03R0101_005
scrdef scr_seq_T03R0101_006
scrdef scr_seq_T03R0101_007
scrdef scr_seq_T03R0101_008
scrdef scr_seq_T03R0101_009
scrdef scr_seq_T03R0101_010
scrdef scr_seq_T03R0101_011
scrdef scr_seq_T03R0101_012
scrdef scr_seq_T03R0101_013
scrdef scr_seq_T03R0101_014
scrdef scr_seq_T03R0101_015
scrdef scr_seq_T03R0101_016
scrdef scr_seq_T03R0101_017
scrdef scr_seq_T03R0101_018
scrdef scr_seq_T03R0101_019
scrdef_end

scr_seq_T03R0101_014:
	compare VAR_UNK_4083, 5
	goto_if_ge _00E8
	compare VAR_UNK_4083, 4
	goto_if_eq _00E8
	compare VAR_UNK_4083, 3
	goto_if_eq _00D8
	compare VAR_UNK_4083, 2
	goto_if_eq _00D8
	compare VAR_UNK_4083, 1
	goto_if_eq _00CE
	hasitem ITEM_ENIGMA_STONE, 1, VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 0
	goto_if_eq _00F4
	scrcmd_546 0, VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 0
	goto_if_eq _00F4
	nop_var_490 VAR_TEMP_x4007
	setvar VAR_UNK_4083, 1
	clearflag FLAG_HIDE_STEVEN_IN_HOUSE_BEFORE_LATIS
	setflag FLAG_HIDE_STEVEN_IN_HOUSE_AFTER_LATIS
	end

_00CE:
	clearflag FLAG_HIDE_STEVEN_IN_HOUSE_BEFORE_LATIS
	setflag FLAG_HIDE_STEVEN_IN_HOUSE_AFTER_LATIS
	end

_00D8:
	setflag FLAG_HIDE_STEVEN_IN_HOUSE_BEFORE_LATIS
	setflag FLAG_HIDE_STEVEN_IN_HOUSE_AFTER_LATIS
	goto _0104

	.byte 0x02, 0x00
_00E8:
	setflag FLAG_HIDE_STEVEN_IN_HOUSE_BEFORE_LATIS
	goto _0104

	.byte 0x02, 0x00
_00F4:
	nop_var_490 VAR_TEMP_x4006
	setflag FLAG_HIDE_STEVEN_IN_HOUSE_BEFORE_LATIS
	goto _0104

	.byte 0x02, 0x00
_0104:
	goto_if_unset FLAG_UNK_189, _0115
	clearflag FLAG_UNK_189
	end

_0115:
	get_weekday VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 1
	goto_if_eq _0139
	compare VAR_TEMP_x4000, 0
	goto_if_eq _0139
	setflag FLAG_HIDE_CAMERON
	end

_0139:
	clearflag FLAG_HIDE_CAMERON
	end

scr_seq_T03R0101_017:
	end

	.byte 0xea, 0x01, 0x06, 0x40, 0x02, 0x00
scr_seq_T03R0101_000:
	simple_npc_msg 0
	end

scr_seq_T03R0101_001:
    play_se SEQ_SE_DP_SELECT
    lockall
    faceplayer
    script_overlay_cmd 2, 0
    // Complete any fossil queued before R5, without charging again.
    compare VAR_UNK_407F, 0
    goto_if_ne _0550
    goto pkhg_fossil_menu

_0550:
	buffer_species_name 0, VAR_UNK_407F, 0, 0
	npc_msg 4
	get_party_count VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 6
	goto_if_ne _0575
	npc_msg 5
	goto _05FC

_0575:
	buffer_species_name 1, VAR_UNK_407F, 0, 0
	buffer_players_name 0
	play_fanfare SEQ_ME_POKEGET
	npc_msg 8
	wait_fanfare
	give_mon VAR_UNK_407F, 20, 0, 0, 0, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne pkhg_fossil_failed
	scrcmd_420 116
	setvar VAR_UNK_407F, 0
	npc_msg 9
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	closemsg
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _0600
	get_party_count VAR_TEMP_x4000
	subvar VAR_TEMP_x4000, 1
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	nickname_input VAR_TEMP_x4000, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _05E8
	scrcmd_420 50
_05E8:
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	script_overlay_cmd 2, 1
	releaseall
	end

_05FC:
	wait_button
	closemsg
_0600:
	script_overlay_cmd 2, 1
	releaseall
	end

    .balign 4
scr_seq_T03R0101_013:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 0
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _070D
	photo_album_is_full VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _0721
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 1
	closemsg
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	get_player_facing VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _0681
	apply_movement obj_player, _0738
	apply_movement obj_T03R0101_gsmiddleman1, _0770
	goto _06AC

_0681:
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _069C
	apply_movement obj_player, _0750
	goto _06AC

_069C:
	apply_movement obj_player, _075C
	apply_movement obj_T03R0101_gsmiddleman1, _0770
_06AC:
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	scrcmd_729 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _06D3
	apply_movement obj_partner_poke, _077C
	wait_movement
_06D3:
	setflag FLAG_UNK_189
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	cameron_photo 65
	lockall
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	clearflag FLAG_UNK_189
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 2
	wait_button
	closemsg
	releaseall
	end

_070D:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 5
	wait_button
	closemsg
	releaseall
	end

_0721:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 3
	wait_button
	closemsg
	releaseall
	end

	.byte 0x00, 0x00, 0x00
	.balign 4
_0738:

	step 14, 1
	step 12, 2
	step 15, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0750:

	step 12, 3
	step 33, 1
	step_end
	.balign 4
_075C:

	step 12, 1
	step 15, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0770:

	step 63, 1
	step 32, 1
	step_end
	.balign 4
_077C:

	step 15, 1
	step 12, 1
	step 1, 1
	step_end
scr_seq_T03R0101_019:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 13
	wait_button
	closemsg
	setvar VAR_UNK_4130, 5
	releaseall
	end

scr_seq_T03R0101_015:
	end

scr_seq_T03R0101_018:
	compare VAR_UNK_4083, 0
	goto_if_eq _07BF
	compare VAR_UNK_4083, 1
	goto_if_eq _07C1
_07BF:
	end

_07C1:
	nop_var_490 VAR_UNK_4083
	scrcmd_344 0, 0
	move_person_facing obj_T03R0101_daigo, 26, 0, 7, DIR_SOUTH
	goto _07BF

	.byte 0x02, 0x00
scr_seq_T03R0101_016:
	scrcmd_609
	lockall
	hasitem ITEM_ENIGMA_STONE, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _0963
	scrcmd_546 0, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq _0963
	apply_movement obj_T03R0101_daigo, _0968
	wait_movement
	npc_msg 14
	closemsg
	apply_movement obj_T03R0101_daigo, _0970
	wait_movement
	npc_msg 15
	npc_msg 16
	closemsg
	apply_movement obj_T03R0101_daigo, _097C
	apply_movement obj_T03R0101_gsassistantm, _09C8
	wait_movement
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	compare VAR_TEMP_x4001, 6
	goto_if_ne _0868
	apply_movement obj_player, _0998
	goto _0870

_0868:
	apply_movement obj_player, _098C
_0870:
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	apply_movement obj_player, _09A4
	wait_movement
	buffer_players_name 0
	npc_msg 17
	closemsg
	apply_movement obj_T03R0101_gsassistantm, _09D0
	wait_movement
	npc_msg 18
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	wait 30, VAR_SPECIAL_RESULT
	release obj_T03R0101_daigo
	move_person_facing obj_T03R0101_daigo, 25, 0, 7, DIR_SOUTH
	wait 10, VAR_SPECIAL_RESULT
	lock obj_T03R0101_daigo
	compare VAR_TEMP_x4001, 6
	goto_if_eq _08F1
	scrcmd_729 VAR_TEMP_x4009
	compare VAR_TEMP_x4009, 0
	goto_if_eq _08F1
	apply_movement obj_partner_poke, _09F0
	wait_movement
_08F1:
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
	wait 10, VAR_SPECIAL_RESULT
	apply_movement obj_T03R0101_gsassistantm, _09D0
	wait_movement
	npc_msg 19
	closemsg
	apply_movement obj_T03R0101_gsassistantm, _09D8
	wait_movement
	takeitem ITEM_ENIGMA_STONE, 1, VAR_SPECIAL_RESULT
	setvar VAR_SPECIAL_x8004, 225
	setvar VAR_SPECIAL_x8005, 1
	callstd std_obtain_item_verbose
	closemsg
	apply_movement obj_T03R0101_daigo, _09B8
	wait_movement
	apply_movement obj_player, _0968
	wait_movement
	npc_msg 21
	closemsg
	apply_movement obj_T03R0101_daigo, _09C0
	wait_movement
	setvar VAR_UNK_4083, 2
	hide_person obj_T03R0101_daigo
_0963:
	releaseall
	end

	.byte 0x00
	.balign 4
_0968:

	step 34, 1
	step_end
	.balign 4
_0970:

	step 63, 1
	step 75, 1
	step_end
	.balign 4
_097C:

	step 71, 1
	step 15, 1
	step 72, 1
	step_end
	.balign 4
_098C:

	step 15, 1
	step 1, 1
	step_end
	.balign 4
_0998:

	step 15, 1
	step 13, 1
	step_end
	.balign 4
_09A4:

	step 13, 1
	step 63, 1
	step 12, 1
	step 1, 1
	step_end
	.balign 4
_09B8:

	step 3, 1
	step_end
	.balign 4
_09C0:

	step 14, 8
	step_end
	.balign 4
_09C8:

	step 32, 1
	step_end
	.balign 4
_09D0:

	step 32, 1
	step_end
	.balign 4
_09D8:

	step 12, 1
	step 32, 1
	step 71, 1
	step 13, 1
	step 72, 1
	step_end
	.balign 4
_09F0:

	step 20, 1
	step 23, 1
	step 1, 1
	step_end
scr_seq_T03R0101_002:
	simple_npc_msg 10
	end

scr_seq_T03R0101_003:
	simple_npc_msg 11
	end

scr_seq_T03R0101_004:
	simple_npc_msg 12
	end

scr_seq_T03R0101_005:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 22
	wait_button
	closemsg
	releaseall
	end

scr_seq_T03R0101_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 23
	wait_button
	closemsg
	releaseall
	end

scr_seq_T03R0101_007:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 24
	wait_button
	closemsg
	releaseall
	end

scr_seq_T03R0101_008:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 25
	wait_button
	closemsg
	releaseall
	end

scr_seq_T03R0101_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 26
	wait_button
	closemsg
	releaseall
	end

scr_seq_T03R0101_010:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 27
	wait_button
	closemsg
	releaseall
	end

scr_seq_T03R0101_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 28
	wait_button
	closemsg
	releaseall
	end

scr_seq_T03R0101_012:
	play_se SEQ_SE_DP_SELECT
	lockall
	npc_msg 29
	wait_button
	closemsg
	releaseall
	end
	.balign 4

.equ PKHG_FOSSIL_TEXT, 30
.equ PKHG_FOSSIL_LEVEL, 20
#include "data/scr_seq/include/pkhg_re_fossil_restore.inc"
