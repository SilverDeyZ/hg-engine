// Shared R5 fossil service: no persistent flags or queued item consumption.
// Caller locks and faces player; Pewter handles an old queued Pokémon first.
pkhg_fossil_menu:
    npc_msg PKHG_FOSSIL_TEXT + 0
pkhg_fossil_groups:
    touchscreen_menu_hide
    menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
    menu_item_add PKHG_FOSSIL_TEXT + 1, 255, 1
    menu_item_add PKHG_FOSSIL_TEXT + 2, 255, 2
    menu_item_add PKHG_FOSSIL_TEXT + 3, 255, 3
    menu_item_add PKHG_FOSSIL_TEXT + 4, 255, 4
    menu_item_add PKHG_FOSSIL_TEXT + 5, 255, 0
    menu_exec
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_fossil_group0
    compare VAR_SPECIAL_RESULT, 2
    goto_if_eq pkhg_fossil_group1
    compare VAR_SPECIAL_RESULT, 3
    goto_if_eq pkhg_fossil_group2
    compare VAR_SPECIAL_RESULT, 4
    goto_if_eq pkhg_fossil_group3
    goto pkhg_fossil_cancel
pkhg_fossil_group0:
    touchscreen_menu_hide
    menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
    menu_item_add PKHG_FOSSIL_TEXT + 13, 255, 10
    menu_item_add PKHG_FOSSIL_TEXT + 14, 255, 11
    menu_item_add PKHG_FOSSIL_TEXT + 15, 255, 12
    menu_item_add PKHG_FOSSIL_TEXT + 6, 255, 1
    menu_item_add PKHG_FOSSIL_TEXT + 5, 255, 0
    menu_exec
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_fossil_groups
    compare VAR_SPECIAL_RESULT, 10
    goto_if_eq pkhg_fossil_omanyte
    compare VAR_SPECIAL_RESULT, 11
    goto_if_eq pkhg_fossil_kabuto
    compare VAR_SPECIAL_RESULT, 12
    goto_if_eq pkhg_fossil_aerodactyl
    goto pkhg_fossil_cancel
pkhg_fossil_group1:
    touchscreen_menu_hide
    menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
    menu_item_add PKHG_FOSSIL_TEXT + 16, 255, 10
    menu_item_add PKHG_FOSSIL_TEXT + 17, 255, 11
    menu_item_add PKHG_FOSSIL_TEXT + 18, 255, 12
    menu_item_add PKHG_FOSSIL_TEXT + 19, 255, 13
    menu_item_add PKHG_FOSSIL_TEXT + 6, 255, 1
    menu_item_add PKHG_FOSSIL_TEXT + 5, 255, 0
    menu_exec
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_fossil_groups
    compare VAR_SPECIAL_RESULT, 10
    goto_if_eq pkhg_fossil_lileep
    compare VAR_SPECIAL_RESULT, 11
    goto_if_eq pkhg_fossil_anorith
    compare VAR_SPECIAL_RESULT, 12
    goto_if_eq pkhg_fossil_shieldon
    compare VAR_SPECIAL_RESULT, 13
    goto_if_eq pkhg_fossil_cranidos
    goto pkhg_fossil_cancel
pkhg_fossil_group2:
    touchscreen_menu_hide
    menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
    menu_item_add PKHG_FOSSIL_TEXT + 20, 255, 10
    menu_item_add PKHG_FOSSIL_TEXT + 21, 255, 11
    menu_item_add PKHG_FOSSIL_TEXT + 22, 255, 12
    menu_item_add PKHG_FOSSIL_TEXT + 23, 255, 13
    menu_item_add PKHG_FOSSIL_TEXT + 6, 255, 1
    menu_item_add PKHG_FOSSIL_TEXT + 5, 255, 0
    menu_exec
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_fossil_groups
    compare VAR_SPECIAL_RESULT, 10
    goto_if_eq pkhg_fossil_tirtouga
    compare VAR_SPECIAL_RESULT, 11
    goto_if_eq pkhg_fossil_archen
    compare VAR_SPECIAL_RESULT, 12
    goto_if_eq pkhg_fossil_tyrunt
    compare VAR_SPECIAL_RESULT, 13
    goto_if_eq pkhg_fossil_amaura
    goto pkhg_fossil_cancel
pkhg_fossil_group3:
    touchscreen_menu_hide
    menu_init 1, 1, 0, 1, VAR_SPECIAL_RESULT
    menu_item_add PKHG_FOSSIL_TEXT + 24, 255, 10
    menu_item_add PKHG_FOSSIL_TEXT + 25, 255, 11
    menu_item_add PKHG_FOSSIL_TEXT + 26, 255, 12
    menu_item_add PKHG_FOSSIL_TEXT + 27, 255, 13
    menu_item_add PKHG_FOSSIL_TEXT + 6, 255, 1
    menu_item_add PKHG_FOSSIL_TEXT + 5, 255, 0
    menu_exec
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 1
    goto_if_eq pkhg_fossil_groups
    compare VAR_SPECIAL_RESULT, 10
    goto_if_eq pkhg_fossil_dracozolt
    compare VAR_SPECIAL_RESULT, 11
    goto_if_eq pkhg_fossil_arctozolt
    compare VAR_SPECIAL_RESULT, 12
    goto_if_eq pkhg_fossil_dracovish
    compare VAR_SPECIAL_RESULT, 13
    goto_if_eq pkhg_fossil_arctovish
    goto pkhg_fossil_cancel
pkhg_fossil_omanyte:
    setvar VAR_SPECIAL_x8000, ITEM_HELIX_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_OMANYTE
    goto pkhg_fossil_offer
pkhg_fossil_kabuto:
    setvar VAR_SPECIAL_x8000, ITEM_DOME_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_KABUTO
    goto pkhg_fossil_offer
pkhg_fossil_aerodactyl:
    setvar VAR_SPECIAL_x8000, ITEM_OLD_AMBER
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_AERODACTYL
    goto pkhg_fossil_offer
pkhg_fossil_lileep:
    setvar VAR_SPECIAL_x8000, ITEM_ROOT_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_LILEEP
    goto pkhg_fossil_offer
pkhg_fossil_anorith:
    setvar VAR_SPECIAL_x8000, ITEM_CLAW_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_ANORITH
    goto pkhg_fossil_offer
pkhg_fossil_shieldon:
    setvar VAR_SPECIAL_x8000, ITEM_ARMOR_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_SHIELDON
    goto pkhg_fossil_offer
pkhg_fossil_cranidos:
    setvar VAR_SPECIAL_x8000, ITEM_SKULL_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_CRANIDOS
    goto pkhg_fossil_offer
pkhg_fossil_tirtouga:
    setvar VAR_SPECIAL_x8000, ITEM_COVER_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_TIRTOUGA
    goto pkhg_fossil_offer
pkhg_fossil_archen:
    setvar VAR_SPECIAL_x8000, ITEM_PLUME_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_ARCHEN
    goto pkhg_fossil_offer
pkhg_fossil_tyrunt:
    setvar VAR_SPECIAL_x8000, ITEM_JAW_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_TYRUNT
    goto pkhg_fossil_offer
pkhg_fossil_amaura:
    setvar VAR_SPECIAL_x8000, ITEM_SAIL_FOSSIL
    setvar VAR_SPECIAL_x8001, ITEM_NONE
    setvar VAR_SPECIAL_x8002, SPECIES_AMAURA
    goto pkhg_fossil_offer
pkhg_fossil_dracozolt:
    setvar VAR_SPECIAL_x8000, ITEM_FOSSILIZED_BIRD
    setvar VAR_SPECIAL_x8001, ITEM_FOSSILIZED_DRAKE
    setvar VAR_SPECIAL_x8002, SPECIES_DRACOZOLT
    goto pkhg_fossil_offer
pkhg_fossil_arctozolt:
    setvar VAR_SPECIAL_x8000, ITEM_FOSSILIZED_BIRD
    setvar VAR_SPECIAL_x8001, ITEM_FOSSILIZED_DINO
    setvar VAR_SPECIAL_x8002, SPECIES_ARCTOZOLT
    goto pkhg_fossil_offer
pkhg_fossil_dracovish:
    setvar VAR_SPECIAL_x8000, ITEM_FOSSILIZED_FISH
    setvar VAR_SPECIAL_x8001, ITEM_FOSSILIZED_DRAKE
    setvar VAR_SPECIAL_x8002, SPECIES_DRACOVISH
    goto pkhg_fossil_offer
pkhg_fossil_arctovish:
    setvar VAR_SPECIAL_x8000, ITEM_FOSSILIZED_FISH
    setvar VAR_SPECIAL_x8001, ITEM_FOSSILIZED_DINO
    setvar VAR_SPECIAL_x8002, SPECIES_ARCTOVISH
    goto pkhg_fossil_offer
pkhg_fossil_offer:
    // Both ingredients must be present before confirmation and before gift.
    hasitem VAR_SPECIAL_x8000, 1, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_ne pkhg_fossil_missing
    compare VAR_SPECIAL_x8001, ITEM_NONE
    goto_if_eq pkhg_fossil_space
    hasitem VAR_SPECIAL_x8001, 1, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_ne pkhg_fossil_missing
pkhg_fossil_space:
    get_party_count VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 6
    goto_if_ge pkhg_fossil_full
    npc_msg PKHG_FOSSIL_TEXT + 7
    touchscreen_menu_hide
    getmenuchoice VAR_SPECIAL_RESULT
    touchscreen_menu_show
    compare VAR_SPECIAL_RESULT, 0
    goto_if_ne pkhg_fossil_cancel
    // Locked single-threaded script: safe to give first, then consume only
    // the prechecked ingredients when the engine confirms the party addition.
    give_mon VAR_SPECIAL_x8002, PKHG_FOSSIL_LEVEL, ITEM_NONE, 0, 0, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_RESULT, 1
    goto_if_ne pkhg_fossil_failed
    takeitem VAR_SPECIAL_x8000, 1, VAR_SPECIAL_RESULT
    compare VAR_SPECIAL_x8001, ITEM_NONE
    goto_if_eq pkhg_fossil_success
    takeitem VAR_SPECIAL_x8001, 1, VAR_SPECIAL_RESULT
pkhg_fossil_success:
    play_fanfare SEQ_ME_POKEGET
    npc_msg PKHG_FOSSIL_TEXT + 10
    wait_fanfare
    goto pkhg_fossil_end
pkhg_fossil_missing:
    npc_msg PKHG_FOSSIL_TEXT + 8
    goto pkhg_fossil_end
pkhg_fossil_full:
    npc_msg PKHG_FOSSIL_TEXT + 9
    goto pkhg_fossil_end
pkhg_fossil_cancel:
    npc_msg PKHG_FOSSIL_TEXT + 11
    goto pkhg_fossil_end
pkhg_fossil_failed:
    npc_msg PKHG_FOSSIL_TEXT + 12
pkhg_fossil_end:
    wait_button
    closemsg
#ifdef PKHG_FOSSIL_PEWTER
    script_overlay_cmd 2, 1
#endif
    releaseall
    end
    .balign 4
