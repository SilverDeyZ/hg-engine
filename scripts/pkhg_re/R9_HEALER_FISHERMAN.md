# R9 Aroma Lady + Route 32 Fisherman

Base: R8 c3c04b08e3a3f8baeac8cc238c8020f20c334b04.
Source-only isolated lot; no independent build, assembly, encoding or ROM mutation.

## R9-001/002 Route30 healer

Map34, event member31 object1 (548,306), script227 export10, text375.
Change only the actor's sprite99 (Doctor) to **SPRITE_WOMAN1=12**.
This is the exact existing native Aroma Lady class mapping, not a guess:
the local pret/pokeheartgold reference src/unk_0204B538.c:113 maps
TRAINERCLASS_AROMA_LADY to SPRITE_WOMAN1. Existing hg-engine tag12 maps to
gfx12, its human overworld 0012.png/pal/metadata exists, and the frozen
R8 overlay131 contains that exact mapping once with a 6,760-byte
a/0/8/1 member12. No texture creation or replacement necessary.
The position, movement, actor script, visibility and native free
heal_party sequence remain intact.

Text375 existing appended messages14/15 now use natural Aroma Lady
dialogue with no terminal CR/pause. The R8 bug was terminal control
0x25BC directly before the message terminator, plus the script's existing
wait_button. Only the text controls are changed; the script still has
one explicit wait_button after each box. No Guide Gent script/wait edits.
Historical strict tests updated to the exact new sprite; the heal
bytecode must be identical to R8.

## R9-007B Qwilfish quest

Route32 Pokémon Center, map169, event163, script233 export1, text381.
Existing Fisherman object4 sprite347, x4,z15, script2 unchanged.
Parties are inspected with native opcode632 count_party_mons_of_species
(destination variable, species211), verified from local
pret/pokeheartgold src/scrcmd_party.c; Eggs are ignored, a hatched
Qwilfish counts even if fainted. No PC search or Pokémon removal.
Route32 Old Rod already offers Qwilfish Lv10-12 at 10% slot odds.
When the player shows one, grant exactly one Mystic Water (item243).
Capacity opcode127 and grant opcode125 are both checked. The latter
really returns Bag_AddItem's result (local decomp scrcmd_items.c).
Flag1038 FLAG_PKHG_RE_R9_QWILFISH_MYSTIC_WATER is written only after
successful grant and before the local receipt/fanfare. A full bag or
failed grant shows retry instructions and leaves the flag unset.
Already-owned Mystic Water does not disqualify the player from this
one-time NPC gift. Subsequent interaction only thanks the player.
The originally unused flag1038 had no references beyond its alias in
R8 tracked source, no zone hidden flags, and no native literal
set/clear/check flag commands in the full frozen R8 script archive.
Flag1037 is reserved for Cherrygrove's other quest.

Text bank381 belongs only to map169; prior R8/original bank bytes
identical. Replace the old Fisherman's active msg5 and append12-15
(success, receipt, repeat, bag full), leave all other messages intact.
No other event/object/scene/flag touched; nurse and existing Lure Ball
giver's exports remain exactly preserved apart from shifted addresses.

## Source checks and future compiled QA

- python3 scripts/pkhg_re/test_r9_healer_fisher.py: source graph interpreter
  checks 112 combinations (Egg vs hatched; fainted/multiple Qwilfish;
  no party; preexisting item; already awarded; capacity and failed
  actual grant) plus retry/repeat. Existing healer source test passes.
- Existing validate_text_archive.py passes on 375/381 source text.
- Read-only original script233 export slices verified: R8 member196
  bytes with offsets [18,30,49,177]. Compiled regression checks that
  export0 nurse, export2 Lure Ball, export3 advice and header478/event163
  remain byte-exact (except normal trailing zero alignment).
- After integrated build, run the new test with --baseline frozen R8
  and --compiled final test.nds; it executes the actual compiled
  Fisherman command graph against the branch cases and checks unchanged
  healer script, exact object graphic, terminal controls and prior text.
- Real QA: healer dialogue tap sequence with hurt/status/PP/fainted
  party and repeat with full HP; no unnecessary blank second pause,
  no charge or progression changes. Fisherman before Qwilfish, after
  ordinary Old Rod capture and in party, exact one Mystic Water,
  repeat, native save/reload, Qwilfish retained. Bag-full verified by
  isolated native fixture if practical. Respect saved user data.
