"""R5 exact event, party and executable assembled fossil script regression."""
import argparse
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from test_violet_revision import parse_zone
from plan_field_path import World
from test_r4_route30 import R5_ROUTE32, revised_party

GROUPS=[
 [(101,0,138),(102,0,140),(103,0,142)],
 [(99,0,345),(100,0,347),(104,0,410),(105,0,408)],
 [(572,0,614),(573,0,616),(710,0,746),(711,0,748)],
 [(1105,1107,930),(1105,1108,931),(1106,1107,932),(1106,1108,933)]
]
RESULT=0x800C

def rows(r,path):return NARC(r.getFileByName(path)).files
def entry(b,i):return 4*i+4+struct.unpack_from("<i",b,4*i)[0]

def simulate(b,index,choices=(),bag=None,party=5,grant=True,pending=0):
    pc=entry(b,index);v={0x407F:pending};cmp=0;items=dict(bag or {});gifts=[];messages=[];menu=[];choices=iter(choices);n=party
    def read(fmt):
        nonlocal pc
        s=struct.Struct("<"+fmt);d=s.unpack_from(b,pc);pc+=s.size;return d
    def val(x):return v.get(x,0) if x>=0x4000 else x
    for _ in range(400):
        op,=read("H")
        if op==2:return items,gifts,messages,v[0x407F]
        if op in (50,53,79,96,97,104,746,747):pass
        elif op in (73,78,420):read("H")
        elif op==45:messages.append(read("B")[0])
        elif op==41:
            x,y=read("HH");v[x]=y
        elif op==17:
            x,y=read("HH");cmp=(val(x)>y)-(val(x)<y)
        elif op==18:
            x,y=read("HH");cmp=(val(x)>val(y))-(val(x)<val(y))
        elif op==22:
            offset,=read("i");pc+=offset
        elif op==28:
            cond,offset=read("Bi")
            if (cmp<0,cmp==0,cmp>0,cmp<=0,cmp>=0,cmp!=0)[cond]:pc+=offset
        elif op==128:
            x,qty,dst=read("HHH");v[dst]=int(items.get(val(x),0)>=val(qty))
        elif op==126:
            x,qty,dst=read("HHH");x=val(x);qty=val(qty)
            assert items.get(x,0)>=qty,(x,qty,items)
            items[x]-=qty;v[dst]=1
        elif op==332:
            dst,=read("H");v[dst]=n
        elif op==137:
            species,lvl,held,form,ability,dst=read("6H")
            assert val(held)==val(form)==val(ability)==0
            ok=grant and n<6;v[dst]=int(ok)
            if ok:gifts.append((val(species),val(lvl)));n+=1
        elif op==190:read("B")
        elif op==202:read("BHHB")
        elif op==748:
            dst,=read("H");v[dst]=next(choices)
        elif op==750:
            *_,dst=read("4BH");menu=[];menu_dest=dst
        elif op==751:
            msg,_unused,value=read("HHH");menu.append(value)
        elif op==752:
            choice=next(choices);assert choice in menu or choice in (255,0xfffe), (choice,menu)
            v[menu_dest]=choice
        elif op==784:read("BB")
        else:raise AssertionError((op,hex(pc-2)))
    raise AssertionError("Runaway fossil script")

def verify_service(b,index,level,base,legacy=False):
    count=0
    for gi,group in enumerate(GROUPS):
        for j,(a,second,sp) in enumerate(group):
            supply={a:2}
            if second:supply[second]=2
            expected=dict(supply);expected[a]-=1
            if second:expected[second]-=1
            choices=(gi+1,j+10,0)
            for opts in ({}, {"party":6}, {"grant":False}):
                result=simulate(b,index,choices,supply,**opts)
                success=not opts
                assert result[0]==(expected if success else supply)
                assert result[1]==([(sp,level)] if success else [])
                assert result[2][-1]==base+(10 if success else 9 if "party" in opts else 12)
                count+=1
            result=simulate(b,index,(gi+1,j+10,1),supply)
            assert result[0]==supply and not result[1] and result[2][-1]==base+11
            count+=1
            for absent in (a,second) if second else (a,):
                missing=dict(supply);missing[absent]=0
                result=simulate(b,index,(gi+1,j+10),missing)
                assert result[0]==missing and not result[1] and result[2][-1]==base+8
                count+=1
    for cancel in (0,255,0xfffe):
        result=simulate(b,index,(cancel,),{101:1})
        assert result[0]=={101:1} and not result[1]
        result=simulate(b,index,(1,1,cancel),{101:1})
        assert result[0]=={101:1} and not result[1] # Back, cancel
        count+=2
    if legacy:
        for sp in (138,140,142,345,347,408,410):
            r=simulate(b,index,(1,),{},pending=sp)
            assert r[0]=={} and r[1]==[(sp,20)] and r[3]==0
            r=simulate(b,index,(),{},party=6,pending=sp)
            assert r[0]=={} and not r[1] and r[3]==sp
            r=simulate(b,index,(),{},grant=False,pending=sp)
            assert r[0]=={} and not r[1] and r[3]==sp
            count+=3
    print(f"{count} exact bytecode fossil transactions / cancel/back/missing/full/failure, level {level}")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",type=Path,required=True)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument("--compiled",type=Path);g.add_argument("--static-dir",type=Path);a=p.parse_args()
    old=NintendoDSRom.fromFile(str(a.baseline));e=rows(old,"a/0/3/2");s=rows(old,"a/0/1/2")
    if a.compiled:
        new=NintendoDSRom.fromFile(str(a.compiled));new_e=rows(new,"a/0/3/2");new_s=rows(new,"a/0/1/2")
        route,research=new_e[33],new_e[292];alph,pewter=new_s[38],new_s[755]
        h0=rows(old,"a/0/5/5");p0=rows(old,"a/0/5/6");p1=rows(new,"a/0/5/6")
        for i,(before,after) in enumerate(zip(p0,p1)):
            if i in R5_ROUTE32:assert after==revised_party(i,before,h0[i])
        assert new_e[424]==e[424]
    else:
        d=a.static_dir
        route=(d/"033_R32.bin").read_bytes();research=(d/"292_D24R0102.bin").read_bytes()
        alph=(d/"00038_D24R0102.bin").read_bytes();pewter=(d/"00755_T03R0101.bin").read_bytes()
    before=parse_zone(e[33]);after=parse_zone(route)
    assert before[0]==after[0] and before[2:]==after[2:]
    tree,=[o for o in before[1] if o[0]==2];assert tree[1]==86 and tree[12:14]==(462,320)
    assert after[1]==[o for o in before[1] if o[0]!=2]
    before=parse_zone(e[292]);after=parse_zone(research)
    assert before[0]==after[0] and before[2:]==after[2:]
    assert after[1]==before[1]+[(3,338,15,0,0,7,3,0,0,0,0,0,2,6,0)]
    w=World(str(a.baseline),273)
    assert w.permission(2,6)==0x600
    w.find((4,11),(3,6),{(1,4),(9,7),(8,4),(2,6)})
    print("Route32 removed only CUT shrub; all trainers/warps/bgs and Rock Smash rock retained; Alph researcher reachable")
    # Alph original 6 exports relocated +4 by new export; area bytecode
    # remains exactly unchanged before newly appended routine.
    assert [entry(alph,i)-entry(s[38],i) for i in range(6)]==[4]*6
    last=entry(alph,6);start=entry(alph,5)
    original=s[38][entry(s[38],5):]
    assert alph[start:start+len(original)]==original
    # The replacement fossil service is the only changed original export.
    # All later scripts are coherently relocated preserving alignment.
    order=sorted(range(20),key=lambda i:entry(s[755],i))
    for i,j in zip(order,order[1:]):
        if i==1:continue
        assert s[755][entry(s[755],i):entry(s[755],j)]==pewter[entry(pewter,i):entry(pewter,j)],i
    tail=s[755][entry(s[755],order[-1]):]
    assert pewter[entry(pewter,order[-1]):entry(pewter,order[-1])+len(tail)]==tail
    verify_service(alph,6,15,25)
    verify_service(pewter,1,20,30,legacy=True)
if __name__=="__main__":main()

