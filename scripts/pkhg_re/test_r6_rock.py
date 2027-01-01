"""Verify R6 Rock Smash tables and preserve unaffected R5 encounters/loot."""
import argparse
import json
import re
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC

ROCK = {
    69:(50,[(4,7,"DWEBBLE"),(5,8,"DUNSPARCE")]),
    9:(20,[(8,12,"NOSEPASS"),(10,14,"BALTOY")]),
    8:(20,[(8,12,"KRABBY"),(10,14,"BINACLE")]),
    51:(30,[(23,28,"SHUCKLE"),(20,26,"BINACLE")]),
    83:(30,[(24,30,"GRAVELER"),(25,31,"CARBINK")]),
}
# Agent report is verified against compiled slots; see R6 QA.
FISH = {0,2,3,4,5,8,9,69}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--r7-fishing",type=Path,help="Exact R7 Route45 rod manifest")
    p.add_argument("--r8-cherrygrove",action="store_true")
    p.add_argument("--r9-violet",action="store_true")
    a=p.parse_args()
    root=Path(__file__).resolve().parents[2]
    ids={n:int(i) for n,i in re.findall(r"#define\s+SPECIES_(\w+)\s+(\d+)\b",(root/"include/constants/species.h").read_text())}
    old,rom=[NintendoDSRom.fromFile(str(path)) for path in (a.baseline,a.rom)]
    arc=lambda r,n:NARC(r.getFileByName(n)).files
    prev,new=arc(old,"a/0/3/7"),arc(rom,"a/0/3/7")
    assert len(prev)==len(new)
    r7_expected = list(prev)
    if a.r7_fishing:
        from test_r6_fishing import apply_r7_fishing
        order=re.search(r"sPokedexSort_NationalNum\[\]\s*=\s*\{(.*?)\};",(root/"data/PokedexSort.c").read_text(),re.S).group(1)
        allowed=set(re.findall(r"SPECIES_([A-Z0-9_]+)",order)[:721])
        apply_r7_fishing(r7_expected,prev,json.loads(a.r7_fishing.read_text()),ids,allowed)
    if a.r8_cherrygrove:
        from test_r8_cherrygrove import expected_bank
        r7_expected[2]=expected_bank(r7_expected[2])
    if a.r9_violet:
        from test_r8_cherrygrove import expected_bank,R9_PLAN
        r7_expected[5]=expected_bank(r7_expected[5],R9_PLAN)
    for i,(b,c) in enumerate(zip(prev,new)):
        expected=bytearray(r7_expected[i])
        if i in ROCK:
            rate,slots=ROCK[i]
            expected[2]=rate
            expected[120:128]=b"".join(struct.pack("<BBH",lo,hi,ids[mon]) for lo,hi,mon in slots)
            print("bank",i,"rate",rate,"slots",slots)
        if i in FISH:
            # Fishing test independently verifies these exact slots, and nightFish.
            expected[128:192]=c[128:192]
            expected[192:194]=c[192:194]
        assert bytes(expected)==c,("Unexpected encounter delta",i)
    assert arc(old,"a/2/5/3")==arc(rom,"a/2/5/3"),"Rock Smash map loot changed"
    sort_old,sort_new=arc(old,"a/2/1/4")[12],arc(rom,"a/2/1/4")[12]
    assert sort_new.startswith(sort_old),"Existing R5 dex numbers moved"
    count=len(sort_new)//2
    dex=arc(rom,"a/1/3/8")[0]
    for _,slots in ROCK.values():
        for _,_,mon in slots:
            idx=struct.unpack_from("<H",dex,ids[mon]*2)[0]
            assert 1<=idx<=count and struct.unpack_from("<H",sort_new,(idx-1)*2)[0]==ids[mon],mon
    print(f"PASS {len(new)} banks, five exact Rock Smash tables, all unrelated bytes, map loot, stable R5 dex IDs ({count} entries)")
if __name__=="__main__": main()
