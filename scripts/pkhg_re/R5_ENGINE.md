# R5 engine: egg hatching and Rock Smash fossils

## Egg hatching

Native ARM9 patch (not a new overlay/hook):
- 0206CCF8 / 0206CD12: cycle length 255 -> 32 steps.
- 0206CD06: special-calendar length 230 -> 29 steps.
- 0206CDBC: skip if counter+1 < length, instead of != length.
  A native R4.1 save with an old cycle counter (0..255) reaches a real cycle
  on the next step if past the new threshold. No wrap/delay.

Ordinary cycles are 7.97x faster; calendar-special cycles 7.93x faster.
Daycare egg-production check remains at 255 steps, the species' original
cycle count and normal Flame Body/Magma Armor 2-cycle subtraction remain,
as do checksum-failed egg exclusion, underflow avoidance, one native hatch
trigger, animation, nickname and stats. Togepi's original 10 cycles remain:
up to 352 steps including the native readiness-confirmation cycle versus
2805 in ordinary vanilla, or up to 192 with a Flame Body/Magma Armor lead
or party member. Existing counter phase can shorten the first cycle.
Only native hatch cadence changes, not friendship or other step systems.

Source verified against pret/pokeheartgold get_egg.c at commit
8b64f1e27998b3fd16611f1b8a2c31e0fc5796fa and the actual clean R4.1 ARM9.

## Fossil ecology

Reference source: Drayano Aurora Crystal
https://github.com/Drayano60/hg-engine/blob/main/src/field/rock_smash_item.c
Existing hg-engine tables already match that reference. Preserve the three
original 8-slot quality tables, probabilities (25/20/10/10/10/10/10/5),
map archive a/2/5/3 and standard rock encounters. Ruins map113 uses loot
30%, quality fossil slots 2 and 6. Cliff Cave map342 uses loot 25%,
quality fossil slots 5 and 6. All other maps, original non-fossil item
outcomes, and unrelated loot or encounters remain unchanged.

Existing native item task first checks for a wild battle. If none, the
original one 0..99 loot roll is drawn. R5 reserves 19 additional points
of the previously no-loot interval at Ruins of Alph and 24 at Cliff Cave;
this is a fossil-only outcome, naturally clipped at the roll's upper bound.
No additional RNG draw on an unchanged no-loot or non-fossil path.
The original fossil slots and rescue outcome select from equal-weight pools.
The Ruins 7-way random selection uses rejection of low-3-bit value 7;
Cliff's 8-way low-3-bit selection is naturally uniform. Both native
quality shifts for Serene Grace/Super Luck are preserved (existing task +1,
then existing engine Determine +1, clamped). Suction Cups, Magnet Pull,
Keen Eye and follower that knows Rock Smash keep their existing +5 loot
odds; fixed rescue intervals ensure these do not reduce fossil probability.

| Area | Fossils (equal conditional chance) |
| --- | --- |
| Ruins of Alph | Helix Fossil (Omanyte), Dome Fossil (Kabuto), Old Amber (Aerodactyl), Root Fossil (Lileep), Claw Fossil (Anorith), Skull Fossil (Cranidos), Armor Fossil (Shieldon) |
| Cliff Cave | Cover Fossil (Tirtouga), Plume Fossil (Archen), Jaw Fossil (Tyrunt), Sail Fossil (Amaura), Fossilized Bird, Fossilized Fish, Fossilized Drake, Fossilized Dino |

All fifteen items and corresponding fifteen species (eleven classic, four
Galar hybrids) exist in the current engine. Galar pieces are not individual
Pokemon; the restoration desks support all four valid combinations:
Bird+Drake Dracozolt, Bird+Dino Arctozolt, Fish+Drake Dracovish, Fish+Dino
Arctovish. Coordination with restoration lot complete.

| Area | Encounter | No-battle nonfossil | No-battle fossil (original + rescue) | No-battle empty | Physical fossil | Specific item mean smashes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ruins | 20% | 24% | 6+19=25% | 51% | 20% | 35.0 |
| Cliff | 30% | 20% | 5+24=29% | 51% | 20.3% | 39.4 |

Neutral lead, ordinary base encounter rates; rounded ideal rolls. Native
modulo-100 mapping (16-bit RNG) retains the original slight modulo bias.
No-battle physical non-fossil chances remain 19.2% Ruins / 14% Cliff
and battle chances remain 20% / 30%, precisely as before. Actual encounter
abilities/Repel may alter encounter acceptance as before; no encounter
code or rows have changed. With +5 item-odds bonus and no quality bonus,
conditional fossil chances become 26% Ruins / 30% Cliff, or 20.8%/21%
assuming unchanged encounter rate. With both +5 bonuses: 27%/31%
conditional. Existing double quality shifts yield 35% native fossil share
rather than 20% at Ruins; Cliff native fossil share stays 20%. This is
the same R4.1 ability behavior on the original fossil slots.

At neutral base the average specific Galar pair takes ~59 physical smashes
(collect both); all four combinations require two of each fragment, expected
~140 smashes by exact coupon-collector calculation. All seven Ruins
classic fossils expected ~91 smashes. These are averages, not guarantees;
the result is substantially less grind than the original ~117/160 per
specific item if pools were expanded without changing the empty outcomes.

## Verification and release gate

Isolated worktree compilation, no principal build products modified:
- Actual armips four-halfword patch verified against unchanged original
  egg routine bytes; 2304 actual HandleDaycareStep fixtures across every
  0..255 counter, calendar and ability cases, six mixed party members,
  ready multi-egg sequence without underflow or duplicate trigger.
- Actual ARM C object linked with native reward trampoline: 22,800 drop
  paths for all original loot maps, custom/default/zero cases, odds/quality
  abilities and follower states; exact original table and drop data,
  original one RNG draw on all nonzero-odds rolls, uniform seven/eight
  pool outcomes including rejection. 120 actual native state-2 reward
  task paths explicitly prove rescue IDs reach the original continuation
  with the correct item, original double ability quality shifts, and
  no non-fossil alteration.
- Route113/342 encounter archive rows unchanged bit-for-bit, rates 20/30.
  No real gameplay claimed by fixtures; before release execute tests on
  fully integrated ROM (not only isolated linked fixture).

  python scripts/pkhg_re/test_r5_engine.py test.nds --baseline <R4.1.nds>

- Real QA plan: obtain original Togepi gift after Falkner (native save),
  count actual overworld tile steps/contact and check egg countdown by
  read-only party telemetry, confirm ordinary hatch animation, resulting
  species, ability/moves and native save reload. On a valid Zephyr-only
  native fixture at Ruins of Alph, use A Rock Smash without learned HM,
  repeat through normal re-entry/map reset to observe new fossil drops;
  log battles and ordinary drops, verify actual fossil item in Bag. If
  available test Cliff Cave fixture and restoration of a new fossil and
  actual Galar pair. Test-only fixture saves must be prepared via a
  separate explicit baseline fixture ROM, exported by ordinary save UI,
  reloaded on untouched candidate; no live memory writes or cross-ROM
  savestates. The normal fresh-game both-gender gate is also mandatory.
