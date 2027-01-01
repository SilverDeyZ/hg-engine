"""R7 optional Route46 battle XP benchmark using existing scaled engine model."""
import argparse,json
from pathlib import Path
from simulate_party_progression import Engine,Member
ROOT=Path(__file__).resolve().parents[2]
PLAN=json.loads(Path(__file__).with_name("r7_route46.json").read_text())
TEAM=("TREECKO","SHINX","ARON","LILLIPUP","MAREEP","WOOPER")
CAP=22

def compare(rom):
    engine=Engine(ROOT,rom);out=[]
    for size in (3,4,6):
        for start in (13,15,17):
            rows={}
            for mode in ("before","after"):
                team=[Member(name,engine.threshold(name,start)) for name in TEAM[:size]]
                xp0=sum(p.xp for p in team);milestones=[]
                for t in PLAN["trainers"]:
                    prev=sum(p.xp for p in team)
                    for species,lvl in zip(t["species"],t[mode]):
                        participants=engine.participants(team,"balanced",CAP)
                        if participants:engine.award(team,participants,species,lvl,(3,2),CAP)
                    milestones.append({"trainer":t["name"],"xp":sum(p.xp for p in team)-prev,"levels":[engine.level(p) for p in team]})
                rows[mode]={"total_xp":sum(p.xp for p in team)-xp0,"end_levels":[engine.level(p) for p in team],"milestones":milestones}
            out.append({"party_size":size,"initial_level":start,**rows})
    return {"baseline_rom_sha256":engine.rom_sha256,"assumptions":"Actual R6 growth curves/base XP and Gen5-style scaled engine formula; 1.5x trainer multiplier, balanced one lowest-progress participant per KO, no Exp. Share/wild battles/catch XP, cap22, no claim about win probability. Encounter path from southern Route46 entry Bailey then Ted and Erin; outcomes can vary by direction.","results":out}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("rom",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args();result=json.dumps(compare(a.rom),indent=2)+"\n"
    if a.output:a.output.write_text(result)
    else:print(result,end="")

