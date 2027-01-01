"""R9 Violet NPC consistency, protected events and compiled dialogue exports.

Source-only checks inspect the frozen R8 ROM and authored JSON/text. Optional
compiled mode checks exact event rows, script exports and text records.
"""
import argparse
from collections import deque
import hashlib
import json
import re
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from test_violet_revision import parse_zone
from test_r8_red_scale import decode
from test_r4_route30 import message_records
from plan_field_path import World
from r9_violet_events import apply, UPDATES, SPRITES, ADDED

ROOT=Path(__file__).resolve().parents[2]
R8_SHA="81747dbdd3ef6980f48fd9077d00b0c6aa582d318fcd648a18fe8e482b888d6b"
MAPS={70:("T22",0,(510,269)),152:("T22FS0101",104,(4,10)),153:("T22PC0101",73,(8,18)),
      154:("T22R0301",102,(6,10)),155:("T22R0401",95,(4,7))}
TEXT={556:{5,6,7,8,26,27,28,29},557:{0,1},559:{9,10,11},560:{7,10},561:{0,3}}
FIELDS=("id","graphics_id","movement_type","trainer_type","hidden_flag","script","initial_dir",
        "param0","param1","param2","movement_range_x","movement_range_z","x","z","y")


def rows(rom,path):return NARC(rom.getFileByName(path)).files

def entries(blob,n):
    return tuple(4*i+4+struct.unpack_from("<i",blob,4*i)[0] for i in range(n))

def adj(p):
    x,z=p
    return ((x-1,z),(x+1,z),(x,z-1),(x,z+1))

def reach(w, objects, start, ev):
    occupied={(x,z) for o in objects for x in range(o[12]-o[10],o[12]+o[10]+1)
                      for z in range(o[13]-o[11],o[13]+o[11]+1)}
    def dry(p):
        x,z=p
        if not(0<=x<32*w.w and 0<=z<32*w.h):return False
        if ev==70 and not(452<=x<=511 and 224<=z<=285):return False
        tile=w.permission(x,z)
        return not tile&0x8000 and tile&255 not in (16,17,21,22)
    seen={start};q=deque([start])
    while q:
        for p in adj(q.popleft()):
            if p not in seen and p not in occupied and dry(p):
                seen.add(p);q.append(p)
    return seen

def check_events(path,old,new=None):
    sprite_defs={s:int(v) for s,v in re.findall(r"^\.equ (SPRITE_\w+),\s*(\d+)",(ROOT/"asm/include/sprites.inc").read_text(),re.M)}
    all_old_tags={o[1] for b in old for o in parse_zone(b)[1]}
    for ev,(name,mat,anchor) in MAPS.items():
        bg,obj,warps,coords=parse_zone(old[ev])
        expected=apply(ev,obj)
        d=json.loads((ROOT/f"data/eventdata/zone_event/{ev:03}_{name}.json").read_text())
        assert len(d["object_events"])==len(expected)
        touched=set(UPDATES.get(ev,{}))|set(SPRITES.get(ev,{}))|{x[0] for x in ADDED.get(ev,[])}
        for o,want in zip(d["object_events"],expected):
            for j,key in enumerate(FIELDS):
                if j in (0,4,5):continue
                actual=sprite_defs[o[key]] if j==1 else o[key]
                assert actual==want[j],(ev,want[0],key,actual,want[j])
            if want[0] in touched:
                assert want[1] in all_old_tags,("sprite unused",want[1])
                assert o["trainer_type"]==0 and o["hidden_flag"]=="FLAG_NOTHING"
        if new:
            actual=parse_zone(new[ev])
            assert actual==[bg,expected,warps,coords],(ev,actual)
        world=World(str(path),mat)
        available=reach(world,obj,anchor,ev)
        after=reach(world,expected,anchor,ev)
        # The door tile itself can be a collision-marked warp. Compare access
        # to every old reachable departure/entry via a dry adjacent position.
        for x,z,*_ in warps:
            assert not any(p in available for p in ((x,z),*adj((x,z)))) or any(p in after for p in ((x,z),*adj((x,z)))),(ev,x,z)
        for o in expected:
            if o[0] in touched:
                pos=o[12:14]
                assert any(p in after for p in adj(pos)),(ev,o)
                for x in range(o[12]-o[10],o[12]+o[10]+1):
                    for z in range(o[13]-o[11],o[13]+o[11]+1):
                        tile=world.permission(x,z)
                        assert not tile&0x8000 and tile&255 not in (16,17,21,22),(ev,o,x,z)
        if ev==70:
            modified={o[12:14] for o in expected if o[0] in touched}
            # Stock Kimono Girl crosses x468,z261..268. Earl walks south
            # x474,z252..260, then east on z260 to the school.
            assert not modified & ({(468,z) for z in range(261,269)}|
                  {(474,z) for z in range(252,261)}|{(x,260) for x in range(474,496)})
            assert expected[9]==obj[9] and bg==parse_zone(old[ev])[0]
        print(ev,"exact objects, native sprite IDs, dry adjacency and preserved door access PASS")


def check_scripts(old,new=None):
    for member,name,n,appended in ((857,"T22",15,(28,29)),(863,"T22R0401",4,(3,))):
        src=(ROOT/f"data/scr_seq/scr_seq_{member:05}_{name}.s").read_text()
        assert len(re.findall(r"^scrdef ",src,re.M))==n+len(appended)
        for i,msg in enumerate(appended,n):
            assert f"scr_seq_{name}_{i:03}:\n\tsimple_npc_msg {msg}\n\tend" in src
        if new:
            a,b=old[member],new[member]
            shift=4*len(appended)
            assert entries(b,n)==tuple(x+shift for x in entries(a,n))
            # Every byte of the old body remains identical after the
            # enlarged export table, including all relative jumps/movement.
            assert b[4*n+shift:len(a)+shift]==a[4*n:],member
            for idx,msg in enumerate(appended,n):
                at=entries(b,n+len(appended))[idx]
                assert b[at:at+19]==struct.pack("<5HB4H",73,1500,96,104,45,msg,50,53,97,2),(member,idx)
        print(member,"new dialogue export(s), stock scene source preserved")


def check_text(old,msgenc,new=None):
    for bank,allowed in TEXT.items():
        before=decode(old[bank],msgenc)
        src=(ROOT/f"data/text/custom/{bank}.txt").read_text().splitlines()
        authored=[s.replace(r"\r","\r").replace(r"\n","\n").replace(r"\f","\f") for s in src]
        assert {i for i in range(len(authored)) if i>=len(before) or authored[i]!=before[i]}==allowed,bank
        if new:
            assert decode(new[bank],msgenc)==authored,bank
            a,b=map(message_records,(old[bank],new[bank]))
            assert {i for i in range(len(b)) if i>=len(a) or a[i]!=b[i]}==allowed,bank
        print(bank,"exact changed/appended dialogue records",sorted(allowed),"PASS")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline",required=True,type=Path)
    p.add_argument("--msgenc",type=Path,default=ROOT/"tools/msgenc")
    p.add_argument("--compiled",type=Path)
    a=p.parse_args()
    with a.baseline.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==R8_SHA
    old=NintendoDSRom.fromFile(str(a.baseline))
    new=NintendoDSRom.fromFile(str(a.compiled)) if a.compiled else None
    check_events(a.baseline,rows(old,"a/0/3/2"),rows(new,"a/0/3/2") if new else None)
    check_scripts(rows(old,"a/0/1/2"),rows(new,"a/0/1/2") if new else None)
    check_text(rows(old,"a/0/2/7"),a.msgenc.resolve(),rows(new,"a/0/2/7") if new else None)
    if new:
        s,t=rows(old,"a/0/1/2"),rows(new,"a/0/1/2")
        for i in (630,631,632,633,635,636,637,858,859,860,862,864):assert s[i]==t[i],i
    print("R9 Violet source audit PASS; actual ROM/controller QA separate" if not new else "R9 Violet compiled exact deltas PASS")


if __name__=="__main__":main()
