# First Flight R5 final QA — 2026-12-30

Frozen candidate CRC32 7DE7C0DA, SHA256
d83c7c150c0691b0bfec9bfd3b7a28539f6e7abcdbfc04192b352803f1df2a2e.
Runtime source 66dc5afc7, test-only dialogue line-ending fix 2f09bc40b.
Original ROM SHA1 verified. Clean code and fresh ARM9 extraction. ARM7
identical to R4.1, all 538 filesystem entries retained. Exactly four NARCs
changed: script 38/755/845, text 73/375/464, event 31/33/292, trainer party
18/26/27/49/56/57/60/383; two code files changed. All 21 compiled/source
suites plus both fresh boot and full fresh starter checks PASS.
The first generator check failed only because Git checkout CRLF; check now
normalizes line endings without changing dialogue content. One repeat of the
full suite on unrestricted Dragon CPU showed two intermittent Python ndspy
decompression exceptions (same ROM SHA, previous successful checks). Full
rerun with process affinity CPU24–31 passed 21/21, no global PC settings
changed, ROM hash unchanged. Evidence qa-r5-integration/regressions-affinity.

## Actual controller-only gameplay
- Both fresh profiles render bedroom and idle frames, move x6,z6→x4,z7
  without undefined ARM9 instructions. Fresh girl proceeds through Mom,
  New Bark, Dedenne, lab, Treecko Lv5 XP135, HP19/19, native 512KiB
  save/reload exact. New test_fresh_starter.py reproduced on R4.1 and R5.
  Separate real R4 Route30 save reload preserved money3864, Treecko and
  Lillipup, location x551,z298.
- Opening: before Pokédex, genuine new map entry shows Bunnelby and Lillipup,
  dialogue "Go, BUNNELBY! Tackle!", north still blocked. A native save
  within old Route30 may retain prior serialized map objects until leaving
  and re-entering the map; verified refreshed on Apricorn House roundtrip.
  After Pokédex both staged Pokémon absent, Mikey's dialogue and ordinary
  Joey preserved, player traverses former blockage x552,z329. Mom's
  script uses exact Options UI sound 1500; fresh sequence succeeds, audible
  playback not assessed in headless test.
- Natural pre-Egg Zephyr save: Route32 NPC correctly blocks until Egg
  progression. Natural Togepi gift acquired from Violet Mart on R4.1,
  reloaded on the same R5 candidate. Gate dialogue and passage normal.
  Albert actual Bunnelby Lv13 and Zubat Lv14, won using Grovyle and Luxio
  without fainting or battle items, +334 XP/+224 money. Old tree tile
  (462,320) entered normally without Cut; 512KiB native save
  6fe4f71cb11cd05289326c65569c4f7a14af84a6d40d1681e220df0f9c797c8c
  reloaded on map36 x462,z320. Other seven trainer teams tested in binary.
  XP model across teams3/4/6; real badge1 team of four balanced gains
  5212 vs 2764 old, levels18/17/17/17 vs18/16/16/16 (no held Exp.Share,
  wild XP, evolution, damage or win-rate model).
- Actual natural old Togepi egg with 10 cycles and step counter143:
  first decrement on first step, then every32 actual tiles, hatched on
  step321 (native confirmation cycle preserved). Togepi Lv1, HP11/11,
  moves preserved, nickname declined; native reload exact SHA
  c7ce5fad8f7992b5667d97e14992de52c8c885d3bc4c35f90088d54885c89d0d.
- Actual natural Zephyr-only save, Route36 and Ruins of Alph entrance,
  first actual Rock Smash without knowing move yielded Dome Fossil (new
  pool result); Bag x1 and native reload map113 x426,z265, Bag x1.
  Native save SHA 69bab08888c286082a19c6325239fb0a6ba298481759918fd5014d5bde3f9bf18.
  Cliff Cave distribution verified by integrated ARM native reward fixture,
  not a natural visit or real statistical sample.
- Five explicitly synthetic native fixtures prepared by separate R4.1
  fixture ROM scripts, normal save/export then loaded on untouched R5.
  Alph: Helix2→Omanyte15 + Helix1, Bird2+Drake1→Dracozolt15 +
  Bird1/Drake0. Pewter: Cover2→Tirtouga20 + Cover1/Fish1 unchanged;
  Fish1+Dino2→Arctovish20 + Fish0/Dino1. Old queued Omanyte claimed
  at Lv20 without consuming item, legacy nickname prompt preserved,
  subsequent interaction standard menu. Missing half, confirmation
  refusal, full party preserve inventory and party. Dracozolt and remaining
  fragments survive native reload. All 15 results and legacy branch
  variants additionally checked in actual compiled bytecode (191 paths).
  No claim of a natural full campaign to Pewter or Cliff.

All actual QA sessions isolated and closed. No user saves modified, no
fixture ROMs or saves published. Source patch contains changes from pinned
hg-engine upstream only; no ROM binary.

