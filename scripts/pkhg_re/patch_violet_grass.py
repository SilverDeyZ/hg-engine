"""R9: carve a small post-Rock-Smash clearing in Violet City's flat land 24.
The native tree meshes are terrain display lists, not standalone props.
Exact input/output hashes, affine UV cropping and native PDSMS Smart Drawing
make this reproducible without committing proprietary binary assets.
"""
import argparse
import hashlib
import json
from pathlib import Path
from pdsms_mcp import __version__
from pdsms_mcp.hgss.land import LandChunk
from pdsms_mcp.hgss.nsbmd import NsbmdDocument, inject_egrass_material_and_shape
from pdsms_mcp.hgss.smart_grass import (
    Quad, decode_quads, _replace_dl, _display, make_quad, edit_smart_grass
)
from pdsms_mcp.io.narc import NarcArchive
from pdsms_mcp.io.workspace import atomic_write_bytes

PLAN=json.loads(Path(__file__).with_name("r9_violet.json").read_text())["terrain"]
def sha(v):return hashlib.sha256(v).hexdigest()

def carve(old):
    assert __version__=="0.2.0"
    assert sha(old)==PLAN["before_sha256"]
    c=LandChunk.from_bytes(24,old)
    original=c.nsbmd_raw
    d=NsbmdDocument.from_bytes(original)
    assert d.n_nodes==1 and d.num_vertices==854
    assert [(d.shapes[i].material_name) for i in (8,11,12)]==["tree01_un","tree01","tree01_re"]
    cleared={(x,z) for x in range(26,30) for z in range(2,6)}
    half={(2*x+dx,2*z+dz) for x,z in cleared for dx in (0,1) for dz in (0,1)}
    # Remove exactly the area from the native horizontal forest-floor quad.
    q=decode_quads(d,8); assert len(q)==22 and half <= q[21].cells(0)
    floor=q[:21]+q[21].clipped(q[21].cells(0)-half,0)+q[22:]
    out=_replace_dl(original,8,len(q),floor)
    # Two front tree strips; retain all other original quads.
    d2=NsbmdDocument.from_bytes(out);q=decode_quads(d2,11);assert len(q)==28
    out=_replace_dl(out,11,len(q),[v for i,v in enumerate(q) if i not in (23,24)])
    # Retain the outer right-hand tree wall. Clip the inner half of the two
    # rear strips at world X=510, with exact interpolation of the native UV.
    d2=NsbmdDocument.from_bytes(out);q=decode_quads(d2,12);assert len(q)==31
    def crop_east(quad):
        xs=[v[0] for v in quad.vertices];lim=224.0
        assert min(xs)==192.0 and max(xs)==256.0
        vs=[]
        for x,y,z,u,v in quad.vertices:
            if x<lim:
                partner=next(p for p in quad.vertices if p[0]==256.0 and p[1]==y and p[2]==z)
                u=u+(partner[3]-u)*(lim-x)/(partner[0]-x);x=lim
            vs.append((x,y,z,u,v))
        return Quad(tuple(vs),quad.normal)
    out=_replace_dl(out,12,len(q),[crop_east(v) if i in (27,28) else v for i,v in enumerate(q)])
    # Reuse the native lawn material, not an imported texture.
    d2=NsbmdDocument.from_bytes(out)
    lawn=make_quad(52,4,59,11,48.0,0,0,0)
    out,info=inject_egrass_material_and_shape(out,local_cells=[],ground_height_model=48.0,
        donor_mat_data=d2.extract_material_raw_data("aa_grass01"),material_name="aa_grass01",
        texture_name="grass01gs",palette_name="grass01",
        display_list=_display([lawn],d2.pos_scale),display_quad_count=1)
    assert not info["injected_material"] and info["shape_index"]==15
    # 3×2, with a 1-tile lawn halo. The west halo is the original corridor.
    grass=[(x,z) for x in range(26,29) for z in (3,4)]
    out,info=edit_smart_grass(out,local_cells=grass,ground_height_model=48.0,existing_cells=set())
    assert info["contour_quads"]=={"egrass_u":2,"egrass_v":2,"egrass_ro":4,"egrass_ri":0}
    assert info["core_tiles"]==6
    nd=NsbmdDocument.from_bytes(out)
    assert len(nd.shapes)==20 and nd.num_vertices==890
    for a,b in zip(d.shapes,nd.shapes):
        if a.index not in (8,11,12):
            assert original[a.dl_offset_abs:a.dl_offset_abs+a.dl_size]==out[b.dl_offset_abs:b.dl_offset_abs+b.dl_size]
    grid=c.parse_permissions()
    # Original corridor already has ordinary lawn except (505,261), which
    # lies inside the tree footprint cleared above. It is only reachable
    # from the Rock-Smash-side component; keep south/east/north walls solid.
    for x,z in cleared|{(25,5)}:
        assert grid.get(x,z)==0x8006
        grid.set(x,z,0x0400)
    for x,z in grass:grid.set(x,z,0x0002)
    c.set_permissions(grid);c.set_nsbmd(out)
    pristine=LandChunk.from_bytes(24,old)
    assert c.bdhc_raw==pristine.bdhc_raw and c.buildings_raw==pristine.buildings_raw
    return c.to_bytes()

def patch(archive_data:bytes,texture_data:bytes)->bytes:
    ar=NarcArchive.from_bytes(archive_data);tex=NarcArchive.from_bytes(texture_data)
    assert len(ar.members)==676 and sha(tex.members[3])==PLAN["tex_sha256"]
    old=ar.members[24]
    if sha(old)==PLAN["after_sha256"]:return archive_data
    edited=carve(old)
    assert sha(edited)==PLAN["after_sha256"]
    prev=list(ar.members);ar.set_member(24,edited)
    result=ar.to_bytes();new=NarcArchive.from_bytes(result)
    assert new.btnf_raw==ar.btnf_raw
    assert [i for i,(a,b) in enumerate(zip(prev,new.members)) if a!=b]==[24]
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("archive",type=Path);p.add_argument("tileset",type=Path)
    a=p.parse_args();raw=a.archive.read_bytes();out=patch(raw,a.tileset.read_bytes())
    if out!=raw:atomic_write_bytes(a.archive,out)
    print("Violet clearing: member 24 exact, native lawn + Smart Drawing, 675 other members intact.")
if __name__=="__main__":main()
