#include "config.h"
#include "debug.h"
#include "types.h"

#include "level_cap.h"

#include "pokemon.h"
#include "save.h"

u32 LONG_CALL GetLevelCap(void)
{
#ifdef DEBUG_BATTLE_SCENARIOS
    return 0;
#else
#ifdef IMPLEMENT_LEVEL_CAP
    u32 levelCap = GetScriptVar(LEVEL_CAP_VARIABLE);
    if (levelCap > 100 || levelCap == 0) {
        // pkHG-Re: deterministic chapter cap from actual badge count.
        // This provides a valid initial cap even on a newly-created save.
        static const u8 johtoCaps[] = { 15, 22, 28, 36, 42, 47, 52, 58, 65 };
        struct PlayerProfile *profile = Sav2_PlayerData_GetProfileAddr(SaveBlock2_get());
        u32 badges = 0;
        for (s32 i = 0; i < 16; i++) {
            if (PlayerProfile_TestBadgeFlag(profile, i)) {
                badges++;
            }
        }
        // The Kanto progression will be specified separately; do not trap
        // players there with a Johto cap. A valid script override still wins.
        levelCap = (badges < sizeof(johtoCaps)) ? johtoCaps[badges] : 100;
    }
    return levelCap;
#else
    return 100;
#endif // IMPLEMENT_LEVEL_CAP
#endif // DEBUG_BATTLE_SCENARIOS
}

u32 LONG_CALL IsLevelAtLevelCap(u32 level)
{
    return level >= GetLevelCap();
}

#ifdef IMPLEMENT_LEVEL_CAP

/**
 *  @brief try leveling up a PartyPokemon
 *
 *  @param mon PartyPokemon to level up
 *  @return TRUE if PartyPokemon should level up and level has been augmented
 */
BOOL LONG_CALL Pokemon_TryLevelUp(struct PartyPokemon *mon)
{
    u16 species = (u16)GetMonData(mon, MON_DATA_SPECIES, NULL);
    u8 level = (u8)(GetMonData(mon, MON_DATA_LEVEL, NULL) + 1);
    u32 exp = GetMonData(mon, MON_DATA_EXPERIENCE, NULL);
    u32 growthrate = (u32)PokePersonalParaGet(species, PERSONAL_EXP_GROUP);
    u32 maxexp = GetExpByGrowthRateAndLevel((int)growthrate, GetLevelCap());
    if (exp > maxexp) {
        exp = maxexp;
        SetMonData(mon, MON_DATA_EXPERIENCE, &exp);
    }
    if (level > GetLevelCap()) {
        return FALSE;
    }
    if (exp >= (u32)GetExpByGrowthRateAndLevel((int)growthrate, level)) {
        SetMonData(mon, MON_DATA_LEVEL, &level);
        return TRUE;
    }
    return FALSE;
}

#endif
