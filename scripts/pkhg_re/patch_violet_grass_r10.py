"""R10: regenerate Violet's cross-seam L clearing with intact native tree faces.
PDSMS 0.2.0 exact private preview recipe, no extracted assets in source.
"""
import argparse
import hashlib
import json
from pathlib import Path
from pdsms_mcp import __version__
from pdsms_mcp.io.narc import NarcArchive
from pdsms_mcp.io.nds import NdsRom
from pdsms_mcp.io.workspace import atomic_write_bytes
from pdsms_mcp.hgss.land import LandChunk
from pdsms_mcp.hgss.nsbmd import NsbmdDocument,inject_egrass_material_and_shape,_merge_cells_to_rectangles
from pdsms_mcp.hgss.smart_grass import Quad,decode_quads,_replace_dl,_display,make_quad,_mat_data,_contour_quads,motif,CORE,CONTOURS

PLAN=json.loads(Path(__file__).with_name("r10_violet_terrain.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def translate(q,dx,dz):return Quad(tuple((x+dx,y,z+dz,u,v) for x,y,z,u,v in q.vertices),q.normal)
def shape(data,index,fn):
 old=decode_quads(NsbmdDocument.from_bytes(data),index);return _replace_dl(data,index,len(old),fn(old))
def inject(data,name,qs,donor,texture=None,pal=None):
 d=NsbmdDocument.from_bytes(data)
 texture=texture or name;pal=pal or name+"_pl"
 return inject_egrass_material_and_shape(data,local_cells=[],ground_height_model=48,
   donor_mat_data=donor,material_name=name,texture_name=texture,palette_name=pal,
   display_list=_display(qs,d.pos_scale),display_quad_count=len(qs))[0]

def carve(originals):
    outputs={}
    # Global half-tile mask anchored at world x480,z224. Cross-seam pattern chosen once.
    grass_world={(x,z) for x in range(506,510) for z in range(254,258)}|{(x,z) for x in range(508,510) for z in (258,259)}
    mask={(2*(x-480)+i,2*(z-224)+j) for x,z in grass_world for i in (0,1) for j in (0,1)}
    halo={(x+i,z+j) for x,z in mask for i in (-1,0,1) for j in (-1,0,1)}
    patterns={p:m for p in halo if (m:=motif(mask,*p))}
    # Verify no interior edge appears on the two sides of the seam.
    assert all((x,z) not in patterns for x in range(52,60) for z in (63,64))
    results={}
    for i,origin_z,floor_ix,floor_q,front_ix,front_remove,rear_ix,rear_remove,zrows,donors in (
     (22,224,1,28,15,(8,),16,(61,),range(30,32),[(9,0,0)]),
     (24,256,8,21,11,(23,24,25),12,(27,28,29),range(0,6),[(26,1,j) for j in (35,36,37)])
    ):
     c=LandChunk.from_bytes(i, originals[i]);old=c.nsbmd_raw
     d=NsbmdDocument.from_bytes(old)
     cleared={(x,z) for x in range(26,30) for z in zrows}
     half={(2*x+dx,2*z+dz) for x,z in cleared for dx in (0,1) for dz in (0,1)}
     def cut_floor(qs):
      q=qs[floor_q]
      assert half<=q.cells(0)
      return qs[:floor_q]+q.clipped(q.cells(0)-half,0)+qs[floor_q+1:]
     out=shape(old,floor_ix,cut_floor)
     # Each original outer front is already a full single tree, only at X144..208.
     # Translate it +64 units to the retained x30..31 footprint: exact same model scale/UV/Y/Z.
     front=decode_quads(d,front_ix)
     full=[]
     for j in front_remove:
      q=front[j]
      assert min(v[0] for v in q.vertices)==144 and max(v[0] for v in q.vertices)==208
      assert {v[3] for v in q.vertices}=={0,64}
      full.append(translate(q,64,0))
     out=shape(out,front_ix,lambda qs:[v for j,v in enumerate(qs) if j not in front_remove]+full)
     out=shape(out,rear_ix,lambda qs:[v for j,v in enumerate(qs) if j not in rear_remove])
     # Native lawn phase UV x,z+32.
     z0,z1=min(zrows),max(zrows)
     lawn=make_quad(52,z0*2,59,z1*2+1,48,0,160,(z0*16-256)+32)
     if i==22:
      out=shape(out,2,lambda qs:qs+[lawn])
     else:
      cur=NsbmdDocument.from_bytes(out)
      out=inject(out,"aa_grass01",[lawn],cur.extract_material_raw_data("aa_grass01"),"grass01gs","grass01")
     tiles={(x-480,z-origin_z) for x,z in grass_world if origin_z<=z<origin_z+32}
     local_patterns={(x,z-2*(origin_z-224)):m for (x,z),m in patterns.items() if 2*(origin_z-224)<=z<2*(origin_z-224)+64}
     core=[make_quad(2*x,2*z,2*X+1,2*Z+1,50,2,0,0) for x,z,X,Z in _merge_cells_to_rectangles(sorted(tiles))]
     contours=_contour_quads(local_patterns,50,2,0x7fc00)
     for name,qs in [(CORE,core)]+[(n,contours[n]) for n in CONTOURS]:
      if qs:out=inject(out,name,qs,_mat_data(name))
     grid=c.parse_permissions()
     for x,z in cleared|({(25,5)} if i==24 else set()):
      assert grid.get(x,z)==0x8006
      grid.set(x,z,0x0400)
     for x,z in tiles:grid.set(x,z,2)
     c.set_permissions(grid);c.set_nsbmd(out)
     assert c.bdhc_raw==LandChunk.from_bytes(i,originals[i]).bdhc_raw and c.buildings_raw==LandChunk.from_bytes(i,originals[i]).buildings_raw
     data=c.to_bytes();nd=NsbmdDocument.from_bytes(out)
     assert sha(data)==PLAN["chunks"][str(i)]["after"]
     outputs[i]=data
     # Exact unchanged original shape payloads beyond approved forest/lawn indices.
     for a,b in zip(d.shapes,nd.shapes):
      if a.index not in ({floor_ix,front_ix,rear_ix,2} if i==22 else {floor_ix,front_ix,rear_ix}):
       assert old[a.dl_offset_abs:a.dl_offset_abs+a.dl_size]==out[b.dl_offset_abs:b.dl_offset_abs+b.dl_size],(i,a.index)

    return outputs

def patch(archive_data, texture_data, base_rom=None):
    assert __version__=="0.2.0"
    ar=NarcArchive.from_bytes(archive_data)
    tex=NarcArchive.from_bytes(texture_data)
    assert len(ar.members)>=676 and sha(tex.members[3])==PLAN["tex_sha256"]
    originals={}
    for i in (22,24):
        row=PLAN["chunks"][str(i)]
        digest=sha(ar.members[i])
        if digest==row["before"]:
            originals[i]=ar.members[i]
        elif digest==row["after"] or (i==24 and digest==PLAN["r9_member24"]):
            if base_rom is not None:
                src=NarcArchive.from_bytes(NdsRom(base_rom).read_file("a/0/6/5"))
                originals[i]=src.members[i]
            elif all(sha(ar.members[j])==PLAN["chunks"][str(j)]["after"] for j in (22,24)):
                return archive_data
            else:
                raise ValueError("Incremental Violet patch needs --base-rom with original ROM")
        else:
            raise ValueError(f"Unexpected land {i} SHA256: {digest}")
        assert sha(originals[i])==row["before"]
    outputs=carve(originals)
    before=list(ar.members)
    if all(before[i]==outputs[i] for i in outputs):
        return archive_data
    for i,data in outputs.items():
        ar.set_member(i,data)
    result=ar.to_bytes()
    after=NarcArchive.from_bytes(result)
    assert after.btnf_raw==ar.btnf_raw
    assert after.members==[outputs.get(i,data) for i,data in enumerate(before)]
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path);p.add_argument("tileset",type=Path)
    p.add_argument("--base-rom",type=Path,help="Original user ROM: required for R9 incremental upgrade")
    a=p.parse_args()
    raw=a.archive.read_bytes()
    out=patch(raw,a.tileset.read_bytes(),a.base_rom)
    if out!=raw:atomic_write_bytes(a.archive,out)
    print("Violet R10: land22/24 exact, 20 grass tiles, complete front trees and cross-seam contours.")
if __name__=="__main__":main()
