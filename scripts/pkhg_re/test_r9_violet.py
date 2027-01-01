"""Exact R8->R9 terrain, encounters, regional order, gate and hidden item QA.
Run using PDSMS 0.2.0 Python (uses the independent world parser).
"""
import argparse, hashlib, re, struct, json
from collections import deque, Counter
from pathlib import Path
from pdsms_mcp.world.index import WorldIndex
from pdsms_mcp.hgss.permissions import decode_permission_word
from pdsms_mcp.hgss.land import LandChunk
from patch_violet_grass import patch
from pdsms_mcp.io.narc import NarcArchive
PLAN=json.loads(Path(__file__).with_name("r9_violet.json").read_text())
BASE_SHA="81747dbdd3ef6980f48fd9077d00b0c6aa582d318fcd648a18fe8e482b888d6b"
def digest(v):return hashlib.sha256(v).hexdigest()
def ids():return {n:int(i) for n,i in re.findall(r"#define\s+SPECIES_(\w+)\s+(\d+)\b",(Path(__file__).resolve().parents[2]/"include/constants/species.h").read_text())}
def expected_bank(old):
    assert len(old)==196 and old[0]==0 and old[8:100]==bytes(92)
    spec=ids();rates=Counter()
    for sp,wt in zip(PLAN["slots"],PLAN["weights"]):rates[sp]+=wt
    assert dict(rates)==PLAN["approved_distribution"]
    encoded=struct.pack("<12H",*(spec[m] for m in PLAN["slots"]))
    radio=struct.pack("<2H",*(spec[m] for m in PLAN["radio"]))
    return bytes([PLAN["walk_rate"]])+old[1:8]+bytes(PLAN["levels"])+encoded*3+radio*2+old[100:]

def graph(w, rock):
    walk=set();m=w.matrices[0]
    for mx,mz,lid in m.cells_for_header(73):
        g=w.get_chunk(lid).parse_permissions()
        for z in range(32):
            for x in range(32):
                dec=decode_permission_word(g.get(x,z))
                if not dec.solid and not dec.surfable:walk.add((mx*32+x,mz*32+z))
    if rock:walk.discard((503,261))
    seen={(500,262)};q=deque(seen)
    while q:
        x,z=q.popleft()
        for n in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if n in walk and n not in seen:seen.add(n);q.append(n)
    return seen

def main():
    p=argparse.ArgumentParser();p.add_argument("--baseline",required=True);p.add_argument("--compiled",required=True);a=p.parse_args()
    old=WorldIndex.open_rom(a.baseline,project_alias="r8",workspace_root="/tmp",expected_rom_sha256=BASE_SHA)
    new=WorldIndex.open_rom(a.compiled,project_alias="r9",workspace_root="/tmp")
    t=PLAN["terrain"];a0=old.land_narc.members;a1=new.land_narc.members
    assert [i for i,(a,b) in enumerate(zip(a0,a1)) if a!=b]==[24]
    assert digest(a0[24])==t["before_sha256"] and digest(a1[24])==t["after_sha256"]
    assert old.map_tex_narc.members==new.map_tex_narc.members
    exact=patch(old.land_narc.to_bytes(),old.map_tex_narc.to_bytes())
    assert NarcArchive.from_bytes(exact).members==a1 and patch(exact,old.map_tex_narc.to_bytes())==exact
    c0,c1=(w.get_chunk(24) for w in (old,new))
    assert c0.bdhc_raw==c1.bdhc_raw and c0.buildings_raw==c1.buildings_raw and c0.extra_raw==c1.extra_raw
    gr={(x,z) for x in range(506,509) for z in (259,260)}
    g0,g1=(c.parse_permissions() for c in (c0,c1))
    changes={(x+480,z+256) for z in range(32) for x in range(32) if g0.get(x,z)!=g1.get(x,z)}
    expected={(x,z) for x in range(506,510) for z in range(258,262)}|{(505,261)}
    assert changes==expected
    for x,z in expected:assert g1.get(x%32,z%32)==(0x0002 if (x,z) in gr else 0x0400)
    assert graph(old,True)==graph(new,True)
    assert graph(old,False)<=graph(new,False) and graph(new,False)-graph(old,False)==expected
    assert gr<=graph(new,False) and not gr&graph(new,True)
    assert (505,255) in graph(new,False) and (505,255) not in graph(new,True)
    assert old.get_header(73)==new.get_header(73)
    assert [h.header_id for h in new.headers.values() if h.wild_encounter_bank==5]==[73]
    e0,e1=(w.get_events(70) for w in (old,new))
    assert e0.bg_events==e1.bg_events and e0.warp_events==e1.warp_events and e0.coord_events==e1.coord_events
    assert next(o for o in e0.object_events if o.event_id==9)==next(o for o in e1.object_events if o.event_id==9)
    assert any((q.script_id,q.x,q.z)==(8003,505,254) for q in e1.bg_events)
    enc=list(old.encounters_narc.members);enc[5]=expected_bank(enc[5]);assert new.encounters_narc.members==enc
    def member(w,archive,i):return NarcArchive.from_bytes(w.rom.read_file(archive)).members[i]
    sort0,sort1=(member(w,"a/2/1/4",12) for w in (old,new))
    species=ids();added=[species[m] for m in ("PURRLOIN","LIEPARD","PIDOVE","TRANQUILL","UNFEZANT")]
    assert len(sort0)==397*2 and sort1==sort0+struct.pack("<5H",*added)
    dex0,dex1=(member(w,"a/1/3/8",0) for w in (old,new));ex=bytearray(dex0)
    for i,s in enumerate(added,398):
        assert struct.unpack_from("<H",ex,2*s)==(0,)
        struct.pack_into("<H",ex,2*s,i)
    assert bytes(ex)==dex1
    print("PASS R9 Violet: 17 new dry tiles, 6 grass, no pre-Zephyr reach, unchanged hidden Hyper Potion event, bank5 only, 402 Dex with all 397 stable.")
if __name__=="__main__":main()
