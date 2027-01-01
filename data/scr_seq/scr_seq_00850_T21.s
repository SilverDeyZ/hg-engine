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

.include "data/scr_seq/include/event_T21.inc"


// text archive to grab from: 550.txt

.data


scrdef scr_seq_T21_000
scrdef scr_seq_T21_001
scrdef scr_seq_T21_002
scrdef scr_seq_T21_003
scrdef scr_seq_T21_004
scrdef scr_seq_T21_005
scrdef scr_seq_T21_006
scrdef scr_seq_T21_007
scrdef scr_seq_T21_008
scrdef scr_seq_T21_009
scrdef scr_seq_T21_010
scrdef scr_seq_T21_011
scrdef_end

scr_seq_T21_010:
	goto_if_unset FLAG_UNK_189, _003F
	clearflag FLAG_UNK_189
	end

_003F:
	check_badge BADGE_PLAIN, VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 0
	goto_if_eq _007D
	get_weekday VAR_TEMP_x4000
	compare VAR_TEMP_x4000, 1
	goto_if_eq _0083
	compare VAR_TEMP_x4000, 3
	goto_if_eq _0083
	compare VAR_TEMP_x4000, 5
	goto_if_eq _0083
_007D:
	setflag FLAG_HIDE_CAMERON
	end

_0083:
	clearflag FLAG_HIDE_CAMERON
	end

// FF-R05: interaction fallback for approaching the guide from outside
// the four coordinate triggers. The cutscene path itself is in _001.
scr_seq_T21_000:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	compare VAR_SCENE_CHERRYGROVE_CITY_OW, 0
	goto_if_ne pkhg_guide_direct_done
	npc_msg 0
	wait_button
	closemsg
	call pkhg_guide_rewards
	npc_msg 26
	wait_button
	closemsg
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	hide_person obj_T21_gsoldman1
	setflag FLAG_HIDE_CHERRYGROVE_GUIDE_GENT
	setvar VAR_SCENE_CHERRYGROVE_CITY_OW, 2
	fade_screen 6, 1, 1, RGB_BLACK
	wait_fade
pkhg_guide_direct_done:
	releaseall
	end

scr_seq_T21_001:
	scrcmd_609
	lockall
	apply_movement obj_T21_gsoldman1, _0350
	wait_movement
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	compare VAR_TEMP_x4001, 397
	goto_if_eq pkhg_guide_approach397
	compare VAR_TEMP_x4001, 398
	goto_if_eq pkhg_guide_approach398
	compare VAR_TEMP_x4001, 399
	goto_if_eq pkhg_guide_approach399
	compare VAR_TEMP_x4001, 400
	goto_if_eq pkhg_guide_approach400
	// Guard against unexpected trigger coordinates without trapping the player.
	goto pkhg_guide_direct_scene
pkhg_guide_approach397:
	apply_movement obj_T21_gsoldman1, _0358
	goto pkhg_guide_approach_done
pkhg_guide_approach398:
	apply_movement obj_T21_gsoldman1, _0360
	goto pkhg_guide_approach_done
pkhg_guide_approach399:
	apply_movement obj_T21_gsoldman1, _0368
	goto pkhg_guide_approach_done
pkhg_guide_approach400:
	apply_movement obj_T21_gsoldman1, _0370
pkhg_guide_approach_done:
	apply_movement obj_player, _0378
	wait_movement
	npc_msg 0
	wait_button
	closemsg
	call pkhg_guide_rewards
	npc_msg 26
	wait_button
	closemsg
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	compare VAR_TEMP_x4001, 397
	goto_if_eq pkhg_guide_leave397
	compare VAR_TEMP_x4001, 398
	goto_if_eq pkhg_guide_leave398
	compare VAR_TEMP_x4001, 399
	goto_if_eq pkhg_guide_leave399
	compare VAR_TEMP_x4001, 400
	goto_if_eq pkhg_guide_leave400
	goto pkhg_guide_hide
pkhg_guide_leave397:
	apply_movement obj_T21_gsoldman1, pkhg_guide_walk397
	goto pkhg_guide_door
pkhg_guide_leave398:
	apply_movement obj_T21_gsoldman1, pkhg_guide_walk398
	goto pkhg_guide_door
pkhg_guide_leave399:
	apply_movement obj_T21_gsoldman1, pkhg_guide_walk399
	goto pkhg_guide_door
pkhg_guide_leave400:
	apply_movement obj_T21_gsoldman1, pkhg_guide_walk400
pkhg_guide_door:
	// The Guide's house entrance is (558,401), approached from (558,402).
	wait_movement
	scrcmd_307 17, 12, 14, 17, 77
	scrcmd_310 77
	scrcmd_308 77
	apply_movement obj_T21_gsoldman1, pkhg_guide_enter_house
	wait_movement
	play_se SEQ_SE_DP_KAIDAN2
	hide_person obj_T21_gsoldman1
	wait_se SEQ_SE_DP_KAIDAN2
	scrcmd_311 77
	scrcmd_308 77
	scrcmd_309 77
	goto pkhg_guide_finished
pkhg_guide_direct_scene:
	npc_msg 0
	wait_button
	closemsg
	call pkhg_guide_rewards
	npc_msg 26
	wait_button
	closemsg
pkhg_guide_hide:
	hide_person obj_T21_gsoldman1
pkhg_guide_finished:
	setflag FLAG_HIDE_CHERRYGROVE_GUIDE_GENT
	// Map Card delivered in the same encounter. Scene3 is still set by the
	// Mr. Pokemon quest and the rival trigger remains unchanged.
	setvar VAR_SCENE_CHERRYGROVE_CITY_OW, 2
	releaseall
	end

// Always grant Map Card (idempotent). Old Rod is reconciled with both flag
// and inventory; a full bag can be retried later at the Guide's house.
pkhg_guide_rewards:
	goto_if_set FLAG_GOT_OLD_ROD, pkhg_guide_map_card
	hasitem ITEM_OLD_ROD, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq pkhg_guide_record_rod
	npc_msg 25
	wait_button
	closemsg
	goto_if_no_item_space ITEM_OLD_ROD, 1, pkhg_guide_bag_full
	// Local receipt: std_give_item_verbose replaces the obtained box
	// with its pocket message after the fanfare, before a button press.
	giveitem ITEM_OLD_ROD, 1, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq pkhg_guide_bag_full
	play_fanfare SEQ_ME_KEYITEM
	npc_msg 28
	wait_fanfare
	wait_button
	closemsg
pkhg_guide_record_rod:
	setflag FLAG_GOT_OLD_ROD
	goto pkhg_guide_map_card
pkhg_guide_bag_full:
	npc_msg 27
	wait_button
	closemsg
pkhg_guide_map_card:
	buffer_players_name 0
	npc_msg 10
	play_fanfare SEQ_ME_KEYITEM
	wait_fanfare
	register_pokegear_card 1
	wait_button
	closemsg
	buffer_players_name 0
	npc_msg 11
	wait_button
	closemsg
	return

// Static collision audit: LEFT3, DOWN(n), LEFT5, UP1; all routes converge
// in front of T21R0401, avoiding the player's tile and their following mon.
	.balign 4
pkhg_guide_walk397:
	step 14, 3
	step 13, 7
	step 14, 5
	step 12, 1
	step_end
	.balign 4
pkhg_guide_walk398:
	step 14, 3
	step 13, 6
	step 14, 5
	step 12, 1
	step_end
	.balign 4
pkhg_guide_walk399:
	step 14, 3
	step 13, 5
	step 14, 5
	step 12, 1
	step_end
	.balign 4
pkhg_guide_walk400:
	step 14, 3
	step 13, 4
	step 14, 5
	step 12, 1
	step_end
	.balign 4
pkhg_guide_enter_house:
	step 12, 1
	step_end

	.balign 4
_0350:

	step 75, 1
	step_end
	.balign 4
_0358:

	step 62, 1
	step_end
	.balign 4
_0360:

	step 13, 1
	step_end
	.balign 4
_0368:

	step 13, 2
	step_end
	.balign 4
_0370:

	step 13, 3
	step_end
	.balign 4
_0378:

	step 32, 1
	step_end
	.balign 4
_0380:

	step 34, 1
	step_end
	.balign 4
_0388:

	step 35, 1
	step_end
	.balign 4
_0390:

	step 18, 2
	step 16, 2
	step 75, 1
	step 37, 1
	step 17, 3
	step 19, 1
	step_end
	.balign 4
_03AC:

	step 18, 2
	step 16, 3
	step 63, 1
	step 37, 1
	step 66, 1
	step 75, 1
	step 17, 4
	step 19, 1
	step_end
	.balign 4
_03D0:

	step 18, 2
	step 16, 4
	step 63, 1
	step 37, 1
	step 66, 1
	step 75, 1
	step 17, 5
	step 19, 1
	step_end
	.balign 4
_03F4:

	step 18, 2
	step 16, 4
	step 63, 1
	step 37, 1
	step 66, 1
	step 75, 1
	step 17, 5
	step 19, 1
	step_end
	.balign 4
_0418:

	step 18, 1
	step 16, 3
	step 37, 1
	step 62, 4
	step 36, 1
	step_end
	.balign 4
_0430:

	step 18, 1
	step 16, 4
	step 37, 1
	step 62, 5
	step 36, 1
	step_end
	.balign 4
_0448:

	step 18, 1
	step 16, 5
	step 37, 1
	step 62, 6
	step 36, 1
	step_end
	.balign 4
_0460:

	step 18, 1
	step 16, 6
	step 37, 1
	step 62, 9
	step 36, 1
	step_end
	.balign 4
_0478:

	step 14, 2
	step 12, 2
	step 63, 1
	step_end
	.balign 4
_0488:

	step 14, 2
	step 12, 3
	step 63, 1
	step_end
	.balign 4
_0498:

	step 14, 2
	step 12, 4
	step 63, 1
	step_end
	.balign 4
_04A8:

	step 14, 2
	step 12, 5
	step 63, 1
	step_end
	.balign 4
_04B8:

	step 18, 9
	step 39, 1
	step 62, 7
	step 36, 1
	step_end
	.balign 4
_04CC:

	step 12, 1
	step 14, 8
	step 63, 2
	step 32, 1
	step_end
	.balign 4
_04E0:

	step 18, 6
	step 16, 2
	step 18, 1
	step 39, 1
	step 62, 7
	step 36, 1
	step_end
	.balign 4
_04FC:

	step 14, 7
	step 12, 2
	step 63, 1
	step_end
	.balign 4
_050C:

	step 17, 2
	step 18, 6
	step 17, 8
	step 14, 6
	step 36, 1
	step 62, 17
	step 38, 1
	step_end
	.balign 4
_052C:

	step 14, 1
	step 13, 2
	step 14, 6
	step 13, 7
	step 14, 6
	step 63, 2
	step 34, 1
	step_end
	.balign 4
_054C:

	step 19, 16
	step 38, 1
	step 62, 6
	step 17, 2
	step 19, 6
	step 38, 1
	step_end
	.balign 4
_0568:

	step 62, 1
	step 13, 1
	step 15, 16
	step 13, 2
	step 15, 5
	step_end
	.balign 4
_0580:

	step 12, 2
	step_end
	.byte 0x0c, 0x00, 0x01, 0x00, 0xfe, 0x00, 0x00, 0x00
// Legacy scene1: a save may have completed the old guided tour but not the
// original Map Card trigger. Preserve its completion and grant missing rod.
scr_seq_T21_002:
	scrcmd_609
	lockall
	apply_movement obj_player, _0680
	wait_movement
	clearflag FLAG_HIDE_CHERRYGROVE_GUIDE_GENT
	show_person obj_T21_gsoldman1
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	move_person_facing obj_T21_gsoldman1, VAR_TEMP_x4000, 1, 394, DIR_NORTH
	compare VAR_TEMP_x4000, 549
	goto_if_ne pkhg_guide_legacy550
	apply_movement obj_T21_gsoldman1, _068C
	goto pkhg_guide_legacy_ready
pkhg_guide_legacy550:
	compare VAR_TEMP_x4000, 550
	goto_if_ne pkhg_guide_legacy_other
	apply_movement obj_T21_gsoldman1, _068C
	goto pkhg_guide_legacy_ready
pkhg_guide_legacy_other:
	apply_movement obj_T21_gsoldman1, _069C
pkhg_guide_legacy_ready:
	wait_movement
	compare VAR_TEMP_x4000, 549
	goto_if_eq pkhg_guide_legacy_face
	compare VAR_TEMP_x4000, 550
	goto_if_eq pkhg_guide_legacy_face
	apply_movement obj_player, _0388
	goto pkhg_guide_legacy_gift
pkhg_guide_legacy_face:
	apply_movement obj_player, _0380
pkhg_guide_legacy_gift:
	wait_movement
	npc_msg 9
	wait_button
	closemsg
	call pkhg_guide_rewards
	npc_msg 26
	wait_button
	closemsg
	apply_movement obj_T21_gsoldman1, _06AC
	wait_movement
	hide_person obj_T21_gsoldman1
	setflag FLAG_HIDE_CHERRYGROVE_GUIDE_GENT
	setvar VAR_SCENE_CHERRYGROVE_CITY_OW, 2
	releaseall
	end

	.byte 0x00, 0x00
	.balign 4
_0680:

	step 75, 1
	step 37, 1
	step_end
	.balign 4
_068C:

	step 18, 1
	step 16, 9
	step 35, 1
	step_end
	.balign 4
_069C:

	step 19, 1
	step 16, 9
	step 34, 1
	step_end
	.balign 4
_06AC:

	step 17, 9
	step_end
scr_seq_T21_003:
	scrcmd_609
	lockall
	fade_out_bgm 0, 3
	apply_movement obj_player, _0350
	wait_movement
	callstd std_play_rival_intro_music
	get_player_coords VAR_TEMP_x4000, VAR_TEMP_x4001
	move_person_facing obj_T21_gsrivel, 583, 0, VAR_TEMP_x4001, DIR_WEST
	apply_movement obj_T21_gsrivel, _0808
	wait_movement
	npc_msg 13
	closemsg
	get_starter_choice VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, SPECIES_TREECKO
	goto_if_ne _070C
	trainer_battle TRAINER_PASSERBY_BOY_2, 0, 1, 0
	goto _072F

_070C:
	compare VAR_SPECIAL_RESULT, SPECIES_TORCHIC
	goto_if_ne _0727
	trainer_battle TRAINER_PASSERBY_BOY_3, 0, 1, 0
	goto _072F

_0727:
	trainer_battle TRAINER_PASSERBY_BOY, 0, 1, 0
_072F:
	check_battle_won VAR_SPECIAL_RESULT
	callstd std_play_rival_outro_music
	npc_msg 14
	closemsg
	play_se SEQ_SE_DP_WALL_HIT2
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 56
	get_player_coords VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 398
	goto_if_ne _076B
	apply_movement obj_player, _0890
	goto _0773

_076B:
	apply_movement obj_player, _08A4
_0773:
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	compare VAR_SPECIAL_x8005, 398
	goto_if_ne _079A
	apply_movement obj_T21_gsrivel, _0810
	goto _07A2

_079A:
	apply_movement obj_T21_gsrivel, _0844
_07A2:
	wait_movement
	npc_msg 15
	closemsg
	get_person_coords 4, VAR_SPECIAL_x8004, VAR_SPECIAL_x8005
	compare VAR_SPECIAL_x8005, 401
	goto_if_ne _07D4
	apply_movement obj_T21_gsrivel, _0880
	apply_movement obj_player, _08B8
	goto _07E4

_07D4:
	apply_movement obj_T21_gsrivel, _0878
	apply_movement obj_player, _08B8
_07E4:
	wait_movement
	hide_person obj_T21_gsrivel
	setflag FLAG_HIDE_CHERRYGROVE_RIVAL
	callstd std_fade_end_rival_outro_music
	releaseall
	setvar VAR_SCENE_CHERRYGROVE_CITY_OW, 4
	setflag FLAG_MET_PASSERBY_BOY
	end

	.byte 0xdb, 0x00, 0x61, 0x00, 0x02, 0x00, 0x00, 0x00
	.balign 4
_0808:

	step 14, 7
	step_end
	.balign 4
_0810:

	step 14, 6
	step 75, 1
	step 37, 1
	step 63, 1
	step 36, 1
	step 63, 1
	step 37, 1
	step 63, 1
	step 35, 1
	step 63, 1
	step 15, 5
	step 33, 1
	step_end
	.balign 4
_0844:

	step 14, 6
	step 75, 1
	step 37, 1
	step 63, 1
	step 36, 1
	step 63, 1
	step 37, 1
	step 63, 1
	step 35, 1
	step 63, 1
	step 15, 5
	step 32, 1
	step_end
	.balign 4
_0878:

	step 14, 11
	step_end
	.balign 4
_0880:

	step 14, 5
	step 12, 1
	step 14, 6
	step_end
	.balign 4
_0890:

	step 0, 1
	step 71, 1
	step 17, 1
	step 72, 1
	step_end
	.balign 4
_08A4:

	step 1, 1
	step 71, 1
	step 16, 1
	step 72, 1
	step_end
	.balign 4
_08B8:

	step 63, 2
	step 34, 1
	step_end
scr_seq_T21_004:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_GOT_MYSTIC_WATER_FROM_CHERRYGROVE_CITY_MAN, _0903
	npc_msg 20
	goto_if_no_item_space ITEM_MYSTIC_WATER, 1, _090E
	callstd std_give_item_verbose
	setflag FLAG_GOT_MYSTIC_WATER_FROM_CHERRYGROVE_CITY_MAN
_0903:
	npc_msg 21
	wait_button
	closemsg
	releaseall
	end

_090E:
	npc_msg 22
	wait_button
	closemsg
	releaseall
	end

scr_seq_T21_009:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 0
	touchscreen_menu_hide
	getmenuchoice VAR_SPECIAL_RESULT
	touchscreen_menu_show
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _0A41
	photo_album_is_full VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_eq _0A55
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 1
	closemsg
	toggle_following_pokemon_movement 0
	wait_following_pokemon_movement
	following_pokemon_movement 55
	get_player_facing VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_ne _0992
	apply_movement obj_player, _0A6C
	apply_movement obj_T21_gsmiddleman1, _0AC0
	goto _09E0

_0992:
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _09AD
	apply_movement obj_player, _0A84
	goto _09E0

_09AD:
	compare VAR_SPECIAL_RESULT, 3
	goto_if_ne _09D0
	apply_movement obj_player, _0AA4
	apply_movement obj_T21_gsmiddleman1, _0AC0
	goto _09E0

_09D0:
	apply_movement obj_player, _0A90
	apply_movement obj_T21_gsmiddleman1, _0AC0
_09E0:
	wait_movement
	wait_following_pokemon_movement
	toggle_following_pokemon_movement 1
	following_pokemon_movement 48
	scrcmd_729 VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 1
	goto_if_ne _0A07
	apply_movement obj_partner_poke, _0ACC
	wait_movement
_0A07:
	setflag FLAG_UNK_189
	fade_screen 6, 1, 0, RGB_BLACK
	wait_fade
	cameron_photo 1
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

_0A41:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 5
	wait_button
	closemsg
	releaseall
	end

_0A55:
	get_std_msg_naix 2, VAR_SPECIAL_RESULT
	msgbox_extern VAR_SPECIAL_RESULT, 3
	wait_button
	closemsg
	releaseall
	end

	.byte 0x00, 0x00, 0x00
	.balign 4
_0A6C:

	step 15, 1
	step 12, 2
	step 14, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0A84:

	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0A90:

	step 12, 1
	step 14, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0AA4:

	step 13, 1
	step 15, 2
	step 12, 2
	step 14, 1
	step 12, 3
	step 33, 1
	step_end
	.balign 4
_0AC0:

	step 63, 1
	step 32, 1
	step_end
	.balign 4
_0ACC:

	step 15, 1
	step 12, 1
	step 1, 1
	step_end
scr_seq_T21_005:
	scrcmd_055 2, 0
	scrcmd_057 3
	scrcmd_058
	trainer_tips 24, VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T21_006:
	direction_signpost 23, 0, 12, VAR_SPECIAL_RESULT
	scrcmd_057 3
	scrcmd_058
	scrcmd_060 VAR_SPECIAL_RESULT
	callstd std_signpost
	end

scr_seq_T21_007:
	simple_npc_msg 19
	end

scr_seq_T21_008:
	simple_npc_msg 17
	end
	.balign 4

// R9: coastal Fisherman wants to see a Basculin, never to keep it.
// Any source counts, even a Pokemon already in the party on first talk.
scr_seq_T21_011:
	play_se SEQ_SE_DP_SELECT
	lockall
	faceplayer
	goto_if_set FLAG_PKHG_RE_R9_BASCULIN_REWARD, pkhg_basculin_done
	count_party_mons_of_species VAR_SPECIAL_RESULT, SPECIES_BASCULIN
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq pkhg_basculin_request
	npc_msg 30
	wait_button
	closemsg
	goto_if_no_item_space ITEM_NET_BALL, 5, pkhg_basculin_full
	giveitem ITEM_NET_BALL, 5, VAR_SPECIAL_RESULT
	compare VAR_SPECIAL_RESULT, 0
	goto_if_eq pkhg_basculin_full
	setflag FLAG_PKHG_RE_R9_BASCULIN_REWARD
	play_fanfare SEQ_ME_ITEM
	npc_msg 31
	wait_fanfare
	wait_button
	closemsg
	releaseall
	end
pkhg_basculin_request:
	npc_msg 29
	wait_button
	closemsg
	releaseall
	end
pkhg_basculin_full:
	npc_msg 32
	wait_button
	closemsg
	releaseall
	end
pkhg_basculin_done:
	npc_msg 33
	wait_button
	closemsg
	releaseall
	end
	.balign 4
