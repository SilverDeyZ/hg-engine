"""Exact R8 Cherrygrove (bank 2 + terrain member 5) compiled regression."""
import argparse
import hashlib
import json
import re
import struct
from collections import Counter
from pathlib import Path

from ndspy.narc import NARC
from ndspy.rom import NintendoDSRom

ROOT=Path(__file__).resolve().parents[2]
PLAN=json.loads(Path(__file__).with_name("r8_cherrygrove.json").read_text())
R9_PLAN=json.loads(Path(__file__).with_name("r9_violet.json").read_text())
R7_SHA="7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1"
def ids():
    return {n:int(i) for n,i in re.findall(r"#define\s+SPECIES_(\w+)\s+(\d+)\b",(ROOT/"include/constants/species.h").read_text())}
def sha(data):return hashlib.sha256(data).hexdigest()
def rows(rom,name):return NARC(rom.getFileByName(name)).files

def expected_bank(old, plan=PLAN):
    assert len(old)==196
    assert old[0]==0 and old[8:100]==bytes(92)
    amounts=Counter()
    for w,mon in zip(plan["weights"],plan["slots"]):amounts[mon]+=w
    assert dict(amounts)==plan["approved_distribution"]
    spec=ids()
    encoded=struct.pack("<12H",*(spec[m] for m in plan["slots"]))
    assert plan["slots"][2:6]==[plan["radio"][0]]*2+[plan["radio"][1]]*2
    radio=struct.pack("<2H",*(spec[m] for m in plan["radio"]))
    return bytes([plan["walk_rate"]])+old[1:8]+bytes(plan["levels"])+encoded*3+radio*2+old[100:]

def verify_terrain(old,new,r9=False):
    t=PLAN["terrain"]
    land0,land1=(rows(r,t["archive"]) for r in (old,new))
    assert len(land0)==len(land1)==676
    i=t["member"]
    assert sha(land0[i])==t["before_sha256"] and sha(land1[i])==t["after_sha256"]
    assert [j for j,(a,b) in enumerate(zip(land0,land1)) if a!=b]==([i,24] if r9 else [i])
    if r9:
        rt=R9_PLAN["terrain"];assert sha(land0[24])==rt["before_sha256"] and sha(land1[24])==rt["after_sha256"]
    a,b=land0[i],land1[i]
    aper,abl,abmd,abdh,mark,extra=struct.unpack_from("<IIIIHH",a)
    bper,bbl,bbmd,bbdh,mark2,extra2=struct.unpack_from("<IIIIHH",b)
    assert (aper,abl,abdh,mark,extra)==(bper,bbl,bbdh,mark2,extra2)
    base=20+extra
    assert aper==2048
    before=struct.unpack_from("<1024H",a,base);after=struct.unpack_from("<1024H",b,base)
    x,z,X,Z=t["local_rect"]
    changed={i for i,(u,v) in enumerate(zip(before,after)) if u!=v}
    assert changed=={j*32+k for j in range(z,Z+1) for k in range(x,X+1)}
    for j in changed:assert (before[j],after[j])==(0x0400,0x0002)
    assert a[20:base]==b[20:base]
    assert a[base+aper:base+aper+abl]==b[base+bper:base+bper+bbl]
    assert a[-abdh:]==b[-bbdh:]
    assert old.getFileByName(t["tileset_archive"])==new.getFileByName(t["tileset_archive"])
    assert sha(rows(new,t["tileset_archive"])[t["tileset_member"]])==t["tex_sha256"]
    print("Terrain: Cherrygrove chunk 5 exact P0.2 output; 6 grass permission words, 675 others, BDHC/BLD/extra/texture exact")

def test(old,new,r9=False):
    enc0,enc1=(rows(r,"a/0/3/7") for r in (old,new))
    expected=list(enc0);expected[2]=expected_bank(enc0[2])
    if r9:expected[5]=expected_bank(enc0[5],R9_PLAN)
    assert enc1==expected,[bank for bank,(a,b) in enumerate(zip(expected,enc1)) if a!=b]
    print("142 exact encounter banks; Cherrygrove land+radio only, fishing/surf/rock/swarm unchanged")
    sort0,sort1=(rows(r,"a/2/1/4")[12] for r in (old,new))
    spec=ids()
    added=tuple(spec[m] for m in PLAN["gen7_family_species"])
    if r9:added+=tuple(spec[m] for m in ("PURRLOIN","LIEPARD","PIDOVE","TRANQUILL","UNFEZANT"))
    assert len(sort0)==391*2 and sort1==sort0+struct.pack("<"+"H"*len(added),*added)
    dex0,dex1=(rows(r,"a/1/3/8")[0] for r in (old,new))
    assert len(dex1)==max(len(dex0),2*(max(added)+1))
    target=bytearray(dex0)+bytearray(len(dex1)-len(dex0))
    for j,mon in enumerate(added,392):
        assert struct.unpack_from("<H",target,2*mon)==(0,)
        struct.pack_into("<H",target,2*mon,j)
    assert dex1==target
    print("RegionalDex: 397; original 391 unchanged; six explicitly approved family members appended")
    verify_terrain(old,new,r9)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",required=True,type=Path);p.add_argument("--compiled",required=True,type=Path)
    p.add_argument("--r9",action="store_true")
    a=p.parse_args();assert hashlib.file_digest(a.baseline.open("rb"),"sha256").hexdigest()==R7_SHA
    test(NintendoDSRom.fromFile(str(a.baseline)),NintendoDSRom.fromFile(str(a.compiled)),a.r9)
