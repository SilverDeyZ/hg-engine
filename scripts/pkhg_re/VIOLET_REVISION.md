# First Flight revision: Violet City / FF-R11–FF-R16

Source checkpoint 4c7378709. This lot was prepared separately from the engine and
opening lots. The source modifications are intentionally narrow.

- Route 29 event member 30: remove trees IDs 4/5 (629,401 and 619,405).
  Route 31 event 32: remove trees IDs 1/3 (552,277 and 533,268).
  All four land permissions are 0x0400; preserve other event IDs/warps and
  the Route 29 coordinate trigger. **Merge note:** opening lot edits object
  ID7 (Marill → Dedenne) in event 30; preserve its sprite change.
- Dark Cave maps 123 and 176: map-header field weather bits1..7 (accessor
  ARM9 0203B3E4). Patch bytes 020F777C/020F7C74 0x16 → 0x18.
  The original field transition at 020530DC compares 11 and sets 12 at
  020530EA when Flash is active. Both preimages verified on stable ROM.
- Sprout Tower 3F event 151: add TM70 item ball object ID7, x11,z8, local script
  4 (script member 18). Hide flag1045 only after successful grant or already
  having TM070, to support an existing First Flight save. Sac full: retry.
  Old TM70 script grant has been removed from Elder Li.
- Elder Li script member18 local script3: preserve win/progression flags
  118/739/740 independently from stone reward flag1044. All eight stones
  use two short menu pages; choose, cancel/back, retry after full Bag or
  return after old victory. Reward flag only set when one stone awarded.
  Prior battle loss still white-outs without progress flags.
- Violet City trade member864 local script2, text562: trade record0
  in a/1/1/2 requires species263 base form0 and creates species263 form1 via
  dedicated hook branch. PID9711 (Hasty), OT Rudy, IVs and Persim Berry
  retained. The Galarian form is Dark/Normal, expected slot2 Gluttony for
  this PID, form-specific moves refreshed; check actual summary and save.
  Existing one-time flag113 retained, so a prior vanilla Onix trade will
  not grant another NPC trade. Regional dex base Zigzagoon/Linoone entries
  stay intact. See violet_trade_registry.json: Galarian Linoone evolution
  at20, Obstagoon at35 (beyond current chapter cap; regional dex extension
  for Obstagoon remains a design decision, not silently added).
- Earl: two event sprites (70 object2, 154 object0) change 332 → 341
  Gentleman to match class138 art. Class names archive730/731 index138
  previously encoded 0x25BC/0xE000 before terminator; remove both controls
  from names. Defeat line IDs738–746 wraps to two lines. Training data and
  school script remain unchanged.

## Static evidence

Assemble only script sources 00018/00864 and five zone-event JSON members
using the existing arm-none-eabi tools in an isolated worktree; run:
```
python scripts/pkhg_re/test_violet_revision.py --baseline FirstFlight.nds --static-dir build/violet-static
```
This checks exact changes to the five event members, all preserved warps and
coord events; 8 stone options in win/retry/full-bag branches (24 paths);
5 cancel/back paths, loss and already-claimed paths; three TM70 branches;
6 trade validation paths; deterministic/idempotent trade record patch with
the 12 unrelated records preserved.

The dialogue generator round-trip was verified for archives056/562 using
the original ROM preimage/hash and preserved controls. C syntax checked
with ARM GCC. No complete ROM compiled or emulator operated in this lot.
On integration, run the same regression with `--compiled test.nds`
instead of `--static-dir` and verify ARM9 bytes, class text controls and
compiled trade record. Full actual-game checks: Fresh playthrough of
routes29/31, Dark Cave both sides and exits/reload, collect TM70, win/lose
Li, cancel and return, claim only once (incl. old save), enter Gym and
battle Falkner, trade wrong species or form and then valid form, inspect
Galarian Zigzagoon typing, ability, moves, dex and native save reload,
Earl exterior/indoor and battle intro/defeat screenshots, Audino XP/EV/prize
and cap regressions.

## Merge notes

- Integrate opening sprite edit into 030_R29.json; keep IDs 4/5 omitted.
- Same generator plan chapter1_dialogue.json includes new changes to
  056 and 562; merge the opening revisions to all other archives.
- BUILD_DUMPED_EVENTDATA enabled in config; 5-digit scripts built regardless
  of BUILD_DUMPED_SCR_SEQ. The two agent worktrees may add the same toggle.
- move_narc now calls patch_violet_trade.py to patch extracted a/1/1/2 in
  place reproducibly. It is verified against an exact original record and
  accepts the revised record for repeated builds.
- Unrelated tracked texts came out CRLF in this worktree (core.autocrlf).
  For an end-to-end generator `--check`, regenerate in integrated WSL
  checkout as appropriate; original 543 file from this separate checkout
  failed only the bytes comparison, while both changed archives passed.
