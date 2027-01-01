"""Isolate R4 Route30 level edits in the existing no-Exp-Share XP benchmark."""
import copy
import json
import simulate_chapter1_xp as model
from test_r4_route30 import LEVELS

new=copy.deepcopy(model.TRAINERS)
# This historical comparison refers to R3/R4, not the later R8 species.
for tid,species in {8:("BUNNELBY","RATTATA"),47:("LILLIPUP","STARLY"),
                    249:("SCATTERBUG","WURMPLE","WEEDLE")}.items():
    for mon,sp in zip(new[tid]["party"],species):
        mon["species"]=sp
old=copy.deepcopy(new)
for tid,levels in LEVELS.items():
    team=old[tid]["party"]
    assert tuple(m["level"] for m in team)==tuple(n+1 for n in levels)
    for mon,lvl in zip(team,levels):
        mon["level"]=lvl
print(json.dumps({"limitations":"No Exp Share, wild XP, evolution, damage or item/trade XP. Lowest-XP assignment; this isolates the Route30 level changes, not the entire R4 progression."}))
for size in (3,4,6):
    for num,den in ((1,1),(3,2)):
        model.TRAINERS=old
        before=model.simulate(size,num,den)
        model.TRAINERS=new
        after=model.simulate(size,num,den)
        print(json.dumps({"team_size":size,"multiplier":num/den,"R3":before,"R4":after}))
