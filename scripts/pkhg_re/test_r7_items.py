"""R7 exploration: exact item balls, one-time Axew, actual BDHC heights.
Use compiled ROM for integrated regression or isolated generated members.
No terrain, player saves, trainer events, or ROM are changed by this test.
"""
import argparse
from collections import deque
import hashlib
from pathlib import Path
import struct
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from test_violet_revision import parse_zone
from plan_field_path import World

R6_HASH="a16e55dbd87ff94f0e611fa8ada4ae708673049a151c6b902bbd6694efa81c75"
FLAGS={1031,1032,1033,1034}
EXPECTED={
 44:[(15,87,0,0,1031,7030,0,0,0,0,0,0,659,339,0)],
 45:[(7,87,0,0,1032,4,0,0,0,0,0,0,613,354,0),
     (8,87,0,0,1033,7019,0,0,0,0,0,0,629,359,0),
     (9,1114,0,0,1034,5,1,0,0,0,0,0,638,340,0)]}
def narc(rom,name):return NARC(rom.getFileByName(name)).files
def p(fmt,*args):return struct.pack("<"+fmt,*args)
def entry(b,i):return 4*i+4+struct.unpack_from("<i",b,4*i)[0]

def check_events(old,actual):
    for raw in old:
        assert not any(obj[4] in FLAGS for obj in parse_zone(raw)[1]),"R6 flag collision"
    for i in (44,45):
        a,b=parse_zone(old[i]),parse_zone(actual[i])
        assert a[0]==b[0] and a[2:]==b[2:],i
        assert b[1]==a[1]+EXPECTED[i],i
    print("Route45/46 exact original event arrays; appended only three item balls and Axew; all trainers/warps unchanged PASS")

def check_flags(scripts):
    # Scan every member for literal direct set/clear/check flag opcodes.
    # These flags are labelled unused hidden-item flags in vanilla.
    for f in FLAGS:
        for opcode in (30,31,32):
            needle=p("HH",opcode,f)
            assert all(needle not in b for b in scripts),(f,opcode)
    print("Flags 1031–1034 absent from all R6 object flags and direct set/clear/check script opcodes PASS")

def simulate_static(blob,outcome,already=False):
    pc=entry(blob,4);cmp=0;flag=already;events=[];vars={}
    def read(fmt):
        nonlocal pc
        result=struct.unpack_from("<"+fmt,blob,pc);pc+=struct.calcsize("<"+fmt);return result
    for _ in range(60):
        op,=read("H")
        if op==2:return flag,events
        if op in (96,97,104,77):continue
        if op==73:
            assert read("H")==(1500,)
        elif op==32:
            assert read("H")==(1034,);cmp=int(flag)
        elif op==28:
            cond,off=read("Bi")
            assert cond==1
            if cmp==1:pc+=off
        elif op==76:
            assert read("HH")== (660,0)
        elif op==589:
            assert read("HHB")== (660,27,0);events.append("battle")
        elif op==683:
            v,=read("H");vars[v]=outcome
        elif op==17:
            v,value=read("HH");cmp=int(vars[v]==value)
        elif op==22:
            off,=read("i");pc+=off
        elif op==30:
            assert read("H")==(1034,);flag=True;events.append("flag")
        elif op==101:
            assert read("H")==(9,);events.append("hide")
        elif op==219:
            events.append("whiteout")
        else:raise AssertionError((op,pc-2))
    raise AssertionError("nonterminating encounter")

def check_scripts(old,new,stock):
    # Header grows by two exports, original script body preserved exactly
    # other than alignment padding at the end of the last old script.
    for i in (0,1):
        assert old[entry(old,i):entry(old,i+1)]==new[entry(new,i):entry(new,i+1)]
    assert old[entry(old,2):].rstrip(b"\0")==new[entry(new,2):entry(new,3)].rstrip(b"\0")
    assert new[entry(new,3):entry(new,4)]==p("9H",41,0x8008,238,41,0x8009,1,20,7255,2)
    # Great Ball / Sitrus exact vanilla wrappers; Hard Stone passes its
    # item+quantity to the same generic stock handler.
    common=entry(stock,255)
    for sid,item in [(7030,3),(7019,158)]:
        at=entry(stock,sid-7000)
        assert struct.unpack_from("<7H",stock,at)==(41,0x8008,item,41,0x8009,1,22)
        assert at+18+struct.unpack_from("<i",stock,at+14)[0]==common
    handler=stock[common:]
    check=handler.index(p("4H",127,0x8004,0x8005,0x800c))
    hide=handler.index(p("2H",101,0x800d))
    grant=handler.index(p("4H",125,0x8004,0x8005,0x800c))
    assert check<hide<grant
    # Verify branches immediately after hasspaceforitem: success jumps to
    # native fanfare+hide+grant; full bag jumps elsewhere and returns without
    # touching the map object. No extra bespoke pickup flag handling.
    after=check+8
    assert handler[after:after+6]==p("HHH",17,0x800c,1)
    cond,rel=struct.unpack_from("<Bi",handler,after+8)
    assert handler[after+6:after+8]==p("H",28) and cond==1
    success=after+13+rel
    assert success<=hide<grant<success+40
    after+=13
    assert handler[after:after+6]==p("HHH",17,0x800c,0)
    cond,rel=struct.unpack_from("<Bi",handler,after+8)
    assert handler[after+6:after+8]==p("H",28) and cond==1
    full=after+13+rel
    assert full>grant
    # Full path buffers item name, displays message4, waits, sets result,
    # then branches to the shared close/release/end. It never executes hide.
    assert p("HB",45,4) in handler[full:full+40]
    assert p("2H",101,0x800d) not in handler[full:full+40]
    for outcome in range(7):
        flag,ev=simulate_static(new,outcome)
        expected=["battle"]+ (["flag","hide"] if outcome in (1,4) else ["whiteout"] if outcome in (2,3) else [])
        assert flag==(outcome in (1,4)) and ev==expected,(outcome,flag,ev)
        assert simulate_static(new,outcome,already=True)==(True,[])
    print("Hard Stone native generic stock handler; Great Ball/Sitrus stock item wrappers; Axew Lv27 all 7 outcomes and already-hidden gate PASS")

def plates(data):
    # HGSS BDHC signature and six size fields; fixed-point plane equation
    # n dot (x,y,z) + d = 0. Tile size 16, origin at map center.
    f=data[data.index(b"BDHC"):]
    np,nn,nc,npl,ns,na=struct.unpack_from("<6H",f,4)
    assert len(f)==16+8*np+12*nn+4*nc+8*npl+8*ns+2*na
    o=16
    points=[tuple(v/4096 for v in t) for t in struct.iter_unpack("<2i",f[o:o+8*np])];o+=8*np
    norms=[tuple(v/4096 for v in t) for t in struct.iter_unpack("<3i",f[o:o+12*nn])];o+=12*nn
    constants=[t[0]/4096 for t in struct.iter_unpack("<i",f[o:o+4*nc])];o+=4*nc
    return [(points[a],points[b],norms[n],constants[c]) for a,b,n,c in struct.iter_unpack("<4H",f[o:o+8*npl])]

def heights(plate,x,z):
    X=(x%32+.5)*16-256;Z=(z%32+.5)*16-256
    return [(-c-nx*X-nz*Z)/ny for (ax,az),(bx,bz),(nx,ny,nz),c in plate
            if min(ax,bx)<=X<=max(ax,bx) and min(az,bz)<=Z<=max(az,bz) and ny]

def check_geometry(path,land):
    w=World(str(path),0)
    a,b,c=map(lambda i:plates(land[i]),(112,113,114))
    for plate,x,z,expected in (
      (a,659,339,48),(a,658,339,48),
      (c,614,352,24),(c,613,354,16),(c,614,354,16),
      (c,627,357,24),(c,629,359,16),(c,628,359,16),
      (b,631,343,32),(b,637,343,112),(b,638,340,112),(b,638,341,112)):
        actual=heights(plate,x,z)
        assert len(actual)==1 and abs(actual[0]-expected)<0.05,(x,z,actual,expected)
    for x in range(632,637):
        assert w.permission(x,343)==0x804c
        assert abs(heights(b,x,343)[0]-(40+16*(x-632)))<0.05
    # Isolated walkable east shelf, including two columns on the adjacent
    # Route45 model, has no walk ingress except the five blocked Climb tiles.
    todo=deque([(638,340)]);seen={(638,340)}
    while todo:
        x,z=todo.popleft()
        for q in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
            if q not in seen and not w.permission(*q)&0x8000:
                assert 636<=q[0]<=642 and 339<=q[1]<=344,("unexpected escape",q)
                seen.add(q);todo.append(q)
    assert seen=={(x,z) for x in range(637,642) for z in range(340,344)}
    for x,z in [(659,339),(613,354),(629,359),(638,340)]:
        assert w.permission(x,z)&0x80ff==0
    print("BDHC: east Axew shelf +112 vs west +32, five ascending Rock Climb tiles; unique isolated walk component. Three item landings flat and adjacent at correct heights PASS")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,required=True)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compiled",type=Path)
    mode.add_argument("--generated-dir",type=Path)
    args=parser.parse_args()
    with args.baseline.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==R6_HASH
    old=NintendoDSRom.fromFile(str(args.baseline))
    es=narc(old,"a/0/3/2");ss=narc(old,"a/0/1/2");land=narc(old,"a/0/6/5")
    check_flags(ss)
    if args.compiled:
        rom=NintendoDSRom.fromFile(str(args.compiled))
        ev=narc(rom,"a/0/3/2");s=narc(rom,"a/0/1/2")
        assert s[141]==ss[141]
        script=s[259];ow=bytes(rom.loadArm9Overlays([131])[131].data)
        for i in (112,113,114):
            assert narc(rom,"a/0/6/5")[i]==land[i]
        assert narc(rom,"a/0/8/1")[957]==narc(old,"a/0/8/1")[957]
    else:
        d=args.generated_dir
        ev=es.copy();ev[44]=(d/"r45.bin").read_bytes();ev[45]=(d/"r46.bin").read_bytes()
        script=(d/"script259.bin").read_bytes();ow=(d/"ow.bin").read_bytes()
    check_events(es,ev);check_scripts(ss[259],script,ss[141])
    # Static Axew uses the same gfx and callback as the ordinary follower.
    assert ow.count(p("3H",1114,957,0x4e27))==1
    assert ow.count(p("3H",3160,957,0x4e27))==1
    assert len(narc(old,"a/0/8/1")[957])>0
    print("Axew static and follower gfx both use existing a081[957] PASS")
    check_geometry(args.baseline,land)

if __name__=="__main__":main()
