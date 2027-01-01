"""Source and frozen-R8 resource checks; optional exact integrated R9 checks.

Source mode does not encode, assemble, compile, or launch a ROM.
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
BASE="c3c04b08e3a3f8baeac8cc238c8020f20c334b04"
BASE_SHA="81747dbdd3ef6980f48fd9077d00b0c6aa582d318fcd648a18fe8e482b888d6b"
EVENT="data/eventdata/zone_event/064_T21.json"
SCRIPT="data/scr_seq/scr_seq_00850_T21.s"
TEXT="data/text/custom/"
FLAG=1037
FISHER=(7,347,15,0,0,12,2,0,0,0,0,0,542,403,0)
FISHER_LOC=(542,403)
CHANGES={64:{1:348,2:37},67:{0:40,1:317},69:{0:44,1:346}}
GFX={348:144,37:40,347:143,40:41,317:115,44:45,346:142}
QUEST_START="scr_seq_T21_011:"
QUEST_FLAG="FLAG_PKHG_RE_R9_BASCULIN_REWARD"


def prior(name):
    return subprocess.check_output(["git","-C",str(ROOT),"show",f"{BASE}:{name}"]).decode()


def narc(rom,path):
    return NARC(rom.getFileByName(path)).files


def source_event(old):
    e=json.loads((ROOT/EVENT).read_text())
    orig=json.loads(prior(EVENT))
    orig["object_events"][1]["graphics_id"]="SPRITE_SEAMAN_2"
    orig["object_events"][2]["graphics_id"]="SPRITE_LADY"
    orig["object_events"].append(dict(id="obj_T21_pkhg_fisherman",graphics_id="SPRITE_FISHING_2",
        movement_type=15,trainer_type=0,hidden_flag="FLAG_NOTHING",script="_EV_scr_seq_T21_011 + 1",
        initial_dir=2,param0=0,param1=0,param2=0,movement_range_x=0,movement_range_z=0,x=542,z=403,y=0))
    assert e==orig
    for bank,stem,names,sprites,warp in [
        (67,"T21R0301",["obj_T21R0301_gsmiddleman1","obj_T21R0301_gsbabyboy1"],["SPRITE_WORKMAN","SPRITE_GSBOY2"],2),
        (69,"T21R0501",["obj_T21R0501_gsboy1","obj_T21R0501_gsgirl1"],["SPRITE_ARTIST","SPRITE_PICNICGIRL_2"],4)]:
        src=json.loads((ROOT/f"data/eventdata/zone_event/{bank:03}_{stem}.json").read_text())
        bg,objs,warps,coords=parse_zone(old[bank])
        assert src["header"]==f"data/scr_seq/include/event_{stem}.inc"
        assert int(src["eventId"])==bank and src["bg_events"]==src["coord_events"]==[]
        assert bg==coords==[] and warps==[(4,8,67,warp,0)]
        assert src["warp_events"]==[dict(x=4,z=8,dest_header_id="MAP_T21",dest_warp_id=warp,y=0)]
        expect=[]
        for n,r in enumerate(objs):
            oid,tag,mov,tr,flag,sc,d,p0,p1,p2,rx,rz,x,z,y=r
            assert oid==n and sc==n+2 and flag==0
            expect.append(dict(id=names[n],graphics_id=sprites[n],movement_type=mov,
                trainer_type=tr,hidden_flag="FLAG_NOTHING",script=f"_EV_scr_seq_{stem}_{sc-1:03} + 1",
                initial_dir=d,param0=p0,param1=p1,param2=p2,movement_range_x=rx,movement_range_z=rz,x=x,z=z,y=y))
        assert src["object_events"]==expect
        inc=(ROOT/f"data/scr_seq/include/event_{stem}.inc").read_text()
        for i,n in enumerate(names): assert f".equ {n}, {i}" in inc and f".equ _EV_scr_seq_{stem}_{i+1:03}, {i+1}" in inc
    print("R9 exact city/house source events: 6 sprite-only changes and 1 appended Fisherman; all old objects/warps/coord triggers preserved PASS")
    return e


def check_source_script():
    old=prior(SCRIPT); new=(ROOT/SCRIPT).read_text()
    prefix=new.split("// R9: coastal Fisherman")[0].rstrip()
    assert prefix==old.replace("scrdef scr_seq_T21_010\nscrdef_end","scrdef scr_seq_T21_010\nscrdef scr_seq_T21_011\nscrdef_end").rstrip()
    inc=(ROOT/"data/scr_seq/include/event_T21.inc").read_text()
    assert ".equ _EV_scr_seq_T21_011, 11" in inc and ".equ obj_T21_pkhg_fisherman, 7" in inc
    assert f".equ {QUEST_FLAG}, {FLAG}" in (ROOT/"asm/include/flags.inc").read_text()
    print("All existing city script bodies exact (Guide, rival, Surf gift, Cameron); new export11 only PASS")
    return new.split(QUEST_START)[1]


def source_vm(body,party=(),already=False,space=True,grant=True):
    # Interpret the actual authored quest commands; party entries are
    # (species, isEgg). Native species count excludes eggs. Unknown commands
    # fail, so no unmodelled transfer or hidden quest state can pass.
    lines=[x.strip() for x in body.splitlines() if x.strip()]
    labels={x[:-1]:i for i,x in enumerate(lines) if x.endswith(":")}
    pc=0; result=0; given=0; calls=0; flag=already; messages=[]; waits=0; locked=False
    for _ in range(60):
        line=lines[pc];pc+=1
        if line.endswith(":"):continue
        op,*args=line.split(maxsplit=1)
        arg=args[0].split(", ") if args else []
        if op=="end":
            assert not locked
            return flag,given,calls,messages,waits
        if op=="lockall":
            assert not locked;locked=True
        elif op=="releaseall":
            assert locked;locked=False
        elif op=="play_se": assert arg==["SEQ_SE_DP_SELECT"]
        elif op in ("faceplayer","closemsg","wait_fanfare"): pass
        elif op=="play_fanfare": assert arg==["SEQ_ME_ITEM"]
        elif op=="wait_button": waits+=1
        elif op=="goto_if_set":
            assert arg[0]==QUEST_FLAG
            if flag:pc=labels[arg[1]]
        elif op=="count_party_mons_of_species":
            assert arg==["VAR_SPECIAL_RESULT","SPECIES_BASCULIN"]
            result=sum(s==600 and not egg for s,egg in party)
        elif op=="compare": assert arg==["VAR_SPECIAL_RESULT","0"]
        elif op=="goto_if_eq":
            if result==0:pc=labels[arg[0]]
        elif op=="npc_msg": messages.append(int(arg[0]))
        elif op=="goto_if_no_item_space":
            assert arg[:2]==["ITEM_NET_BALL","5"]
            if not space:pc=labels[arg[2]]
        elif op=="giveitem":
            assert arg==["ITEM_NET_BALL","5","VAR_SPECIAL_RESULT"] and space and not flag
            calls+=1;result=int(grant)
            if grant:given+=5
        elif op=="setflag":
            assert arg==[QUEST_FLAG] and given==5 and calls==1
            flag=True
        else: raise AssertionError(line)
    raise AssertionError("script failed to terminate")


def check_quest(body):
    for party,already,space,grant,expected in [
        ((),False,True,True,(False,0,0,[29],1)),
        (((25,False),(600,True)),False,True,True,(False,0,0,[29],1)),
        (((600,False),),False,True,True,(True,5,1,[30,31],2)),
        (((25,False),(600,False),(600,False)),False,True,True,(True,5,1,[30,31],2)),
        (((600,False),),False,False,True,(False,0,0,[30,32],2)),
        (((600,False),),False,True,False,(False,0,1,[30,32],2)),
        (((600,False),),True,True,True,(True,0,0,[33],1)),
        ((),True,True,True,(True,0,0,[33],1)),
    ]:
        assert source_vm(body,party,already,space,grant)==expected
    print("Native species check + source command VM: absent/egg, first talk with Basculin, multiple, full bag, grant failure, retry, repeat/no duplicate PASS")


def check_text():
    before=prior(TEXT+"550.txt").splitlines();after=(ROOT/(TEXT+"550.txt")).read_text().splitlines()
    assert len(before)==29 and len(after)==34
    assert {i for i,(a,b) in enumerate(zip(before,after)) if a!=b}=={17,19}
    plan=json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())
    for archive,ids in [("550",[17,19,29,30,31,32,33]),("553",[0,1]),("555",[0,1])]:
        rows=(ROOT/(TEXT+archive+".txt")).read_text().splitlines()
        for i in ids:
            t=plan[archive][str(i)]["text"]
            assert not re.search(r"[-‐‑‒–—]",t)
            assert not t.endswith(("\r","\n","\f"))
            assert all(len(s)<=38 for s in re.split("[\r\n\f]",t))
            assert rows[i]==t.replace("\n",r"\n").replace("\r",r"\r").replace("\f",r"\f")
    print("R9 dialogue exact source manifest; Guide/Silver/Surf gift texts and separate receipts unchanged; no terminal pauses PASS")


def check_assets_geometry(path,rom,e):
    ow=bytes(rom.loadArm9Overlays([131])[131].data);gfx=narc(rom,"a/0/8/1")
    for tag,file in GFX.items():
        assert ow.count(struct.pack("<3H",tag,file,0))==1 and gfx[file][:4]==b"BTX0"
    old=narc(rom,"a/0/3/2");scripts=narc(rom,"a/0/1/2")
    assert all(r[4]!=FLAG for raw in old for r in parse_zone(raw)[1])
    assert all(struct.pack("<2H",op,FLAG) not in raw for raw in scripts for op in (30,31,32))
    w=World(str(path),0)
    matrix=narc(rom,"a/0/4/1")[0];width,height,has,_,nlen=matrix[:5]
    assert has==1
    headers=struct.unpack_from(f"<{width*height}H",matrix,5+nlen)
    x,z=FISHER_LOC
    assert headers[z//32*width+x//32]==67 and w.permission(x,z)==0x400
    oldpos={(o["x"],o["z"]) for o in e["object_events"][:-1]}
    assert FISHER_LOC not in oldpos and FISHER_LOC not in {(o["x"],o["z"]) for o in e["bg_events"]+e["warp_events"]}
    assert not any(c["x"]<=x<c["x"]+c["width"] and c["z"]<=z<c["z"]+c["length"] for c in e["coord_events"])
    tiles={(X,Z) for X in range(541,577) for Z in range(385,411) if w.permission(X,Z) in (0,0x400,0x402)}-oldpos
    def flood(start,allowed):
        assert start in allowed
        q=deque([start]);seen={start}
        while q:
            X,Z=q.popleft()
            for a in ((X+1,Z),(X-1,Z),(X,Z+1),(X,Z-1)):
                if a in allowed and a not in seen:seen.add(a);q.append(a)
        return seen
    before=flood((565,399),tiles);after=flood((565,399),tiles-{FISHER_LOC})
    assert FISHER_LOC in before and after==before-{FISHER_LOC}
    assert {(542,402),(543,403),(544,405),(547,400),(558,402),(567,406)}<=after
    enc=(ROOT/"data/Encounters.c").read_text().split("[ENCDATA_R31_ROUTE_31] = {",1)[1].split(".goodRodSlots",1)[0]
    assert ".rateOldRod = 25" in enc and "{ 7, 8, SPECIES_BASCULIN }" in enc
    print(f"All 7 native BTX0 resources, flag1037 collision scan, map67 coast safe and {len(after)} dry connected tiles preserved, Route31 Old Rod Basculin PASS")


def check_compiled(old,new):
    a,b=(narc(r,"a/0/3/2") for r in (old,new))
    for bank,tags in CHANGES.items():
        before,after=parse_zone(a[bank]),parse_zone(b[bank])
        assert before[0]==after[0] and before[2:]==after[2:]
        expected=[(r[0],tags[r[0]],*r[2:]) if r[0] in tags else r for r in before[1]]
        assert after[1]==expected+([FISHER] if bank==64 else [])
    a,b=(narc(r,"a/0/1/2") for r in (old,new))
    for i in (854,855,856):assert a[i]==b[i]
    x,y=a[850],b[850]
    assert get_entry(y,11)==len(x)+4
    assert tuple(get_entry(y,i) for i in range(11))==tuple(get_entry(x,i)+4 for i in range(11))
    assert y[48:len(x)+4]==x[44:]
    body=y[len(x)+4:]
    assert struct.pack("<3H",632,0x800c,600) in body # species count
    assert struct.pack("<4H",125,6,5,0x800c) in body # actual five-ball grant
    assert struct.pack("<2H",30,FLAG) in body
    assert body.count(struct.pack("<HB",45,31))==1
    a,b=(narc(r,"a/0/2/7") for r in (old,new))
    x,y=map(message_records,(a[550],b[550]))
    assert len(x)==29 and len(y)==34 and {i for i,(u,v) in enumerate(zip(x,y)) if u!=v}=={17,19}
    for i in (17,19,29,30,31,32,33):assert y[i][-1]==0xffff and y[i][-2] not in (0x25bc,0x25bd,0xe000)
    for i in (553,555):
        x,y=map(message_records,(a[i],b[i])); assert len(x)==len(y)==2 and all(u!=v for u,v in zip(x,y))
        assert all(m[-1]==0xffff and m[-2] not in (0x25bc,0x25bd,0xe000) for m in y)
    assert a[554]==b[554]
    print("Exact compiled city+house event rows, old script bodies unchanged, quest species/gift/flag opcodes and text scopes PASS")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline",type=Path,required=True)
    ap.add_argument("--compiled",type=Path)
    args=ap.parse_args()
    with args.baseline.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==BASE_SHA
    old=NintendoDSRom.fromFile(str(args.baseline))
    e=source_event(narc(old,"a/0/3/2"))
    check_quest(check_source_script());check_text()
    check_assets_geometry(args.baseline,old,e)
    if args.compiled:check_compiled(old,NintendoDSRom.fromFile(str(args.compiled)))
    else:print("Source + read-only R8 ROM checks only; R9 compilation and live QA deferred.")


if __name__=="__main__":
    main()
