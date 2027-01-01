# R5 Opening: Running Shoes sound and Route 30 staged battle

## Scope
- Mom's one-time native Running Shoes reward uses the same selection sound as
  the game's Options menu. In the local pokeheartgold decomp reference,
  `src/options_app.c`, `OptionsApp_HandleKeyInput` invokes
  `PlaySE(SEQ_SE_DP_SELECT)` when selecting another row or changing an option.
  That sequence is 1500 in hg-engine. The existing explanation and player
  button input precede the native shoe grant as before. The reward helper
  plays and waits for that short SE, then presents the receipt message.
  A migrated save with shoes already granted neither hears it nor receives
  shoes again. The Cherrygrove Old Rod and other item fanfares stay unchanged.
- Route 30's scripted pre-Mr. Pokémon blockage is NOT the regular Joey/Mikey
  trainer fight. Event member31 objects6/7 are two static Pokémon with
  FLAG_HIDE_ROUTE_30_BATTLERS (406), facing each other at x552,z327 and x552,z326.
  Their graphics tags 996 (Rattata) and 995 (Pidgey) are now independent
  static tags 1112 (Bunnelby) and 1113 (Lillipup). Existing dynamic follower
  resources (gfx 1006 and 853) are reused, with the same small-size callback
  parameters as all former scene sprites. All event fields, actor IDs,
  flag, facing, movement types and scripts remain exactly unchanged.
- Route30 message bank375 index0 is the only text edit: "Go, BUNNELBY!
Tackle!".
  This is the original Joey staged actor's line with just its species changed.
  The actual trainer teams, Pokégear/phone rematches, hide/reveal scripts,
  and progression are not modified.

## Targeted validation
Individually assembled script845 and event31, msgenc text375 and compiled
`src/field/overworld_table.c` (not a whole-ROM build). test_r5_opening.py
validates exact R4.1 event bytes except the two tags, one decrypted text index
only, the once-only Mom helper execution with a play/wait sound 1500, and
both compiled static tags use the same resource as their dynamic followers.
The R4 trainer and R3 item historic tests now permit these exact additional
two sprite bytes and still reject all other unintended changes.

On the frozen integrated candidate, run
```
python scripts/pkhg_re/test_r5_opening.py --baseline <R4.1.nds> --compiled <R5.nds>
```
plus standard cumulative regression suites and the fresh boot gate.

Live QA: fresh save, Mom receipt and continuation after the new sound (audio
headless limitations explicitly reported); starter and Cherrygrove, Route30
before Mr. Pokémon with controller-only path to staged Joey at x552,z329,
both new species visibly facing each other and shout Bunnelby; confirm no
passage until required event. After Mr. Pokémon/Oak/Silver, return to verify
staged Pokémon disappear, Joey/Mikey remain active, trainer teams/Pokégear
intact. Native save/reload if convenient; never edit existing saves.
