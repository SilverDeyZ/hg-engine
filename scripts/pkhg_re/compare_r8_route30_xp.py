"""Compare only the R7/R8 Route30 species substitution with the early XP model."""
import copy
import json
import simulate_chapter1_xp as model
new=copy.deepcopy(model.TRAINERS)
old=copy.deepcopy(new)
for tid,species in {8:("BUNNELBY","RATTATA"),47:("LILLIPUP","STARLY"),
                    249:("SCATTERBUG","WURMPLE","WEEDLE")}.items():
    for mon,sp in zip(old[tid]["party"],species):
        mon["species"]=sp
for n in (3,4,6):
    model.TRAINERS=old
    a=model.simulate(n,3,2)
    model.TRAINERS=new
    b=model.simulate(n,3,2)
    print(json.dumps({"team_size":n,"R7":a,"R8":b}))
