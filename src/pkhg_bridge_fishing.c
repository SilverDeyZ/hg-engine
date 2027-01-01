#include "types.h"
#include "script.h"
#include "map_events_internal.h"
#include "constants/maps.h"

// All ordinary metatile behavior remains unchanged. Only the fishing rod's
// native caller may treat the two rail edges of the lower Route 45 bridge as
// water. The Surf/A-button predicate is never diverted to this wrapper.
BOOL LONG_CALL PkHG_NativeWaterBehavior(u8 behavior);

BOOL LONG_CALL PkHG_BridgeFishingWater(u8 behavior)
{
    if (PkHG_NativeWaterBehavior(behavior))
        return TRUE;

    FieldSystem *fs = gFieldSysPtr;
    if (behavior != 0 || fs == NULL || fs->location == NULL ||
        fs->location->mapId != MAP_R45 || fs->playerAvatar == NULL ||
        fs->playerAvatar->mapObject == NULL)
        return FALSE;

    LocalMapObject *player = fs->playerAvatar->mapObject;
    if (player->xCurr != 653 && player->xCurr != 654)
        return FALSE;

    return (player->yCurr == 338 && player->curFacing == 0) ||
           (player->yCurr == 340 && player->curFacing == 1);
}
