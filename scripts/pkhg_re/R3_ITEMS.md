# R3 exploration and Experience Share

Base: 66ce701badc9728dd64c1c80c837310d9eb9bb7c (First Flight R2).

## Design

Eight additional visible Poké Ball pickups, one each, in optional side
spaces. No extra cash, Rare Candies, held battle boosts or mandatory
detours. Existing items, signs, NPCs, warps and coordinate triggers are
untouched. Reusing the stock item-ball handler means the same pickup
fanfare, Bag-space check, hiding/persistent flag and retry behavior used
by vanilla items.

| Zone | Item | Coordinates | Object ID | Flag | Standard script |
| --- | --- | --- | --- | --- | --- |
| Route 29 | Poké Ball | 636,405 | 11 | 1046 | 7004 |
| Route 29 | Oran Berry | 594,391 | 12 | 1047 | 7015 |
| Cherrygrove City | Paralyze Heal | 543,405 | 6 | 1048 | 7007 |
| Route 30 | Pecha Berry | 554,360 | 15 | 1049 | 7016 |
| Route 30 | Repel | 548,317 | 16 | 1050 | 7029 |
| Route 31 | Great Ball | 523,274 | 9 | 1051 | 7030 |
| Route 31 | Escape Rope | 562,272 | 10 | 1052 | 7010 |
| Violet City | Super Potion | 466,275 | 13 | 1053 | 7041 |

All eight positions are legitimate walkable ground (permission 0x0400),
correct overworld map header and have an adjacent path from a normal route
anchor while avoiding other object origins. This static path check does
not simulate dynamic NPCs or one-way ledges. Real playtest required.

Repel is deliberately early, because R2 makes it reusable and this gives
the player control over wild encounters before Dark Cave. Great Ball and
Super Potion are one each, enough to reward exploration without dominating
the early economy. Existing vanilla item scripts are reused solely as
generic item-and-quantity selectors (not as shared pickup flags):
the standard member 141 selects item/qty then hides the last-talked object
and awards it only after a successful inventory-space check. New objects
have their own unique flags.

## Violet Pokémon Center

New stationary researcher: event member 153, object 10, sprite
SPRITE_GSASSISTANTM (338), coordinates 5,18 (near left of entrance), local
script ID7 / exported index6, script member860, text archive559 indices
27-29. Reads once-only flag1054, explains held Exp. Share, waits for the
player before giving item216, checks Bag space, awards and marks flag only
on success. Full Bag: return later; repeated talk explains purpose without
additional item. Old saves can claim it normally. This is the existing
held-item Exp. Share (HOLD_EFFECT_EXP_SHARE 51), not a global team toggle.
Existing engine XP algorithm allocates half to participants and half to
holders when one or more conscious party Pokémon hold Exp. Share; no XP
engine change in this lot. No change to the late-game vanilla source of
Exp. Share, because this scope ends at Violet City.

Flags1046-1055 were originally unknown placeholders. No event hide flag
or raw flag op30/31/32 references existed in all R2 event/script members.
R3 reserves 1046-1054 here, leaves 1055 spare.

## Verification

6 targeted event JSON members and script860 assembled using existing
jsonproc/ARM toolchain in isolated worktree; no full ROM build in this
lot. All untouched event rows and old center script bytes compare exactly
with base R2. New gift branch simulation covers fresh claim, full Bag,
repeat, migrated save and repeat with full Bag. Archive559 preserves all
27 original strings, appends three new, validates character map and
encode/decode round-trip.

Run:
```
python scripts/pkhg_re/test_r3_items.py --baseline FirstFlight-R2.nds --static-dir build/r3-items-static
python scripts/pkhg_re/test_r3_items.py --baseline FirstFlight-R2.nds --compiled test.nds
python scripts/pkhg_re/generate_chapter1_dialogue.py --original rom.nds --compiled test.nds
```

QA: collect visible drops with actual controller inputs, observe inventory
and independent native reload; ensure original NPC/route triggers remain.
Center researcher sprite and dialogue, award, repeated talk and holder
summary/XP sharing in a real non-training battle, save/reload. Verify
Nurse Joy and original Primo behavior not disturbed. Full Bag is
statically covered; in-game test only if feasible via ordinary play.

## Merge notes

Cherrygrove event64 is newly dumped from R2, its old six objects are
exactly unchanged. Source event64 may overlap with story's event edits:
merge intentional changes only. Item-manifest adds archive559 to
chapter1_dialogue.json, so merge that new key alongside other story
archives. Route29, Route31 and Violet JSON additions preserve R2 labels
and original rows. No Makefile, battle code, global standard script or
base ROM modifications.
