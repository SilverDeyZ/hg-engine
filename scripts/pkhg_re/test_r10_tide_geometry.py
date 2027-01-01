"""R10 Tide Cave source/compiled terrain regression; runs on authorized local ROMs only."""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from collections import deque
from pathlib import Path

from pdsms_mcp.io.nds import NdsRom
from pdsms_mcp.io.narc import NarcArchive
from pdsms_mcp.hgss.land import LandChunk
from pdsms_mcp.hgss.nsbmd import NsbmdDocument
from tide_cave_geometry import (
    patch,sha,SOURCE_LAND,SOURCE_TEXTURE,EXTERIOR_SHA,INTERIOR_SHA
)


def verify_geometry(ar):
    assert len(ar.members)==677
    for i in (10,490):assert sha(ar.members[i])==SOURCE_LAND[i]
    assert sha(ar.members[4])==EXTERIOR_SHA and sha(ar.members[676])==INTERIOR_SHA
    ex=LandChunk.from_bytes(4,ar.members[4]);g=ex.parse_permissions();h=ex.parse_bdhc()
    assert [g.get(x,8) for x in (26,27,28)]==[0x8000,0x521,0x8000]
    assert g.get(27,7)==0x046e
    assert [s.height_model for s in h.query_candidates(27,7)]==[16.0]
    cave=LandChunk.from_bytes(676,ar.members[676]);d=NsbmdDocument.from_bytes(cave.nsbmd_raw)
    assert cave.extra_raw==cave.buildings_raw==b""
    assert (d.num_vertices,d.num_polygons,d.num_triangles,d.num_quads)==(1590,415,70,345)
    g=cave.parse_permissions();h=cave.parse_bdhc()
    assert not h.validate_integrity()
    assert g.get(15,28)==0x0a6f and g.get(15,27)==0 and g.get(15,29)==0x8000
    assert g.get(17,11)==0 and g.get(17,12)==0
    walk={(x,z) for x in range(32) for z in range(32) if not g.get(x,z)&0x8000}
    assert len(walk)==176 and all([s.height_model for s in h.query_candidates(*p)]==[16.] for p in walk)
    wet={(x,z) for x in range(32) for z in range(32) if [s.height_model for s in h.query_candidates(x,z)]==[8.]}
    assert len(wet)==16 and all(g.get(*p)==0x8000 for p in wet)
    # NPC itself is stationary; the player still reaches adjacent cells and
    # can move freely around the chamber without traversing it or the pool.
    walk.remove((17,11));seen={(15,28)};queue=deque(seen)
    while queue:
        x,z=queue.popleft()
        for p in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if p in walk and p not in seen:seen.add(p);queue.append(p)
    assert seen==walk and (17,12) in seen


def test_source(path):
    r=NdsRom(str(path));land=r.read_file("a/0/6/5");tex=r.read_file("a/0/4/4")
    original=NarcArchive.from_bytes(land);assert len(original.members)==676
    candidate=patch(land,tex)
    ar=NarcArchive.from_bytes(candidate);assert ar.btnf_raw==original.btnf_raw
    assert [i for i,(a,b) in enumerate(zip(original.members,ar.members)) if a!=b]==[4]
    verify_geometry(ar)
    assert patch(candidate,tex)==candidate
    # No repair or silent append when dependencies/partial patch disagree.
    bad=NarcArchive.from_bytes(land);bad.set_member(10,b"bad")
    bad_tex=NarcArchive.from_bytes(tex);bad_tex.set_member(84,b"bad")
    partial=NarcArchive.from_bytes(land);partial.members.append(b"bad");partial.dirty=True
    for aa,tt in ((bad.to_bytes(),tex),(land,bad_tex.to_bytes()),(partial.to_bytes(),tex)):
        try:patch(aa,tt)
        except AssertionError:pass
        else:raise AssertionError("Expected fail-closed mismatched source")
    # Exercise the actual pre-pack CLI on isolated copies, including exact
    # no-write behavior after second invocation and on failure.
    with tempfile.TemporaryDirectory(prefix="r10-tide-") as scratch:
        folder=Path(scratch);a=folder/"land.narc";t=folder/"tex.narc"
        a.write_bytes(land);t.write_bytes(tex)
        cmd=[sys.executable,str(Path(__file__).with_name("tide_cave_geometry.py")),str(a),str(t)]
        subprocess.run(cmd,check=True);assert a.read_bytes()==candidate and t.read_bytes()==tex
        subprocess.run(cmd,check=True);assert a.read_bytes()==candidate
        invalid=partial.to_bytes();a.write_bytes(invalid)
        failed=subprocess.run(cmd,capture_output=True)
        assert failed.returncode!=0 and a.read_bytes()==invalid and t.read_bytes()==tex
    print("PASS source: exact v3/v2 hashes, 675 original members preserved, CLI atomic/idempotent, topology and BDHC")


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--compiled",type=Path)
    a=p.parse_args();test_source(a.baseline)
    if a.compiled:
        r=NdsRom(str(a.compiled));ar=NarcArchive.from_bytes(r.read_file("a/0/6/5"))
        verify_geometry(ar)
        tex=NarcArchive.from_bytes(r.read_file("a/0/4/4"))
        assert all(sha(tex.members[i])==v for i,v in SOURCE_TEXTURE.items())
        print("PASS compiled: exact Tide Cave land4/676 and native textures, all walkable floor/solid water")
if __name__=="__main__":main()
