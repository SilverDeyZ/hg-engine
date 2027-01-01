# R4 field HMs

User-authorized seven field HMs; badge only, no HM item or learned move.
A conscious non-Egg party member is required so traversal receives a valid
party index; scripts explicitly refuse if none exists. Existing field context,
escorts, native progression barriers and battle move availability remain.
Fly, Flash and Headbutt were not changed.

| Move | Badge |
| --- | --- |
| Rock Smash | Zephyr (Falkner) |
| Cut | Hive (Bugsy) |
| Rock Climb | Plain (Whitney) |
| Surf | Fog (Morty) |
| Whirlpool | Mineral (Jasmine) |
| Strength | Glacier (Pryce) |
| Waterfall | Rising (Clair) |

Script member 146 is shared by direct A interaction and the existing known-move
party context menu. The latter retains its native display/context restrictions;
its execution checks the same badges. The former is the badge-only entrypoint,
so no HM slot is necessary. Text member 211 removes reliance on a nickname for
these moves. Rock Smash's original optional follower move bonus to item odds is
preserved but never needed for access. Cut/Rock Smash still execute native
terrain animations; the standalone Pokemon presentation is gone. Surf, Rock
Climb, Whirlpool and Waterfall retain their native tasks and only skip popup
allocation/poll; first conscious party index is supplied, including when the
first party slot is fainted. Follower cleanup and terrain transition tasks are
not bypassed. Strength preserves its per-map flag and clears normally; native
check/set now also validate Glacier, including on an old migrated save.

Reference: pokeheartgold decomp source commit
8b64f1e27998b3fd16611f1b8a2c31e0fc5796fa (field_control.c, field_move.c,
scrcmd_party.c, overlay_01_021F1AFC.s). No external ROM used. See
armips/asm/pkhg_re_field_hms.s for exact native callsites.

## Engine-only build and QA

CRC32 3C08174F; SHA256
4ddeff1b9b8556c9fa9f92ee79042c5703ecdf30509a5e28c8b27d17b47bb386.
R3 release and native saves retained. Controller-only DeSmuME, separate
native copies, no RAM writes:
- Postbadge save FirstFlightBadge1.sav: Zephyr only, map73 x503,z262,
  Grovyle18/Luxio15/Aron14/Lillipup15, no move249. A opens prompt,
  YES then "You used Rock Smash!", native terrain removal and Star Piece
  reward. Walking into x503,z261 succeeds, follower still visible.
  Bag TMs/HMs page 1/1 contains Roost TM51 and Flash TM70 only, no Rock
  Smash HM. Star Piece x1 verified in Items. Party/XP/HP/money unchanged.
- Prebadge save GalarianTrade.sav: badge mask0 at same rock, A displays
  "The Zephyr Badge is needed to smash this rock." After dismissal,
  pressing UP cannot enter x503,z261; remains x503,z262.
- Evidence: sibling qa-r4-hm/postbadge-session/{RockPrompt,RockYes,
  RockRemoved,RockWalk}, qa-r4-hm/postbadge-bag/{Bag,TMs}, and
  qa-r4-hm/prebadge-session/{Refusal,Blocked}, manifest.json/screenshots.
  Local private QA checkpoints only; original saves unmodified.

Compiled tests: 3584 script direct/menu badge-mask paths, safe nonzero lead,
no conscious party, cancel, escort and loot bonus fixtures; 768 installed
Strength ARM-hook calls; 256 native Waterfall automatic badge-mask paths;
exact decoded badge menu immediates, Surf dispatch, popup-skip and adjacent
instruction checks. The harness uses simulated ordinary script/native game
services, not gameplay. No actual later badge save is available; actual Cut,
Surf, Rock Climb, Strength, Whirlpool and Waterfall traversal in-world remain
future chapter QA. Native Rock Smash A-button behavior is tested, not a
learned-move menu interaction in game. The new terrain access can affect
later map shortcuts; progression gating is separately audited.
