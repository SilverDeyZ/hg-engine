# First Flight revision: Engine lot

- Isolated branch: pkhg-re-revision, from First Flight release 4c7378709.
- Build: test.nds, CRC32 0FBCF786, SHA256 90c0e458ed60ef91053e6a6e4afb2d30072478fef410e5e1db05385f0f9ab8d4.
- First Flight release remains immutable: SHA256 af092eaea8a592f68c522b497adac8fa7ef140b9acb2c857c55368ff814846b6.
- No release/save overwrite or external distribution.
- ROM data diff: unnamed file IDs 129/131 (code), file 188 (a/0/3/4 evolution data), file 209 (a/0/5/5 trainer headers). All other files, metadata, filenames and parties unchanged.

## Shiny

SHINY_ODDS 128 and shared exclusive XOR predicate (<128) give precisely 128/65536 = 1/512. Previous inclusive comparison would give an off-by-one. Forced shiny helper already uses an exclusive upper bound and remains consistent. Shared no-shiny reroll predicate is preserved; no existing special shiny-lock trainer records were present in compiled data. The actual installed ARM9 hook passed all 65536 XOR inputs; forced helper passed 513 synthetic OT/PID cases (including boundary 127), retaining PID substructure bits. Not a natural encounter sample. No separate charm or reroll hook found in hg-engine source; vanilla breeding/Masuda/Charm effective odds remain unverified. Existing native-save Pokemon will be evaluated against the new base predicate.

## Trainer AI

Red ID260 uses mask 7: prioritize super-effective moves, evaluate attacks, expert attacks. The generator ORs 7 onto ordinary trainer headers, preserving all additional scripted/status/weather/partner flags. All 747 headers checked, 737 actual ordinary trainers baseline, 541 masks changed. Sentinel 0 and nine Audino training IDs 738-746 remain unchanged. No party data or other header bytes changed. Special battle-mode AI and script routines untouched.

Actual game: prior native Route30Joey save reloaded; Mikey ID47 battle header mask7, battle type1, compiled prior mask1. Treecko won, XP392->505 (Lv9), HP20/28, money596->692, learned Mega Drain. Prior native Cap22Fixed save reloaded; actual Audino Lv16 ID739 battle type2049, runtime header masks all zero. Grovyle at cap stayed XP7577/Lv22, EVs unchanged, money7292, party healed. Both sessions were controller-only, with read-only snapshots. See revision_engine_trace.json. We verify the runtime mask, not each AI decision.

## Eevee

Eight stone methods now cover all eight evolutions. Sun Stone80 Espeon, Moon Stone81 Umbreon, Shiny Stone107 Sylveon replace old friendship-day, friendship-night, fairy-move methods. Leaf85, Ice849, Thunder83, Water84, Fire82 unchanged. Eevee member133 sole changed evolution record. Actual compiled normal and battle-item evolution overlay routines tested via synthetic mon/service fixtures: all eight stones, four item contexts, old level-up high friendship/fairy-move and no-item conditions. This is not a full game UI evolution or proof of stone availability.

## Form dependency inspection only

Galarian Zigzagoon uses base species263 form1, MON_WITH_FORM(...,1)=2311, not the separate form data index. Encounter hooks split high form bits from low base bits and recalculate form-dependent data; Dark/Normal, follower mapping, learnset and Galarian Linoone evolution at 20 are present; Obstagoon at35. Existing early-route generator accepts only base species from National dex generation 1-6 and lacks structured form syntax. A future ecology lot must extend the generator and registry to support the encoded form and Obstagoon without removing base entries. Dedenne (engine species752, National702) is a normal allowed Gen6 registry species, Electric/Fairy, catch180, base XP151, follower mapping, no evolution. Neither species encounter/dex availability was altered.

## Regression coverage

PASS: test_revision_engine.py; test_chapter1_trainers.py (27 trainers/73 Pokemon and events); test_training_data.py (9 tiers, scripts and zero-prize/EV); test_early_routes.py (324 slots and 359 regional dex); test_encounter_rates.py (500/500); test_starter_stone.py (13 paths); test_desmume_smoke.py (boot720, restore/replay); simulate_party_progression.py exact regressions; audit_early_ecology.py (131 combinations). Repeated actual controller entry tests above passed. Full chapter replay, large natural encounter sampling, full Eevee item UI and UI starter OCR not repeated.
