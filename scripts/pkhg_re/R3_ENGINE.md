# First Flight R3: Engine

## Global FPS

Global uncapping enabled, battle-only override disabled, same ordinary battle FPS behavior as the global game loop. Incremental armips builds reuse base/arm9.bin; the old battle-only BL overwrote 4 bytes and its trampoline occupied SDK string. Therefore restore both original STR instructions (global replaces only second by NOP) and the exact original SDK bytes when battle-only disabled. On the actual candidate, original gate e0622563 -> e062c046, original SDK string restored. The battle-only branch retains prior hook. The initial test candidate with stale halfword was discarded.

Measured controller input on actual graphics, no emulator frame skip during measurement: light bedroom R2 2 tiles/32 frames, 12 changed top screen frames; R3 4 tiles/32 frames, 28 changed frames. Logic cadence doubles in light scenes (8 vs 16 frames/tile); busy Route30 R2 and R3 both moved 3 tiles/48 frames and 21 vs22 changed top screen images. This is variable-rate uncapping, not interpolation or constant-speed 60 FPS. No guarantee every scene is 60. Real fresh intro, bedroom, staircase warp, Mom dialogue and menu functional. Real Falkner battle started and two opponent KOs processed under Set. Story guide and further cinematic coverage deferred to integrated QA. Exact frame evidence in local qa-r3-engine.

## Apricorn

Standard common script ID2800 member150, text archive23; native animation handles availability and daily cooldown. Actual native RNG command380 calls gf_rand % bound, rejecting 3 from a four-way draw then adding1 gives exactly equal yields. Actual compiled handler exhaustive 65,536 synthetic RNG inputs yielded 16,384 occurrences each residue. Native give command625 reads variable quantity and performs atomic per-color capacity <=99; 126 executable fixtures all pass, no partial grants or overflow. Do not claim live full-box test; no box/empty/full tested exact assembled branches. Native animation precedes grant just as original (full box consumes day's tree animation as in vanilla); grant failure now correctly displays failure without success fanfare or stat increment. The actual UI quantity message is exact for 1/2/3 and records only accepted amount.

Actual Route30 tree x553,z355 from original Joey native checkpoint, real controller approach and interaction. "3 Grn Apricorns!" visible; inventory block38 index3 0->3. Repeated same day "There are no Apricorns..." and no second grant. Native save 524288 bytes SHA256 1ade0522bc73be6f91812b75cd75a3f8e24767e2936d488f3c46ec5c0a422bb8, restored at same position and three items. No prior save overwritten.

## Set

Actual vanilla Options initializer at 0202ACCC clears bit0x40; OR instead. Setter/getter unmodified, FORCE_SET disabled. Compiled constructor fixture, getter/setter both directions pass. Real fresh game Options SET selected (read-only options word0x41). Old Joey native save retains SHIFT (0x2). Shift UI choice allowed, old pre-Falkner save selected SET and confirmed (0x42); actual Hoothoot and Drifloon KOs immediately sent next opponent with Luxio remaining on field, no free-switch prompt. Battle not played through entire champion here.

Engine-only candidate CRC109F4207 SHA256 9dee98538516bc97b36d64df986b6496acd06d36f0997747d029e3ac3f68a25d. Source branch pkhg-re-r3. No ROM uploaded. R2 preserved.
