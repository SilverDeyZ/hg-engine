"""Compare Route 32 R4.1 and R5 using compiled experience/growth tables.
The eight opponent teams keep their species; only levels change. This is a
successful-KO XP model, not a win-rate prediction (no wild XP, evolutions,
Exp. Share, matchup, EVs or damage simulation). Actual post-Falkner party
is from FirstFlightBadge1; three/six-member examples start at level 15.
"""
import argparse,copy,json,struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from simulate_party_progression import Engine,Member
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("rom",type=Path)
p.add_argument("--baseline",type=Path,required=True)
p.add_argument("--trainer-manifest",type=Path,default=Path("scripts/pkhg_re/chapter1_trainers.json"))
a=p.parse_args()
root=Path(__file__).resolve().parents[2]
engine=Engine(root,a.rom); engine.regressions()
ids=[49,27,60,18,57,26,56,383]
new={t["id"]:t for t in json.loads(a.trainer_manifest.read_text())["trainers"] if t["id"] in ids}
old=copy.deepcopy(new)
base=NintendoDSRom.fromFile(str(a.baseline)); parties=NARC(base.getFileByName("a/0/5/6")).files
for i in ids:
    for j,mon in enumerate(old[i]["party"]):
        mon["level"]=struct.unpack_from("<H",parties[i],j*8+2)[0]
        assert mon["level"]<=new[i]["party"][j]["level"]
examples={3:[Member(s,engine.threshold(s,15)) for s in ("GROVYLE","LUXIO","ARON")],
          4:[Member("GROVYLE",3998),Member("LUXIO",2035),Member("ARON",4004),Member("LILLIPUP",2035)],
          6:[Member(s,engine.threshold(s,15)) for s in ("GROVYLE","LUXIO","ARON","LILLIPUP","WOOPER","STARAVIA")]}
for size,initial in examples.items():
    for strategy in ("balanced","switch","starter-heavy"):
        outcomes={}
        for name,teams in (("R4.1",old),("R5",new)):
            party=copy.deepcopy(initial)
            milestones=[]
            for i in ids:
                for mon in teams[i]["party"]:
                    slots=engine.participants(party,strategy,22)
                    if slots: engine.award(party,slots,mon["species"],mon["level"],(3,2),22)
                milestones.append({"trainer":teams[i]["name"],"levels":[engine.level(m) for m in party]})
            outcomes[name]={"total_xp_gain":sum(m.xp for m in party)-sum(m.xp for m in initial),"levels":[engine.level(m) for m in party],"milestones":milestones}
        print(json.dumps({"size":size,"strategy":strategy,"initial_levels":[engine.level(m) for m in initial],**outcomes}))

