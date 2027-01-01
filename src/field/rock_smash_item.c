#include "debug.h"
#include "types.h"

#include "rock_smash_item.h"

#include "constants/maps.h"

#include "map_events_internal.h"
#include "script.h"

/*
This table can be expanded as you please.
Each vanilla header has a file in a253 that has 2 bytes for odds (out of 100) to receive an item from a rock and 2 bytes for the item table index.
Items are sorted in ascending order of quality, which affects their individual chance to be received.
*/
const u16 RockSmashItemTable[NUM_ROCK_SMASH_TABLES][MAX_ROCK_SMASH_ITEMS_PER_TABLE] = {
    {
        // Default:
        ITEM_MAX_ETHER,
        ITEM_REVIVE,
        ITEM_HEART_SCALE,
        ITEM_RED_SHARD,
        ITEM_BLUE_SHARD,
        ITEM_GREEN_SHARD,
        ITEM_YELLOW_SHARD,
        ITEM_STAR_PIECE,
    },
    {
        // Ruins of Alph:
        ITEM_RED_SHARD,
        ITEM_YELLOW_SHARD,
        ITEM_HELIX_FOSSIL,
        ITEM_MAX_ETHER,
        ITEM_BLUE_SHARD,
        ITEM_GREEN_SHARD,
        ITEM_OLD_AMBER,
        ITEM_MAX_REVIVE,
    },
    {
        // Cliff Cave:
        ITEM_MAX_ETHER,
        ITEM_PEARL,
        ITEM_BIG_PEARL,
        ITEM_RED_SHARD,
        ITEM_YELLOW_SHARD,
        ITEM_CLAW_FOSSIL,
        ITEM_CLAW_FOSSIL,
        ITEM_RARE_BONE,
    },
};

// pkHG-Re R5: preserve the original Aurora Crystal quality slots and all
// non-fossil items. Only fossil outcomes select from a regional pool.
// Early Ruins: 7 traditional fossils (Kanto, Hoenn, Sinnoh).
static const u16 sRuinsFossils[] = {
    ITEM_HELIX_FOSSIL, ITEM_DOME_FOSSIL, ITEM_OLD_AMBER,
    ITEM_ROOT_FOSSIL, ITEM_CLAW_FOSSIL, ITEM_SKULL_FOSSIL, ITEM_ARMOR_FOSSIL
};

// Cliff Cave: Unova, Kalos and all four Galar fragments. The restoration
// NPCs accept every ordinary fossil and the four valid Galar combinations.
static const u16 sCliffFossils[] = {
    ITEM_COVER_FOSSIL, ITEM_PLUME_FOSSIL, ITEM_JAW_FOSSIL, ITEM_SAIL_FOSSIL,
    ITEM_FOSSILIZED_BIRD, ITEM_FOSSILIZED_FISH,
    ITEM_FOSSILIZED_DRAKE, ITEM_FOSSILIZED_DINO
};

static u16 DrawFossilFromPool(u32 tableIndex)
{
    u16 index;
    if (tableIndex == ROCK_SMASH_TABLE_RUINS_OF_ALPH ||
        tableIndex == ROCK_SMASH_TABLE_RUINS_FOSSIL_ONLY) {
        // The RNG is a 16-bit value. Rejection of index 7 gives seven
        // exactly equiprobable outcomes. No bias from taking modulo 7.
        do {
            index = gf_rand() & 7;
        } while (index >= NELEMS(sRuinsFossils));
        return sRuinsFossils[index];
    }
    return sCliffFossils[gf_rand() & 7];
}

// List of abilities that increase the odds (out of 100) to receive an item from a rock and their percentage increases.
const RockSmashAbilityOdds RockSmashAbilityOddsTable[] = {
    { ABILITY_SUCTION_CUPS, 5 },
    { ABILITY_MAGNET_PULL, 5 },
    { ABILITY_KEEN_EYE, 5 },
};

// List of abilities that increase the quality of items received from a rock and their increase amounts.
// Note: Having any of these abilities active will prevent items of the lowest quality from appearing at all!
const RockSmashAbilityQuality RockSmashAbilityQualityTable[] = {
    { ABILITY_SERENE_GRACE, 1 },
    { ABILITY_SUPER_LUCK, 1 },
};

u32 DetermineRockSmashItem(u32 tableIndex, u32 quality)
{
    if (tableIndex == ROCK_SMASH_TABLE_RUINS_FOSSIL_ONLY ||
        tableIndex == ROCK_SMASH_TABLE_CLIFF_FOSSIL_ONLY) {
        return DrawFossilFromPool(tableIndex);
    }
    if (tableIndex >= NELEMS(RockSmashItemTable)) {
        return ITEM_NONE;
    }

    int partySlot = 0;
    struct Party *party = SaveData_GetPlayerPartyPtr(gFieldSysPtr->savedata);
#ifdef ENTIRE_PARTY_AFFECTS_ROCK_SMASH
    for (; partySlot < party->count; partySlot++) {
#endif
        int ability;
        struct PartyPokemon *mon = Party_GetMonByIndex(party, partySlot);
        if (GetMonData(mon, MON_DATA_IS_EGG, NULL) == FALSE) {
            ability = GetMonData(mon, MON_DATA_ABILITY, NULL);
        } else {
            ability = NUM_ABILITIES;
        }

        for (u32 i = 0; i < NELEMS(RockSmashAbilityQualityTable); i++) {
            if (ability == RockSmashAbilityQualityTable[i].ability) {
                quality += RockSmashAbilityQualityTable[i].quality;
                break;
            }
        }
#ifdef ENTIRE_PARTY_AFFECTS_ROCK_SMASH
    }
#endif

    if (quality >= MAX_ROCK_SMASH_ITEMS_PER_TABLE) {
        quality = MAX_ROCK_SMASH_ITEMS_PER_TABLE - 1;
    }

    // Keep every non-fossil slot, including all ability quality shifts.
    if ((tableIndex == ROCK_SMASH_TABLE_RUINS_OF_ALPH && (quality == 2 || quality == 6)) ||
        (tableIndex == ROCK_SMASH_TABLE_CLIFF_CAVE && (quality == 5 || quality == 6))) {
        return DrawFossilFromPool(tableIndex);
    }
    return RockSmashItemTable[tableIndex][quality];
}

BOOL LONG_CALL CheckRockSmashItemDrop(FieldSystem *fieldSystem, RockSmashItemCheckWork *env);
int LONG_CALL DrawRockSmashIdx(FieldSystem *fieldSystem);

BOOL LONG_CALL CheckRockSmashItemDrop(FieldSystem *fieldSystem, RockSmashItemCheckWork *env)
{
    int ability;
    RockSmashMapData data;

    int mapID = fieldSystem->location->mapId;
    if (mapID < MAP_ID_MAX) {
        // Fills data with base odds and table ID.
        ReadWholeNarcMemberByIdPair(&data, 255, mapID); // NARC_a_2_5_3
    } else {
        // It's definitely easier to store that here for now with custom maps.
        switch (mapID) {
        default:
            data.odds = 50;
            data.table = ROCK_SMASH_TABLE_DEFAULT;
            break;
        }
    }

    int odds = data.odds;
    if (odds == 0 || data.table >= NUM_ROCK_SMASH_TABLES) {
        return FALSE;
    }

    int partySlot = 0;
    struct Party *party = SaveData_GetPlayerPartyPtr(fieldSystem->savedata);
#ifdef ENTIRE_PARTY_AFFECTS_ROCK_SMASH
    for (; partySlot < party->count; partySlot++) {
#endif
        struct PartyPokemon *mon = Party_GetMonByIndex(party, partySlot);
        if (GetMonData(mon, MON_DATA_IS_EGG, NULL) == FALSE) {
            ability = GetMonData(mon, MON_DATA_ABILITY, NULL);
        } else {
            ability = NUM_ABILITIES;
        }
        env->ability = ability;

        for (u32 i = 0; i < NELEMS(RockSmashAbilityOddsTable); i++) {
            if (ability == RockSmashAbilityOddsTable[i].ability) {
                odds += RockSmashAbilityOddsTable[i].odds;
                break;
            }
        }
#ifdef ENTIRE_PARTY_AFFECTS_ROCK_SMASH
    }
#endif

    if (env->followMonKnowsHM) {
        odds += 5;
    }

    if (odds > 100) {
        odds = 100;
    } else if (odds <= 0) {
        return FALSE;
    }

    // Use the same original roll. On a previously empty outcome in the
    // two fossil areas, reserve part of the remaining interval for fossils.
    // Wild encounters precede this check (Ruins 20%, Cliff 30% base), so
    // target about 20% fossil per physical smash, not per no-battle roll.
    // Ruins: (6% native + 19% rescue) * 80% no-battle = 20%.
    // Cliff: (5% native + 24% rescue) * 70% no-battle = 20.3%.
    // Fixed rescue widths (clipped by the 0..99 roll) retain the benefit
    // of item-odds abilities/follower bonuses instead of shrinking rescue
    // faster than the original fossil share increases. Other maps and
    // every original non-fossil interval are unchanged.
    u16 roll = gf_rand() % 100;
    if (roll < odds) {
        env->rockSmash = data;
        return TRUE;
    }
    if (data.table == ROCK_SMASH_TABLE_RUINS_OF_ALPH &&
        roll < odds + 19) {
        data.table = ROCK_SMASH_TABLE_RUINS_FOSSIL_ONLY;
    } else if (data.table == ROCK_SMASH_TABLE_CLIFF_CAVE &&
               roll < odds + 24) {
        data.table = ROCK_SMASH_TABLE_CLIFF_FOSSIL_ONLY;
    } else {
        return FALSE;
    }
    env->rockSmash = data;
    return TRUE;
}

// Exposing this lets us mess with the odds and total number of items in the rock smash tables.
int LONG_CALL DrawRockSmashIdx(UNUSED FieldSystem *fieldSystem)
{
    u8 rand = gf_rand() % 100;
    if (rand < 25) { // 25%
        return 0;
    } else if (rand < 45) { // 20%
        return 1;
    } else if (rand < 55) { // 10%
        return 2;
    } else if (rand < 65) { // 10%
        return 3;
    } else if (rand < 75) { // 10%
        return 4;
    } else if (rand < 85) { // 10%
        return 5;
    } else if (rand < 95) { // 10%
        return 6;
    }
    return 7; // 5%
}
