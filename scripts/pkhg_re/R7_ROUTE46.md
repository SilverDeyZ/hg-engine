# R7 Route46 trainer calibration and Route45 mountain fishing

## Scope and geometry

The three trainer encounters in Route 46 event member 45, map48, use standard trainer scripts 3153/3146/3150. The real pictured bridge is **not** in fishing bank68: its deck is in Route45's map47 / bank67, matrix0, land model112, x653–654,z338–340. Route46 has no water behavior and zero rod rates; it is kept byte-identical. Rock Climb / terrain and item placement are independently managed by other R7 lots; this work changes no event or terrain geometry.

## Trainer levels

| Trainer | Event object / coords | Before | After |
|---|---|---|---|
| Hiker Bailey (154) | obj0 (628,353) | 5 Geodude Lv13 | Geodude 14,14,15,15,16 |
| Camper Ted (147) | obj1 (615,344) | Mankey 17 | Mankey 16 |
| Picnicker Erin (151) | obj2 (615,348) | Ponyta17, Oddish14 | Ponyta17, Oddish15 |

Bailey is the first encounter from the south gate and retains five Pokémon for endurance. Ted's single high-level Mankey drops one level; Erin's second Pokémon catches up. Route46's optional progression now Lv14–17, comparable Route32 Lv13–18, under post-Falkner cap22. All original party slots, abilities, held items, IVs, classes, dialogue, Red AI flags and rematches stay intact. The three new manifest entries ensure source regeneration is idempotent. Actual compiled header flags remain 0x7, 0x7, 0x27 (Bailey's additional damage flag retained).

## Mountain river

Fishing only in Route45 bank67. Slot order 40/20/20/10/10.

| Old Rod | Good Rod Lv20 | Super Rod Lv40 |
|---|---|---|
| Barboach Lv10–11 | Barboach | Whiscash |
| Basculin Lv11–12 | Basculin | Crawdaunt |
| Corphish Lv10–12 | Stunfisk | Azumarill |
| Marill Lv11–12 | Corphish | Seismitoad |
| Stunfisk Lv12–13 | Tympole | Stunfisk |

All single-stage/unevolved Good Rod species and natural Super Rod forms (or Stunfisk). Stock night Poliwag replaces Good index3 (10%) and Super index1 (20%): five distinct daytime and nighttime species. Old Rod unaffected by night. Stock Magikarp swarm and bite rates25/50/75 unchanged. Stunfisk is the only new direct species missing from R6 regional dex; root handles registry.

## XP benchmark

`simulate_r7_route46.py` uses actual R6 species growth curves, base XP and existing scaled integer engine formula, cap22, trainer multiplier1.5x. Assumes one balanced participant per KO, no Exp. Share/capture/wild XP. This is not a battle simulation. Results in `r7_route46_xp.json`; sample initial uniform Lv15:
- 3 Pokémon: 2100 → 2353 XP, final 16/16/16.
- 4 Pokémon: 2100 → 2368 XP, final 16/16/15/16.
- 6 Pokémon: 2100 → 2368 XP, final all 15.

## Verification

Targeted actual ARM Encounters compile/o2narc and host trainerdatagen. Exact 747 trainer headers, only three party members of archive differ, exactly seven level fields; exact 142 encounter banks with only bank67 rod bytes128:188 changed. Static test:
`python scripts/pkhg_re/test_r7_route46.py --baseline <R6.nds> --static-dir build/r7-route46-static`.
Integrated use `--compiled test.nds`. Historical R6 fishing regression supports `--r7-fishing scripts/pkhg_re/r7_route46.json` in addition to exact R6 rock overrides. Runtime after freeze: verify actual map47 bridge fishing using genuine inputs, species/level match upgraded bank, then battle one of the three trainers from reachable path with no RAM writes. The terrain agent owns bridge tiles and item agent owns placement; no claim of runtime access before combined candidate.

