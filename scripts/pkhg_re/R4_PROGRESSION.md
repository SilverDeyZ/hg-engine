# R4 progression: Mahogany and Blackthorn gates

Base First Flight R3 c234c1d7e2fcce9754604e15e5b1dc94ec9f36c2.
All changes are separate from the R4 HM/battle engine work.

## Mahogany / Route 44

T28 (Mahogany Town map87, event84, script930, text620):
- Relocate the RageCandyBar seller object0 from x540,z175 to x536,z177
  (southern edge of a three-tile-wide road, same sprite, stationary,
  same script/visibility flag517). He still sells one RageCandyBar
  (item504), charging the original actual price $200 and setting
  FLAG_GOT_RAGECANDYBAR355 only on successful purchase. The original
  text erroneously advertised $300 while direct dialogue charged $200;
  the prompt now matches the actual price. Yes buys; no/cancel does not.
- Remove the unique coord event x540,z176 width1 length2, var0x407A==0,
  which forcibly intercepted and moved the player. Its old local
  script2 remains exported as a no-op; no scripted movement, forced
  purchase or requirement remains.
- Route44 event43 also held a duplicate placeholder of that exact
  NPC at x540,z175: object ID0, sprite328, hidden flag87, script65535.
  Remove *only that trailing row*, NOT the real trainer ID0. The
  eleven real trainer/tree/item objects, signs, and Ice Path warp are
  unchanged.
- Mahogany Rocket takeover callback (local script6) is byte-for-byte
  identical. No story flags, Lake of Rage events, Team Rocket base,
  Red Scale, shop or Pryce Gym scripts changed.

## Clair's Gym

Blackthorn City map89 T30, event86, script941, text629. The vanilla
guard already has two positions: object0 (668,152) and object6
(669,152). Reuse these rather than introduce a third NPC. The solitary
Gym141 warp (668,151) in all event members has only one walkable
cardinal approach, the tile (668,152); the building blocks the other
three (permission 0x8000). Rock Climb does not make those solid tiles
walkable. A front guard therefore physically blocks the door; no
separate coordinate trigger or teleport is needed.

New isolated visibility flags 1043 and 1055 were unreferenced in every
R3 object table and flag opcode 30/31/32. Do not change original
Rocket-managed flags512/513. The existing T30 map-load type2 callback
script6 (the type-2 entry of level script714 is unchanged) refreshes the guard before
its unchanged story/weekday/photo logic. It explicitly tests badges
0-7 via check_badge and sums their values, rather than using vanilla
count_badges which assumes badge8 follows other badges. 0-6 Johto:
front present, aside hidden. 7-8 Johto: front hidden, aside present.
Kanto badges are irrelevant; nonstandard badge order works.

Front guard also checks current badges on interaction. On a stale old
save with >=7, he politely clears the door and shows the aside object
if necessary (without duplicating). Existing Dragon's Den guards
objects1/7, their flags514/515, entrance and scripts remain unchanged.
No new restriction inside the Gym. Migration safety is city-only:
the original Gym event137 exit (13,87) returns to T30 warp1 at
(668,151), then normal door animation can step onto the front guard
tile (668,152). This is a real overlap/re-entry risk on a legacy save
already inside with fewer than seven badges.

Type-2 transition init occurs before player avatar creation. For <7
badges it arms unused T30 temporary variable 0x4004, and only when
previous map is Gym141 does it defer the front guard (opcode445 uses
the saved previous Location, not the player avatar). The new first
condition of existing type-1 frame table714 runs local script18
before ordinary input, with the original phone callback condition
unchanged after it. Script18 clears its temp condition before doing
anything else, rechecks all badges, then checks player coordinates
after the avatar is initialized. Only the doorway / front tile
(668,151) or (668,152) warrants a standard same-city warp with a
brief fade to exact safe ground (668,153), facing south. The new
transition has previous map T30, so the front guard is visible;
the following frame check finds safe coordinates and cannot repeat
the warp. In any other position it simply restores a deferred guard.
At >=7 the condition is never armed. No added warp rows, no change to
the Gym exit or ordinary entry, and no player movement when loading
any unrelated city position. Old saves inside are not forcibly ejected.
Entry remains conditioned on seven Johto badges, not Rocket state.

Primary engine references: pret/pokeheartgold src/field_warp_tasks.c
(map transition resolves target warp and saves prior Location before
type-2, then creates player avatar), src/field/field_control.c
(INIT_SCRIPT_ON_FRAME_TABLE before processing input), src/scrcmd_c.c
(op445 previous map reading, op105 player coordinates, op176 exact
coordinate warp with warpId -1, not the placeholder script field).
Direct moving the player object was rejected because that primitive
does not explicitly handle player camera/follower state; the ordinary
warp task does. Source URLs:
- https://github.com/pret/pokeheartgold/blob/master/src/field_warp_tasks.c
- https://github.com/pret/pokeheartgold/blob/master/src/field/field_control.c
- https://github.com/pret/pokeheartgold/blob/master/src/scrcmd_c.c

## Ice Path / HM audit

Route44 access is now open, but moving Strength to Glacier (Pryce)
naturally affects passage through Ice Path. B1F map237 has four
movable boulders and hole triggers, B2F map238 has four corresponding
landed objects. Static tile model using behavior0x20 for ice and
0x08 for cave floor finds no path from (26,10/11) to ladder (16,17)
without landed rocks, but finds a path when four boulders are present.
This is a static directional slide model; actual emulator confirmation
remains required. The Ice Path puzzle is intentionally preserved.
Later exploration alone does not bypass it.

HM field script member146 has badge checks at local exports 2
(Strength/Plain), 3 (Rock Climb/Earth), 16 (Whirlpool/Glacier).
Their party menu counterparts 9,10,17 skip those checks and rely on
the engine's menu availability code. Both paths must agree with the
new HM mapping; this lot does not edit them. The per-map Strength
activation and Rock Climb escort restriction must remain.

## Verification

Reproduced original R3 binaries exactly for events43/84/86 and scripts
930/941 before editing. Assembled all five revised members independently.
Regression test:
```
python scripts/pkhg_re/test_r4_progression.py --baseline FirstFlight-R3.nds --static-dir build/r4-progression-static
python scripts/pkhg_re/test_r4_progression.py --baseline FirstFlight-R3.nds --compiled test.nds
```
Covers exact event deltas, all old warps, sole Gym entrance and
physical obstruction, 3072 combinations of every Johto mask, three
Kanto masks and four stale visibility combinations via actual assembled
bytecode (map load and front talk), 63 original story/weekday callback
regressions, 504 migration map-load/doorstep/normal-position/stale-flag scenarios including same-map return with no repeated warp, 18 vendor buy/no/cancel/poverty/Bag-full/repeat cases,
no-op former scene, unchanged Rocket callback, and static Ice Path
slide model. Archives620/629 preserve all original strings except
the seven purposeful replacements; msgenc roundtrip validates.

Real game QA later: reach Mahogany before/after Rocket event, cross
former coords x540,z175-177 both directions with no dialogue, purchase
optional seller in new position, verify no hidden collision and
original trainers remain; normal Ice Path puzzle; Blackthorn with <7
Johto badges, front guard dialogue, approach door from all directions;
>=7 naturally acquired badges, guard aside, enter/exit/reload Gym;
old save already inside with <7 can exit at safe tile without re-entry and no repeated fade; old Blackthorn doorstep migration, other city warps, and Dragon's Den unaffected. Avoid RAM writes and
teleporting.

Merge notes: only shared files are flags.inc (1043/1055 reserved by
root) and chapter1_dialogue.json (new keys620/629). No Makefile changes,
no modified executable or full build in this isolated worktree.
