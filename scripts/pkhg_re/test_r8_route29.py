"""R8 Route29 source-only checks and optional exact compiled resource checks.

Use the frozen R7 ROM as baseline. Without --compiled nothing is assembled,
encoded, or launched. The optional mode is for the later integration build.
"""
import argparse
import hashlib
import json
import re
import struct
import subprocess
from collections import deque
from pathlib import Path

from ndspy.narc import NARC
from ndspy.rom import NintendoDSRom
from plan_field_path import World
from test_opening_revision import get_entry
from test_r4_route30 import message_records
from test_violet_revision import parse_zone

ROOT=Path(__file__).resolve().parents[2]
BASE_COMMIT="f1e045185"
BASE_SHA="7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1"
EVENT="data/eventdata/zone_event/030_R29.json"
SCRIPT="data/scr_seq/scr_seq_00225_R29.s"
TEXT="data/text/custom/373.txt"
NPCS={0:("SPRITE_GSASSISTANTM",338,136),1:("SPRITE_MOUNT_2",333,131),
      2:("SPRITE_FARMER",41,42),3:("SPRITE_SPORTSMAN",45,46)}
PHANPY=(13,1115,0,0,0,10,1,0,0,0,0,0,621,392,0)
PHANPY_LOCATION=(621,392)
CHANGED_MSGS={9,10,11,12,13,14}
NEW_MSG=19


def old_source(name):
    return subprocess.check_output(["git","-C",str(ROOT),"show",f"{BASE_COMMIT}:{name}"]).decode()


def narc(rom,name):
    return NARC(rom.getFileByName(name)).files


def check_source():
    old=json.loads(old_source(EVENT)); new=json.loads((ROOT/EVENT).read_text())
    for key in ("header","eventId","bg_events","warp_events","coord_events"):
        assert old[key]==new[key],key
    expected=old["object_events"]
    for i,(symbol,_,_) in NPCS.items():
        expected[i]["graphics_id"]=symbol
    expected.append(dict(id="obj_R29_pkhg_phanpy",graphics_id="SPRITE_FOLLOWER_MON_STATIC_PHANPY",
        movement_type=0,trainer_type=0,hidden_flag="FLAG_NOTHING",script="_EV_scr_seq_R29_009 + 1",
        initial_dir=1,param0=0,param1=0,param2=0,movement_range_x=0,movement_range_z=0,x=621,z=392,y=0))
    assert expected==new["object_events"]
    before=old_source(SCRIPT);after=(ROOT/SCRIPT).read_text()
    original_end=after.index("// R8: the Hiker")
    assert after[:original_end].rstrip()==before.replace("scrdef scr_seq_R29_008\nscrdef_end",
        "scrdef scr_seq_R29_008\nscrdef scr_seq_R29_009\nscrdef_end").rstrip()
    assert after[original_end:].split("scr_seq_R29_009:\n")[1].split()==[
        "play_se","SEQ_SE_DP_SELECT","lockall","faceplayer","play_cry","SPECIES_PHANPY,","0",
        "npc_msg","19","wait_cry","wait_button","closemsg","releaseall","end",".balign","4"]
    header=(ROOT/"data/scr_seq/include/event_R29.inc").read_text()
    assert ".equ _EV_scr_seq_R29_009, 9" in header and ".equ obj_R29_pkhg_phanpy, 13" in header
    assert ".equ SPRITE_FOLLOWER_MON_STATIC_PHANPY, 1115" in (ROOT/"asm/include/sprites.inc").read_text()
    ow=(ROOT/"src/field/overworld_table.c").read_text()
    assert ow.count("{ .tag = 1115, .gfx = MON_OVERWORLD_GFX_START + SPECIES_PHANPY, .callback_params = OVERWORLD_SIZE_SMALL },")==1
    before=old_source(TEXT).splitlines();after=(ROOT/TEXT).read_text().splitlines()
    assert len(before)==19 and len(after)==20
    assert {i for i,(a,b) in enumerate(zip(before,after)) if a!=b}==CHANGED_MSGS
    plan=json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())["373"]
    for i in CHANGED_MSGS|{NEW_MSG}:
        s=plan[str(i)]["text"]
        assert not re.search(r"[-‐‑‒–—]",s)
        assert not s.endswith(("\n","\r","\f"))
        assert all(len(v)<=38 for v in re.split("[\n\r\f]",s))
        assert after[i]==s.replace("\n",r"\n").replace("\r",r"\r").replace("\f",r"\f")
    print("R8 Route29 exact source delta: 4 sprites, 1 static partner, 6 messages + cry, all prior scripts/objects unchanged PASS")
    return new


def check_geometry(path,source,rom):
    world=World(str(path),0)
    matrix=narc(rom,"a/0/4/1")[0]
    w,h,has_headers,_,nlen=matrix[:5]
    assert has_headers==1
    headers=struct.unpack_from(f"<{w*h}H",matrix,5+nlen)
    x,z=PHANPY_LOCATION
    assert headers[(z//32)*w+x//32]==33 and world.permission(x,z)==0x400
    old_objects={(o["x"],o["z"]) for o in source["object_events"][:-1]}
    assert (x,z) not in old_objects
    # Compare the entire ordinary dry/grass connected neighborhood before
    # and after adding Phanpy. Exclude ledges entirely rather than assuming
    # they are two-way and exclude all original obstacles.
    neighborhood={(X,Z) for X in range(609,634) for Z in range(389,399)
                  if world.permission(X,Z) in (0x400,0x402)}-old_objects
    assert (x,z) in neighborhood
    def flood(start,allowed):
        q=deque([start]);seen={start}
        while q:
            X,Z=q.popleft()
            for a in ((X+1,Z),(X-1,Z),(X,Z+1),(X,Z-1)):
                if a in allowed and a not in seen:seen.add(a);q.append(a)
        return seen
    anchor=(621,391)
    prior=flood(anchor,neighborhood)
    after=flood(anchor,neighborhood-{(x,z)})
    assert len(prior)>25 and after==prior-{(x,z)},(len(prior),len(after),prior-after)
    assert {(620,392),(621,391),(621,393)}<=after
    print(f"Route29 map33 dry safe tile, all {len(after)} other reachable local tiles connected, three adjacent approaches PASS")


def check_assets(rom):
    ow=bytes(rom.loadArm9Overlays([131])[131].data)
    gfx=narc(rom,"a/0/8/1")
    for _,tag,file in NPCS.values():
        assert ow.count(struct.pack("<3H",tag,file,0))==1
        assert gfx[file][:4]==b"BTX0"
    assert ow.count(struct.pack("<3H",2731,528,0x4e27))==1
    assert gfx[528][:4]==b"BTX0"
    print("Verified R7 four native NPC graphics and Phanpy follower BTX0 resource 528 PASS")


def check_compiled(old,new):
    before=parse_zone(narc(old,"a/0/3/2")[30])
    after=parse_zone(narc(new,"a/0/3/2")[30])
    assert before[0]==after[0] and before[2:]==after[2:]
    expected=[(o[0],NPCS[o[0]][1],*o[2:]) if o[0] in NPCS else o for o in before[1]]
    assert after[1]==expected+[PHANPY]
    a=narc(old,"a/0/1/2")[225];b=narc(new,"a/0/1/2")[225]
    assert get_entry(b,9)==len(a)+4
    assert tuple(get_entry(b,i) for i in range(9))==tuple(get_entry(a,i)+4 for i in range(9))
    assert b[40:len(a)+4]==a[36:]
    cry=struct.pack("<8HB5H",73,1500,96,104,76,231,0,45,19,77,50,53,97,2)
    assert b[len(a)+4:]==cry+b"\0"
    a,b=map(message_records,(narc(old,"a/0/2/7")[373],narc(new,"a/0/2/7")[373]))
    assert len(a)==19 and len(b)==20
    assert {i for i,(x,y) in enumerate(zip(a,b)) if x!=y}==CHANGED_MSGS
    for i in CHANGED_MSGS|{NEW_MSG}:
        assert b[i][-1]==0xffff and b[i][-2] not in (0x25bc,0x25bd,0xe000)
    ow=bytes(new.loadArm9Overlays([131])[131].data)
    assert ow.count(struct.pack("<3H",1115,528,0x4e27))==1
    assert narc(new,"a/0/8/1")[528]==narc(old,"a/0/8/1")[528]
    print("Compiled R8 exact Route29 event/script delta, text record preservation, one static Phanpy asset row PASS")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--compiled",type=Path)
    a=p.parse_args()
    with a.baseline.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==BASE_SHA
    old=NintendoDSRom.fromFile(str(a.baseline))
    src=check_source()
    check_geometry(a.baseline,src,old)
    check_assets(old)
    if a.compiled:
        check_compiled(old,NintendoDSRom.fromFile(str(a.compiled)))
    else:
        print("Source + frozen R7 resources only; build and live QA explicitly deferred.")


if __name__=="__main__":
    main()
