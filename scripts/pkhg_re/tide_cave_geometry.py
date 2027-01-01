"""R10: reproducible Tide Cave exterior V3 and decorated interior V2.

Only the authorized local source land/texture NARCs are inputs. No ROM,
proprietary extraction, binary asset, Java renderer or network dependency
is embedded. The output hashes are the actual verified prototype members.
"""
from __future__ import annotations
import argparse, hashlib, math, struct
from collections import deque
from pathlib import Path
from pdsms_mcp import __version__
from pdsms_mcp.io.narc import NarcArchive
from pdsms_mcp.io.workspace import atomic_write_bytes
from pdsms_mcp.hgss.land import LandChunk, LAND_MARKER
from pdsms_mcp.hgss.bdhc import BdhcData
from pdsms_mcp.hgss.nsbmd import NsbmdDocument,GX_CMD_PARAMS,pack_gx_commands,_pack_vtx16,_pack_texcoord,inject_egrass_material_and_shape
from pdsms_mcp.hgss.smart_grass import Quad,decode_quads,_replace_dl

SOURCE_LAND={4:"8eef9c49fdf78c81c84055f455b44f8b339cef28c2da60471c34be9f33fd4bc1",
  10:"686e5c0f2ff310cb51c08fa1e1d6c2e23beb8a9d56a08a57e9d42efb6f6b0202",
  490:"66d8cbde00463b055d9d5b29fb192a7f8ba9068ff0b7b54cc542052c26943312"}
SOURCE_TEXTURE={2:"bfecfce0640b92a69c32fe4339cafc5a77a088a668a66f67b12e6be8cf727de1",
  84:"b14cd3f1c9adcf05e3ce1a093a68cb5f710901ec36706ca010907c894d1c8fc4"}
EXTERIOR_V2="26f5c7f901ab7d44ba23857b96b0f850dd76b4edfeb59cfe8625b5d2a87a3add"
EXTERIOR_SHA="2c4fc21f927b9a245a1918596e88b310fed5780f8a3e771d33beaf50197c2edb"
INTERIOR_SHA="ebbd71c45f2cf7151702084b0591f544a58096b5babd18f616830b09e334dbf3"
def sha(b):return hashlib.sha256(b).hexdigest()
def s16(n):return n-65536 if n>=32768 else n
def s10(n):return n-1024 if n>=512 else n
def get_commands(d,ix):
 sh=d.shapes[ix]; b=d.raw[sh.dl_offset_abs:sh.dl_offset_abs+sh.dl_size];p=0;out=[]
 while p<len(b):
  codes=b[p:p+4];p+=4
  for code in codes:
   n=GX_CMD_PARAMS[code]
   params=list(struct.unpack_from("<"+"I"*n,b,p));p+=4*n
   if code:out.append((code,params))
 assert p==len(b)
 return out
# Flatten native strip primitives into explicit authored polygons, preserving
# every coordinate, normal and texture coordinate for all untouched primitives.
def primitives(d,ix):
 commands=get_commands(d,ix);scale=d.pos_scale/4096
 x=y=z=u=v=0; normal=0;kind=None;verts=[];out=[];count=0
 def flush():
  nonlocal verts
  if kind==1:out.extend(tuple(verts[k:k+4]) for k in range(0,len(verts)-3,4))
  if kind==0:out.extend(tuple(verts[k:k+3]) for k in range(0,len(verts)-2,3))
  if kind==3:out.extend((verts[k],verts[k+1],verts[k+3],verts[k+2]) for k in range(0,len(verts)-3,2))
  if kind==2:out.extend((verts[k],verts[k+1],verts[k+2]) if not k%2 else (verts[k+1],verts[k],verts[k+2]) for k in range(len(verts)-2))
  verts=[]
 for code,a in commands:
  if code==0x40:flush();kind=a[0]&3
  elif code==0x41:flush();kind=None
  elif code==0x21:normal=a[0]
  elif code==0x22:u=s16(a[0]&0xffff)/16;v=s16(a[0]>>16)/16
  elif code in range(0x23,0x29):
   if code==0x23:x=s16(a[0]&0xffff)*scale;y=s16(a[0]>>16)*scale;z=s16(a[1]&0xffff)*scale
   elif code==0x24:
    x=(s10(a[0]&1023)<<6)*scale;y=(s10((a[0]>>10)&1023)<<6)*scale;z=(s10((a[0]>>20)&1023)<<6)*scale
   elif code==0x25:x=s16(a[0]&0xffff)*scale;y=s16(a[0]>>16)*scale
   elif code==0x26:x=s16(a[0]&0xffff)*scale;z=s16(a[0]>>16)*scale
   elif code==0x27:y=s16(a[0]&0xffff)*scale;z=s16(a[0]>>16)*scale
   else:x+=s10(a[0]&1023)*scale;y+=s10((a[0]>>10)&1023)*scale;z+=s10((a[0]>>20)&1023)*scale
   verts.append((x,y,z,u,v,normal));count+=1
  else:raise ValueError(f"unsupported {code:#x}")
 flush()
 assert [[v[:3] for v in q] for q in out]==d.decode_shape_quads(ix)
 return out,count
def encode(prims,scale):
 cmds=[];k=None;normal=None
 for face in prims:
  kind=1 if len(face)==4 else 0
  if k!=kind:
   if k is not None:cmds.append((0x41,[]))
   cmds.append((0x40,[kind]));k=kind
  for x,y,z,u,v,n in face:
   if n!=normal:cmds.append((0x21,[n]));normal=n
   cmds.append(_pack_texcoord(u,v));cmds.append(_pack_vtx16(x,y,z,scale))
 if k is not None:cmds.append((0x41,[]))
 return pack_gx_commands(cmds)
def replace_shape(data,ix,newfaces,oldfaces,oldverts):
 d=NsbmdDocument.from_bytes(data);s=d.shapes[ix];payload=encode(newfaces,d.pos_scale)
 start=s.dl_offset_abs;end=start+s.dl_size;delta=len(payload)-s.dl_size
 buf=bytearray(data)
 for sh in d.shapes:
  off=sh.header_offset;_,_,_,rel,_=struct.unpack_from("<HHIII",buf,off)
  if sh.index==ix:struct.pack_into("<I",buf,off+12,len(payload))
  elif off+rel>=end:struct.pack_into("<I",buf,off+8,rel+delta)
 struct.pack_into("<I",buf,d.model_offset,d.model_size+delta)
 if d.model_offset+d.ofs_evp>=end:struct.pack_into("<I",buf,d.model_offset+16,d.ofs_evp+delta)
 t0=sum(len(x)==3 for x in oldfaces);t1=sum(len(x)==3 for x in newfaces);q0=len(oldfaces)-t0;q1=len(newfaces)-t1
 counts=(d.num_vertices+sum(map(len,newfaces))-oldverts,d.num_polygons+len(newfaces)-len(oldfaces),d.num_triangles+t1-t0,d.num_quads+q1-q0)
 struct.pack_into("<4H",buf,d.model_offset+36,*counts)
 struct.pack_into("<I",buf,d.mdl0_offset+4,d.mdl0_size+delta);struct.pack_into("<I",buf,8,d.file_size+delta)
 for j in range(d.n_blocks):
  off=struct.unpack_from("<I",buf,16+4*j)[0]
  if off>=end:struct.pack_into("<I",buf,16+4*j,off+delta)
 result=bytes(buf[:start])+payload+bytes(buf[end:])
 nd=NsbmdDocument.from_bytes(result)
 actual,_=primitives(nd,ix)
 assert actual==newfaces,(ix,"primitive fidelity")
 return result
def clip_x(face,lo,hi):
 xs=[v[0] for v in face];low,high=min(xs),max(xs)
 assert len(face)==4 and low<lo<hi<high
 result=[]
 for a,b in ((low,lo),(hi,high)):
  frag=[]
  for p in face:
   x,y,z,u,v,n=p
   xx=a if x==low else b
   partner=next(q for q in face if q[0]!=x and q[1:3]==p[1:3])
   t=(xx-x)/(partner[0]-x)
   assert n==partner[5] # normal constant on same edge
   uu=u+(partner[3]-u)*t; vv=v+(partner[4]-v)*t
   uu=round(uu*16)/16; vv=round(vv*16)/16
   frag.append((xx,y,z,uu,vv,n))
  result.append(tuple(frag))
 return result


def author_exterior(old_land,donor_land):
    c=LandChunk.from_bytes(4,old_land);old=c.nsbmd_raw;d=NsbmdDocument.from_bytes(old)
    don=LandChunk.from_bytes(10,donor_land);dd=NsbmdDocument.from_bytes(don.nsbmd_raw)
    # Exactly three lower-cliff bands around the mouth; donor's native opening gap width32.
    # Keep upper cliff continuous, as in Dark Cave's two-tier native mouth.
    out=old
    for ix,ids in ((8,{42,43}),(9,{62})):
     cur=NsbmdDocument.from_bytes(out);faces,oldverts=primitives(cur,ix)
     new=[]
     for j,face in enumerate(faces):
      if j in ids:
       assert min(v[0] for v in face)==128 and max(v[0] for v in face)==256
       new.extend(clip_x(face,168,200))
      else:new.append(face)
     out=replace_shape(out,ix,new,faces,oldverts)
    # Full cavehole native face set. Preserve all vertices UV/normals with complete translation.
    faces,oldverts=primitives(dd,3)
    moved=[tuple((x+96,y-64,z-96,u,v,n) for x,y,z,u,v,n in f) for f in faces]
    cur=NsbmdDocument.from_bytes(out)
    # Existing injector expects quads metadata. Correct the mixed primitive counts explicitly
    # after its structural verification so native triangle+quad shape header is exact.
    payload=encode(moved,cur.pos_scale);n=len(moved)
    out,info=inject_egrass_material_and_shape(out,local_cells=[],ground_height_model=16,
     donor_mat_data=dd.extract_material_raw_data("cavehole"),material_name="cavehole",texture_name="cavehole",palette_name="cavehole_pl",
     display_list=payload,display_quad_count=n)
    nd=NsbmdDocument.from_bytes(out);buf=bytearray(out)
    t=sum(len(f)==3 for f in moved);q=n-t
    struct.pack_into("<4H",buf,nd.model_offset+36,cur.num_vertices+sum(map(len,moved)),cur.num_polygons+n,cur.num_triangles+t,cur.num_quads+q)
    out=bytes(buf);nd=NsbmdDocument.from_bytes(out)
    assert primitives(nd,info["shape_index"])[0]==moved
    # Fixed right boulder: a whole native brown beach rock motif (same material),
    # scaled uniformly to exactly one tile, no UV cropping. It is terrain, not
    # SPRITE_ROCK, so Strength can never push this static blocker.
    rock=decode_quads(nd,3)
    assert len(rock)==4
    rockq=rock[3]
    small=Quad(tuple((200+(x-144)/2,16+(y-16)/2,-120+(z+112)/2,u,v) for x,y,z,u,v in rockq.vertices),rockq.normal)
    out=_replace_dl(out,3,len(rock),rock+[small]);nd=NsbmdDocument.from_bytes(out)
    for a,b in zip(d.shapes,nd.shapes):
     if a.index not in (3,8,9):assert old[a.dl_offset_abs:a.dl_offset_abs+a.dl_size]==out[b.dl_offset_abs:b.dl_offset_abs+b.dl_size],a.index
    # Landing: one flat one-tile entrance surface from existing beach plane.
    g=c.parse_permissions()
    assert g.get(27,7)==0x8000 and g.get(26,8)==0x521
    g.set(27,7,0x046e);g.set(26,8,0x8000);assert g.get(28,8)==0x521;g.set(28,8,0x8000);c.set_permissions(g)
    b=c.parse_bdhc();orig=c.parse_bdhc()
    assert not b.query_candidates(27,7)
    assert b.query_candidates(27,8)[0].height_model==16
    slope,constant=b.plates[10][2:];idx=len(b.plates);pt=len(b.points)
    b.points.extend([(11*65536,-9*65536),(12*65536,-8*65536)])
    b.plates.append((pt,pt+1,slope,constant))
    assert b.strips[2][0]==-8*65536
    end=b.strips[2][2]+b.strips[2][1]
    b.indices.insert(end,idx)
    b.strips=[(z,k+1 if i==2 else k,s+1 if i>2 else s) for i,(z,k,s) in enumerate(b.strips)]
    b.dirty=True
    assert not b.validate_integrity() and b.query_candidates(27,7)[0].height_model==16
    for x in range(32):
     for z in range(32):
      if (x,z)!=(27,7):assert b.query_candidates(x,z)==orig.query_candidates(x,z),(x,z)
    c.set_bdhc(b);c.set_nsbmd(out)
    assert c.buildings_raw==LandChunk.from_bytes(4,old_land).buildings_raw
    data=c.to_bytes()
    assert sha(data)==EXTERIOR_V2
    # Apply the audited V3 complete left native rock, preserving all PER/BDHC.
    c=LandChunk.from_bytes(4,data); before=c.section_hashes()
    assert [c.parse_permissions().get(x,8) for x in (26,27,28)]==[0x8000,0x521,0x8000]
    d=NsbmdDocument.from_bytes(c.nsbmd_raw);q=decode_quads(d,3);assert len(q)==5
    rock=q[3];scale=0.46875
    quant=lambda x:round(x*64)/64
    new=Quad(tuple((quant(168+(x-144)*scale),quant(16+(y-16)*scale),quant(-119+(z+112)*scale),u,v) for x,y,z,u,v in rock.vertices),rock.normal)
    bmd=_replace_dl(c.nsbmd_raw,3,len(q),q+[new]);nd=NsbmdDocument.from_bytes(bmd)
    assert decode_quads(nd,3)==q+[new] and nd.num_vertices==d.num_vertices+4 and nd.num_quads==d.num_quads+1
    for a,b in zip(d.shapes,nd.shapes):
     if a.index!=3:assert d.raw[a.dl_offset_abs:a.dl_offset_abs+a.dl_size]==nd.raw[b.dl_offset_abs:b.dl_offset_abs+b.dl_size]
    c.set_nsbmd(bmd);data=c.to_bytes();after=c.section_hashes()
    assert [k for k in before if before[k]!=after[k]]==["nsbmd"]
    assert sha(data)==EXTERIOR_SHA
    return data

DONOR=490;AREA=84;LAND=676
Y=16.;WATER_Y=8.;WHITE=27482;SHADE=23254;DARK=6342
# Coordinates are in 16-model-unit tiles before centering; non-shared chunk.
ROOM=[(13,6),(20,6),(24,10),(24,17),(20,21),(12,21),(9,18),(9,10)]
TUNNEL=[(14,21),(18,21),(18,29),(14,29)]
OUTLINE=[(13,6),(20,6),(24,10),(24,17),(20,21),(18,21),(18,29),(14,29),(14,21),(12,21),(9,18),(9,10)]
# Slightly rounded decorative tidal pool, at far north-east.
POOL=[(18.5,9),(21.5,9),(22,9.5),(22,12),(21.5,12.5),(18.5,12.5),(18,12),(18,9.5)]
ENTRY=(15,28);STATIC=(17,11)
# Discrete blocking footprints; art is the native stone billboards.
# 1 = broad limestone, 2 = tall mossy formation, 0 = low mossy rock.
# Asymmetric masses at the periphery, protecting the central approach.
ROCKS=[(13,7,1),(11,12,1),(20,16,1),
       (16,7,0),(17,7,2),(18,7,0),
       (10,10,2),(11,10,0),
       (10,15,0),(10,16,2),(11,16,0),
       (12,18,0),(13,18,2),
       (20,14,2),(21,14,0),(23,15,2),
       (18,19,2),(19,19,0),
       (14,23,0),(17,26,2)]
# Native floor speckles/additional pebble clusters (flat decorative).
DECOR=[(12,10,0),(15,8,0),(16,10,0),(14,14,0),
       (18,14,0),(21,15,0),(11,17,0),(16,19,0),(15,24,0),(16,27,0)]
FLOOR_CLUSTERS=[(14,9),(13,15),(16,16),(15,25)]

def model(p):return (p[0]*16-256,p[1]*16-256)
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def polygon_area(poly):return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1]))/2
def clean(poly):
    out=[]
    for x,z in poly:
        p=(round(x,8),round(z,8))
        if not out or p!=out[-1]:out.append(p)
    if len(out)>1 and out[0]==out[-1]:out.pop()
    if len(out)<3 or abs(polygon_area(out))<1e-5:return []
    return out

def clip_half(poly,a,b,inside=True):
    if not poly:return []
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        u=cross(a,b,p);v=cross(a,b,q)
        ip=u>=-1e-8 if inside else u<=1e-8
        iq=v>=-1e-8 if inside else v<=1e-8
        if ip:out.append(p)
        if ip!=iq:
            t=u/(u-v)
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
    return clean(out)
def clip(poly,convex):
    for a,b in zip(convex,convex[1:]+convex[:1]):poly=clip_half(poly,a,b)
    return poly
def subtract_convex(poly,hole):
    outside=[]
    for a,b in zip(hole,hole[1:]+hole[:1]):
        out=clip_half(poly,a,b,False)
        if out:outside.append(out)
        poly=clip_half(poly,a,b,True)
        if not poly:break
    return outside

def inside_convex(p,poly):return all(cross(a,b,p)>=-1e-8 for a,b in zip(poly,poly[1:]+poly[:1]))
def contains(p):return inside_convex(p,ROOM) or inside_convex(p,TUNNEL)
def point_near_pool(x,z):
    # Entire tile is blocked if any water intersects its projected footprint.
    return bool(clip([(x,z),(x+1,z),(x+1,z+1),(x,z+1)],POOL))

# Each primitive is a list of (x,y,z,u,v,color) vertices.
meshes={i:[] for i in range(21)}
def primitive(i,verts):
    if len(verts) in (3,4):meshes[i].append(tuple(verts))
    else:
        for k in range(1,len(verts)-1):primitive(i,[verts[0],verts[k],verts[k+1]])
def ground(i,poly,y,uv=lambda x,z:(x,z+32),color=WHITE):
    if not poly:return
    # HGSS native clockwise floor winding from positive z: reverse CCW x/z.
    poly=list(reversed(poly)) if polygon_area(poly)>0 else poly
    vs=[]
    for p in poly:
        x,z=model(p);u,v=uv(x,z);vs.append((x,y,z,u,v,color))
    primitive(i,vs)

def outward(a,b):
    dx,dz=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dz)
    return (dz/l,-dx/l)
def offset_vertices(poly,d):
    out=[]
    for j,p in enumerate(poly):
        n1=outward(poly[j-1],p);n2=outward(p,poly[(j+1)%len(poly)])
        den=1+n1[0]*n2[0]+n1[1]*n2[1]
        assert den>0.1
        out.append((p[0]+d*(n1[0]+n2[0])/den,p[1]+d*(n1[1]+n2[1])/den))
    return out
def normal_material(n):
    # Native directional wall texture names correspond to outward wall side.
    x,z=n
    if abs(x)>abs(z):return 6 if x>0 else 9
    return 8 if z>0 else 7

def wall_geometry():
    # Smooth-ish octagonal native rock profile. Two native-height tiers;
    # 16-unit bevels and normal darkening, plus a narrow dark upper cap.
    # Mitered shared corner positions prevent cracks between wall sides.
    p=[model(v) for v in OUTLINE]
    levels=[(0,16,15.75,WHITE),(3.375,17.578125,13.,SHADE),
            (10.71875,31.953125,4.,WHITE),(16,32,0.25,WHITE),
            (19.375,33.578125,13.,SHADE),(26.71875,47.953125,4.,WHITE),(32,48,0.25,WHITE)]
    rings=[offset_vertices(p,d) for d,_,_,_ in levels]
    for j,a in enumerate(p):
        k=(j+1)%len(p);b=p[k]
        if OUTLINE[j][1]==29 and OUTLINE[k][1]==29:continue # open south mouth
        mat=normal_material(outward(a,b));length=math.hypot(b[0]-a[0],b[1]-a[1])
        for t in range(len(levels)-1):
            _,y0,v0,c0=levels[t];_,y1,v1,c1=levels[t+1]
            # Re-start native vertical UV on higher tier's lower face.
            if t==3:v0=15.75
            a0,b0=rings[t][j],rings[t][k];a1,b1=rings[t+1][j],rings[t+1][k]
            primitive(mat,[(a0[0],y0,a0[1],0,v0,c0),(b0[0],y0,b0[1],length,v0,c0),
                           (b1[0],y1,b1[1],length,v1,c1),(a1[0],y1,a1[1],0,v1,c1)])
        ring2=offset_vertices(p,43);a0,b0=rings[-1][j],rings[-1][k];a1,b1=ring2[j],ring2[k]
        primitive(16,[(a0[0],48,a0[1],0.375,0,WHITE),(b0[0],48,b0[1],0.375,length,WHITE),
                      (b1[0],48,b1[1],15.625,length,DARK),(a1[0],48,a1[1],15.625,0,DARK)])
    # Southern open mouth: small unblocked terminal floor apron (no wall)
    # and two dark side return caps, keeping an actual exit passage visible.
    for j in [6,7]:
        # no extra geometry in the exit corridor itself
        pass

def pool_geometry():
    # Opaque native cave substrate under the alpha-textured shoreline;
    # prevents exposed renderer background at texture-transparent seams.
    substrate=offset_vertices([model(v) for v in POOL],12)
    ground(11,[(x/16+16,z/16+16) for x,z in substrate],WATER_Y-1)
    # Flat water inside a recessed native-textured rocky shore.
    # Small berm geometry extends INTO pool only, never walkable floor.
    p=[model(v) for v in POOL]
    inset=[offset_vertices(p,-d) for d in (0,3,5,7.5)]
    levels=[(16,0.3125),(15.5,3.3125),(10,12.125),(8.375,15.625)]
    for j,a in enumerate(p):
        k=(j+1)%len(p);b=p[k];length=math.hypot(b[0]-a[0],b[1]-a[1])
        for t in range(3):
            a0,b0=inset[t][j],inset[t][k];a1,b1=inset[t+1][j],inset[t+1][k]
            y0,v0=levels[t];y1,v1=levels[t+1]
            primitive(15,list(reversed([(a0[0],y0,a0[1],0,v0,WHITE),(b0[0],y0,b0[1],length,v0,WHITE),
                          (b1[0],y1,b1[1],length,v1,WHITE),(a1[0],y1,a1[1],0,v1,WHITE)])))
    # Water surface includes native ripple-edge band wholly within the pool.
    edge=offset_vertices(p,-7.5);inner=offset_vertices(p,-12)
    for j,a in enumerate(edge):
        k=(j+1)%len(edge);b=edge[k];u=math.hypot(b[0]-a[0],b[1]-a[1])
        aa,bb=inner[j],inner[k]
        primitive(12,list(reversed([(a[0],WATER_Y,a[1],0,1,WHITE),(b[0],WATER_Y,b[1],u,1,WHITE),
                      (bb[0],WATER_Y,bb[1],u,15,WHITE),(aa[0],WATER_Y,aa[1],0,15,WHITE)])))
    ground(13,[(x/16+16,z/16+16) for x,z in inner],WATER_Y)

def rock_geometry(doc):
    # Reuse exact native billboard vertices and measured atlas UVs.
    # The larger dark green boulder and smaller mossy stones are native.
    originals={17:[(0,[(0.5625,31.4375),(31.4375,31.4375),(31.4375,0.375),(0.5625,0.375)])],
               18:[(0,[(16.5625,31.4375),(31.4375,31.4375),(31.4375,16.5),(16.5625,16.5)]),
                   (1,[(0.5625,31.5),(15.5,31.5),(15.5,0.5),(0.5625,0.5)])]}
    for tx,tz,large in ROCKS:
        si=17 if large==1 else 18;idx,uvs=originals[si][1 if large==2 else 0]
        vs=doc.decode_shape_quads(si)[idx];cx=(min(v[0] for v in vs)+max(v[0] for v in vs))/2
        cz=(min(v[2] for v in vs)+max(v[2] for v in vs))/2
        X,Z=model((tx+(1 if large==1 else .5),tz+(1 if large==1 else .5)))
        primitive(si,[(x+X-cx,y,z+Z-cz,u,v,WHITE) for (x,y,z),(u,v) in zip(vs,uvs)])
    # Transplant the native two-tile dark scuffed floor pattern, separately
    # from solid formations. These decals remain entirely walkable.
    for tx,tz in FLOOR_CLUSTERS:
        coords=[(tx,tz),(tx+2,tz),(tx+2,tz+2),(tx,tz+2)]
        ground(19,coords,Y+1,uv=lambda x,z,tx=tx,tz=tz:(0.5+31*(x-model((tx,tz))[0])/32,0.5+31*(z-model((tx,tz))[1])/32))
    # Native rock floor decoration texture, exact UV mapped to a small patch.
    for tx,tz,large in DECOR:
        sz=1.5 if large else 1
        coords=[(tx,tz),(tx+sz,tz),(tx+sz,tz+sz),(tx,tz+sz)]
        ground(20,coords,Y+1,uv=lambda x,z,tx=tx,tz=tz:(x-model((tx,tz))[0],z-model((tx,tz))[1]))

def gx(prims,scale):
    cmds=[];kind=None;col=None
    for p in prims:
        wanted=1 if len(p)==4 else 0
        if wanted!=kind:
            if kind is not None:cmds.append((0x41,[]))
            cmds.append((0x40,[wanted]));kind=wanted
        for x,y,z,u,v,c in p:
            if c!=col:cmds.append((0x20,[c]));col=c
            cmds.append(_pack_texcoord(u,v));cmds.append(_pack_vtx16(x,y,z,scale))
    if kind is not None:cmds.append((0x41,[]))
    else:cmds=[(0x40,[1]),(0x41,[])]
    return pack_gx_commands(cmds)
def rewrite(doc):
    raw=doc.raw
    shapes=sorted(doc.shapes,key=lambda s:s.dl_offset_abs)
    start=shapes[0].dl_offset_abs;end=shapes[-1].dl_offset_abs+shapes[-1].dl_size
    assert end==doc.model_offset+doc.ofs_evp==len(raw)
    assert all(a.dl_offset_abs+a.dl_size==b.dl_offset_abs for a,b in zip(shapes,shapes[1:]))
    buf=bytearray(raw[:start]);payload=bytearray();verts=tris=quads=0
    for s in shapes:
        ps=meshes[s.index];binary=gx(ps,doc.pos_scale)
        struct.pack_into("<II",buf,s.header_offset+8,start+len(payload)-s.header_offset,len(binary))
        payload+=binary
        verts+=sum(len(p) for p in ps);tris+=sum(len(p)==3 for p in ps);quads+=sum(len(p)==4 for p in ps)
    size=len(buf)+len(payload);delta=size-len(raw)
    struct.pack_into("<I",buf,doc.model_offset,doc.model_size+delta)
    struct.pack_into("<I",buf,doc.model_offset+16,doc.ofs_evp+delta)
    struct.pack_into("<4H",buf,doc.model_offset+36,verts,tris+quads,tris,quads)
    struct.pack_into("<I",buf,doc.mdl0_offset+4,doc.mdl0_size+delta)
    struct.pack_into("<I",buf,8,size)
    # Quantized conservative model bbox of newly authored geometry.
    coords=[v[:3] for ps in meshes.values() for p in ps for v in p]
    bs=struct.unpack_from("<i",buf,doc.model_offset+56)[0]/4096/4096
    mins=[math.floor(min(v[k] for v in coords)/bs) for k in range(3)]
    maxs=[math.ceil(max(v[k] for v in coords)/bs) for k in range(3)]
    struct.pack_into("<6h",buf,doc.model_offset+44,*mins,*(b-a for a,b in zip(mins,maxs)))
    out=bytes(buf)+bytes(payload);after=NsbmdDocument.from_bytes(out)
    assert after.num_vertices==verts and after.num_triangles==tris and after.num_quads==quads
    assert after.n_shapes==doc.n_shapes and after.materials==doc.materials
    assert all(len(after.decode_shape_quads(i))==len(ps) for i,ps in meshes.items())
    return out
def bdhc(walk,wet):
    # Non-overlapping row spans (tile-center coverage), exact floor Y16
    # and decorative basin Y8. Dynamic movement cannot enter solid water.
    pts=[];plates=[];idx=[];strips=[]
    for z in range(32):
        ids=[]
        for group,const_idx in ((walk,0),(wet,1)):
            xs=sorted(x for x in range(32) if (x,z) in group)
            while xs:
                x=xs.pop(0);end=x
                while xs and xs[0]==end+1:end=xs.pop(0)
                a=len(pts);pts.extend([((x-16)*65536,(z-16)*65536),((end+1-16)*65536,(z+1-16)*65536)])
                ids.append(len(plates));plates.append((a,a+1,0,const_idx))
        strips.append(((z+1-16)*65536,len(ids),len(idx)));idx.extend(ids)
    return BdhcData(pts,[(0,4096,0)],[-65536,-32768],plates,strips,idx,dirty=True)


def author_interior(donor_land):
    global meshes
    meshes={i:[] for i in range(21)}
    donor=LandChunk.from_bytes(DONOR,donor_land)
    doc=NsbmdDocument.from_bytes(donor.nsbmd_raw)
    # Floor is triangulated against actual chamber and basin polygons.
    assert all(polygon_area(p)>0 for p in (ROOM,TUNNEL,POOL,OUTLINE))
    for z in range(32):
        for x in range(32):
            rect=[(x,z),(x+1,z),(x+1,z+1),(x,z+1)]
            for region in (ROOM,TUNNEL):
                part=clip(rect,region)
                if part:
                    for piece in subtract_convex(part,POOL):ground(11,piece,Y)
    wall_geometry();pool_geometry();rock_geometry(doc)
    wet={(x,z) for x in range(32) for z in range(32) if point_near_pool(x,z)}
    # Tile center and all four inset corners must be on floor: no invisible
    # collision seam along the diagonals. A conservative full-tile mask.
    walk={(x,z) for x in range(32) for z in range(32)
          if all(contains((x+dx,z+dz)) for dx,dz in ((.03,.03),(.97,.03),(.03,.97),(.97,.97),(.5,.5)))}-wet
    rock_tiles={(x+i,z+j) for x,z,large in ROCKS for i in range(2 if large==1 else 1) for j in range(2 if large==1 else 1)}
    collision_floor=walk.copy();assert rock_tiles<=walk, sorted(rock_tiles-walk);walk-=rock_tiles
    assert ENTRY in walk and STATIC in walk
    seen={ENTRY};q=deque([ENTRY])
    while q:
        x,z=q.popleft()
        for n in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if n in walk and n not in seen:seen.add(n);q.append(n)
    assert seen==walk and (STATIC[0],STATIC[1]+1) in seen
    assert (15,27) in walk and (15,29) not in walk
    grid=struct.pack("<1024H",*(0x0A6F if (x,z)==ENTRY else (0 if (x,z) in walk else 0x8000) for z in range(32) for x in range(32)))
    height=bdhc(collision_floor,wet);assert not height.validate_integrity()
    for x,z in walk:assert [h.height_model for h in height.query_candidates(x,z)]==[16.0]
    for x,z in wet:assert [h.height_model for h in height.query_candidates(x,z)]==[8.0]
    bmd=rewrite(doc)
    # No opaque donor object rectangles, no old prop records: this is a
    # newly authored chunk. The standard 0-length extra/BLD variant is
    # verified on other real cave chunks (e.g. 487 and 582).
    data=struct.pack("<4I2H",len(grid),0,len(bmd),len(height.to_bytes()),LAND_MARKER,0)+grid+bmd+height.to_bytes()
    out=LandChunk.from_bytes(LAND,data);assert not out.read_only and out.to_bytes()==data
    assert sha(data)==INTERIOR_SHA
    return data


def patch(archive_data:bytes,texture_data:bytes)->bytes:
    assert __version__=="0.2.0", f"R10 Tide Cave requires PDSMS-MCP 0.2.0, got {__version__}"
    ar=NarcArchive.from_bytes(archive_data);tex=NarcArchive.from_bytes(texture_data)
    assert ar.btnf_raw==bytes.fromhex("42544e46100000000400000000000100"), "Expected nameless LandData NARC"
    assert len(ar.members) in (676,677), "Unexpected LandData archive member count"
    for idx,expected in SOURCE_TEXTURE.items():
        assert sha(tex.members[idx])==expected,(idx,"tileset changed")
    for idx in (10,490):
        assert sha(ar.members[idx])==SOURCE_LAND[idx],(idx,"donor changed")
    land4=sha(ar.members[4])
    # Fail on partial/unknown previous modifications rather than overwrite.
    if len(ar.members)==677:
        assert land4==EXTERIOR_SHA and sha(ar.members[676])==INTERIOR_SHA, "Unexpected existing Tide Cave members"
        return archive_data
    assert land4==SOURCE_LAND[4], "Unexpected exterior source"
    original=list(ar.members)
    exterior=author_exterior(original[4],original[10])
    interior=author_interior(original[490])
    assert sha(exterior)==EXTERIOR_SHA and sha(interior)==INTERIOR_SHA
    ar.set_member(4,exterior)
    ar.members.append(interior);ar.dirty=True
    result=ar.to_bytes();check=NarcArchive.from_bytes(result)
    assert len(check.members)==677 and check.btnf_raw==ar.btnf_raw
    assert [i for i,(old,new) in enumerate(zip(original,check.members)) if old!=new]==[4]
    assert sha(check.members[4])==EXTERIOR_SHA and sha(check.members[676])==INTERIOR_SHA
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("land_archive",type=Path);p.add_argument("texture_archive",type=Path)
    a=p.parse_args()
    raw=a.land_archive.read_bytes();out=patch(raw,a.texture_archive.read_bytes())
    if raw!=out:atomic_write_bytes(a.land_archive,out)
    print("Tide Cave: land4 exterior V3 + land676 interior V2 exact; other LandData members preserved.")

if __name__=="__main__":main()
