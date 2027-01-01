# R5 exploration & fossil restoration

## Route 32
Event member 33 removes only the optional Cut shrub (object 2, sprite 86, x462,z320, standard 10000). Rock Smash object 15 (sprite 85, x471,z439, standard 10001) remains. Original north progression trigger at (475–476,305) and gate NPC at (477,305) are preserved. At z305–307 these three columns form the only walkable approach, and the original script checks egg/progression flag 112 and Zephyr Badge in the blocked branch. First upgraded trainer is further south, Albert at (470,329). All original NPCs, item drops, warps and scripts outside the shrub are unchanged.

Trainer levels only (species, moves, AI, items and other data preserved):
- Albert 13/14
- Liz 13/14
- Henry 14/14/15
- Justin 14/15/14/15
- Ralph 15/16
- Roland 15/16
- Gordon 16/17
- Peter 16/16/18

## Fossils
Ruins of Alph Research Center (map321, script38, event292, text073) contains a new scientist at (2,6), reachable from doorway (4,12). Pewter Museum (map471, script755, event424 unchanged, text464) uses the same service with different restoration level. Alph level15; Pewter level20. New service checks ingredients, party space and confirmation before a native party gift. Only a confirmed successful gift consumes prechecked ingredients; fragments require exactly one of each. Existing Pewter queued species (save var 0x407F) are claimed without new payment and preserved if party is full or native grant fails. The shared immediate service has no new persistent flags or save variables; neither scientist changes other story scripts.

| Fossil(s) | Pokémon |
|---|---|
| Old Amber | Aerodactyl |
| Helix Fossil | Omanyte |
| Dome Fossil | Kabuto |
| Root Fossil | Lileep |
| Claw Fossil | Anorith |
| Armor Fossil | Shieldon |
| Skull Fossil | Cranidos |
| Cover Fossil | Tirtouga |
| Plume Fossil | Archen |
| Jaw Fossil | Tyrunt |
| Sail Fossil | Amaura |
| Fossilized Bird + Fossilized Drake | Dracozolt |
| Fossilized Bird + Fossilized Dino | Arctozolt |
| Fossilized Fish + Fossilized Drake | Dracovish |
| Fossilized Fish + Fossilized Dino | Arctovish |

The native menu groups recipes in Kanto, Hoenn/Sinnoh, Unova/Kalos, Galar fragments; Back and Cancel preserve inventory. Missing ingredients and full party give explicit feedback. Existing Pewter queued restoration retains original nickname flow. The new immediate service uses standard GiveMon, dex update, fanfare, and no nickname prompt; nickname can be changed by existing game services.

## QA
- Targeted build: assembled script members38/755 and zone events33/292; source text archives073/464 exact encrypted encode/decode roundtrip, original records preserved. All 6 prior Alph exports unchanged (+4 relocation); all 19 unrelated Pewter exports byte-identical relocated.
- `test_r5_exploration.py --baseline <R4.1.nds> --compiled <R5.nds>`; use `--static-dir build/r5-exploration-static` for targeted script/event builds. 85 Alph +106 Pewter actual-bytecode paths; all mappings, both halves absent, refusal/back/cancel/full/failed gifts, old pending any prior vanilla species. Historical trainer comparisons extended with exact 8 Route32 level arrays.
- Integrated gameplay QA: load a copied native save, reach Research Center and verify scientist/wardrobe, choose ordinary and paired recipe, inspect exact bag/party deltas and save/reload, refusal and full party. Pewter similarly using an explicitly synthetic native fixture with valid ingredients and old queue. No external publication of fixture ROMs or saves. Check Route32 gate/first trainer after Falkner, remove tree and ensure actual corridor accessible/spawn rock unaffected. Rock Smash drop odds owned by Engine, independent of this script service.

