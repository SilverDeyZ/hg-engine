"""Source-only R8 HM revision checks. No assembly, encoding, or ROM build."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "data/scr_seq"
CASES = {
    "R42": (252, 6),
    "R39": (249, 8),
    "D35R0103": (90, 15),
    "T01R0301": (740, 11),
    "D47R0101": (119, 12),
}


def ordered(code, *items):
    pos = 0
    for item in items:
        pos = code.index(item, pos) + len(item)


def main():
    codes = {}
    for name, (num, count) in CASES.items():
        code = (SCRIPTS/f"scr_seq_{num:05}_{name}.s").read_text()
        exports = re.findall(r"^scrdef (\w+)$", code, re.M)
        assert exports == [f"scr_seq_{name}_{i:03}" for i in range(count)], (name,exports)
        labels = re.findall(r"^(\w+):",code,re.M)
        assert len(labels)==len(set(labels)), name
        for label in re.findall(r"(?:goto(?:_if_\w+)?|call(?:_if_\w+)?)\s+(?:[^\n,]+,\s*)?((?:_\w+|pkhg_r8_\w+|scr_seq_\w+))\s*$",code,re.M):
            assert label in labels, (name,label)
        codes[name] = code

    route = codes["R42"]
    assert "giveitem_no_check ITEM_HM04" not in route
    ordered(route,"hasitem ITEM_HM08, 1","hasspaceforitem ITEM_HM08, 1",
            "giveitem_no_check ITEM_HM08, 1","hasitem ITEM_HM08, 1",
            "setflag FLAG_HIDE_ROUTE_42_HIKER","setvar VAR_UNK_4091, 1")
    assert not (ROOT/"data/eventdata/zone_event/041_R42.json").exists(), "no new Route42 object or trigger"

    lance = codes["D35R0103"]
    assert "giveitem_no_check ITEM_HM05" not in lance
    ordered(lance,"hasitem ITEM_HM04, 1","hasspaceforitem ITEM_HM04, 1",
            "giveitem_no_check ITEM_HM04, 1","hasitem ITEM_HM04, 1",
            "setflag FLAG_RED_GYARADOS_MEET","setvar VAR_UNK_40AC, 10",
            "setvar VAR_UNK_410F, 1")

    oak = codes["T01R0301"]
    assert "giveitem_no_check ITEM_HM08" not in oak
    ordered(oak,"_0282:","goto_if_set FLAG_GOT_HM08, _02C0",
            "setvar VAR_UNK_4110, 2","setflag FLAG_UNLOCKED_MT_SILVER",
            "setflag FLAG_GOT_HM08")
    assert "giveitem_no_check ITEM_JADE_ORB, 1" in oak
    assert "std_in_person_evaluate_dex" in oak

    baoba = codes["R39"]
    ordered(baoba,"npc_msg 5","goto_if_eq _01E3",
            "register_gear_number PHONE_CONTACT_BAOBA",
            "check_registered_phone_number PHONE_CONTACT_BAOBA",
            "goto_if_ne pkhg_r8_baoba_registration_failed",
            "call pkhg_r8_baoba_whirlpool","setflag FLAG_UNK_228",
            "setvar VAR_UNK_408F, 1")
    no = baoba[baoba.index("_01E3:"):].split("\n\t.byte",1)[0]
    ordered(no,"npc_msg 7","npc_msg 5","goto_if_eq _01E3","goto _0173")
    for name,label in (("R39","pkhg_r8_baoba_whirlpool"),("D47R0101","pkhg_r8_safari_whirlpool")):
        sub = codes[name].split(label+":",1)[1]
        ordered(sub,"goto_if_set FLAG_PKHG_RE_R8_WHIRLPOOL_GIFT",
                "check_registered_phone_number PHONE_CONTACT_BAOBA",
                "hasitem ITEM_HM05, 1","hasspaceforitem ITEM_HM05, 1",
                "giveitem_no_check ITEM_HM05, 1","hasitem ITEM_HM05, 1",
                "setflag FLAG_PKHG_RE_R8_WHIRLPOOL_GIFT")
        assert sub.count("giveitem_no_check ITEM_HM05, 1")==1
        assert "no_space:" in sub and "return" in sub
    assert "call pkhg_r8_safari_whirlpool" in codes["D47R0101"]
    assert ".equ FLAG_PKHG_RE_R8_WHIRLPOOL_GIFT, 1036" in (ROOT/"asm/include/flags.inc").read_text()

    plan=json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())
    for archive, changes, total in (("113",{15,16,17,28},29),("135",{97,98},99),
                    ("396",{15,16,17},18),("399",{5,6,10},11),("451",{9,10,55,56,57},58)):
        lines=(ROOT/f"data/text/custom/{archive}.txt").read_text().splitlines()
        assert len(lines)==total,(archive,len(lines))
        assert {int(i) for i in plan[archive]}==changes
        for index,entry in plan[archive].items():
            text=entry["text"]
            assert lines[int(index)]==text.replace("\n",r"\n").replace("\r",r"\r").replace("\f",r"\f")
    assert "Plain Badge" in plan["399"]["6"]["text"]
    assert "Glacier Badge" in plan["113"]["17"]["text"]
    assert "Mineral Badge" in plan["396"]["15"]["text"]
    print("R8 HM source graph, exact native exports, phone gate, 17 altered/appended texts and legacy progression PASS")


if __name__=="__main__":
    main()
