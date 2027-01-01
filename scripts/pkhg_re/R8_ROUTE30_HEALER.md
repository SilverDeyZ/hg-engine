# R8 Route 30 healer (source only)

Base source f1e045185ec0acfc60566ca0f6b247289193025c.
User explicitly held builds: no assembly, encoding, ROM build or live test
was performed. Existing local frozen R7 ROM was inspected read-only.

- Actual map34, event member31, field script member227, text archive375.
- Existing ordinary girl object1 at (548,306), sprite320, non-trainer,
  script 11/export10, becomes native SPRITE_DOCTOR=99. No change to
  object ID, position, height, movement, script reference, flag or collision.
- Doctor tag99 maps to existing gfx54 (0054.png, 0054-doctor.pal, metadata);
  frozen R7 overlay131 contains the tag99/gfx54 row exactly once and
  overworld archive a/0/8/1 member54 is 6,760 bytes. Same vanilla sprite
  is already used at New Bark Town event57 object5 and event58 object0.
- Every normal A-button interaction prints a short offer, waits, closes the
  message, plays the existing short recovery SE, executes native heal_party
  opcode282, announces success, then releases control. Full party HP, PP
  and status (including fainted party members) are native heal semantics.
  No fee, inventory, flags, story counters, or once-only condition.
- Text archive375 appends entries14 and15 only. Original 14 messages are
  preserved, including the R5 Bunnelby scene text and R4 trainer advice.
- Script227 is decoded from the user-authorized frozen R7 using the local
  decoder without make. The original decoder's object8 alias is translated
  to the existing tracked label obj_R30_gsboy2_3; otherwise the source
  prefix is unchanged. Actual old script export10 begins at byte744 of
  member764 bytes; earlier ten exports and pointer table must remain
  byte-for-byte unchanged after a future build.

## Integration

Concurrent Route30 trainer desk modifies graphics fields for objects3,4,5,8
only. Preserve the Doctor graphics change on object1 when merging; keep
all other actor fields, current coordinate/warp/script data and message
375 indices0-13. Doctor branch only appends14/15 to the existing manifest.
No other script227 change is expected. Trainer desk owns the historic
test_r4_route30 strict aggregate; this lot updates test_r5_opening to check
all seven exact cumulative graphics tags (old R4.1 vs R8), first 744
script bytes unchanged and exact new export, text0+append14/15 only,
and unchanged header472. The new test_r8_route30_healer independently
checks source and later compiled candidate against frozen R7.

## Verification

Source-only python3 scripts/pkhg_re/test_r8_route30_healer.py PASS.
Read-only validate_text_archive.py archive375 PASS. Confirmed frozen R4.1
and R7 script227 and header472 are identical; R7 message375 differs
from R4.1 only at existing R5 message0. Confirmed Doctor resource in R7,
and source prefix exact after id8 label normalization. No new ROM.

After build authorization, run test_r8_route30_healer.py --baseline
../release/FirstFlight-R7/pkHG-Re-FirstFlight-R7.nds --compiled test.nds,
historical test_r5_opening and test_r4_route30, and regular full suite.
Use real native fresh/post-starter save: encounter a wild Pokemon,
suffer HP loss, PP use and ideally status/faint; interact with Doctor
at x548,z306, verify free full-party heal and normal control/follower.
Repeat on healthy team and after damage, prove no charge/flag/story
changes, preserve nearby trainer and phone progression, native save
and reload. No RAM injection on release candidate.
