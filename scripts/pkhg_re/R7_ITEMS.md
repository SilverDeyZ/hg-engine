# R7 Route45/46 exploration rewards and elevated Axew

Based on R6 source e1d512298e425213e431872b1e7c795280f2dc4a and release
SHA256 a16e55dbd87ff94f0e611fa8ada4ae708673049a151c6b902bbd6694efa81c75.

## Object placements

| Map | Object ID | Coordinates | Reward | BDHC physical height |
|---|---:|---|---|---:|
| Route45 (47) | 15 | 659,339 | Great Ball | +48 |
| Route46 (48) | 7 | 613,354 | Hard Stone | +16 |
| Route46 (48) | 8 | 629,359 | Sitrus Berry | +16 |
| Route46 (48) | 9 | 638,340 | Axew Lv27 | +112 |

The depicted bridge is Route45, spanning x651–656 z338–340; its east
approach x657–659 is level +48. The Great Ball is right of the bridge,
not on its deck. The two lower Route46 branches have stair tiles at west
x613–615 z352 and east x626–628 z357. The two item balls are two rows south
of those stairs on flat +16 landings, off the central corridor; they do not
occupy a stair, ledge, warp, trainer, or its original position. The original
Route46 Hiker Bailey, Camper Ted and Picnicker Erin objects, IDs 0/1/2,
and normal trainer scripts/sight ranges stay unchanged. There are no extra
trainer-beaten gates.

Collection uses the existing native standard item-ball logic. Great Ball
and Sitrus use stock wrappers 7030/7019. Hard Stone sets the standard
item/quantity vars 0x8008=238 and 0x8009=1 before calling std_itemball_variadic
7255, which checks bag capacity then hides LAST_TALKED and grants the item;
full bag takes the untouched stock refusal branch. All pickups have unique
ordinary persistent object flags (1031–33). These come from the unused
hidden-item flag range; they were absent from every compiled R6 object flag
and direct set/clear/check script opcode, and from existing named source
uses except their unused aliases.

## Axew

The existing native east-west Rock Climb corridor is map48/model113
x632–636,z343. Its walking endpoints are x631,z343 and x637,z343.
Reading the real BDHC geometry resolves the misleading permission high byte:
west plateau plane is +32; ascending ramp tile centers are +40,+56,+72,
+88,+104; eastern plateau is +112. The end shelf is therefore **80 world
units higher**, not merely north on the map. Plane equation and 16-unit tile
centers follow the BDHC format reference:
https://github.com/sandow977/Tarnished-Platinum/blob/main/docs/maps/file_format_specifications.md
and are verified against actual serialized HGSS model headers and plates.
The East shelf dry component is x637–641,z340–343, enclosed on every side
apart from the existing five Climb tiles. x638,z340 leaves space to turn,
approach from x638,z341, and return to the cliff. No terrain/height change
or artificial flag gate. R4 badge rules require Whitney for Rock Climb.

Static tag1114 references the same existing gfx NARC a/0/8/1 index957 as
Axew follower tag3160; small callback, normal static NPC, event Y=0 by the
stock convention (one actual BDHC plate at the object tile). Script export4
plays the species cry and starts native wild battle Lv27 with flee allowed.
Stock GetStaticEncounterOutcome copies the exact native battle win flag:
1=player wins/KO, 4=caught are consumed, setting the unique object flag
1034 and hiding object9 once; 2=loss, 3=draw use normal whiteout without
consuming; 5=player fled, 6=foe fled and 0 leave the object available.
No global engaging flag or NPC/trainer quest. The R6 Pokédex prefix plus
new static species registry is handled separately by the project lead.

## Validation

Individual event44/45 assembly via jsonproc+GNU ARM as/ld, script259
assembly from source, and C overworld table builds passed. The original
event arrays compare byte-exact except appended 1+3 objects. The three
original script exports compare byte-exact except trailing align padding
and necessary header-offset growth; no changes to level scripts.
`test_r7_items.py --baseline <R6.nds> --generated-dir build/r7items`
passes all seven native battle outcomes + already-consumed, the precise
stock bag-full branch, exact appended rows, graphic resource binding, all
four item/static tile heights, and isolated east shelf flood-fill.

On final integrated ROM:
```
python scripts/pkhg_re/test_r7_items.py --baseline <R6.nds> --compiled <R7.nds>
```
Also run R5 opening regression (expected adjacent Axew tag only), general
fresh boot and R6 enc/dex/terrain cumulative tests. Live QA plan: prebadge
natural save, navigate cave/Scout/Hiker landings and bridge, collect three
items only once and preserve native saves; verify Climb gate and high-shelf
rendering using a legitimate Whitney-badge save if available. Test Axew
flee/retry and successful battle/capture, one-time flag/reload. No
fabricated save, teleport or RAM write counts as live validation.
