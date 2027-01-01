# First Flight revision — lot 2 (FF-R04–FF-R10)

## Implementation and compatibility

- Mom's house (map 63, script 845, event 60, text 545): native Running Shoes
  check/grant after the original initial UI presentation; also called from
  the Pokégear and later savings dialogue for migrated saves. New Lv5 Eevee
  object id 1 at (10,7), vertical movement range 1, cry/interaction export 7.
  The new shared flag 1042 is one of the original documented unused
  hidden-item flags; it both hides Eevee and records the one-time gift.
  It is not the Bill Eevee flag. The gift checks party count before and after
  give_mon, supports refusal/full party/retry/nickname, and never changes
  the savings flag. The existing initial yes/no savings path and the later
  welcome/phone path both offer the gift. The Route 30 phone event already
  marks flag 167 and clears scene 0x4095; no change to the phone event itself.
- Cherrygrove (map 67, script 850, text 550): replace the tour with a greeting,
  the Old Rod and the Map Card, then the Guide walks home to T21R0401 (558,401)
  and disappears. The original first trigger spans (566,397..400).
  Keep the four original approach movements, then paths LEFT3, DOWN7/6/5/4,
  LEFT5, UP1 converge at (558,402) without crossing the player or follower.
  Static land permissions checked against First Flight; dynamic actor
  collision requires native gameplay. Set original scene to 2 after card.
  Original scene3 is written by Mr. Pokémon's script 229, and original rival
  script 850 export3 sets scene4; preserve both. The old scene1 Map Card
  trigger still handles an intermediate save. Direct NPC interaction is
  also supported without assuming trigger coordinates.
- Old Rod flag 117 retained. If Old Rod is already in the bag (even without
  flag), set flag but do not duplicate. Bag-full path allows retrieval
  at Guide Gent's home (map71, script855, text554), including First Flight
  saves that completed the old tour. Route32 Pokémon Center fisherman
  (map169, script233, text381) now only explains fishing.
- Elm (script843): text106 before the verbose Mega Stone gift; same three
  stones, original bag-space check and one-time flag1041 retained.
- Route29 (script225, text373): native catch tutorial followed by 25 balls,
  retaining all original trigger/animation/quest conditions.
- Dedenne: static tag1050 and Eevee tag1051 in the engine's NPC table (not
  follower tags). Replace the ten specific Marill sprite objects across
  event members 30,35,57,94,114,115,302,335,341. The four cry scripts 93,
  225,842,849 replace cry species183 with 752. Dialogue banks 115,265,379,
  542,545,549,662,663 adapt Lyra/Ethan texts, including phone anecdotes;
  unrelated Marill references untouched. Source object labels retain old
  names deliberately to keep existing event identity.
- The tutorial's base ARM9 constructor BattleSetup_New_Tutorial at
  02051AAC actually creates Marill at 02051B78/02051B80; source reference:
  pret/pokeheartgold src/battle/battle_setup.c. The existing hg-engine
  SetupAndStartTutorialBattle hook in src/field/enemy_party.c now
  recreates that temporary party slot as Dedenne Lv5, restoring the RNG
  seed after construction. It retains the previous Marill raw Attack
  (not its ability), so the scripted Tackle does not become stronger
  because of Dedenne's higher base Attack. Existing move slots Tackle,
  Tail Whip, empty, empty remain; clear PP/PP Ups in slots 3/4. Existing
  CalcAccuracy ignores misses in BATTLE_TYPE_TUTORIAL, and
  CalculateBallShakesInternal returns 4 shakes, i.e. forced capture.
  Native tutorial gameplay remains to be proven on integrated ROM.

## Static proof (isolated worktree)

- Nine field scripts compiled with GCC/ld/objcopy; ten changed event JSON
  members rendered by jsonproc and compiled. Object comparison against
  user's original ROM: ten Dedenne objects across nine members, each
  old tag1032 -> new tag1050 changes just one byte. Event60 preserves all
  other records byte-for-byte with exactly one extra 32-byte object and
  incremented count.
- Script bytes for 93/842/849 differ from vanilla only in cry species
  ushort183 -> 752; script225 only that and one quantity byte 5 -> 25.
- Two C objects (src/field/enemy_party.c, src/field/overworld_table.c)
  compile independently. This is not a full ROM build.
- Message generator verifies original text hashes, unchanged control tokens,
  line width, unchanged entries and encrypt/decrypt roundtrip; 80 authored
  messages across 23 archives cumulative at this checkpoint.
- test_opening_revision.py --assembled-dir ... --original rom.nds uses
  actual individual binary members and a restricted script VM to check
  shoes once, 6 Eevee gift scenarios + repeat, both Mom callsites, Guide
  inventory/flag/full cases for outdoor and house, Map Card, all Dedenne
  sprite IDs, Eevee hidden flag/interaction and 25 ball count.
  It accepts the integrated ROM path instead of --assembled-dir.
  test_starter_stone.py tests 13 cases and requires the text before the
  grant. Both tests need rerun on the full candidate.

## Integrated QA checklist (not covered by the static proof)

1. Fresh game for each gender: Mom shoes, visible walking Eevee and its
   cry, shoes sprint controls; partner Dedenne and cry before/after starter.
2. Each of four initial Cherrygrove trigger tiles: player stationary,
   Guide approaches, Old Rod + Map Card visible/registered, Guide walks to
   correct home and hides; player/follower freely move. Verify no stale
   tour when going north; normal Mr. Pokémon / Silver progression.
3. Migrated old save scene1 still receives missing card/rod. Existing
   post-guide save: Guide inside house gives missing rod once. Existing rod
   without flag reconciles; route32 fisherman never grants another.
4. After returning Mystery Egg, check dialogue precedes correct starter
   Mega Stone (all three choices); repeat interactions and native reload.
5. Catch demo with Dedenne visibly used: Tackle/Tail Whip sequence completes,
   Rattata captured and exactly +25 actual Poké Balls in player's bag;
   no demonstration party/RNG leak.
6. Mom post-Egg: savings YES and NO remain as intended. With and without
   prior Route30 phone call, offer Eevee; refuse and return; six-member
   party no gift/hide; free one spot, accept Lv5; nickname yes/no; verify
   actual party count, species, Dex entry and gift visibility after reload.
7. Future Dedenne locations only statically covered here; playtest each
   during its chapter (Ilex, Daycare, Underground, Kanto).
