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

.include "data/scr_seq/include/event_T30.inc"


// text archive to grab from: 629.txt

.data


scrdef scr_seq_T30_000
scrdef scr_seq_T30_001
scrdef scr_seq_T30_002
scrdef scr_seq_T30_003
scrdef scr_seq_T30_004
scrdef scr_seq_T30_005
scrdef scr_seq_T30_006
scrdef scr_seq_T30_007
scrdef scr_seq_T30_008
scrdef scr_seq_T30_009
scrdef scr_seq_T30_010
scrdef scr_seq_T30_011
scrdef scr_seq_T30_012
scrdef scr_seq_T30_013
scrdef scr_seq_T30_014
scrdef scr_seq_T30_015
scrdef scr_seq_T30_016
scrdef scr_seq_T30_017
scrdef_end

scr_seq_T30_005:
    call pkhg_r4_refresh_clair_guard
	compare VAR_UNK_40C4, 1
	goto_if_ne _005D
	setflag FLAG_HIDE_VICTORY_ROAD_CLAIR
	setvar VAR_UNK_40C4, 2
_005D:
	goto_if_unset FLAG_UNK_189, _006E
	clearflag FLAG_UNK_189
	end

_006E:
	get_weekday VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 0
	goto_if_ne _0089
	clearflag FLAG_HIDE_CAMERON
	goto _00A4

_0089:
	compare VAR_TEMP_x4000, 2
	goto_if_ne _00A0
	clearflag FLAG_HIDE_CAMERON
	goto _00A4

_00A0:
	setflag FLAG_HIDE_CAMERON
_00A4:
	get_weekday VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 6
	goto_if_ne _00BF
	clearflag FLAG_UNK_204
	goto _00C3

_00BF:
	setflag FLAG_UNK_204
_00C3:
	end

scr_seq_T30_007:
	setvar VAR_SPECIAL_x8004, 1
	setvar VAR_SPECIAL_x8005, 2
	setvar VAR_SPECIAL_x8006, 3
	callstd std_phone_call
	setvar VAR_UNK_407B, 2
	end

scr_seq_T30_006:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	get_party_lead_alive VAR_SPECIAL_x8002
	mon_has_ribbon VAR_SPECIAL_RESULT, VAR_SPECIAL_x8002, RIBBON_SNOOZE
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _0209
	goto_if_set FLAG_DAILY_GOT_SHOCK_RIBBON, _021D
	compare VAR_NUM_MET_WEEKDAY_SIBLINGS, 7
	goto_if_eq _01B7
	goto_if_set FLAG_GOT_SOFT_SAND_FROM_SANTOS, _0199
	get_weekday VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 6
	goto_if_eq _014A
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 23
	goto _0191

_014A:
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 20
	goto_if_no_item_space ITEM_SOFT_SAND, 1, _01AD
	callstd std_give_item_verbose
	setflag FLAG_GOT_SOFT_SAND_FROM_SANTOS
	addvar VAR_NUM_MET_WEEKDAY_SIBLINGS, 1
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 21
_0191:
	wait_button
	closemsg
	releaseall
	end

_0199:
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 22
	wait_button
	closemsg
	releaseall
	end

_01AD:
	callstd std_bag_is_full
	closemsg
	releaseall
	end

_01B7:
	get_weekday VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 6
	goto_if_eq _01DA
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 23
	goto _0191

_01DA:
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 48
	buffer_mon_species_name 0, VAR_SPECIAL_x8002
	msgbox_extern VAR_SPECIAL_RESULT, 50
	give_ribbon VAR_SPECIAL_x8002, RIBBON_SNOOZE
	play_fanfare SEQ_ME_ITEM
	wait_fanfare
	setflag FLAG_DAILY_GOT_SHOCK_RIBBON
	wait_button
	closemsg
	releaseall
	end

_0209:
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 49
	wait_button
	closemsg
	releaseall
	end

_021D:
	get_std_msg_naix 0, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 51
	wait_button
	closemsg
	releaseall
	end

// The front guard blocks the only walkable tile south of the Gym door.
scr_seq_T30_000:
    play_se SEQ_SE_DP_SELECT
    lockall
    faceplayer
    call pkhg_r4_count_johto_badges
    compare VAR_TEMP_x4003, 7
    goto_if_ge pkhg_r4_clair_front_open
    npc_msg 0
    wait_button
    closemsg
    releaseall
    end

// Fallback for an old save if its map-load callback did not refresh.
pkhg_r4_clair_front_open:
    npc_msg 1
    wait_button
    closemsg
    setflag FLAG_PKHG_RE_CLAIR_GUARD_FRONT_HIDE
    hide_person obj_T30_gsman1
    goto_if_unset FLAG_PKHG_RE_CLAIR_GUARD_ASIDE_HIDE, pkhg_r4_clair_front_end
    clearflag FLAG_PKHG_RE_CLAIR_GUARD_ASIDE_HIDE
    show_person obj_T30_gsman1_2
pkhg_r4_clair_front_end:
    releaseall
    end

scr_seq_T30_001:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_UNK_0D1, _0262
	npc_msg 1
	wait_button
	closemsg
	releaseall
	end

_0262:
	npc_msg 2
	wait_button
	closemsg
	releaseall
	end

scr_seq_T30_002:
	simple_npc_msg 3
	end

scr_seq_T30_003:
	simple_npc_msg 4
	end

scr_seq_T30_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	compare VAR_SCENE_ROCKET_TAKEOVER, 2
	goto_if_ne _02B1
	npc_msg 5
	goto _02B4

_02B1:
	npc_msg 6
_02B4:
	wait_button
	closemsg
	releaseall
	end

scr_seq_T30_016:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 0
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _03C1
	photo_album_is_full VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _03D5
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 1
	closemsg
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	get_player_facing VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _0335
	apply_movement obj_player, _03EC
	apply_movement obj_T30_gsmiddleman1, _0424
	goto _0360

_0335:
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0350
	apply_movement obj_player, _0404
	goto _0360

_0350:
	apply_movement obj_player, _0410
	apply_movement obj_T30_gsmiddleman1, _0424
_0360:
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	scrcmd_729 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0387
	apply_movement obj_partner_poke, _0430
	wait_movement
_0387:
	setflag FLAG_UNK_189
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	cameron_photo 44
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

_03C1:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 5
	wait_button
	closemsg
	releaseall
	end

_03D5:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 3
	wait_button
	closemsg
	releaseall
	end

	.byte 0x00, 0x00, 0x00
	.balign 4
_03EC:

	step 14, 1
	step 12, 2
	step 15, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0404:

	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0410:

	step 12, 1
	step 15, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0424:

	step 63, 1
	step 32, 1
	step_end
	.balign 4
_0430:

	step 15, 1
	step 12, 1
	step 1, 1
	step_end
scr_seq_T30_008:
	direction_signpost 10, 0, 20, VAR_SPECIAL_RESULT
	scrcmd_057 3
	scrcmd_058
	scrcmd_060 VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T30_009:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 11, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T30_010:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 12, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T30_011:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 13, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T30_012:
	scrcmd_055 3, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 14, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T30_013:
	simple_npc_msg 7
	end

scr_seq_T30_014:
	simple_npc_msg 8
	end

scr_seq_T30_015:
	simple_npc_msg 9
	end
	.balign 4

// Vanilla type-2 map load calls this before the original story code.
pkhg_r4_refresh_clair_guard:
    call pkhg_r4_count_johto_badges
    setvar VAR_TEMP_x4004, 0
    compare VAR_TEMP_x4003, 7
    goto_if_ge pkhg_r4_clair_open
    setvar VAR_TEMP_x4004, 1
    setflag FLAG_PKHG_RE_CLAIR_GUARD_ASIDE_HIDE
    // Return from the Gym may animate across the front guard tile.
    // Type-2 init runs before the player avatar exists. Opcode 445
    // reads the saved previous map, so defer the guard until input init.
    scrcmd_445 VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, MAP_T30GYM0101
    goto_if_eq pkhg_r4_clair_defer_front
    clearflag FLAG_PKHG_RE_CLAIR_GUARD_FRONT_HIDE
    return
pkhg_r4_clair_defer_front:
    setflag FLAG_PKHG_RE_CLAIR_GUARD_FRONT_HIDE
    return
pkhg_r4_clair_open:
    setflag FLAG_PKHG_RE_CLAIR_GUARD_FRONT_HIDE
    clearflag FLAG_PKHG_RE_CLAIR_GUARD_ASIDE_HIDE
    return

// Count all eight Johto badges independently; no Kanto or order assumption.
pkhg_r4_count_johto_badges:
    setvar VAR_TEMP_x4003, 0
    check_badge BADGE_ZEPHYR, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    check_badge BADGE_HIVE, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    check_badge BADGE_PLAIN, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    check_badge BADGE_FOG, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    check_badge BADGE_STORM, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    check_badge BADGE_MINERAL, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    check_badge BADGE_GLACIER, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    check_badge BADGE_RISING, VAR_SPECIAL_RESULT
    addvar VAR_TEMP_x4003, VAR_SPECIAL_RESULT
    return
    .balign 4

// First input frame, after transition and player creation. A legacy save
// with fewer than seven badges may already be inside the Gym. Let it exit
// without colliding with or standing under the front guard. Recover old
// city saves directly on the doorstep too. Never open a re-entry window.
scr_seq_T30_017:
    setvar VAR_TEMP_x4004, 0
    call pkhg_r4_count_johto_badges
    compare VAR_TEMP_x4003, 7
    goto_if_ge pkhg_r4_clair_safe_end
    get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
    compare VAR_TEMP_x4000, 668
    goto_if_ne pkhg_r4_clair_safe_show
    compare VAR_TEMP_x4001, 151
    goto_if_eq pkhg_r4_clair_safe_exit
    compare VAR_TEMP_x4001, 152
    goto_if_ne pkhg_r4_clair_safe_show
pkhg_r4_clair_safe_exit:
    lockall
    fade_screen 6, 1, 0, RGB_BLACK
    wait_fade
    // Opcode 176 ignores argument 1 and uses exact explicit coordinates.
    // Reloading the same city will now make the front guard visible.
    warp MAP_T30, 0, 668, 153, DIR_SOUTH
    fade_screen 6, 1, 1, RGB_BLACK
    wait_fade
    releaseall
    end
pkhg_r4_clair_safe_show:
    goto_if_unset FLAG_PKHG_RE_CLAIR_GUARD_FRONT_HIDE, pkhg_r4_clair_safe_end
    clearflag FLAG_PKHG_RE_CLAIR_GUARD_FRONT_HIDE
    show_person obj_T30_gsman1
pkhg_r4_clair_safe_end:
    end
    .balign 4
