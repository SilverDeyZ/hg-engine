# R6 – Fishing progression

Eight approved encounter banks only, no land/surf/rock changes in this worktree. Species below are engine constants rendered as English names. Each list is in fixed weighted order **40% / 20% / 20% / 10% / 10%**. Old Rod now has five actual species per location, with Lv4–8 before Falkner and Lv8–12 along Route 32. The other entrance of Dark Cave (bank70), Union Cave and all other banks stay unchanged.


| Area (bank) | Old Rod (levels) | Good Rod (Lv20) | Super Rod (Lv40) | Stock nightFish |
|---|---|---|---|---|
| New Bark Town (0) | Magikarp 4–5, Remoraid 5–6, Tentacool 5–7, Finneon 6–7, Chinchou 7–8 | Remoraid, Tentacool, Chinchou, Finneon, Horsea | Octillery, Lanturn, Tentacruel, Lumineon, Clamperl | Shellder |
| Cherrygrove City (2) | Krabby 4–6, Finneon 5–6, Horsea 5–7, Shellder 6–8, Tentacool 5–7 | Krabby, Horsea, Corsola, Skrelp, Shellder | Kingler, Seadra, Cloyster, Starmie, Relicanth | Staryu |
| Route 30 (3) | Poliwag 5–6, Goldeen 5–7, Wooper 5–7, Surskit 6–7, Tympole 6–8 | Goldeen, Wooper, Tympole, Surskit, Lotad | Poliwhirl, Seaking, Quagsire, Seismitoad, Ludicolo | Poliwag |
| Route 31 (4) | Corphish 6–7, Barboach 6–8, Poliwag 5–7, Tympole 6–8, Basculin 7–8 | Corphish, Barboach, Basculin, Tympole, Carvanha | Crawdaunt, Basculin, Seismitoad, Sharpedo, Poliwrath | Poliwag |
| Violet City (5) | Magikarp 5–6, Goldeen 6–8, Psyduck 6–8, Poliwag 6–7, Feebas 6–8 | Goldeen, Psyduck, Feebas, Lotad, Marill | Golduck, Seaking, Gyarados, Azumarill, Milotic | Poliwag |
| Route 32 (8) | Tentacool 8–10, Shellos 8–10, Buizel 9–11, Qwilfish 10–12, Chinchou 9–11 | Shellos, Buizel, Qwilfish, Chinchou, Clauncher | Tentacruel, Floatzel, Gastrodon, Lanturn, Clawitzer | Tentacool |
| Ruins of Alph (outside) (9) | Wooper 6–8, Barboach 6–8, Corphish 6–8, Magikarp 5–7, Feebas 7–8 | Wooper, Barboach, Corphish, Surskit, Feebas | Quagsire, Crawdaunt, Gyarados, Masquerain, Politoed | Poliwag |
| Dark Cave (Route 31 entrance) (69) | Barboach 6–8, Wooper 5–7, Goldeen 6–7, Tympole 6–8, Corphish 7–8 | Barboach, Wooper, Corphish, Tympole, Basculin | Whiscash, Quagsire, Crawdaunt, Seismitoad, Seaking | Goldeen |

### Design and mechanics

- Good Rod holds unevolved species (or single-stage aquatic species); evolved rewards belong predominantly to Super Rod. Relicanth appears solely at Cherrygrove's ocean shore on Super Rod's 10% final slot. Whiscash inhabits the deep freshwater pools of Dark Cave, on Super Rod's 40% first slot only, not Old Rod. No new fish species beyond Generation VI.
- Stock nightFish is shared: it replaces Good Rod index3 (10%) and Super Rod index1 (20%) at night. Old Rod is unaffected. All new tables maintain five distinct species in both daytime and nighttime absent swarms.
- Preserve stock land/surf/fishing swarm species and the original swarm algorithm: Old Rod index2, Good Rod 0/2/3, Super Rod all five. During an active swarm, stock behavior intentionally supersedes ordinary table variety. Violet's stock Whiscash swarm is preserved, separate from the new Dark Cave Super Rod design.
- Bite rates remain 25/50/75. No change to progression, obtained rods, fishing inputs, land tables, fishing map-bank mappings, or item/level-cap logic.

### QA

- Exact machine-readable source: `scripts/pkhg_re/r6_fishing.json`; source changes only fishing fields in `data/Encounters.c`.
- Targeted ARM compile and o2narc generate the real 142-bank, 196-byte encounter archive. `test_r6_fishing.py --baseline <R5.nds> --narc build/r6-fishing-static/encounters.narc` compares all bytes with R5 and asserts exact 120 slots, levels, Gen I–VI validity, 5-way variety, stock night/swarm and unchanged bite rates. Integrated candidate mode: `--compiled test.nds`, with optional explicit `--rock-overrides <JSON>` with bank → {rate, slots} for independently approved exact Rock Smash rate and slot rows (no general exemptions).
- Runtime candidate QA: load real native save once frozen, use Old Rod normally at a scoped accessible shore; record caught species, level, map-bank and stock bite behavior. Verify against table. Do not infer probability coverage from one sample.
