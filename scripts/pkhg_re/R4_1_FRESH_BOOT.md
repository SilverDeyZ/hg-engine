# First Flight R4.1 fresh-boot fix

R4 (CRC 1F13D88D, source 29ca77aa5) crashed immediately after Oak's
introduction on a genuinely new save: black top and bottom screens,
map64 at x6,z6, inputs ineffective, DeSmuME logged
ARM9 Undefined instruction 0xE7FFDEFF PC=0x02000000. R3 with identical
controller sequence rendered 389 colors and responded to movement.
The prior R4 terrain tests loaded existing native saves or explicitly
synthetic native fixtures and missed this particular initialization path.

The new R4 StrengthFlagAction ARM9 hook at 0x020668C0 was linked into
the field overlay131, which is not guaranteed resident during the
first field transition. The function is used during ordinary field
input, including initial map entry. Its implementation now lives in
the permanent hg-engine expansion overlay129, loaded by Main
(armips/asm/syntheticoverlay.s, 0x02000CD0). The ABI, badge logic,
script behavior and native clear path remain unchanged. The exact
same new game inputs that crash R4 now render and respond in R4.1.
The native Strength executable fixture now intentionally maps only
resident overlay129, instead of preloading overlay131 and masking
the availability issue.

R4.1 candidate CRC 3316A14F, SHA256
7d53340c165051cee93e87c8e92c36911a8dbed69d048a0a27d96afed526533c.
Strength hook target 0x023D9C3D (Thumb), resident range
0x023D8000-0x023DE01F; gFieldSysPtr 0x023DDFA8.
No game data changed: all NARCs and ARM7 exact. Overlay129 +64 bytes,
overlay131 -64 bytes; outside those two, all executable differences
were verified as 243 absolute pointer and 210 Thumb BL relocations
(+/-0x40 plus the moved Strength hook target). Original R4 release
retained.

## Regression results

- 17 original suites pass (dialogue generator requires normalizing
  LF/CRLF checkout endings before exact check).
- Resident-only Strength native test: 768 gate cases PASS, plus 3584
  compiled script paths, 256 Waterfall native paths, popup skips.
- Actual unchanged Glacier-only synthetic native save (mask 0x40),
  no move70, Dark Cave map176 x27,z20: prompt, activation, boulder
  pushed from x28 to x29, player moves to x28,z20, follower and
  already-active dialog correct. Local QA strength-session proof.
- New fresh boot automated gate, both genders with native profile
  gender assertion and distinct empty HOME/XDG, no savestate: initial
  room rendered 389 colors, idle 1200 frames 389, real controller
  movement from x6,z6 to x4,z7 379 colors. Clean logs, no undefined
  instruction. Negative test against 1F13D88D fails with identical
  ARM9 undefined instruction and one-color screenshot.
- Existing R3/R4 native saves remain the supported migration method.
  Do not load savestates from another ROM hash.

## Required release gate from now on

Run the new fresh boot check in addition to existing binary regressions:

    python scripts/pkhg_re/test_fresh_boot.py test.nds --output <new-qa-dir>

Both gender paths must begin with empty save/config directories and
real controller input (no initial savestates, RAM writes or synthetic
fixtures). Do not ship if the new room does not render/respond, gender
does not match, or emulator logs an undefined instruction. Afterward
continue real fresh gameplay through Mom/Running Shoes, starter
selection, normal menu save and native reload. This longer playtest
is a separate mandatory release gate, not claimed by room smoke alone.
