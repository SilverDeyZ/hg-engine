# R8 Route29 ecology and permanent NPCs

Source-only checkpoint; no ROM build, no encoding, no assembly or live QA.

| Object ID | Coordinates | New identity | Native sprite tag / BTX0 resource |
| --- | --- | --- | --- |
| 0 | 626,410 | Researcher surveying Route29 Pokémon | GSASSISTANTM 338 / 136 |
| 1 | 622,392 | Hiker with Phanpy, Route46 trail | MOUNT_2 333 / 131 |
| 2 | 600,395 | Apricorn picker, close to tree 596,392 | FARMER 41 / 42 |
| 3 | 608,404 | Jogger using ledges to New Bark Town | SPORTSMAN 45 / 46 |
| 13 (new) | 621,392 | Hiker's Phanpy, ordinary NPC | Static tag1115 / resource528 |

The four existing permanent NPCs keep their IDs, coordinates, movement
types/ranges and all script bindings. The picker still has its original
time-of-day dialogue selection, now with three suitable lines. The Hiker's
Phanpy has no flag, no trainer type, no encounter and no movement range.
It cries while its speech box appears, then one explicit button closes it.
Route29 event30 appends only object13, script225 appends only export9,
text373 changes messages 9–14 and appends 19. No existing script body,
item ball, Apricorn tree, coordinate trigger, warp or weekday event changes.
The original capture tutorial, Dedenne, 25 Poké Balls and all its movements
remain untouched.

R7 terrain/source verification: Phanpy's tile is map33, permission 0x0400,
not grass, beside the Hiker. Dry/grass flood fill excludes all original
objects and directional ledges, and verifies all 133 other reachable tiles
remain connected after adding Phanpy. Three separate neighboring approach
tiles remain accessible. Verified the four native graphics tag/file rows
and the exact existing Phanpy dynamic follower resource528 in frozen R7.
The NPC uses a dedicated static tag rather than the dynamic follower tag.

## Validation after build authorization

- Run test_r8_route29.py --baseline <frozen R7.nds> --compiled test.nds.
  The baseline hash is pinned. It compares all old event fields, all old
  script bodies (only header offsets shift), exact cry script, text control
  endings, unchanged text records and the new static graphic/tag.
- Run generate_chapter1_dialogue.py --original rom.nds --compiled test.nds
  for exact manifest text. Historical opening, Violet and R3 items tests
  retain strict expectations with only these documented R8 deltas.
- Actual playtest: approach each of the four NPCs, verify sprites,
  dialogue and no blocked tiles; speak to Phanpy from multiple directions
  and verify cry/box concurrency and no battle. Walk to the Route46 gate,
  pick the Apricorn tree and use ledges toward New Bark Town. Complete a
  genuine catching tutorial before/after encountering the Phanpy and check
  all previous item/tutorial behavior. Test a weekday NPC visit after
  Zephyr Badge and existing same-map save re-entry.
