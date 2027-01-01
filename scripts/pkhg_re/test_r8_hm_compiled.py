"""R8 compiled HM and Guide changes against immutable R7 (source graph + actual resources)."""
import argparse,hashlib,json,struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from test_r8_hm_source import CASES,main as verify_hm_sources
from test_r8_red_scale import decode,R7_SHA
ROOT=Path(__file__).resolve().parents[2]

def rows(r,path):return NARC(r.getFileByName(path)).files
def changes(a,b):assert len(a)==len(b);return {i for i,(u,v) in enumerate(zip(a,b)) if u!=v}
def expected_gift(item):return struct.pack("<6H",41,0x8004,item,41,0x8005,1)

def verify(old,new,msgenc):
    verify_hm_sources()
    a,b=(rows(r,"a/0/1/2") for r in (old,new))
    assert changes(a,b)=={90,119,225,227,229,249,252,740}
    for _,(bank,n) in CASES.items():
        for blob in (a[bank],b[bank]):
            assert blob[n*4:n*4+2]==bytes.fromhex("13fd")
            assert all(n*4+2<=struct.unpack_from("<I",blob,i*4)[0]+i*4+4<len(blob) for i in range(n))
    for bank,before,after in ((90,424,423),(252,423,427)):
        assert a[bank].count(expected_gift(before))==1
        assert b[bank].count(expected_gift(before))==0
        assert b[bank].count(expected_gift(after))==1
    assert a[740].count(expected_gift(427))==1 and b[740].count(expected_gift(427))==0
    for bank in (119,249):
        assert b[bank].count(expected_gift(424))==1
        assert struct.pack("<HH",128,424) in b[bank] and struct.pack("<HH",127,424) in b[bank]
        assert struct.pack("<HH",147,24) in b[bank]
        assert struct.pack("<HH",30,1036) in b[bank]
    assert struct.pack("<HH",146,24) in b[249]
    assert a[850]==b[850] and a[855]==b[855]
    assert changes(*(rows(r,"a/0/3/2") for r in (old,new)))=={30,31}
    print("Compiled HM gifts: 5 native export tables, Rock Climb/Strength/Whirlpool, phone and reward flag, unrelated scripts/events exact PASS")
    a,b=(rows(r,"a/0/2/7") for r in (old,new))
    assert changes(a,b)=={113,135,373,375,377,396,399,451,550,675,728,729}
    plan=json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())
    for archive,indexes in ((113,{15,16,17,28}),(135,{97,98}),(396,{15,16,17}),(399,{5,6,10}),(451,{9,10,55,56,57})):
        oldm,newm=decode(a[archive],msgenc),decode(b[archive],msgenc)
        exp=oldm.copy()
        for i in sorted(indexes):
            entry=plan[str(archive)][str(i)]
            if i<len(exp):
                assert hashlib.sha256(exp[i].encode()).hexdigest()==entry["original_sha256"]
                exp[i]=entry["text"]
            else:
                assert i==len(exp) and entry.get("append")
                exp.append(entry["text"])
        assert newm==exp,archive
    oldm,newm=decode(a[550],msgenc),decode(b[550],msgenc)
    assert len(oldm)==len(newm)
    exp=oldm.copy()
    for i in (0,9,11):
        assert exp[i].endswith("\\r") or exp[i].endswith("\r"),repr(exp[i])
        exp[i]=exp[i][:-2] if exp[i].endswith("\\r") else exp[i][:-1]
    assert newm==exp
    print("17 exact HM dialogue edits; Guide 3 terminal CR controls removed, scripts unchanged PASS")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",required=True,type=Path);p.add_argument("--compiled",required=True,type=Path);p.add_argument("--msgenc",type=Path,default=ROOT/"tools/msgenc")
    a=p.parse_args()
    assert hashlib.file_digest(a.baseline.open("rb"),"sha256").hexdigest()==R7_SHA
    verify(NintendoDSRom.fromFile(str(a.baseline)),NintendoDSRom.fromFile(str(a.compiled)),a.msgenc.resolve())
