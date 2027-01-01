"""Audit early wild Pokémon against the next boss using compiled ROM tables.

Every route slot/time is evaluated at its actual encounter level and cap 15.
Report nominal damage coverage, resistances, and simple level-evolutions.
This is NOT a damage simulation: abilities, items, power-changing effects,
switches, status, PP and actual player moves are not assumed.
No ROM changes. Requires build/battle/battle_pokemon.o and the ARM binutils
for extraction of hg-engine's exact compiled effectiveness table.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path
from ndspy.narc import NARC
from ndspy.rom import NintendoDSRom

TYPES = ["NORMAL","FIGHTING","FLYING","POISON","GROUND","ROCK","BUG","GHOST",
         "STEEL","FAIRY","FIRE","WATER","GRASS","ELECTRIC","PSYCHIC","ICE",
         "DRAGON","DARK","TYPELESS","STELLAR"]


def numeric_defines(path, prefix):
    return {k:int(v) for k,v in re.findall(
        rf"^#define {prefix}_(\w+)\s+(\d+)(?:[ \t]+//[^\n]*)?[ \t]*$",path.read_text(),re.M)}


class Audit:
    def __init__(self, root, rom):
        self.hash=hashlib.sha256(rom.read_bytes()).hexdigest()
        r=NintendoDSRom.fromFile(str(rom))
        self.species=numeric_defines(root/"include/constants/species.h","SPECIES")
        self.moves=numeric_defines(root/"include/constants/moves.h","MOVE")
        self.move_names={v:k for k,v in self.moves.items()}
        self.personal=NARC(r.getFileByName("a/0/0/2")).files
        self.movedata=NARC(r.getFileByName("a/0/1/1")).files
        self.learns=NARC(r.getFileByName("a/0/3/3")).files[0]
        self.max_moves=numeric_defines(root/"include/constants/generated/learnsets.h","MAX")["LEVELUP_MOVES"]
        self.evolutions={}
        for sp, body in re.findall(r"\[SPECIES_(\w+)\]\s*=\s*\{(.*?)(?=\n    \[SPECIES_|\Z)",(root/"data/Evolutions.c").read_text(),re.S):
            self.evolutions[sp]=[(method,int(l),target) for method,l,target in re.findall(
                r"\{\s*(EVO_LEVEL(?:_PID_LO|_PID_HI)?)\s*,\s*(\d+)\s*,\s*SPECIES_(\w+)\s*\}",body)]
        obj=root/"build/battle/battle_pokemon.o"
        sym=subprocess.check_output(["arm-none-eabi-nm","-S",str(obj)],text=True)
        m=re.search(r"^([0-9a-fA-F]+)\s+([0-9a-fA-F]+)\s+D\s+TypeEffectivenessTable$",sym,re.M)
        if not m:raise ValueError("Missing compiled effectiveness table")
        off,size=(int(x,16) for x in m.groups())
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"data.bin"
            subprocess.run(["arm-none-eabi-objcopy","-O","binary","-j",".data",str(obj),str(path)],check=True)
            b=path.read_bytes()[off:off+size]
        assert len(b)==size and size%3==0
        self.chart={(a,b):c/10 for a,b,c in zip(b[::3],b[1::3],b[2::3]) if a<len(TYPES) and b<len(TYPES) and c in (0,5,20)}
        assert self.chart[(13,2)]==2 and self.chart[(2,8)]==.5 and self.chart[(4,2)]==0
        t=json.loads((root/"scripts/pkhg_re/chapter1_trainers.json").read_text())
        self.boss=next(v for v in t["trainers"] if v["id"]==20)["party"]
        self.routes=json.loads((root/"scripts/pkhg_re/early_routes.json").read_text())

    def types(self,sp):
        data=self.personal[self.species[sp]]
        if len(data)!=44:raise ValueError("Unexpected personal record")
        return tuple(dict.fromkeys(data[6:8]))

    def eff(self,at,defenders):
        p=1
        for d in defenders:p*=self.chart.get((at,d),1)
        return p

    def learnset(self,sp):
        i=self.species[sp]
        offset=i*self.max_moves*4
        data=struct.unpack_from(f"<{self.max_moves}I",self.learns,offset)
        result=[]
        for value in data:
            if value==0xffff:break
            level,move=value>>16,value&0xffff
            result.append((level,move))
        return result

    def attack(self,mid):
        m=self.movedata[mid]
        if len(m)!=16:raise ValueError("Unexpected move record")
        effect,split,power,typ,acc,pp=struct.unpack_from("<HBBBBB",m)
        if split==2 or power<=1:return None
        return {"move":self.move_names.get(mid,str(mid)),"power":power,
                "type":typ,"accuracy":acc,"pp":pp,"split":"physical" if split==0 else "special","effect_id":effect}

    def paths(self,sp,caught,cap):
        # Keep all plausible future moves (four-slot constraint not simulated),
        # but start with last four natural moves at capture. Level zero is
        # evolution-only. No TM, friendship, trade or item evolutions assumed.
        prior=[x for x in self.learnset(sp) if 1<=x[0]<=caught][-4:]
        def rec(cur,start,old,line):
            future=[x for x in self.learnset(cur) if start<x[0]<=cap]
            options=old+future
            yield cur,options,line
            for method,level,target in self.evolutions.get(cur,[]):
                evo_level=max(start+1,level)
                if evo_level>cap or target in line:continue
                carried=old+[x for x in future if x[0]<evo_level]
                # Evolution move level 0 allowed, moves at same evo level
                # included as potential, not a guaranteed live event.
                inherited=[(evo_level,m) for l,m in self.learnset(target) if l==0 or l==evo_level]
                yield from rec(target,evo_level,carried+inherited,line+[target])
        yield from rec(sp,caught,prior,[sp])

    def candidate(self,sp,caught,cap):
        results=[]
        for form,learn,path in self.paths(sp,caught,cap):
            types=self.types(form)
            attacks=[]
            for lv,mid in learn:
                a=self.attack(mid)
                if a: attacks.append(dict(a,level=lv,stab=a["type"] in types))
            coverage={}
            for opp in self.boss:
                name=opp["species"];dts=self.types(name)
                options=[]
                for a in attacks:
                    mul=self.eff(a["type"],dts)
                    if mul<=1:continue
                    score=a["power"]*mul*(1.5 if a["stab"] else 1)*(a["accuracy"] or 100)/100
                    options.append(dict(a,type=TYPES[a["type"]],multiplier=mul,nominal_score=round(score,2)))
                if options:coverage[name]=max(options,key=lambda a:a["nominal_score"])
            stab_targets=sum(a["stab"] for a in coverage.values())
            # Separate existence of STAB move per target from best selected.
            possible_stab_targets=sum(any(a["stab"] and self.eff(a["type"],self.types(opp["species"]))>1 for a in attacks)
                                      for opp in self.boss)
            results.append({"form":form,"evolution_path":path,
                "types":[TYPES[t] for t in types],"flying_multiplier":self.eff(2,types),
                "super_effective_targets":len(coverage),"stab_super_effective_targets":possible_stab_targets,
                "best_nominal_moves":coverage,"has_damaging_stab":any(a["stab"] for a in attacks)})
        return {"species":sp,"capture_level":caught,"cap":cap,"forms":results}

    def report(self):
        cap=self.routes["level_cap_target"]
        routes=[]
        candidates={}
        for route in self.routes["routes"]:
            times={}
            for tod in ("morning","day","night"):
                weights=self.routes["weights"]
                slots=[]
                for sp,lv,w in zip(route[tod],route["levels"],weights):
                    k=f"{sp}:{lv}"
                    if k not in candidates:candidates[k]=self.candidate(sp,lv,cap)
                    fs=candidates[k]["forms"]
                    slots.append({"species":sp,"level":lv,"rate":w,
                                  "any_super_effective":any(f["super_effective_targets"] for f in fs),
                                  "all_six_coverage":any(f["super_effective_targets"]==6 for f in fs),
                                  "all_six_stab":any(f["stab_super_effective_targets"]==6 for f in fs),
                                  "flying_resist":any(f["flying_multiplier"]<1 for f in fs),
                                  "no_damaging_stab":not any(f["has_damaging_stab"] for f in fs)})
                times[tod]={"slots":slots,**{key+"_rate":sum(s["rate"] for s in slots if s[key])
                       for key in ("any_super_effective","all_six_coverage","all_six_stab","flying_resist","no_damaging_stab")}}
            routes.append({"route":route["route"],"times":times})
        return {"rom_sha256":self.hash,
                "limitations":"Potential learnset paths only; unconditional/PID-level evolution assumed, no TMs, friendship, items or actual battle outcome. Rates are per grass encounter, not step frequency. Nominal scores ignore combat stats, abilities, dynamic move effects, and four-move limits after capture.",
                "boss":[v["species"] for v in self.boss],"routes":routes,"candidates":candidates}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    audit=Audit(a.root,a.rom);r=audit.report()
    # Verify relevant known in-ROM moves; not source assumptions.
    assert any(x["type"]=="ELECTRIC" for x in r["candidates"]["SHINX:5"]["forms"][0]["best_nominal_moves"].values())
    assert audit.candidate("ARON",6,15)["forms"][0]["stab_super_effective_targets"]==6
    assert audit.candidate("ROGGENROLA",6,15)["forms"][0]["stab_super_effective_targets"]==0
    if a.output:a.output.write_text(json.dumps(r,indent=2)+"\n")
    for route in r["routes"]:
        t=route["times"]["day"]
        print(route["route"], "coverage all-six",t["all_six_coverage_rate"],
              "STAB all-six",t["all_six_stab_rate"],"resist Flying",t["flying_resist_rate"],
              "no damaging STAB",t["no_damaging_stab_rate"])
    print("PASS",len(r["candidates"]),"species-level combinations")


if __name__=="__main__":main()
