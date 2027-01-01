# First Flight R3: opening story and readable rewards

This change is deliberately limited to story dialogue and event pacing. It
does not change the four guide coordinate triggers, actor movement tables,
Map Card registration, flags, or other progression triggers. The Dedenne
partner, Eevee gift, and starter Mega Stone remain the same rewards.

## Changes

- Eevee at home (script 845 entry 7): start the cry immediately before the
  npc_msg; wait for the cry and a player input before closing the box.
- Dedenne in New Bark Town (842 entry 5) and the friend's home (849 entry 1):
  same order. The Route 29 and Goldenrod encounter cues are only attention
  sounds, not speech boxes; leave their existing movement/audio synchronization.
- Cherrygrove Guide Gent (850): all four reward callers, including direct,
  unexpected-position fallback and old scene 1, wait before closing intro.
  Old Rod offer is held, then the grant checks both bag space and actual
  giveitem result. The local Key Item fanfare and obtained message remain
  on screen until a button, before Map Card receipt and separate Town Map
  acknowledgement. Farewell already waits before the walk home. The guide's
  house (855) uses the same receipt and failure guard for migrated saves.
  Using the existing standard give-item helper here would replace the initial
  obtained box with a pocket message after the fanfare without input.
- Mr. Pokémon (text 377): more conversational greetings, Egg handoff, healing
  and farewell; names Steven Stone as the Hoenn visitor whose stone glowed
  when held near the Egg. He left stones with Elm. Elm (543) reports the
  discovery in his mail, identifies Steven only after Mr. Pokémon's account,
  and names Steven as the donor of the starter's Mega Stone.
  The Egg and Pokédex scripts and grant timing are unchanged. Authored Elm
  lines contain no hyphen/dash punctuation.

## Isolated verification

The existing test_opening_revision.py extends the original-ROM byte delta
checks to the exact authored cry timing changes and tests both guide gift
paths for inventory reconciliation, full bag and simulated grant failure.
It also verifies all four call sites, button gates at the fanfare/Map Card,
the three visible cry boxes, the two standalone audio cues, and the authored
dialogue continuity. Existing Eevee, Running Shoes, Dedenne sprites, 25
Poké Balls and Route 32 fisher checks are retained.

Run after integration on the new compiled ROM:

    python scripts/pkhg_re/test_opening_revision.py test.nds --original rom.nds
    python scripts/pkhg_re/generate_chapter1_dialogue.py --original rom.nds --compiled test.nds

The generator should be run before the check to normalize generated files to
LF in an eol=crlf checkout.

## Real QA required

- Fresh game: verify Eevee/Dedenne speech start together with cry; box waits
  on input. Use an audio-capable emulator for actual audible timing (headless
  screenshots prove text box and pauses, not audio).
- Approach from each of the four Cherrygrove trigger tiles z397-400: wait
  without input at greeting, Old Rod offer, actual receipt, Map Card and
  Town Map acknowledgement; then verify guide walks home and player remains
  mobile. Test existing scene 1 and post-guide saves with no Old Rod, plus
  a repeated visit to his house. Confirm exactly one Old Rod and no false
  receipt on full bag/failure.
- Follow the Mr. Pokémon visit, Egg, Oak, Silver and Elm sequence, checking
  dialogue line layout, Steven reveal and the unchanged progression.
