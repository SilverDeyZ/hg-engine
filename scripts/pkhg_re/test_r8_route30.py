"""R8 Route30 source audit and future compiled phone/identity regression.

Source-only mode reads the frozen R7 ROM; it does not generate or encode
compiled resources. Pass --compiled only after the user authorizes a build.
"""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

from ndspy.narc import NARC
from ndspy.rom import NintendoDSRom
from generate_chapter1_trainers import generate
from patch_route30_phonebook import apply, reverse, idx, COUNT
from test_r8_red_scale import decode
from test_r4_route30 import R8_IDS, R8_OLD_PARTIES, r8_party, message_records

ROOT=Path(__file__).resolve().parents[2]
R7_SHA="7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1"
CLASSES={8:5,47:3,249:14,279:5,280:5,510:5}
SPRITES={3:("obj_R30_gsboy3","SPRITE_GSFIGHTER",344),
         4:("obj_R30_gsboy2","SPRITE_PICNICGIRL_2",346),
         5:("obj_R30_gsboy2_2","SPRITE_GSGIRL1",319),
         8:("obj_R30_gsboy2_3","SPRITE_PICNICGIRL_2",346)}
CONTACT_TEXT=675
PLAN={t["id"]:t for t in json.loads((ROOT/"scripts/pkhg_re/chapter1_trainers.json").read_text())["trainers"]}


def rows(r,path):return NARC(r.getFileByName(path)).files

def verify_source():
    generate(check=True)
    assert [(PLAN[i]["name"],PLAN[i]["trainer_class"]) for i in (8,47,249)]==[
        ("Nora","PICNICKER"),("Mina","LASS"),("Kai","BLACK_BELT")]
    expected=[(("BUNNELBY",6),("HOPPIP",7)),(("LILLIPUP",6),("BUDEW",7)),
              (("MANKEY",6),("MAKUHITA",6),("SHROOMISH",7))]
    for i,party in zip((8,47,249),expected):
        assert tuple((m["species"],m["level"]) for m in PLAN[i]["party"])==party
    learn=json.loads((ROOT/"data/learnsets/learnsets.json").read_text())
    for i,lv in ((279,34),(280,40),(510,54)):
        t=PLAN[i]
        assert t["name"]=="Nora" and t["trainer_class"]=="PICNICKER"
        assert tuple((m["species"],m["level"]) for m in t["party"])==(("DIGGERSBY",lv),("JUMPLUFF",lv))
        for m in t["party"]:
            valid={x["Move"][5:] for x in learn["SPECIES_"+m["species"]]["LevelMoves"] if x["Level"]<=lv}
            assert set(m.get("moves",[]))<=valid,(i,m)
    genders=(ROOT/"src/trainer_data.c").read_text()
    for c,g in (("PICNICKER","FEMALE"),("LASS","FEMALE"),("BLACK_BELT","MALE")):
        assert f"[TRAINERCLASS_{c}] = TRAINER_{g}" in genders
    event=json.loads((ROOT/"data/eventdata/zone_event/031_R30.json").read_text())
    by_id={x["id"]:x for x in event["object_events"]}
    for oid,(label,sprite,_) in SPRITES.items():
        assert by_id[label]["graphics_id"]==sprite
    assert by_id["obj_R30_gsboy2"]["hidden_flag"]=="FLAG_HIDE_ROUTE_30_YOUNGSTER_JOEY"
    assert by_id["obj_R30_gsboy2_3"]["hidden_flag"]=="FLAG_HIDE_ROUTE_30_BATTLERS"
    assert by_id["obj_R30_follower_mon_static_bunnelby"]["graphics_id"]=="SPRITE_FOLLOWER_MON_STATIC_BUNNELBY"
    assert by_id["obj_R30_follower_mon_static_lillipup"]["graphics_id"]=="SPRITE_FOLLOWER_MON_STATIC_LILLIPUP"
    # IDs retain symbolic legacy labels, hence saves, phone and event IDs persist.
    assert ".equ PHONE_CONTACT_JOEY, 10" in (ROOT/"asm/include/scriptmacros.inc").read_text()
    assert "patch_route30_phonebook.py $(FILESYS)/tel/pmtel_book.dat" in (ROOT/"Makefile").read_text()
    print("Selected identities/teams, level-legal rematches, genders, exact live/staged sprites and phone save index PASS")


def verify_phone(stock):
    new=apply(stock)
    assert reverse(new)==stock
    # All fields besides the new contact's class & greeting, and two
    # corrected sort permutations, must be byte-identical.
    allowed={idx(i,f) for i in range(COUNT) for f in (16,17)}|{idx(10,3),idx(10,12)}
    assert all(a==b or k in allowed for k,(a,b) in enumerate(zip(stock,new)))
    assert new[idx(10,3)]==5 and new[idx(10,12)]==7
    assert (new[idx(12,16)],new[idx(10,16)],new[idx(54,16)])==(53,54,55)
    assert (new[idx(0,17)],new[idx(10,17)],new[idx(45,17)])==(54,55,56)
    print("Phonebook: class/greeting + sort ranks only, stock hash and reverse exact PASS")
    return new


def verify_text(old,msgenc):
    before=decode(old,msgenc)
    assert len(before)==13 and before[0]=="Joey"
    plan=json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())["675"]
    expected=before.copy()
    assert set(plan)=={"0","7"}
    for i in (0,7):
        r=plan[str(i)]
        assert hashlib.sha256(before[i].encode()).hexdigest()==r["original_sha256"]
        expected[i]=r["text"]
        assert re.findall(r"\{[^}]+\}",before[i])==re.findall(r"\{[^}]+\}",expected[i])
    assert expected[0]=="Nora" and "top percentage" not in expected[7]
    assert "{STRVAR_1 0, 10, 0}" in expected[7]
    assert (ROOT/"data/text/custom/675.txt").read_text().splitlines()==[
        x.replace("\n",r"\n").replace("\r",r"\r").replace("\f",r"\f") for x in expected]
    print("Phone archive675 exactly name + non-hardcoded dynamic party dialogue PASS")
    return expected


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline",required=True,type=Path)
    p.add_argument("--msgenc",type=Path,default=ROOT/"tools/msgenc")
    p.add_argument("--compiled",type=Path)
    a=p.parse_args()
    with a.baseline.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==R7_SHA
    baseline=NintendoDSRom.fromFile(str(a.baseline))
    verify_source()
    rematches=struct.pack("<6H",8,8,279,280,510,0)
    old_ov=bytes(baseline.loadArm9Overlays([26])[26].data)
    assert old_ov.count(rematches)==1 and old_ov.find(rematches)==0x254
    print("Actual R7 rematch table [8,8,279,280,510,0] confirmed PASS")
    new_phone=verify_phone(baseline.getFileByName("tel/pmtel_book.dat"))
    old_msg=rows(baseline,"a/0/2/7")[CONTACT_TEXT]
    expected=verify_text(old_msg,a.msgenc.resolve())
    if a.compiled:
        r=NintendoDSRom.fromFile(str(a.compiled))
        assert r.getFileByName("tel/pmtel_book.dat")==new_phone
        assert bytes(r.loadArm9Overlays([26])[26].data).count(rematches)==1
        new_msg=rows(r,"a/0/2/7")[CONTACT_TEXT]
        assert decode(new_msg,a.msgenc.resolve())==expected
        assert {i for i,(u,v) in enumerate(zip(message_records(old_msg),message_records(new_msg))) if u!=v}=={0,7}
        h0,h1=rows(baseline,"a/0/5/5"),rows(r,"a/0/5/5")
        p0,p1=rows(baseline,"a/0/5/6"),rows(r,"a/0/5/6")
        for i in R8_IDS:
            new=bytearray(h0[i])
            struct.pack_into("<H",new,1,CLASSES[i])
            new[3]=(new[3]&0x80)|len(PLAN[i]["party"])
            assert h1[i]==new
            assert p1[i]==r8_party(i,R8_OLD_PARTIES[i],h0[i])
        print("Compiled phonebook/text and six exact trainer header/party transformations PASS")
    else:
        print("No compile/encode/assembly performed; later ROM/controller QA pending")


if __name__=="__main__":
    main()
