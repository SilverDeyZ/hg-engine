"""R6 fishing: exact compiled rod slots against R5, and explicit integration rock overrides."""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
ROOT=Path(__file__).resolve().parents[2]
PLAN=json.loads(Path(__file__).with_name("r6_fishing.json").read_text())
BASE_SHA="d83c7c150c0691b0bfec9bfd3b7a28539f6e7abcdbfc04192b352803f1df2a2e"
BANKS=(0,2,3,4,5,8,9,69)
RODS=("oldRod","goodRod","superRod")
OFFSETS={"oldRod":128,"goodRod":148,"superRod":168}
def ids():
    return {m[0]:int(m[1]) for m in re.findall(r"^#define\s+SPECIES_([A-Z0-9_]+)\s+(\d+)\b",(ROOT/"include/constants/species.h").read_text(),re.M)}
def packed(slots, species):
    return b"".join(struct.pack("<BBH",lo,hi,species[mon]) for lo,hi,mon in slots)
def apply_r7_fishing(expected,base,plan,species,allowed):
    # Exactly bank67, the actual Route45 mountain river. Never add water
    # encounters to bank68, which has no native fishing slots.
    area=plan["fishing"];bank=area["bank"]
    assert bank==67 and area["id"]=="ENCDATA_R45_ROUTE_45"
    assert plan["weights"]==[40,20,20,10,10]
    assert area["nightFish"]=="POLIWAG" and area["fishSwarm"]=="MAGIKARP"
    assert struct.unpack_from("<2H",base[bank],192)==(species["POLIWAG"],species["MAGIKARP"])
    assert tuple(base[bank][3:6])==(25,50,75)
    row=bytearray(expected[bank])
    for rod in RODS:
        slots=area[rod];assert len(slots)==5 and len({x[2] for x in slots})==5
        assert all(m in allowed for _,_,m in slots)
        if rod=="oldRod":
            assert [x[2] for x in slots]==["BARBOACH","BASCULIN","CORPHISH","MARILL","STUNFISK"]
            assert all(10<=lo<=hi<=13 for lo,hi,_ in slots)
        else:
            assert all(lo==hi==(20 if rod=="goodRod" else 40) for lo,hi,_ in slots)
            nightly=[x[2] for x in slots];nightly[PLAN["night"][rod]]=area["nightFish"]
            assert len(set(nightly))==5
        off=OFFSETS[rod];row[off:off+20]=packed(slots,species)
    expected[bank]=bytes(row)
    assert expected[68]==base[68] # No Route46 fishing/rate invention.
    return expected

def checks(old,new,rock_overrides=None,r7_fishing=None,r8_cherrygrove=False,r9_violet=False):
    species=ids()
    order=re.search(r"sPokedexSort_NationalNum\[\]\s*=\s*\{(.*?)\};",(ROOT/"data/PokedexSort.c").read_text(),re.S).group(1)
    allowed=set(re.findall(r"SPECIES_([A-Z0-9_]+)",order)[:721])
    assert PLAN["weights"]==[40,20,20,10,10] and PLAN["night"]=={"oldRod":None,"goodRod":3,"superRod":1}
    assert PLAN["swarm"]=={"oldRod":[2],"goodRod":[0,2,3],"superRod":[0,1,2,3,4]}
    assert len(old)==len(new)==142
    assert tuple(a["bank"] for a in PLAN["areas"])==BANKS
    rocks=rock_overrides or {}
    expected=list(old)
    for bank,override in rocks.items():
        bank=int(bank);slots=override["slots"];rate=override["rate"]
        assert len(slots)==2 and isinstance(rate,int) and 0<=rate<=100
        expected[bank]=old[bank][:2]+bytes([rate])+old[bank][3:120]+packed(slots,species)+old[bank][128:]
    count=0
    for a in PLAN["areas"]:
        bank=a["bank"];base=old[bank];row=bytearray(expected[bank]);nextra=species[a["nightFish"]]
        assert len(base)==len(row)==196
        assert struct.unpack_from("<2H",base,192)==(nextra,species[a["fishSwarm"]]),a["name"]
        assert tuple(base[3:6])==(25,50,75)
        for k in RODS:
            slots=a[k]
            assert len(slots)==5 and len({v[2] for v in slots})==5
            assert all(mon in allowed for _,_,mon in slots),a["name"]
            for lo,hi,mon in slots:
                if k=="oldRod":assert (8<=lo<=hi<=12) if bank==8 else (4<=lo<=hi<=8)
                elif k=="goodRod":assert lo==hi==20
                else:assert lo==hi==40
                assert mon!="RELICANTH" or bank==2 and k=="superRod" and slots[-1][2]=="RELICANTH"
                assert mon!="WHISCASH" or bank==69 and k=="superRod"
            if k!="oldRod":
                n=PLAN["night"][k]
                nightly=[x[2] for x in slots];nightly[n]=a["nightFish"]
                assert len(set(nightly))==5,(bank,k,nightly)
            start=OFFSETS[k];row[start:start+20]=packed(slots,species);count+=len(slots)
        expected[bank]=bytes(row)
    assert count==120
    if r7_fishing:
        apply_r7_fishing(expected,old,r7_fishing,species,allowed)
    if r8_cherrygrove:
        from test_r8_cherrygrove import expected_bank
        expected[2]=expected_bank(expected[2])
    if r9_violet:
        from test_r8_cherrygrove import expected_bank,R9_PLAN
        expected[5]=expected_bank(expected[5],R9_PLAN)
    for bank,(a,b) in enumerate(zip(expected,new)):
        assert a==b,(bank,[i for i,(x,y) in enumerate(zip(a,b)) if x!=y])
    print("8 scoped banks × 15 verified slots = 120; five distinct day/night species per rod, original bite rates, nightFish, fishSwarm and all other bytes exact")
    if r7_fishing:print("Additionally 15 exact approved R7 Route45 slots, bank68 unchanged")
    if rocks:print(f"Additionally {len(rocks)} explicit independently verified R6 rock slot rows")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",type=Path,required=True)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument("--compiled",type=Path);g.add_argument("--narc",type=Path)
    p.add_argument("--rock-overrides",type=Path,help="JSON bank -> {rate, slots: 2 exact [min,max,SPECIES] rows} for separately approved R6 rock delta")
    p.add_argument("--r7-fishing",type=Path,help="Explicit R7 Route45 plan JSON; apply only the 15 approved rod slots for integrated verification")
    p.add_argument("--r8-cherrygrove",action="store_true",help="Apply the exact independently validated bank 2 land/radio delta")
    p.add_argument("--r9-violet",action="store_true")
    a=p.parse_args()
    assert hashlib.file_digest(a.baseline.open("rb"),"sha256").hexdigest()==BASE_SHA
    old=NARC(NintendoDSRom.fromFile(str(a.baseline)).getFileByName("a/0/3/7")).files
    if a.compiled:new=NARC(NintendoDSRom.fromFile(str(a.compiled)).getFileByName("a/0/3/7")).files
    else:new=NARC(a.narc.read_bytes()).files
    checks(old,new,json.loads(a.rock_overrides.read_text()) if a.rock_overrides else None,json.loads(a.r7_fishing.read_text()) if a.r7_fishing else None,a.r8_cherrygrove,a.r9_violet)
if __name__=="__main__": main()
