"""Regression tests for FF-R11--16; can run on assembled members or integrated ROM.

The script interpreter below checks exact assembled bytecode branches, not
emulator behavior, so UI and native-save tests still have to be done in game.
"""
import argparse
import json
import struct
from pathlib import Path
from ndspy.narc import NARC
from ndspy.rom import NintendoDSRom
from ndspy.codeCompression import decompress
from patch_violet_trade import ORIGINAL, REVISED, replace

U16 = "<H"
RESULT = 0x800C
STONES = (84,83,82,80,81,85,849,107)
EVENTS = {30:"030_R29",32:"032_R31",70:"070_T22",151:"151_D15R0103",154:"154_T22R0301"}


def narc(rom, path):
    return NARC(rom.getFileByName(path)).files


def parse_zone(b):
    off=0; parts=[]
    for fmt in ("<HHIIII","<HHHHHHhHHHhhHHl","<HHHHL","<8H"):
        n,=struct.unpack_from("<I",b,off);off+=4
        z=struct.Struct(fmt); rows=[]
        for _ in range(n):
            rows.append(z.unpack_from(b,off));off+=z.size
        parts.append(rows)
    assert not b[off:] or not any(b[off:]), b[off:]
    return parts


from r9_violet_events import apply as violet_npc_delta

def verify_events(old, new, allow_dedenne, r3_items=False):
    plan=json.loads(Path(__file__).with_name("r3_items.json").read_text()) if r3_items else {"drops":[]}
    for e in EVENTS:
        before=parse_zone(old[e]);after=parse_zone(new[e])
        assert before[0]==after[0] and before[2:]==after[2:], e
        objs=before[1].copy()
        if e==30:
            objs=[x for x in objs if x[0] not in (4,5)]
            if allow_dedenne:
                # The independently revised opening may change the static
                # Marill sprite to Dedenne on this same event member.
                idx=next(i for i,x in enumerate(objs) if x[0]==7)
                entry=next(x for x in after[1] if x[0]==7)
                objs[idx]=(objs[idx][0],entry[1],*objs[idx][2:])
        if e==30 and r3_items:
            # R8 reuses the four permanent Route29 NPCs. Only their sprite
            # tags change; the Hiker's nonblocking Phanpy is appended below.
            npc_tags={0:338,1:333,2:41,3:45}
            objs=[(o[0],npc_tags[o[0]],*o[2:]) if o[0] in npc_tags else o for o in objs]
        if e==32:
            objs=[x for x in objs if x[0] not in (1,3)]
        if e in (70,154):
            i=next(i for i,x in enumerate(objs) if x[0]==(2 if e==70 else 0))
            assert objs[i][1]==332
            objs[i]=(objs[i][0],341,*objs[i][2:])
        if e==151:
            objs.append((7,87,0,0,1045,4,0,0,0,0,0,0,11,8,0))
        for d in plan["drops"]:
            if d["event"]==e:
                objs.append((d["object"],87,0,0,d["flag"],d["std"],0,0,0,0,0,0,*d["position"],0))
        if e==30 and r3_items:
            objs.append((13,1115,0,0,0,10,1,0,0,0,0,0,621,392,0))
        if r3_items and e in (70,154):
            objs=violet_npc_delta(e,objs)
        assert objs==after[1],(e,objs,after[1])
    print("5 exact event-member diffs; all other object fields, B.G./warps/coord events preserved")


def simulate(b, entry, flags=(), won=1, choices=(), space=True, contents=(), selection=0,
             offered=263, form=0):
    pc=4*entry+4+struct.unpack_from("<i",b,4*entry)[0]
    vars={};flags=set(flags);cmp=0;messages=[];gifts=[];hides=[];battles=[];trades=[]
    result={"flags":flags,"gifts":gifts,"hides":hides,"battles":battles,"messages":messages,"trades":trades,"whiteout":False}
    choices=iter(choices)
    v=lambda x:vars.get(x,0) if x>=0x4000 else x
    def take(fmt):
        nonlocal pc
        z=struct.Struct("<"+fmt)
        res=z.unpack_from(b,pc);pc+=z.size;return res
    menu_var=None;menu=[]
    for _ in range(300):
        op,=take("H")
        if op==2:return result
        if op in (50,53,96,97,104,150,175,566,746,747):pass
        elif op==73:take("H")
        elif op==45:messages.append(take("B")[0])
        elif op==30:flags.add(take("H")[0])
        elif op==31:flags.discard(take("H")[0])
        elif op==32:cmp=int(take("H")[0] in flags)
        elif op==17:
            x,y=take("HH");cmp=int(v(x)==y)
        elif op==18:
            x,y=take("HH");cmp=int(v(x)==v(y))
        elif op==28:
            cond,offset=take("Bi")
            assert cond in (0,1,5),cond
            if (cond==1 and cmp) or (cond in (0,5) and not cmp):pc+=offset
        elif op==22:
            offset,=take("i");pc+=offset
        elif op==41:
            x,y=take("HH");vars[x]=y
        elif op==42:
            x,y=take("HH");vars[x]=v(y)
        elif op==213:
            tr,partner,canlose,mode=take("HHBB")
            assert (partner,canlose,mode)==(0,0,0);battles.append(tr)
        elif op==220:vars[take("H")[0]]=won
        elif op==219:result["whiteout"]=True
        elif op==750:
            x,y,ret,menu_style,menu_var=take("BBBBH");menu=[]
        elif op==751:
            label,desc,value=take("HHH");menu.append(value)
        elif op==752:
            choice=next(choices)
            assert choice in menu or choice==0xFFFE,(menu,choice)
            vars[menu_var]=choice
        elif op==748:vars[take("H")[0]]=next(choices)
        elif op==127:
            item,quantity,dest=take("HHH");vars[dest]=int(space)
        elif op==128:
            item,quantity,dest=take("HHH");vars[dest]=int(v(item) in contents)
        elif op==20:
            assert take("H")[0]==2033
            assert space
            gifts.append((v(0x8004),v(0x8005)))
        elif op==101:hides.append(take("H")[0])
        elif op==174:take("HHHH")
        elif op==351:vars[take("H")[0]]=selection
        elif op==354:
            idx,dest=take("HH");assert v(idx)==selection;vars[dest]=offered
        elif op==470:assert take("B")[0]==0
        elif op==472:vars[take("H")[0]]=263
        elif op==827:
            idx,dest=take("HH");assert v(idx)==selection;vars[dest]=form
        elif op==473:trades.append(v(take("H")[0]))
        elif op==474:pass
        else:raise AssertionError((hex(pc),op))
    raise AssertionError("Script did not end")


def verify_scripts(li, trade):
    for i,item in enumerate(STONES):
        choice=(10+i,) if i<4 else (1,10+i)
        o=simulate(li,2,flags=(740,),choices=choice)
        assert o["gifts"]==[(item,1)] and o["flags"]=={118,739,1044} and o["battles"]==[290]
        o=simulate(li,2,flags=(118,739),choices=choice)
        assert o["gifts"]==[(item,1)] and not o["battles"] and 1044 in o["flags"]
        o=simulate(li,2,flags=(740,),choices=choice,space=False)
        assert not o["gifts"] and o["flags"]=={118,739} and o["messages"][-1]==22
    for choice in [(0,), (0xFFFE,), (1,0), (1,0xFFFE), (1,2,0)]:
        o=simulate(li,2,flags=(740,),choices=choice)
        assert o["flags"]=={118,739} and not o["gifts"] and o["messages"][-1]==21
    o=simulate(li,2,flags=(740,),won=0);assert o["flags"]=={740} and o["whiteout"]
    o=simulate(li,2,flags=(118,739,1044));assert not o["gifts"] and o["messages"]==[6]
    o=simulate(li,3);assert o["gifts"]==[(397,1)] and o["flags"]=={1045} and o["hides"]==[7]
    o=simulate(li,3,contents=(397,));assert not o["gifts"] and o["flags"]=={1045} and o["hides"]==[7]
    o=simulate(li,3,space=False);assert not o["gifts"] and not o["hides"] and not o["flags"]
    print("Li: 8 stones x win/return/full, 5 cancel/back paths, loss, repeat; TM70 pickup/owned/full")
    for opts,should_trade in [
        (dict(choices=[0],selection=2),True),
        (dict(choices=[0],selection=3,form=1),False),
        (dict(choices=[0],selection=4,offered=69),False),
        (dict(choices=[0],selection=255),False),
        (dict(choices=[1]),False),
        (dict(flags=[113]),False),
    ]:
        o=simulate(trade,1,**opts)
        assert bool(o["trades"])==should_trade,o
        assert (113 in o["flags"])==(should_trade or opts.get("flags")==[113]),o
    print("Trade: normal Zigzagoon only, correct form reject/wrong species/cancel/repeat paths")


def decoded_words(b,i):
    n,key=struct.unpack_from("<HH",b);assert i<n
    k=765*(i+1)*key&0xffff;k|=k<<16
    off,ln=struct.unpack_from("<II",b,4+8*i);off^=k;ln^=k
    return tuple(x^((596947*(i+1)+18749*j)&0xffff) for j,x in enumerate(struct.unpack_from("<"+"H"*ln,b,off)))


def main():
    a=argparse.ArgumentParser()
    a.add_argument("--baseline",required=True,type=Path)
    a.add_argument("--r3-items",action="store_true",help="Also verify intentional R3 drop rows in shared Route29/31/Violet event members")
    g=a.add_mutually_exclusive_group(required=True)
    g.add_argument("--compiled",type=Path)
    g.add_argument("--static-dir",type=Path)
    opts=a.parse_args()
    base=NintendoDSRom.fromFile(str(opts.baseline))
    old=narc(base,"a/0/3/2")
    if opts.compiled:
        rom=NintendoDSRom.fromFile(str(opts.compiled))
        verify_events(old,narc(rom,"a/0/3/2"),True,opts.r3_items)
        sc=narc(rom,"a/0/1/2")
        verify_scripts(sc[18],sc[864])
        orig=narc(base,"a/1/1/2");new=narc(rom,"a/1/1/2")
        assert struct.unpack("<21I",new[0])==REVISED and new[1:]==orig[1:]
        arm=decompress(rom.arm9);oldarm=decompress(base.arm9)
        for o in (0xF777C,0xF7C74):
            assert oldarm[o]==0x16 and arm[o]==0x18
            assert oldarm[o+1:o+4]==arm[o+1:o+4]
        msg=narc(rom,"a/0/2/7")
        for idx in (730,731):
            words=decoded_words(msg[idx],138);assert words[-1]==0xffff and 0x25bc not in words and 0xe000 not in words
        m=narc(rom,"a/0/5/7")[0];off=narc(rom,"a/1/3/1")[0]
        for i in range(738,747):
            o,=struct.unpack_from("<H",off,2*i)
            assert struct.unpack_from("<HH",m,o)==(i,1)
            words=decoded_words(msg[728],o//4)
            assert words.count(0xe000)==2 and words[-1]==0xffff
        print("ROM: Dark Cave weather, exact trade record, Earl class/text terminators PASS")
    else:
        stage=opts.static_dir
        verify_events(old,{i:(stage/(name+".json.bin")).read_bytes() for i,name in EVENTS.items()},False)
        verify_scripts((stage/"scr_seq_00018_D15R0103.s.bin").read_bytes(),(stage/"scr_seq_00864_T22R0601.s.bin").read_bytes())
        trade=NARC(base.getFileByName("a/1/1/2"));others=tuple(trade.files[1:])
        assert struct.unpack("<21I",trade.files[0])==ORIGINAL
        assert replace(trade) and not replace(trade) and tuple(trade.files[1:])==others
        print("Trade archive generator: exact preimage, idempotence, all 12 other members preserved")
    print("Violet revision static regressions PASS (not playtest)")


if __name__=="__main__":
    main()
