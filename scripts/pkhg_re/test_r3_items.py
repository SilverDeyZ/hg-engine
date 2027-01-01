"""R3 item drop/scientist regression, assembled members or integrated ROM.

Static evidence only; test pickups, nurse and researcher via normal controller
inputs and native save/reload on integrated ROM to verify real gameplay.
"""
import argparse
import json
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from test_violet_revision import parse_zone, simulate
from test_r4_route30 import revised_route30_event
from r9_violet_events import apply as violet_npc_delta
from plan_field_path import World

PLAN = json.loads(Path(__file__).with_name("r3_items.json").read_text())
MAP_IDS = {"R29":33,"R30":34,"R31":35,"T21":67,"T22":73}
ANCHORS = {"R29":(605,400),"R30":(552,327),"R31":(534,268),
           "T21":(570,401),"T22":(497,272)}


def narc(rom, name):
    return NARC(rom.getFileByName(name)).files


def offset(script, index):
    return 4*index+4+struct.unpack_from("<i",script,4*index)[0]


def verify_drop_scripts(stock):
    common = offset(stock,255)
    for row in PLAN["drops"]:
        pc = offset(stock,row["std"]-7000)
        assert struct.unpack_from("<7H",stock,pc)==(
            41,0x8008,row["item"],41,0x8009,1,22),row
        assert pc+18+struct.unpack_from("<i",stock,pc+14)[0]==common,row
    # Common handler: only a successful inventory-space check reaches the
    # stock hide_person(LAST_TALKED) then giveitem. Preserve this member
    # byte-for-byte rather than inventing custom pickup behavior.
    assert struct.pack("<4H",127,0x8004,0x8005,0x800C) in stock[common:]
    assert struct.pack("<2H",101,0x800D) in stock[common:]
    print("8 standard item scripts select exact item/quantity, same vanilla collection handler")


def verify_events(old,new):
    flags=set(range(1046,1056))
    for raw in old:
        assert not any(row[4] in flags for row in parse_zone(raw)[1]), "flag collision in R2"
    for i,b in enumerate(new):
        if i not in {row["event"] for row in PLAN["drops"]}|{153}:
            continue
        # R8 cumulative permit exactly 7 Route30 sprite changes, without altering
        # positions, scripts, flags, or any R3 item placement.
        prior=revised_route30_event(old[i]) if i==31 else old[i]
        before,after=parse_zone(prior),parse_zone(b)
        assert before[0]==after[0] and before[2:]==after[2:],i
        expected=[]
        for d in PLAN["drops"]:
            if d["event"]==i:
                expected.append((d["object"],87,0,0,d["flag"],d["std"],0,0,0,0,0,0,*d["position"],0))
        if i==153:
            expected=[(10,338,15,0,0,7,1,0,0,0,0,0,5,18,0)]
        prior_objects=before[1]
        if i==30:
            tags={0:338,1:333,2:41,3:45}
            prior_objects=[(o[0],tags[o[0]],*o[2:]) if o[0] in tags else o for o in prior_objects]
            expected.append((13,1115,0,0,0,10,1,0,0,0,0,0,621,392,0))
        if i==64:
            tags={1:348,2:37}
            prior_objects=[(o[0],tags[o[0]],*o[2:]) if o[0] in tags else o for o in prior_objects]
            expected.append((7,347,15,0,0,12,2,0,0,0,0,0,542,403,0))
        planned=prior_objects+expected
        if i in (70,153):planned=violet_npc_delta(i,planned)
        assert after[1]==planned,(i,planned,after[1],expected)
    print("6 exact event members; R8 Route29/30 and R9 city NPC deltas; item scripts/warps/coords unchanged")


def verify_placement(rompath, events):
    rom=NintendoDSRom.fromFile(str(rompath))
    matrix=narc(rom,"a/0/4/1")[0]
    w,h,has_headers,_,nlen=matrix[:5]
    assert has_headers==1
    headers=struct.unpack_from(f"<{w*h}H",matrix,5+nlen)
    world=World(str(rompath),0)
    for d in PLAN["drops"]:
        x,z=d["position"]
        assert headers[z//32*w+x//32]==MAP_IDS[d["map"]]
        assert world.permission(x,z)==0x400,(d,hex(world.permission(x,z)))
        bg,objs,warps,coords=parse_zone(events[d["event"]])
        assert (x,z) not in {(r[2],r[3]) for r in bg}
        assert (x,z) not in {(r[0],r[1]) for r in warps}
        assert not any(r[1]<=x<r[1]+r[3] and r[2]<=z<r[2]+r[4] for r in coords)
        avoid={(r[12],r[13]) for r in objs}|{(x,z)}
        # Choose adjacent access through static land permissions. This is not
        # a guarantee about directional ledges or roaming NPCs in real play.
        reachable=[]
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            q=(x+dx,z+dz)
            if q in avoid or world.permission(*q)&0x8000:continue
            try:
                world.find((550,374) if d["map"]=="R30" and z>350 else ANCHORS[d["map"]],q,avoid)
                reachable.append(q)
            except ValueError:pass
        assert reachable,(d,"no static adjacent path")
    world=World(str(rompath),73)
    assert world.permission(5,18)==0x600
    world.find((8,19),(5,17),{(5,18)})
    print("8 drops are on walkable land, correct map header, no warp or trigger, adjacent path; researcher accessible")


def verify_scientist(old,new):
    # A seventh local script is appended. The six original offsets all move
    # by four bytes and their complete body, including Primo and Nurse Joy,
    # is retained byte-for-byte.
    for i in range(6):assert offset(new,i)==offset(old,i)+4
    assert old[24:]==new[28:len(old)+4]
    assert offset(new,6)>=len(old)+4
    for kwargs,expected_flags,expected_gifts,msg in [
        ({},{1054},[(216,1)],[27,28]),
        ({"space":False},set(),[],[27,29]),
        ({"flags":(1054,)},{1054},[],[28]),
        ({"flags":(118,739,1044,1045)},{118,739,1044,1045,1054},[(216,1)],[27,28]),
        ({"flags":(1054,), "space":False},{1054},[],[28]),
    ]:
        result=simulate(new,6,**kwargs)
        assert result["flags"]==expected_flags and result["gifts"]==expected_gifts and result["messages"]==msg
        assert not result["hides"]
    print("Six old center scripts byte-identical, new researcher: fresh/full/retry/repeat/old-save paths")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline",type=Path,required=True)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--compiled",type=Path)
    g.add_argument("--static-dir",type=Path)
    a=p.parse_args()
    base=NintendoDSRom.fromFile(str(a.baseline))
    old=narc(base,"a/0/3/2")
    scripts=narc(base,"a/0/1/2")
    for flag in range(1046,1056):
        for op in (30,31,32):
            assert not any(struct.pack("<HH",op,flag) in b for b in scripts), (op,flag)
    if a.compiled:
        rom=NintendoDSRom.fromFile(str(a.compiled))
        new=narc(rom,"a/0/3/2")
        scr=narc(rom,"a/0/1/2")
        assert scr[141]==scripts[141]
        scientist=scr[860]
    else:
        new=old.copy()
        for d in PLAN["drops"]+[PLAN["scientist"]]:
            i=d["event"]
            new[i]=(a.static_dir/f"{i:03}_{d['map']}.bin").read_bytes()
        scientist=(a.static_dir/"860.bin").read_bytes()
    verify_events(old,new)
    verify_drop_scripts(scripts[141])
    verify_placement(a.baseline,new)
    verify_scientist(scripts[860],scientist)

if __name__=="__main__":main()
