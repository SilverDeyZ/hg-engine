"""R7 Route46 trainer levels / Route45 fishing exact binary regression."""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from test_violet_revision import parse_zone
from test_r6_fishing import apply_r7_fishing,ids,ROOT

PLAN=json.loads(Path(__file__).with_name("r7_route46.json").read_text())

def rows(rom,name):return NARC(rom.getFileByName(name)).files

def verify(old,headers,parties,encounters,events=None,r8=False,r9=False):
    h0,p0,enc0=(rows(old,a) for a in ("a/0/5/5","a/0/5/6","a/0/3/7"))
    assert len(headers)==len(parties)==len(h0)==len(p0)==747
    expected={147,151,154}
    assert {t['id'] for t in PLAN['trainers']}==expected
    if r8:
        from test_r4_route30 import R8_IDS,R8_OLD_PARTIES,R8_PLAN,r8_party
        classes={8:(2,5),47:(60,3),249:(4,14),279:(2,5),280:(2,5),510:(2,5)}
        expected_headers=list(h0)
        for i in R8_IDS:
            h=bytearray(h0[i])
            assert struct.unpack_from("<H",h,1)[0]==classes[i][0]
            struct.pack_into("<H",h,1,classes[i][1])
            h[3]=(h[3]&0x80)|len(R8_PLAN[i]["party"])
            expected_headers[i]=bytes(h)
            assert parties[i]==r8_party(i,R8_OLD_PARTIES[i],h0[i])
        assert headers==expected_headers
        expected |= R8_IDS
    else:
        assert headers==h0,"Any unrelated trainer header/Red AI change is outside R7"
    assert {i for i,(a,b) in enumerate(zip(p0,parties)) if a!=b}==expected
    spec=ids()
    for mon in PLAN["trainers"]:
        i=mon["id"]
        assert tuple(spec[s] for s in mon["species"])==tuple(struct.unpack_from("<H",p0[i],8*j+4)[0] for j in range(len(mon["species"])))
        assert h0[i][0]==0 and h0[i][3]&0x7f==len(mon["before"])
        assert len(p0[i])==8*len(mon["before"]) and len(mon["before"])==len(mon["after"])
        expected_party=bytearray(p0[i])
        for j,(old_level,new_level) in enumerate(zip(mon["before"],mon["after"])):
            assert struct.unpack_from("<H",p0[i],8*j+2)[0]==old_level
            struct.pack_into("<H",expected_party,8*j+2,new_level)
        assert parties[i]==bytes(expected_party)
        assert struct.unpack_from("<I",headers[i],12)[0]&7==7
    print("747 exact trainer headers; 3 Route46 parties with only 7 level changes; Red AI and abilities intact"+("; 6 exact R8 identities/parties" if r8 else ""))
    old_events=rows(old,"a/0/3/2")
    b=parse_zone(old_events[45]);trainer=[o for o in b[1] if o[3]==1]
    assert {(o[5]-2999,o[12],o[13]) for o in trainer}=={(t["id"],*t["coords"]) for t in PLAN["trainers"]}
    if events is not None:
        n=parse_zone(events[45])
        assert [o for o in n[1] if o[3]==1]==trainer
    order=re.search(r"sPokedexSort_NationalNum\[\]\s*=\s*\{(.*?)\};",(ROOT/"data/PokedexSort.c").read_text(),re.S).group(1)
    allowed=set(re.findall(r"SPECIES_([A-Z0-9_]+)",order)[:721])
    enc_expected=apply_r7_fishing(list(enc0),enc0,PLAN,spec,allowed)
    if r8:
        from test_r8_cherrygrove import expected_bank
        enc_expected[2]=expected_bank(enc_expected[2])
    if r9:
        from test_r8_cherrygrove import expected_bank,R9_PLAN
        enc_expected[5]=expected_bank(enc_expected[5],R9_PLAN)
    assert len(encounters)==len(enc_expected)==142
    assert encounters==enc_expected, [i for i,(a,b) in enumerate(zip(encounters,enc_expected)) if a!=b]
    assert [i for i,(a,b) in enumerate(zip(enc0,encounters)) if a!=b]==([2,5,67] if r9 else [2,67] if r8 else [67])
    print("142 exact encounter banks, 15 targeted Route45 rod slots, Route46 bank68 untouched; original rates/night/swarm intact")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",type=Path,required=True)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument("--compiled",type=Path);g.add_argument("--static-dir",type=Path)
    p.add_argument("--r8",action="store_true")
    p.add_argument("--r9",action="store_true")
    a=p.parse_args()
    with a.baseline.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==PLAN["baseline_sha256"]
    old=NintendoDSRom.fromFile(str(a.baseline))
    if a.compiled:
        r=NintendoDSRom.fromFile(str(a.compiled))
        h,p,e,o=(rows(r,path) for path in ("a/0/5/5","a/0/5/6","a/0/3/7","a/0/3/2"))
        verify(old,h,p,e,o,a.r8,a.r9)
    else:
        d=a.static_dir
        h=[(d/f"h/5_{i:03}").read_bytes() for i in range(747)]
        p=[(d/f"p/6_{i:03}").read_bytes() for i in range(747)]
        e=NARC((d/"encounters.narc").read_bytes()).files
        verify(old,h,p,e,r8=a.r8,r9=a.r9)
if __name__=="__main__":main()
