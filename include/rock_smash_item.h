#ifndef ROCK_SMASH_ITEM_H
#define ROCK_SMASH_ITEM_H

#include "constants/ability.h"
#include "constants/item.h"

#include "battle.h"

typedef struct {
    u16 odds;
    u16 table;
} RockSmashMapData;

typedef struct {
    int ability;
    s16 odds;
} RockSmashAbilityOdds;

typedef struct {
    int ability;
    s8 quality;
} RockSmashAbilityQuality;

typedef struct {
    BOOL followMonKnowsHM;
    int ability;
    u16 *itemFound; // TODO: bool16
    u16 *item;
    RockSmashMapData rockSmash;
    u32 unk14;
} RockSmashItemCheckWork;

enum {
    ROCK_SMASH_TABLE_DEFAULT = 0,
    ROCK_SMASH_TABLE_RUINS_OF_ALPH,
    ROCK_SMASH_TABLE_CLIFF_CAVE,
    NUM_ROCK_SMASH_TABLES,
    // Internal result IDs for the fossil-only rescue path. These are not
    // valid map-data table IDs: the original three map tables remain exact.
    ROCK_SMASH_TABLE_RUINS_FOSSIL_ONLY = NUM_ROCK_SMASH_TABLES,
    ROCK_SMASH_TABLE_CLIFF_FOSSIL_ONLY
};

#define MAX_ROCK_SMASH_ITEMS_PER_TABLE 8

// overlay_01_022001E4.h in pokeheartgold
int LONG_CALL ov01_02200540(LocalMapObject *obj, int a0, int a1);
BOOL LONG_CALL ov01_022003F4(int a0);

// unk_020689C8.h in pokeheartgold
void LONG_CALL sub_02068B48(int a0);

#endif // ROCK_SMASH_ITEM_H
