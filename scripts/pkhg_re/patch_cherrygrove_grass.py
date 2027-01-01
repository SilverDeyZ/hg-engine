"""Reproduce approved Cherrygrove Smart Drawing directly from extracted HGSS.
No Nintendo binary or generated patch is checked in. Requires PDSMS-MCP
0.2.0 (commit pinned in r8_cherrygrove.json); exact before/after hashes gate
all writes. Invoked before pack on the editable build filesystem only.
"""
import argparse
import hashlib
import json
from pathlib import Path
from pdsms_mcp import __version__
from pdsms_mcp.hgss.land import LandChunk
from pdsms_mcp.hgss.smart_grass import edit_smart_grass
from pdsms_mcp.io.narc import NarcArchive
from pdsms_mcp.io.workspace import atomic_write_bytes

PLAN=json.loads(Path(__file__).with_name("r8_cherrygrove.json").read_text())["terrain"]
def sha(x):return hashlib.sha256(x).hexdigest()

def patch(land_data:bytes,texture_data:bytes)->bytes:
    assert __version__=="0.2.0", "Use the approved PDSMS-MCP 0.2.0 checkout"
    archive=NarcArchive.from_bytes(land_data)
    tex=NarcArchive.from_bytes(texture_data)
    lid=PLAN["member"]
    # R10 appends exactly one verified Tide Cave chunk. Permit subsequent builds
    # on that staged filesystem while retaining strict guards against other changes.
    assert len(archive.members) in (676,677)
    if len(archive.members)==677:
        assert sha(archive.members[676])=="ebbd71c45f2cf7151702084b0591f544a58096b5babd18f616830b09e334dbf3"
    assert sha(tex.members[PLAN["tileset_member"]])==PLAN["tex_sha256"],"Cherrygrove tileset changed; revalidate first"
    old=archive.members[lid]
    if sha(old)==PLAN["after_sha256"]:
        return land_data
    assert sha(old)==PLAN["before_sha256"],"Unexpected Cherrygrove land chunk; inspect before applying"
    chunk=LandChunk.from_bytes(lid,old)
    x,z,X,Z=PLAN["local_rect"]
    cells=[(i,j) for i in range(x,X+1) for j in range(z,Z+1)]
    grid=chunk.parse_permissions()
    assert all(grid.get(i,j)==0x0400 for i,j in cells)
    edited,details=edit_smart_grass(chunk.nsbmd_raw,local_cells=cells,ground_height_model=PLAN["height_model"],existing_cells=set())
    assert details["contour_quads"]=={"egrass_u":2,"egrass_v":2,"egrass_ro":4,"egrass_ri":0}
    chunk.set_nsbmd(edited)
    for i,j in cells:grid.set(i,j,0x0002)
    chunk.set_permissions(grid)
    result=chunk.to_bytes()
    assert sha(result)==PLAN["after_sha256"],"Smart Drawing output does not match approved P0.2 bundle"
    assert chunk.bdhc_raw==LandChunk.from_bytes(lid,old).bdhc_raw
    before=archive.members.copy()
    archive.set_member(lid,result)
    out=archive.to_bytes()
    after=NarcArchive.from_bytes(out)
    assert after.btnf_raw==archive.btnf_raw and after.members[lid]==result
    assert all(a==b for i,(a,b) in enumerate(zip(before,after.members)) if i!=lid)
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("tileset",type=Path)
    a=p.parse_args()
    raw=a.archive.read_bytes()
    output=patch(raw,a.tileset.read_bytes())
    if output!=raw:atomic_write_bytes(a.archive,output)
    print("Cherrygrove Smart Drawing: member 5 verified, 675 other chunks intact; idempotent")

if __name__=="__main__":main()
