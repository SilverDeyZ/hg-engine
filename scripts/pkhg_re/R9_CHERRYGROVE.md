# R9 Cherrygrove City character diversity and Basculin request

Source-only lot, based on frozen R8 c3c04b08e. No independent build or
emulator session was run.

## Permanent NPC revisions

| Location | Object | Position | New role | Sprite tag |
| --- | --- | --- | --- | --- |
| Cherrygrove exterior | 1 | 554,399 | Sailor who misses the sea and remembers Olivine | 348 |
| Cherrygrove exterior | 2 | 561,407 | Flower keeper who enjoys local Pokémon | 37 |
| Southwest house | 0 | 5,5 | Working father encouraging his future Gym Leader son | 40 |
| Southwest house | 1 | 2,4 | Young Trainer with Gym ambitions | 317 |
| Southeast house | 0 | 5,5 | Pokémon artist sketching evolving partners | 44 |
| Southeast house | 1 | 8,5 | Nature enthusiast comparing her partners | 346 |
| Cherrygrove coast | 7 (new) | 542,403 | Fisherman with Basculin request | 347 |

Every pre-existing position, movement/range, flag, script binding, door,
background object and trigger remains unchanged. The Guide Gent, Cameron,
rival, Surf-accessible Mystic Water reward, Mart, Center and R8 grass
are untouched. The original Southwest/Southeast script banks 854/856
are not replaced; only their exact event rows have new native sprites and
message archives 553/555 are revised. All seven sprite BTX0 resources are
verified in R8.

## Fisherman quest

Map67, event64, new object7, no hidden flag, static x542,z403 facing west.
Tile permission 0x0400, adjacent to shore x541,z403; can be reached from
the city before Surf. The existing Paralyze Heal item at x543,z405 remains
unobstructed. Dry/grass flood compares before/after and proves the other
429 connected tiles are preserved, including all three house accesses.
No route geometry modified.

Script850 adds export11 (object script12), with the one-time completion
flag FLAG_PKHG_RE_R9_BASCULIN_REWARD=1037. This flag was unused in every
R8 event object and direct set/clear/check opcode across all script banks.
The existing unused flag alias is retained. The native party species
count ignores eggs and accepts Basculin already in the party, regardless of
where/how it was obtained. Route31 still has Basculin Lv7–8 in Old Rod
slot5, with 25% bite rate and 10% species slot after a bite.

No Basculin: rumor and request. Any Basculin: appreciation, check space
for all five Net Balls, attempt actual giveitem, set flag only if grant
succeeds, then fanfare and visible receipt. Full bag or failed native
grant: request remains repeatable; Pokémon never removed. Completed
quest: thanks only, no repeat reward. Dialogue archive550 appends five
messages 29–33 and changes two ordinary exterior messages 17/19; all
Guide and Surf reward text records preserved.

## Verification

Run test_r9_cherrygrove.py --baseline <R8.nds> for source and read-only
baseline checks. It passed all eight source-interpreted quest branches,
exact old-script source preservation, all event row comparisons, all
sprite resources, flag scan, route access and dialogue constraints.
The optional --compiled test.nds mode is for integration: compares exact
compiled events, scripts, affected text records and reward opcodes.
Run generate_chapter1_dialogue.py --original rom.nds --compiled test.nds
after the authorized build to verify exact authored messages.

Live QA still needed: ordinary city walk from Route29 through Guide
scene, visit both houses and coast, interact before any Basculin;
catch naturally on Route31 (or use an existing native party containing
Basculin) and return, verify +5 Net Balls and party retained, repeat
before/after native save reload, and ensure full-bag retry if practicable.
Also test first visit with a pre-existing Basculin, no quest prerequisite.
