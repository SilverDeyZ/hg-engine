# R8 Guide Gent input pacing

Source-only change from R7. The user observed a redundant press at the end
of several Guide Gent boxes. This is a text-printer/script interaction, not
an Old Rod or Map Card grant issue.

## Diagnosis and correction

The local charmap.txt maps \n to E000 (new line, no button),
\r to 25BC (wait for input, clear the page) and \f to 25BD (wait for
input, scroll the page). Native render_text.c states 2/3 and
TextPrinter_ContinueInputNew() use a new A/B press; script
ScrCmd_WaitButton() likewise waits on new input in scrcmd_c.c.
A terminal \r followed by script wait_button therefore consumes two
presses and can leave the second press waiting on an empty box.

R7 compiled text archive 550 had exactly three such active Guide messages:
0 (greeting, three script call sites), 9 (legacy scene 1 greeting),
and 11 (Town Map acknowledgement). Strip the trailing \r from these alone.
Retain the internal page controls in 0/9, the player-name token in 11,
and all existing explicit script waits. Messages 10, 25–28 and the four
Guide-house messages in 554 already end normally; leave them unchanged.
No changes to movement, coordinate triggers, flags, inventory safeguards,
registration, fanfare or separate Old Rod and Map Card receipts.

The generator now accepts an explicit manifest permission to remove
a terminal pause only for these three messages. Original text hashes,
control-token checks and preservation of unchanged entries remain enforced.
No compilation or game execution was performed for this source-only step.

## After integration and permission to build

- Run generate_chapter1_dialogue.py --original rom.nds --compiled test.nds
  to compare compiled text to the exact new manifest.
- Run test_opening_revision.py test.nds --original rom.nds; existing
  binary timing checks verify the explicit script gates and the R8 check
  requires no terminal control in every active Guide message.
- In fresh game, wait for the first page of greeting to finish, press A
  once for the second page, wait for its text to finish, press A once.
  Confirm no empty box/new input is required before the Old Rod offer.
- Advance each finished Old Rod offer/receipt, Map Card receipt, Town Map
  acknowledgement and farewell with one deliberate new A press, allowing
  the fanfares to finish. Confirm the separate receipts remain visible and
  the Guide walks home; the player can move afterwards.
- Exercise the four entrance coordinates z397–400 and the legacy scene1
  path. Verify a migrated save recovering missing Old Rod inside the
  house still shows one receipt, and repeated visits never give duplicates.
