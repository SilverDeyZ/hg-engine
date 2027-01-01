# First Flight R7 — release QA

Candidate b5d209653, CRC32 3C537D9A, SHA256 7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1.
Main clean build from authorized original SHA1 4fcded0e2713dc03929845de631d0932ea2b5a37; extraction refreshed. gFieldSysPtr 0x023DE010, gBattleSystem 0x023D5E00, bridge hook 0x023D9C3C resident overlay129.
R6 reference SHA a16e55dbd87ff94f0e611fa8ada4ae708673049a151c6b902bbd6694efa81c75.

## Approved scope
- Remove only Strength boulder in Dark Cave map176 event169 (object0, x28,z20). Preserve native Rock Smash obstruction(s), warps and triggers; dry path to south Route46 available after Zephyr. No dry connection to north Route45/Blackthorn through cave or bridge. Terrain grid/BDHC unchanged.
- Route45 map47 bank67 bridge model112 at x653/654 z338 facing north / z340 facing south. Dedicated fishing caller redirects only native water eligibility at exact positions/facing. Native direct Surf predicate unchanged. No new walking surfaces. 15 fishing slots at rates 40/20/20/10/10, Old Lv10–13; existing bite, night, swarm preserved. Route46 bank68 unchanged: no water.
- Route46 Bailey (154) five Geodude Lv14/14/15/15/16, Ted (147) Mankey16, Erin (151) Ponyta17/Oddish15. Only seven level fields, Red AI flags and all other bytes preserved. Model from Lv15: three team XP2100→2353, four/six 2100→2368, end levels far below cap22.
- Great Ball map47 x659,z339 (height +48), Hard Stone map48 x613,z354 (+16), Sitrus Berry map48 x629,z359 (+16). Real flat stair landings. Flags1031–1033 only for permanent ordinary pickup, no trainer requirements.
- Axew Lv27 at map48 x638,z340, BDHC +112 vs west +32, actual unique five-tile climb path x632–636,z343. Plain required, no move learned. Flag1034 only for consumed encounter, KO/capture hides, flee retry, loss whiteout. Native sprite file957 existing, tag1114.
- RegionalDex 387→391, exact original 387 ID prefix: Stunfisk388, Axew389, Fraxure390, Haxorus391. 126 direct species across scoped methods, 231 tracked family members.

## Release gates
26/26 cumulative suites pass, exact frozen SHA. Integrated tests preserve all 747 trainer headers and unrelated parties, 142 encounter banks except approved delta, 1912 executable bridge contexts; Surf native BL and land archive a/0/6/5 exact unchanged, three item event arrays+Dark Cave boulder and local script259 exact, 7 static outcomes and already-consumed gate, bag-full branch.
Six changed data files only: a/0/1/2 member259; a/0/3/2 members44,45,169; a/0/3/7 member67; a/0/5/6 members147,151,154; a/1/3/8 member0; a/2/1/4 member12. ARM7 unchanged, ARM9/overlay code repacked/relocated for hook and sprite; code tests on final pass.
Fresh boy/girl: map64 chamber 389 colors, movement (6,6)→(4,7) both. Fresh girl through Mom, Dedenne, lab, Treecko Lv5 XP135 HP20/20, actual native save and independent reload exact map61(4,7), 512KiB SHA908ff1b97a9eba6d2610e45479cc26dd6f1ce0e26440200170127bfc019199d0.
ZIP local 81,881,609 bytes, SHA256 329839ac28f15d7ecc3c93b9850cc25e6ec53dc364375241ebe59e0a4f829792, internal ROM CRC and SHA verified, Windows SHA matches.

## Playtests

Synthetic native Zephyr/Plain fixture: at Route46 x631,z343, Zephyr alone gives Plain Badge required, Plain alone permits actual ascending Rock Climb without any party move. Final render on elevated x637,z343. Old save made directly on changed map may cache its prior object list; exit and re-enter changed maps (Dark Cave, Route45/46), or begin in an unchanged adjacent map before the first visit.

R7 native fixture R6 save was loaded onto same map and initially cached the old object list. On actual high shelf, walking x641,z343 switched map47 then x639,z343 returned to map48 and instantiated the new object. Actual correctly positioned Axew sprite; approach x638,z341 and interact, female Axew Lv27 battle on final candidate.

Bridge native synthetic fixture: ordinary native script granted Fog badge mask15 and Old Rod, registered normally and saved at map47 x648,z339 approach; native reload on unmodified final. Walked onto deck. Facing north/south, A did not offer Surf and sustained direction input did not cross blocked edge. Y cast fishing normally from both positions; south no nibble, north bite !, A reels, “Landed a Pokémon!”, actual Basculin Lv12 (new mountain river range). No terrain/collision/follower issue. Synthetic prerequisite is not full campaign progress.

Actual Basculin Lv12 caught first Poké Ball, regional dex #0377 (existing index), species600 HP41 XP1728.

Bridge Great Ball: native R6 fixture loaded within map47 initially held old event objects; crossed into map48 x639,z332 then back to map47, actual new Great Ball appeared at x659,z339. Collected normally and saved at x658,z339. Native R7BridgeBasculinGreatBall.sav 524288 bytes SHA a732355da9297b18b7930b222ea6e72478da28e97fba9f40aaa62f1bab18ee25; fresh independent reload same map/coordinates mask15, Basculin slot6 Lv12 XP1728 HP41, Great Ball x1, Poké Ball x10, Premier Ball x1. Session closed.

Axew captured on final R7 after same actual ascent on a separate synthetic native Plain-only fixture with one QA-only Master Ball (granted via native script, no party changes). Actual female Axew Lv27 captured in battle, dex #0389 registered and Lillipup Lv16 from capture XP; no test fixture distributed.

Axew consumed encounter persistence: caught on unmodified R7 after Master Ball synthetic native preparation. Sprite immediately disappeared and stayed absent crossing map47 x641,z341 then back to map48. Native R7AxewCaughtSynthetic.sav SHA256 ee9331c1385376d574a600a443deeb02facc67c6c9133ad35559d2c728cf7c84 (524288 bytes); independent Continue and movement onto formerly occupied x638,z340, no sprite/battle. Second independent native reload six party entries exact: Axew Lv27 HP64/64 XP24603, moves337/184/242/349. Lillipup evolved Herdier Lv16 via natural capture XP +597. Earlier weak-team escape trial inconclusive (not claimed); static branch outcomes covered by compiled suite. All sessions closed. Synthetic prerequisite not campaign progress, no item/party changes in user saves.

Natural post-Zephyr path: legitimate R6 RuinsR6Natural save walked via Ruins, Violet, Route31, Repel purchased, Togepi naturally hatched. Native R6 Dark Cave save at x16,z18 loaded on final R7; first Rock Smash succeeded; cached old Strength boulder still present because same-map saved objects. Replayed recorded same-ROM R6 controller state outside cave door, native saved outside with SHA a6a8daabf0c3b4ae628ba7655bb769af8e04c433f0bf11aac6ccda509f5559dd, independent Continue R7 on unchanged ROM and entered Dark Cave normally. First Rock Smash succeeded, Dunsparce Lv8/Aron Lv6 encounters fled without HP loss, actually walked over former boulder tile map176 x28,z20, badge1 and no Strength; evidence R7-fresh-cave-session/boulderTileCrossed. Native cache resolved by entering new map, as advised for existing saves.

Natural traversal continued through second Rock Smash at x40,z13; unavoidable Arena Trap Diglett defeated with Grovyle Mega Drain without HP loss. Reached map176 x56,z35 through dry eastern corridor, badge1.

Dry topology from map176 x56,z40 to Route46 warp x55,z56 is LEFT 1 then DOWN 16, with third original smashable rock at x55,z53. Verified on exact permission grid (matrix99); the full natural traversal continues under a separate QA replay.
