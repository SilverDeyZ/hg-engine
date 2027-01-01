#include "types.h"
#include "save.h"

// Vanilla helper takes the script-state pointer, action (0 clear, 1 set,
// 2 check), and flag. Check/set require the Glacier Badge for Strength,
// even if an old native save happened to carry a pre-Pryce active flag.
// Leave clear unconditional so every map transition retains its cleanup.
BOOL LONG_CALL PkHG_NativeFlagAction(SCRIPT_STATE *state, u32 action, u32 flag);

BOOL LONG_CALL PkHG_StrengthFlagAction(SCRIPT_STATE *state, u32 action)
{
    if (action == 1 || action == 2) {
        struct PlayerProfile *profile = Sav2_PlayerData_GetProfileAddr(SaveBlock2_get());
        if (!PlayerProfile_TestBadgeFlag(profile, 6)) {
            return FALSE;
        }
    }
    return PkHG_NativeFlagAction(state, action, 0x962);
}
