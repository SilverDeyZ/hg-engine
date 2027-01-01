# R8 preparation — source changes only

Alex, 2026-12-31 11:16 GST: do not build yet; he will provide additional changes.
Baseline: First Flight R7, c9f5d559a04e14fd34696b240790c35b32cc965f, ROM CRC 3C537D9A, SHA256 7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1.

Requested initial scope:
- Mount Mortar bumping NPC: give HM Rock Climb instead of Strength.
- Professor Oak after Blue: no longer give Rock Climb; retain all other progression.
- Lance: Strength in place of Whirlpool.
- Baoba on Route 38: give Whirlpool after forced Pokégear phone registration.
- Mr. Pokémon: Lucky Egg instead of Exp. Share for Red Scale. Retain the unrelated Violet City Exp. Share.
- Cherrygrove Guide Gent: eliminate redundant button presses caused by trailing text control and script wait, if confirmed; preserve distinct item receipts and existing branching.

R4 badge assignment remains unchanged. No build, no ROM output, no upload and no gameplay claims until Alex explicitly completes the batch or authorizes compilation. R7 remains the latest deliverable.

## Initial batch status — sources integrated, build intentionally withheld
- Guide Gent: archive550 messages 0, 9, 11 only; terminal \\r caused double input with wait_button, removed terminal control. c4a4b3846; scripts850/855 unchanged. See R8_GUIDE.md.
- Mr. Pokémon: native script229 Red Scale reward operand becomes Lucky Egg (231); message377 records16/17 updated; Violet Exp. Share unchanged. 9859f3efb. test_r8_red_scale.py source check passed; exact compiled delta assertion prepared for later.
- HM distribution: script252 Route42 Mount Mortar HM08; script90 Lance HM04; script740 Oak no HM08, old progression flag and Mt. Silver intact; script249 actual Route39 Baoba HM05 after native forced registration; script119 existing Safari Zone Baoba recovery. 00deb0c75. See R8_HM_DISTRIBUTION.md, test_r8_hm_source.py (source PASS).
- All merged source checks passed; no build/assembly or new ROM. Existing test.nds still exact R7 SHA256 7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1.
- Later build QA: full cumulative suites, fresh gates, exact HM scripts/text archive checks, legacy progression/phone registration and Red Scale/Guide controller replays. Add the user's next batch before authorizing build. R7 remains delivered.

## Lot 2 — Routes 29 / 30 (Alex approved 11:41 GST)
- Route29: replace four ordinary NPCs with researcher, Hiker with Phanpy, Jogger, and Apricorn picker. Preserve capture tutorial, calendar events, Apricorn trees, balls and routes.
- Route30: preserve first-stage Bunnelby/Lillipup scene and native trainer/story IDs while changing Joey to Picnicker Nora (Bunnelby6, Hoppip7); Mikey to Lass Mina (Lillipup6, Budew7); Don to Black Belt Kai (Mankey6, Makuhita6, Shroomish7). Match class and OW actors, adapt full dialogue and phone/rematches, preserve phone slot and story flags.
- Route30: replace the north-side ordinary girl with a doctor and add free repeatable full-party healing without blocking the route.
- Source-only integration; no build, compiled assets, ROM release or new playtest until authorized. Future QA must cover natural pre/post-Mr. Pokémon blocker, all three battles, rematch contact/calls, repeated healing, new Route29 NPCs, fresh gates and map-entry migration from R7 native saves.

### Lot 2 status — all three source lots integrated
- Route29: 6ce0a07ad. Four verified graphics, Phanpy tag1115 (existing graphics528), six rewritten messages + cry, exact existing script bodies retained, new localized export; 133 other reachable local tiles remain connected and three adjacent approaches. See R8_ROUTE29.md and test_r8_route29.py.
- Route30 healer: e690b7f57. Object1 sprite99, existing doctor asset54; native script227 export10 only, append text375 records14/15, repeatable free heal_party. See R8_ROUTE30_HEALER.md and test_r8_route30_healer.py.
- Route30 trainers: ebc3db154. Six exact trainer records: Nora/Mina/Kai and Nora rematches 279/280/510 (Diggersby/Jumpluff Lv34/40/54). Preserve contact10 and native table; phone class/greeting profile and title/name sort permutations adjusted deterministically in patch_route30_phonebook.py; phone archive675 only name and dynamic party dialogue. Scene and live sprites match identities. test_r8_route30.py and generator --check pass. XP model shows unchanged Audino bouts to full cap for team sizes 3/4/6 (5/8/16).
- Merged source QA: all three focused suites, trainer generator check (33 variants/87 Pokémon), HM source test, Red Scale source test, new text charset validators, XP comparison, git diff --check all PASS. R7 test.nds SHA256 unchanged. No compile, encoding, assembly, ROM upload or playtest performed.
- Future build: run full regressions with these three focused suites' compiled modes, validate phonebook and contact in real Pokégear UI (fresh registration and old-contact save), trainer battle wins/rematches, staged story, Doctor HP/PP/status/full party and repeat use, Phanpy cry and navigation. Check older map caches by reentry. Await explicit build authorization.


## Lot 3 — Cherrygrove / feu vert build (Alex, 16:21 GST)
- Add a 3×2 native tall-grass patch with Smart Drawing P0.2, Cherrygrove header67 matrix0 land5, x546..548,z404..405, ground Y16.0. Contours only visual; exactly six permissions become 0x0002. PDSMS-MCP commit 72bde35d, terrain/tileset hashes in r8_cherrygrove.json; Makefile invokes pinned source-first patcher after armips, before ROM pack. No proprietary patch bytes committed. The separate PDSMS-MCP checkout must be available at ../../PDSMS-MCP (override PDSMS_MCP_PYTHON).
- Bank2 walk rate 25, Lv3–5, same morning/day/night: Krabby/Crabrawler/Shellos/Binacle 20% each, Wimpod/Sandygast 10% each. Radio slots match ordinary species so no SPECIES_NONE, unchanged fishing/surf/Rock Smash/swarm bytes. Append only Crabrawler/Crabominable/Wimpod/Golisopod/Sandygast/Palossand to RegionalDex (391→397), preserving earlier IDs.
- Preflight: Smart Drawing hook on isolated NARC copy twice produced exact approved member SHA and 675 untouched members; generator --check PASS; 6 Gen 7 entries new, species sprites and evolution/learnset data confirmed. R7 test.nds unchanged. Alex explicitly authorizes R8 build and actual QA; previous hold is lifted for this release.
