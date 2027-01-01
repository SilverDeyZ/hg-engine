"""R10 exact Violet terrain regression; accepts isolated Tide Cave append."""
import argparse
from collections import deque
from pathlib import Path
from patch_violet_grass_r10 import PLAN, patch, sha
from pdsms_mcp.io.nds import NdsRom
from pdsms_mcp.io.narc import NarcArchive
from pdsms_mcp.hgss.land import LandChunk
from pdsms_mcp.world.index import WorldIndex
from test_r9_violet import graph

R9_SHA="e11b3257bc0081d2e3e7985b26d111f3aeb45341156acda7de4091ce59677f17"

def verify(original, baseline, compiled=None):
    base=NdsRom(original); old=NdsRom(baseline)
    assert sha(Path(baseline).read_bytes())==R9_SHA
    pristine=base.read_file("a/0/6/5")
    prior=old.read_file("a/0/6/5")
    textures=base.read_file("a/0/4/4")
    generated=patch(pristine,textures)
    migrated=patch(prior,textures,original)
    assert patch(generated,textures)==generated
    assert patch(migrated,textures)==migrated
    refs=NarcArchive.from_bytes(generated)
    prev=NarcArchive.from_bytes(prior)
    revised=NarcArchive.from_bytes(migrated)
    assert [i for i,(a,b) in enumerate(zip(prev.members,revised.members)) if a!=b]==[22,24]
    for i in (22,24):
        assert refs.members[i]==revised.members[i]
        assert sha(refs.members[i])==PLAN["chunks"][str(i)]["after"]
    if compiled is None:
        print("PASS source: exact clean/incremental/idempotent Violet members22/24")
        return
    w0=WorldIndex.open_rom(baseline,project_alias="r9",workspace_root="/tmp",expected_rom_sha256=R9_SHA)
    w1=WorldIndex.open_rom(compiled,project_alias="r10",workspace_root="/tmp")
    for i in (22,24):
        assert w1.land_narc.members[i]==refs.members[i]
        c0=LandChunk.from_bytes(i,NarcArchive.from_bytes(pristine).members[i])
        c1=w1.get_chunk(i)
        assert (c0.bdhc_raw,c0.buildings_raw,c0.extra_raw)==(c1.bdhc_raw,c1.buildings_raw,c1.extra_raw)
        oldg,newg=c0.parse_permissions(),c1.parse_permissions()
        row=PLAN["chunks"][str(i)]
        cleared={tuple(t) for t in row["cleared"]}|({(25,5)} if i==24 else set())
        grass={tuple(t) for t in row["grass"]}
        assert {(x,z) for x in range(32) for z in range(32) if oldg.get(x,z)!=newg.get(x,z)}==cleared
        assert all(newg.get(x,z)==(0x0002 if (x,z) in grass else 0x0400) for x,z in cleared)
    assert w1.map_tex_narc.members[3]==w0.map_tex_narc.members[3]
    assert w1.get_header(73)==w0.get_header(73)
    assert w1.get_events(70)==w0.get_events(70)
    assert w1.encounters_narc.members[5]==w0.encounters_narc.members[5]
    grass={tuple(t) for t in PLAN["world_grass"]}
    assert len(grass)==20
    assert graph(w0,True)==graph(w1,True)
    assert graph(w0,False)<=graph(w1,False)
    assert grass<=graph(w1,False) and not grass&graph(w1,True)
    assert (505,254) in graph(w1,False) and (505,254) not in graph(w1,True)
    print("PASS R10 Violet: exact 20-tile L / unchanged bank5, header, event70, hidden potion, pre-gate reach and BDHC/BLD")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original",required=True,type=Path)
    p.add_argument("--baseline",required=True,type=Path)
    p.add_argument("--compiled",type=Path)
    a=p.parse_args()
    verify(a.original,a.baseline,a.compiled)
