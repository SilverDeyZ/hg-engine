# First Flight R6 — release QA

Candidate 3f7296be1, ROM CRC32 998D9931, SHA256 a16e55dbd87ff94f0e611fa8ada4ae708673049a151c6b902bbd6694efa81c75.

## Scope and exact binary comparison

- User-approved eight Old Rod zones, Good/Super Rod progression, and five Rock Smash zones. Exact tables: r6_fishing.json and r6_rock.json. Rod bites still 25/50/75; slot weights 40/20/20/10/10 and Rock Smash 70/30. Night replacement and swarm rules unchanged.
- Route 32 new 20% Rock Smash encounter rate; Violet City remains loot-only. Existing loot map archive a/2/5/3 unchanged. Ruins of Alph and Cliff Cave still 20% and 20.3% physical fossil chances under neutral conditions.
- RegionalDex 359→387, exact prefix retained; 124 direct species across scoped terrestrial/fishing/rock tables; 227 tracked family members. No change to existing IDs.
- Clean code build from user-provided original, SHA1 4fcded0e2713dc03929845de631d0932ea2b5a37. ARM9, ARM7 and ARM9 overlay table exactly match R5. 538 file entries unchanged count. Only a/0/3/7 banks 0,2,3,4,5,8,9,51,69,83; a/1/3/8 member 0; a/2/1/4 member 12 differ.
- Frozen SHA checked before and after tests. 23/23 regression suites on candidate (including 21 historical R5 suites, amended R5 fossil check only with explicit R6 switch, new independent exact fishing and rock tests). All other encounter bytes, day/night five species, original swarm and fossil code checked. 22,800 isolated loot-roll paths and 120 native reward paths pass. 142 banks, 196 bytes each.
- Fresh boot both profiles: bedroom map64 (6,6), 389 colors; movement (4,7), no hang.
- Fresh girl normal controller: Mom, Dedenne, Elm, Treecko Lv5 XP135 HP19/19; actual native save and independent reload map61 (4,7), identical party stats. No state imports across ROM hashes.
- ZIP local 81,881,267 bytes, SHA256 11a14638ed047163a57830dbc6179db4d2011dd2880098e21930cec67499a2a2, CRC and internal ROM SHA verified; independent Windows SHA agrees.
- Playtests: see final evidence below.

## Natural Rock Smash replay

Ruins of Alph map113 (424,263), native R5 save imported and replayed with Zephyr alone, no party member knows Rock Smash. Natural encounters and loot observed: Old Amber, Red Shard, Baltoy Lv10. Grovyle defeated Baltoy with Mega Drain; XP3998→4060 and +1 Sp.Def EV, no HP/money loss. Returned normally to field. Exported native RuinsR6Natural.sav, 524288 bytes, SHA256 7beeb07a698fa6492a7f567bb8c3e5e246c638a35980ad35123cba36fa615358; independent emulator native reload same map, badge, XP, Dome Fossil x1, Old Amber x1, Red Shard x1. Other Rock Smash zones checked compiled only.

## Natural Old Rod replay

A native R2 OpeningEevee save loaded on the unchanged R6 candidate. Prior real tutorial and Old Rod gift. New Bark Town map60 (700,398), facing right; Old Rod registered to Y, no badge. Seven natural casts (six no nibble, seventh real bite): visible !, A reeled, "Landed a Pokémon!", wild male Magikarp Lv5, which matches R6 bank0 Lv4–5 instead of the prior fixed Lv10. One actual encounter is proof of the rod path and changed level, not a statistical test of distribution. Other rod tables, night variants and Rock Smash zones verified in compiled archives. No RAM writes or cross-ROM savestate import.

Caught on the first Poké Ball at full HP; Pokédex #0201 Magikarp (R5 ID preserved). Native menu save R6FishingMagikarp.sav (524288 bytes), SHA256 8fedb7a30637e2676e468b6754545fed76ef46622758d204a4c1e32fd446c8de; fresh independent Continue restores map60 (700,398), Magikarp species129 Lv5 HP17/17 XP156 Splash, Treecko Lv10 XP659 (+20 capture XP), Eevee Lv5, money3788 unchanged. All emulator sessions completed and closed.
