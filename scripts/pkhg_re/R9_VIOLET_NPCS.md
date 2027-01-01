# R9 Violet City: people and place

Three new residents, twelve renewed or relocated residents across five maps.
The city should feel like a living crossroads rather than a tutorial corridor.
There are no new required tasks, gifts, barriers or new persistent flags.

| Map / event | Object | Role | Placement |
|---|---:|---|---|
| Violet / 70 | 0 | Picnicker who warns about Sprout Tower Ghost Pokémon | 490,277 |
| Violet / 70 | 1 | Elder, balanced-team advice and cap 15 | 487,254 (horizontal stroll 1) |
| Violet / 70 | 3 | Old woman, Falkner's technique | 478,264 |
| Violet / 70 | 4 | Black Belt, Earl's practice battles | 463,260 |
| Violet / 70 | 11 | Roofer, traditional city colors | 506,268 |
| Violet / 70 | 12 | Child, tower folklore | 479,243 |
| Violet / 70 | 14 NEW | Explorer of the southern ruins | 490,265 |
| Violet / 70 | 15 NEW | Gardener, Apricorns | 467,263 |
| Center / 153 | 0 | Visitor, Bill's storage and team composition | 12,14 (horizontal stroll 1) |
| Center / 153 | 2 | Lass, traded Pokémon warning | 2,15 |
| Center / 153 | 1 | Existing gentleman, city history/Team Rocket | unchanged |
| Mart / 152 | 0 | Elder, raising Pokémon patiently | 7,4 (horizontal stroll 1) |
| Mart / 152 | 1 | Picnicker, held Berries vs Potions | 11,9 |
| School / 154 | 1,2 | Two distinct students, type matchups/held items | unchanged |
| House / 155 | 3 NEW | Carpenter, old temple and family memory | 2,5 |

The house's existing family and Strawberry the Pidgey remain; the mother has
a refreshed line. Mart cashier/assistant and Togepi egg story, Center
Nurse Joy/Primo/Exp. Share, Earl's school movement and training, gym,
trade, Shard trader, items/flags and all warps are preserved. The new
gardener is deliberately west of the scripted Kimono Girl exit on x468,
and all new/relocated object footprints avoid Earl's path. The NE
Rock Smash pocket (rock x503,z261 and hidden Hyper Potion x505,z254)
is unchanged; terrain/encounter design belongs to the separate root lot.

Script 857 adds exports15/16 to simple messages28/29, script863 adds
export4 to house message3. Both are source disassemblies from exact R8
with only appended dialogue exports and necessary label aliases. Compiled
test checks old body byte-equivalence after enlarged header. Five
message members556/557/559/560/561 contain precisely 17 changed/appended
entries (8+2+3+2+2); all old service messages preserved.

Source test reads frozen R8 with existing decoder:
    python scripts/pkhg_re/test_r9_violet_npcs.py --baseline R8.nds --msgenc tools/msgenc
After integrated build, add --compiled candidate.nds. It checks native
sprite IDs were already used in R8, exact object tuples and scripts,
dry movement footprint, adjacent access, preserved entry/exit paths,
unchanged service script members, and exact changed text. Plan routes
statically account for NPC movement footprints but not runtime ledges,
height transitions or event-specific actors; real controller QA is
still required. QA priorities: two new outside NPCs and home resident;
NPC sprite/animation/text and old-save map refresh; Earl/egg scene
walkthrough; unchanged Nurse Joy/Exp. Share/trade and pocket access.
