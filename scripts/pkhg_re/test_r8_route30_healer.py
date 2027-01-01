"""R8 Route30 free healer. Default source-only checks; compiled mode later."""
import argparse
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[2]
S = ROOT/"data/scr_seq/scr_seq_00227_R30.s"

EXPECTED = [
    "play_se SEQ_SE_DP_SELECT", "lockall", "faceplayer",
    "npc_msg 14", "wait_button", "closemsg",
    "play_se SEQ_SE_DP_KAIFUKU", "wait_se SEQ_SE_DP_KAIFUKU",
    "heal_party", "npc_msg 15", "wait_button", "closemsg",
    "releaseall", "end", ".balign 4"
]


def source():
    source = S.read_text()
    exports = re.findall(r"^scrdef (scr_seq_R30_\d{3})$", source, re.M)
    assert exports == [f"scr_seq_R30_{i:03}" for i in range(11)]
    assert "apply_movement obj_R30_gsboy2_3, _0098" in source
    body = source.split("scr_seq_R30_010:\n",1)[1]
    assert [line.strip() for line in body.splitlines() if line.strip()] == EXPECTED
    event=json.loads((ROOT/"data/eventdata/zone_event/031_R30.json").read_text())
    obj=next(x for x in event["object_events"] if x["id"]=="obj_R30_gsgirl2")
    assert obj == dict(id="obj_R30_gsgirl2",graphics_id="SPRITE_WOMAN1",movement_type=15,
            trainer_type=0,hidden_flag="FLAG_NOTHING",script="_EV_scr_seq_R30_010 + 1",
            initial_dir=1,param0=0,param1=0,param2=0,movement_range_x=0,movement_range_z=0,
            x=548,z=306,y=0)
    assert ".equ SPRITE_WOMAN1, 12" in (ROOT/"asm/include/sprites.inc").read_text()
    assert "{ .tag = 12, .gfx = 12, .callback_params = 0x0000 }" in (ROOT/"src/field/overworld_table.c").read_text()
    assert (ROOT/"data/graphics/overworlds/0012.png").is_file()
    text=(ROOT/"data/text/custom/375.txt").read_text().splitlines()
    assert len(text)==16
    plan=json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())["375"]
    for i in (14,15):
        e=plan[str(i)]
        assert e["append"] is True
        assert text[i]==e["text"].replace("\r",r"\r").replace("\n",r"\n").replace("\f",r"\f")
    print("R8 healer: existing Aroma Lady tag12->gfx12, object1 exact, original 11 exports, unconditional repeat heal and appended texts14/15 PASS")


def verify_healer_script(old, new):
    """R4.1/R7 export10 is the last, so no unrelated pointer/byte may shift."""
    start=44+struct.unpack_from("<I",old,40)[0]
    assert start==744 and len(old)==764
    assert old[start:]==bytes.fromhex("4900dc05600068002d0004320035006100020000")
    heal=(struct.pack("<4H",73,1500,96,104)+struct.pack("<HB",45,14)+
          struct.pack("<7H",50,53,73,1516,75,1516,282)+struct.pack("<HB",45,15)+
          struct.pack("<4H",50,53,97,2))
    heal+=b"\0"*((-len(heal))%4)
    assert new==old[:start]+heal, "Route30 script must change only the final healer export"
    print("Compiled R30 script: first 744 bytes exactly unchanged; final export exact native full heal PASS")


def compiled(oldpath, rompath):
    from ndspy.rom import NintendoDSRom
    from ndspy.narc import NARC
    from test_r4_route30 import message_records
    old, new = map(lambda x:NintendoDSRom.fromFile(str(x)),(oldpath,rompath))
    script="a/0/1/2"
    a,b=[NARC(r.getFileByName(script)).files for r in (old,new)]
    verify_healer_script(a[227],b[227])
    assert a[472]==b[472]
    ev="a/0/3/2"
    event=NARC(new.getFileByName(ev)).files[31]
    pos=4+20*struct.unpack_from("<I",event)[0]
    count=struct.unpack_from("<I",event,pos)[0]
    objs=list(struct.iter_unpack("<HHHHHHhHHHhhHHl",event[pos+4:pos+4+32*count]))
    doc=next(o for o in objs if o[0]==1)
    assert doc==(1,12,15,0,0,11,1,0,0,0,0,0,548,306,0)
    ov=new.loadArm9Overlays([131])[131]
    assert bytes(ov.data).count(struct.pack("<3H",12,12,0))==1
    gfx=NARC(new.getFileByName("a/0/8/1")).files
    assert len(gfx[12])>0
    text="a/0/2/7"
    a,b=[message_records(NARC(r.getFileByName(text)).files[375]) for r in (old,new)]
    assert len(a)==14 and len(b)==16 and b[:14]==a
    print("Compiled Aroma Lady row/resource and exact prior 14 Route30 message records PASS")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--baseline",type=Path)
    p.add_argument("--compiled",type=Path)
    args=p.parse_args()
    source()
    if args.compiled:
        assert args.baseline, "Use frozen R7 baseline"
        compiled(args.baseline,args.compiled)
