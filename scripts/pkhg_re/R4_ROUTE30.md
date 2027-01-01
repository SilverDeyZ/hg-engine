# First Flight R4 — Route 30 Trainer diversity

Alex confirmed Route 30, the first route with ordinary Trainers. Route 29
contains no battle Trainers, only the Lyra/Ethan tutorial and other NPCs.

| Trainer | ID | Class | Overworld sprite | First encounter party |
|---|---:|---|---|---|
| Joey | 8 | Youngster (unchanged) | GSBOY2 (317, unchanged) | Bunnelby Lv6, Rattata Lv7 |
| Mikey | 47 | School Kid (male, 60) | GSBOY1 (146) | Lillipup Lv6, Starly Lv7 |
| Don | 249 | Camper (4) | CAMPBOY_2 (345) | Scatterbug Lv6, Wurmple Lv6, Weedle Lv7 |

All seven levels increase by exactly one from R3. Species, move generation,
IVs, ability slots, trainer IDs, story flags and level cap (15) are unchanged.
Wade in Route 31 remains a Bug Catcher. The sprite mapping is corroborated
by the existing compiled game's other Youngsters, School Kids and Campers.
No duplicate route trainer identities were introduced.

Joey's Rattata identity, both Route30 actors (live ID4 and staged ID8),
phone-registration script, and rematch IDs279/280/510 are byte-identical
apart from the ordinary encounter's two approved level increments.
Mikey and Don have no other named trainer records/rematch variants.
Their introduction, defeat and after-battle messages now fit their classes.
The original numeric Script/Trainer constants retain their old symbolic names
to preserve compatibility with dumped scripts.

Prize money is calculated using the existing class multiplier; the School
Kid multiplier is 5 rather than Youngster's 4. No prize table edit.

## Isolated XP comparison

Run compare_r4_route30_xp.py for a reproducible R3 versus R4 benchmark
using simulate_chapter1_xp.py. This models only ordinary trainer experience
with no Exp Share, wild encounters, damage/PP or item/trade multipliers.
It intentionally isolates these seven levels from other R4 progression
changes. At the calibrated 1.5x downstream trainer multiplier:

| Team size | Sum XP before Falkner R3 → R4 | Level range | Audino bouts to cap |
|---|---:|---|---:|
| 3 | 6426 → 6529 | 12–13 | 5 → 5 |
| 4 | 6866 → 6947 | 11–12 | 8 → 8 |
| 6 | 7507 → 7642 | 10–11 | 16 → 16 |

The same model at 1x has modest XP growth with unchanged level ranges.
This is not a playtest or real XP distribution for the new Exp Share feature.
Historical progression-results.jsonl is kept unchanged because it records
earlier ROM-hash-specific simulations and test snapshots.

## Binary regressions

The actual trainerdatagen host tool compiled successfully and generated
747 header and party members plus message mapping/offsets and raw names/text.
Route30 event31 compiled independently through jsonproc, GNU ARM assembler,
linker and objcopy. test_r4_route30.py compares against the frozen R3 ROM
SHA256 ee885f701f4e688846b34302cc436f22ba0b1f66ae2800b0c0309f7eea4d7886.
The isolated generated fixture passed:

- 747 headers and parties exact with only the two class IDs and seven levels
  intentionally changed; all Red AI masks, exceptions and rematches unchanged.
- Complete event31 binary exact with only the two graphics IDs changed.
  All scripts, story/hidden flags, coordinates, items, warps, and NPCs unchanged.
- All 1726 encrypted trainer message entries compared as decrypted words
  (including embedded CR/LF), only six intended changes; all message map and
  offset rows, 747 names unchanged. Authored strings encoded with msgenc.
- Existing chapter trainer test validates class and sprite correspondence;
  R3 item event and R2 engine data regressions accept precisely these
  documented deltas, and their other original invariants remain exact.

Integrated QA:

    python scripts/pkhg_re/test_r4_route30.py --baseline <frozen-R3.nds> --compiled test.nds
    python scripts/pkhg_re/test_chapter1_trainers.py test.nds

Real playtest still required after R4 integration: reach Route30 after
catch tutorial, inspect both new overworld sprites and battle portraits,
read the class-specific messages and teams in all three battles, confirm
ordinary battle win/route progression and Joey's Pokégear contact. No RAM
writes, no cheats, no candidate ROM changes. Check R4 Exp Share independently.
