# R8 HM distribution (source-only, pending build and real QA)

Base: verified First Flight R7 source c9f5d559a04e14fd34696b240790c35b32cc965f,
ROM CRC 3C537D9A / SHA256 7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1.
The request explicitly prohibits a build at this stage. No assembler, linker,
message encoder, ROM compilation or release operation was run. Source scripts
were decoded from the authorized local R7 ROM using the existing decoder
with its make-dependent import setup bypassed; only selected field scripts,
label includes and source text archives are versioned. The five affected
text banks were verified byte-identical between R7 and the original local ROM
before using original-hash manifest entries.

## Native script locations and design

| Actual location | Map | Script member | Text bank | Event member (unchanged) | Revision |
| --- | ---: | ---: | ---: | ---: | --- |
| Route 42, Mount Mortar entrance | 44 | 252 | 399 | 41 | Hiker, export 0: HM08 Rock Climb (item 427), instead of HM04 Strength (423) |
| Pallet Town, Oak's Lab | 505 | 740 | 451 | 457 | Oak after all Kanto Badges: no HM08 gift; Mount Silver unlock still happens |
| Team Rocket HQ B3F | 248 | 90 | 113 | 234 | Lance, after Electrode sequence: HM04 Strength (423), instead of HM05 Whirlpool (424) |
| Route 39, first Baoba encounter | 43 | 249 | 396 | 40 | Forced native phone-registration dialogue then HM05 Whirlpool (424) |
| Safari Zone gate building, later Baoba | 173 | 119 | 135 | 167 | Recovery only for registered players missing the HM, same existing indoor actor (export 10) |

The original Baoba scene really is on Route 39, not Route 38: the R7 event
member 40 places the gentleman object 8 at x275,z172 with a coordinate
trigger at x278,z171-173; Route 38 (map42, member39) contains only trainers,
Apricorns and items. This revision does not relocate him or add actors.

Route42 scene retains all movement, cutscene, hide flag and VAR4091=1.
Lance retains the native Rocket radio signal progression, Gyarados flag,
Rocket gate flags, trap variables and departure. Both check item ownership
and bag space before granting; a full/invalid bag never blocks story.
The native machine pocket is a dedicated store; no plausible ordinary
playthrough should fill it at these early milestones. Already-consumed R7
scenes are deliberately not replayed: the old Hiker/Lance disappeared.
An old save that already received the old Strength/Whirlpool keeps them.
An old save that has passed Route42 but never obtained Rock Climb will
retain field Rock Climb under its badge but cannot receive that item from
the vanished Hiker; this is a known migration limitation, not a softlock.
Fresh game is the reference for reordered item distribution. An exceptional
full machine pocket when receiving from Lance or Hiker similarly does not
replay their one-time scene.

Oak keeps native FLAG_GOT_HM08 (389) as the legacy scene-completion marker,
even though it no longer means the item was awarded. FLAG_UNLOCKED_MT_SILVER
(299), VAR4110=2, congratulations, Dex evaluation, Jade Orb and other
postgame branches are unchanged. Dialogue no longer promises a gift or
refers to that HM. This does not alter badge gating.

Baoba's native refusal loop remains intact; after acceptance the actual
phone-book result is checked. If registration fails unexpectedly, the
scene remains incomplete and the same actor is reset to his original
location for retry. The HM grant happens only with phone contact24
registered. FLAG_PKHG_RE_R8_WHIRLPOOL_GIFT=1036 is set only after
ownership is verified; preexisting HM05 counts as already received.
Native R7 all-zone-event object flag scan and all-script opcode30/31/32
set/clear/check scans found no references to flag1036. If the bag is full,
the reward flag remains unset and the real later indoor Baoba interaction
checks registration, ownership and capacity for another attempt; existing
Safari Zone owner tests remain intact.

## Validation and intended playtest once authorized

- Source-only: python3 scripts/pkhg_re/test_r8_hm_source.py; confirms exact
  native export counts, branch/reward order, no duplicate item gifts, Oak
  legacy progression, native refusal loop, and text manifest for 17 entries.
- Existing validate_text_archive.py run in read-only mode for each of the
  five text sources. No encode/roundtrip at present.
- After user authorizes build, compile normally, run original R7 suite and
  existing dialogue manifest generator --check / compiled checks. Verify
  compiled script members 90,119,249,252,740 and text banks 113,135,396,399,451
  with semantic decoder and original unchanged event bytes. Check all
  untouched scripts/archives, flags and R4 badge mappings.
- Ordinary controller QA on frozen candidate: Route42 bump from each
  allowed approach row (172-176), HM08 once, no HM04; native save/reload.
  Lance Electrode completion presents HM04 instead of HM05, Rocket
  story flags and exits remain correct. Oak 16-badge fixture unlocks
  Mt. Silver without HM08 and subsequent conversation remains normal.
  Baoba Route39 decline before yes, verify no HM05 before contact present,
  then registration/fanfare/gift; repeat/save/reload only one. Later
  Safari Gate Baoba existing conversation receives HM05 on a registered
  old native save lacking it, not if already carried. Capacity failure
  continues story and preserves retry at Safari Gate. No synthetic RAM
  mutation on release candidate; use separately labelled native script
  fixtures if the complete game is not yet naturally playable to those
  points. Fresh boot both genders and native save reload remain mandatory.
