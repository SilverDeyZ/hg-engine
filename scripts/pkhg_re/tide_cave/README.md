# R10 Tide Cave metadata postbuild

The normal hg-engine source build must first pack the independently generated
R10 terrain (Violet edits plus Tide Cave); the resulting ROM is a **staging**
input, not a release. The Tide geometry source generator owns the LandData
payload and produces exact V3 exterior (land4) and decorated V2 interior
(land676). This script consumes, never alters, that archive. No ROM,
geometry payload, copyrighted asset, or user save belongs in this directory.

From the hg-engine checkout, after an authorized successful normal build:

```bash
BASE=/absolute/path/to/fresh-staging.nds
BASE_SHA=$(sha256sum "$BASE" | cut -d' ' -f1)
.venv/bin/python scripts/pkhg_re/tide_cave/integrate_tide_cave.py \
  --base "$BASE" --expected-base-sha "$BASE_SHA" \
  --out /absolute/path/to/new-r10-candidate.nds \
  --msgenc tools/msgenc --charmap charmap.txt
```

The root release coordinator pins the digest when freezing the input, then
passes it explicitly. Do not use Python -O. New output and JSON report must
not exist. Do not target the input. The command is a separate metadata
postbuild step, not a normal ROM build. It refuses drift in prerequisite
header rows, archive counts, known exact member digests, overlay sprite mapping,
flag use and map references. A future change to any prerequisite should be
audited rather than automatically accepted or bypassed.

Allocation: unused native header538, matrix288, area84, land676 (already
present), event491, ordinary script965, level script966 (type2 export2, frame export3),
message854, map section235 and persistent flag1039. Cherrygrove event64 gains
one native Rock Smash rock (object8 x539,z393, script10001, temporary flag16)
and one warp (index5 at x539,z391). Native terrain collision on both sides
prevents normal progression bypass. R9 native saves may retain stale exterior\nobject tables (missing the rock), so the native Tide level script independently\nchecks the Zephyr Badge on map transition; if missing, first input frame runs\na safe coordinate warp south of the gate (539,394), faces south, releases\ncontrols. This use of temporary var0x4004 and type1 pre-input callback follows\nthe tested Clair migration pattern. All 256 badge masks and three stale states\nverified in actual compiled-bytecode VM; no prompt/input dependency. Interior exit x15,z28 goes back to Cherrygrove warp5; native
Squirtle sprite2507 at x17,z11 is level10, no random encounters. Native
Axew-template battle semantics are pinned and VM checked: KO/catch consume,
loss/draw white-out without consuming, flee/other outcomes retain. Existing
RegionalDex already includes Squirtle #340. Source recipe/objects and script
assembly are provided alongside the Python binary encoder.

The exact new header is dynamically found by three old header-row signatures.
SDK module parameters are located by verified magic, and compressed static end
is adjusted and decompression checked. Only the metadata header row and
compression pointer may differ in decompressed ARM9. All NitroFS file payloads
must remain identical except four archives, whose allowed member changes are:
matrix append288; event64 plus append491; script append965 and header966; map label279 plus
append message854. The entire terrain archive, other source changes including
the Violet chunks, ARM7, ARM9 postdata and both overlay tables must be identical.
All 235 original map section message entries remain exactly the same after
decoding. Device capacity and 256MiB FF padding are retained.

Before adding the guard, private isolated replay on an R9 geometry-only staging ROM passed; all 538
NitroFS payloads, compressed ARM9, ARM7, ARM9 postdata and both overlay tables
matched the independently playtested V3 prototype exactly. Output CRC3831F935,
SHA256 0d65318737e2749d6ccf58b3ebc073ac9f544085fa2ea52636cfd3ae5ef095a1.
This is not the combined R10 candidate. Root must run the same command on
the actual combined frozen build and complete release QA, including fresh
boot, Violet terrain and actual Tide Cave approach, badge gate, battle,
native save/reload, and exit.
