"""Project-specific First Flight progression model fitted to observed playtest.

Uses source base XP yields and actual compiled ROM personal/XP curve tables.
Not a battle simulator. Each scenario describes opponents won against, optional
captures and XP participation. It estimates XP, not win probability, PP or time.
No ROM or save writes.

Run from repo: python scripts/pkhg_re/simulate_party_progression.py test.nds
Use --root to point at another checkout, --scenario for a custom JSON plan.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
from dataclasses import dataclass
from math import isqrt
from pathlib import Path

from ndspy.narc import NARC
from ndspy.rom import NintendoDSRom

GROWTH_NAMES = (
    "MEDIUM_FAST", "ERRATIC", "FLUCTUATING", "MEDIUM_SLOW", "FAST", "SLOW"
)
CAP = 15
TOWER = [51, 43, 52, 53, 55, 54, 290]
GYM = [29, 50]


@dataclass
class Member:
    species: str
    xp: int


class Engine:
    def __init__(self, root: Path, rom: Path):
        self.rom_sha256 = hashlib.sha256(rom.read_bytes()).hexdigest()
        r = NintendoDSRom.fromFile(str(rom))
        growth = NARC(r.getFileByName("a/0/0/3")).files
        self.curves = [struct.unpack("<101I", row) for row in growth[:6]]
        for row in self.curves:
            if any(a > b for a, b in zip(row, row[1:])):
                raise ValueError("Nonmonotonic XP table")
        personal = NARC(r.getFileByName("a/0/0/2")).files
        self.ids = {sp: int(idx) for sp, idx in re.findall(
            r"^#define SPECIES_(\w+)\s+(\d+)\s*$",
            (root / "include/constants/species.h").read_text(), re.M
        )}
        # 0x13 is growth group; validate against actual source species entries.
        src = (root / "data/Species.c").read_text()
        self.growth = {}
        for sp, idx in self.ids.items():
            if idx >= len(personal) or len(personal[idx]) != 44:
                continue
            rec = personal[idx]
            if rec[0x13] >= len(self.curves):
                continue
            self.growth[sp] = rec[0x13]
        for sp in ("TREECKO", "LILLIPUP", "SHINX", "MAREEP", "ARON", "NOSEPASS"):
            m = re.search(r"\[SPECIES_" + sp + r"\] = \{(.*?)(?=\n    \[SPECIES_|\Z)", src, re.S)
            actual = re.search(r"\.expRate = GROWTH_(\w+)", m.group(1)).group(1)
            if actual != GROWTH_NAMES[self.growth[sp]]:
                raise ValueError(f"Source/ROM XP growth mismatch: {sp}")
        self.yields = {sp: int(x) for sp, x in re.findall(
            r"\[SPECIES_(\w+)\s*\]\s*=\s*(\d+)",
            (root / "data/BaseExperienceTable.c").read_text()
        )}
        self.trainers = {x["id"]: x for x in json.loads(
            (root / "scripts/pkhg_re/chapter1_trainers.json").read_text()
        )["trainers"]}

    def threshold(self, species, level):
        return self.curves[self.growth[species]][level]

    def level(self, m):
        return max(i for i in range(1, 101) if self.threshold(m.species, i) <= m.xp)

    def base(self, enemy, enemy_level, player_level):
        l, lp = enemy_level, player_level
        top = (2*l+10)**2 * isqrt(2*l+10)
        bottom = (l+lp+10)**2 * isqrt(l+lp+10)
        return (self.yields[enemy] * l // 5) * top // bottom

    def award(self, party, ids, enemy, level, ratio=(3,2), cap=CAP):
        """Split before downstream multiplier, as hg-engine does.

        Assumes non-fainted participants, no Exp Share/trade/held item.
        Each receiver uses their own level at the time of the KO/capture.
        """
        if not ids or len(set(ids)) != len(ids):
            raise ValueError("Participant indices must be distinct")
        for i in ids:
            m = party[i]
            gain = max(1, self.base(enemy, level, self.level(m)) // len(ids))
            gain = gain * ratio[0] // ratio[1]
            m.xp = min(self.threshold(m.species, cap), m.xp + gain)

    def need(self, m, cap):
        return self.threshold(m.species, cap) - m.xp

    def order(self, party, cap):
        # Compare level, then fractional progress to next level, not raw XP
        # across growth curves. Prefer lower levels; exclude capped members.
        def key(i):
            m=party[i];l=self.level(m)
            if l>=cap: return (l,1.0)
            lo,hi=self.threshold(m.species,l),self.threshold(m.species,l+1)
            return (l,(m.xp-lo)/(hi-lo))
        return sorted((i for i,m in enumerate(party) if self.level(m)<cap),key=key)

    def participants(self, party, strategy, cap):
        order=self.order(party,cap)
        if not order: return []
        if strategy=="balanced": return [order[0]]
        if strategy=="switch":
            # Lowest member gains split XP with the healthiest theoretical
            # carry (highest level). Actual HP and matchup are not simulated.
            carry=max(range(len(party)),key=lambda i:self.level(party[i]))
            return [order[0],carry] if carry!=order[0] else [carry]
        if strategy=="starter-heavy":
            # Direct solo starter fights until cap, then distribute.
            return [0] if self.level(party[0])<cap else [order[0]]
        raise ValueError(f"Unknown strategy {strategy}")

    def snapshot(self, party, cap):
        return [{"species":m.species,"growth":GROWTH_NAMES[self.growth[m.species]],
                 "level":self.level(m),"xp":m.xp,"xp_to_cap":max(0,self.need(m,cap))}
                for m in party]

    def simulate(self, scenario):
        party=[Member(p["species"],p["xp"]) for p in scenario["initial_party"]]
        cap=scenario.get("cap",CAP)
        strategy=scenario.get("strategy","balanced")
        milestones=[]
        for event in scenario["events"]:
            if "trainer" in event:
                t=self.trainers[event["trainer"]]
                for enemy in t["party"]:
                    ids=self.participants(party,strategy,cap)
                    if ids:
                        self.award(party,ids,enemy["species"],enemy["level"],(3,2),cap)
                label=t["name"]
            elif "capture" in event:
                c=event["capture"]
                if c.get("award_xp",True):
                    ids=self.participants(party,strategy,cap)
                    if ids:
                        self.award(party,ids,c["species"],c["level"],(1,1),cap)
                party.append(Member(c["species"],self.threshold(c["species"],c["level"])))
                label=f"capture {c['species']}"
            else:
                raise ValueError(f"Unknown event {event}")
            milestones.append({"event":label,"party":self.snapshot(party,cap)})
        before=self.snapshot(party,cap)
        training={}
        # Use dedicated training battles with one participant per KO, and
        # 1.5x is measured at tier 0; 1x remains a sensitivity comparison.
        for ratio in [(1,1),(3,2)]:
            copy=[Member(m.species,m.xp) for m in party]
            counts={m.species:0 for m in copy}
            while self.order(copy,cap):
                i=self.order(copy,cap)[0]
                self.award(copy,[i],"AUDINO",scenario.get("audino_level",10),ratio,cap)
                counts[copy[i].species]+=1
                if sum(counts.values())>1000:
                    raise RuntimeError("Nonconvergent training")
            training[f"{ratio[0]}/{ratio[1]}"]={"bouts":sum(counts.values()),"by_species":counts}
        return {"name":scenario["name"],"strategy":strategy,"initial_party":scenario["initial_party"],
                "events":scenario["events"],"cap":cap,"before_falkner":before,
                "training_bouts":training,"milestones":milestones}

    def regressions(self):
        # Real controller evidence, not hand-tuned.
        assert self.threshold("TREECKO",5)==135
        assert self.threshold("LILLIPUP",3)==57
        assert self.threshold("TREECKO",15)==2035
        m=[Member("TREECKO",135)]
        self.award(m,[0],"PIDGEY",2,(1,1));assert m[0].xp==145
        self.award(m,[0],"TORCHIC",5,(3,2));assert m[0].xp==238
        self.award(m,[0],"LILLIPUP",3,(1,1));assert m[0].xp==259
        self.award(m,[0],"BUNNELBY",5,(3,2));assert m[0].xp==316
        self.award(m,[0],"RATTATA",6,(3,2));assert m[0].xp==392
        assert self.level(m[0])==8
        # Actual trainer and capture evidence, Dragon controller playtest.
        m=[Member("TREECKO",907)]
        self.award(m,[0],"AUDINO",10,(3,2));assert m[0].xp==2002
        self.award(m,[0],"AUDINO",10,(3,2));assert m[0].xp==2035
        m.append(Member("LILLIPUP",57))
        self.award(m,[0,1],"AUDINO",10,(3,2));assert [x.xp for x in m]==[2035,1300]
        m.append(Member("SHINX",236))
        self.award(m,[0,2],"AUDINO",10,(3,2));assert m[2].xp==957 and self.level(m[2])==11
        m.append(Member("ARON",270))
        self.award(m,[0,3],"AUDINO",10,(3,2));assert m[3].xp==1048 and self.level(m[3])==9
        self.award(m,[0],"AUDINO",10,(3,2));assert [x.xp for x in m]==[2035,1300,957,1048]
        # Observed corrected ROM tier 1 (cap22) in controller-only playback.
        m=[Member("GROVYLE",3998)]
        self.award(m,[0],"AUDINO",16,(3,2),22);assert m[0].xp==5703
        self.award(m,[0],"AUDINO",16,(3,2),22);assert m[0].xp==7263
        self.award(m,[0],"AUDINO",16,(3,2),22);assert m[0].xp==7577
        self.award(m,[0],"AUDINO",16,(3,2),22);assert m[0].xp==7577 and self.level(m[0])==22
        # Model cap boundary regression (actual playtest also passed).
        m=[Member("TREECKO",2034)]
        self.award(m,[0],"AUDINO",10,(3,2));assert m[0].xp==2035
        self.award(m,[0],"AUDINO",10,(3,2));assert m[0].xp==2035


def scenarios():
    # Actual party after Joey, capture choices not yet verified. Give player
    # credit for capture XP; exclude random wild battles and other detours.
    for electric,rock in [("SHINX","ARON"),("MAREEP","NOSEPASS"),("SHINX","ROGGENROLA")]:
        for route in ("all-listed", "skip-optional"):
            for strategy in ("balanced","switch","starter-heavy"):
                events=[{"trainer":i} for i in ([47,249,4] if route=="all-listed" else [4])]
                events += [{"capture":{"species":electric,"level":5}},
                           {"capture":{"species":rock,"level":6}}]
                events += [{"trainer":i} for i in TOWER+GYM]
                yield {"name":f"{electric}+{rock}/{route}", "strategy":strategy,
                       "initial_party":[{"species":"TREECKO","xp":392},
                                        {"species":"LILLIPUP","xp":57}],
                       "events":events}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument("--scenario",type=Path,help="Custom scenario JSON")
    p.add_argument("--full",action="store_true",help="Include event-by-event XP")
    a=p.parse_args();e=Engine(a.root,a.rom);e.regressions()
    print(json.dumps({"rom_sha256":e.rom_sha256,"regressions":"PASS",
                      "limitations":"Hypothetical successful KOs; no damage, PP, EV, wild XP or held-item XP modeled."}))
    plans=[json.loads(a.scenario.read_text())] if a.scenario else list(scenarios())
    for scenario in plans:
        result=e.simulate(scenario)
        if not a.full: result.pop("milestones")
        print(json.dumps(result))


if __name__=="__main__":
    main()
