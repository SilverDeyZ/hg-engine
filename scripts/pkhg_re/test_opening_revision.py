"""Static binary regression tests for FF-R04–FF-R10.

This small VM executes the actual assembled helper bytecode, not game UI.
It models script flags, inventory, party count and menu answers. Native gifts,
actor movement and capture tutorial require real emulator tests separately.
Run on a built ROM, or --assembled-dir containing individual assembler/ld outputs.
"""
import argparse
import json
import re
import struct
from dataclasses import dataclass, field
from pathlib import Path

import ndspy.rom
import ndspy.narc

SHOES_VAR = 0x800C
RESULT = 0x800C
ITEM_VAR, QTY_VAR = 0x8004, 0x8005
OUTCOME = 0x4004
PARTY_SLOT = 0x4005
GIFT_FLAG, ROD_FLAG = 1042, 117
EEVEE, OLD_ROD = 133, 445
DEDE_TAG, EEVEE_TAG, MARILL_TAG = 1050, 1051, 1032


def p(fmt, *values):
    return struct.pack("<" + fmt, *values)


def find_unique(blob, pattern):
    matches = [i for i in range(len(blob)) if blob.startswith(pattern, i)]
    assert len(matches) == 1, matches
    return matches[0]


def get_entry(blob, index):
    offset = index * 4
    return offset + 4 + struct.unpack_from("<i", blob, offset)[0]


@dataclass
class State:
    flags: set = field(default_factory=set)
    bag: dict = field(default_factory=dict)
    space: bool = True
    accepts_item: bool = True
    party: list = field(default_factory=lambda: [252])
    accepts_gift: bool = True
    shoes: bool = False
    choices: list = field(default_factory=list)
    events: list = field(default_factory=list)
    vars: dict = field(default_factory=dict)
    maps: set = field(default_factory=set)

    def value(self, v):
        return self.vars.get(v, 0) if v >= 0x4000 else v


def execute(blob, start, s):
    pc = start
    cmp = 0
    def read(fmt):
        nonlocal pc
        out = struct.unpack_from("<" + fmt, blob, pc)
        pc += struct.calcsize("<" + fmt)
        return out
    def compare(a, b):
        return 0 if a < b else 1 if a == b else 2
    for _ in range(200):
        op, = read("H")
        if op == 27 or op == 2:
            return s
        if op == 22:
            off, = read("i")
            pc += off
        elif op == 28:
            c, off = read("Bi")
            if (cmp == 0, cmp == 1, cmp == 2, cmp <= 1, cmp >= 1, cmp != 1)[c]:
                pc += off
        elif op == 17:
            var, val = read("HH")
            cmp = compare(s.value(var), val)
        elif op == 18:
            a, b = read("HH")
            cmp = compare(s.value(a), s.value(b))
        elif op == 41:
            var, val = read("HH")
            s.vars[var] = val
        elif op == 32:
            flag, = read("H")
            cmp = int(flag in s.flags)
        elif op == 30:
            flag, = read("H")
            s.flags.add(flag)
            s.events.append(("flag", flag))
        elif op == 45:
            msg, = read("B")
            s.events.append(("msg", msg))
        elif op == 78:
            fanfare, = read("H")
            s.events.append(("fanfare", fanfare))
        elif op in (50, 53, 79, 175, 746, 747):
            pass
        elif op == 292:
            var, = read("H")
            s.vars[var] = int(s.shoes)
        elif op == 293:
            assert not s.shoes
            s.shoes = True
            s.events.append(("shoes", 1))
        elif op == 748:
            var, = read("H")
            s.vars[var] = s.choices.pop(0)
        elif op == 332:
            var, = read("H")
            s.vars[var] = len(s.party)
        elif op == 137:
            species, level, item, a, b, var = read("6H")
            assert (species, level, item, a, b) == (EEVEE, 5, 0, 0, 0)
            assert len(s.party) < 6
            if s.accepts_gift:
                s.party.append(species)
                s.events.append(("gift", species))
            s.vars[var] = int(s.accepts_gift)
        elif op == 101:
            obj, = read("H")
            s.events.append(("hide", obj))
        elif op == 174:
            read("4H")
        elif op == 173:
            slot, var = read("HH")
            s.events.append(("nickname", s.value(slot)))
            s.vars[var] = 0
        elif op == 128:
            item, qty, result = read("3H")
            s.vars[result] = int(s.bag.get(s.value(item), 0) >= s.value(qty))
        elif op == 127:
            item, qty, result = read("3H")
            assert (s.value(item), s.value(qty)) == (OLD_ROD, 1)
            s.vars[result] = int(s.space)
        elif op == 125:
            item, qty, result = read("3H")
            item, qty = s.value(item), s.value(qty)
            assert (item, qty) == (OLD_ROD, 1) and s.space
            if s.accepts_item:
                s.bag[item] = s.bag.get(item, 0) + qty
                s.events.append(("item", item))
            s.vars[result] = int(s.accepts_item)
        elif op == 20:
            std, = read("H")
            assert std == 2033 and s.space
            item, qty = s.vars[ITEM_VAR], s.vars[QTY_VAR]
            s.bag[item] = s.bag.get(item, 0) + qty
            s.events.append(("item", item))
        elif op == 190:
            read("B")
        elif op == 145:
            card, = read("B")
            s.maps.add(card)
            s.events.append(("card", card))
        elif op == 73:
            se, = read("H")
            s.events.append(("se", se))
        elif op == 75:
            se, = read("H")
            s.events.append(("wait_se", se))
        elif op in (96, 97, 104):
            # lock/release/faceplayer are cosmetic in the helper VM.
            pass
        else:
            raise AssertionError(f"Unsupported opcode {op} at {pc - 2:#x}")
    raise AssertionError("Helper did not terminate")


def check_mom(blob):
    shoes = find_unique(blob, p("HH", 292, SHOES_VAR))
    a = execute(blob, shoes, State())
    assert a.shoes and a.events == [("msg",39),("shoes",1),("se",1500),("wait_se",1500),("msg",40)]
    b = execute(blob, shoes, State(shoes=True))
    assert b.shoes and b.events == []
    gift = find_unique(blob, p("HHHHH", 41, OUTCOME, 0, 32, GIFT_FLAG))
    full = execute(blob, gift, State(party=[252]*6, choices=[0]))
    assert len(full.party) == 6 and GIFT_FLAG not in full.flags and ("msg",42) in full.events
    decline = execute(blob, gift, State(choices=[1]))
    assert len(decline.party) == 1 and GIFT_FLAG not in decline.flags and ("msg",43) in decline.events
    again = execute(blob, gift, State(flags={GIFT_FLAG}))
    assert again.events == []
    failed = execute(blob, gift, State(choices=[0], accepts_gift=False))
    assert GIFT_FLAG not in failed.flags and ("hide",1) not in failed.events and ("msg",47) in failed.events
    for nickname in (0,1):
        s = execute(blob, gift, State(party=[252,263,396,304,403], choices=[0,nickname]))
        assert s.party[-1] == EEVEE and len(s.party) == 6
        assert GIFT_FLAG in s.flags and s.vars[OUTCOME] == 1
        assert s.events.index(("gift",EEVEE)) < s.events.index(("flag",GIFT_FLAG)) < s.events.index(("hide",1))
        assert (("nickname",5) in s.events) == (nickname == 0)
        # Reload/next interaction represented by restored state, never duplicate.
        s.events.clear()
        execute(blob, gift, s)
        assert len(s.party) == 6 and s.events == []
    # Existing talk-to-Mom branches must retain their two gift callsites.
    calls = []
    for i in range(gift):
        if blob[i:i+2] == p("H",26) and i+6+struct.unpack_from("<i",blob,i+2)[0] == gift:
            calls.append(i)
    assert len(calls) == 2, calls
    print("Mom: shoes once, 6 gift scenarios + repeat, both callsites PASS")


def check_guide(blob, home):
    prefix = p("HHHB",32,ROD_FLAG,28,1)
    helper = find_unique(blob,prefix)
    # At-home helper is directly in script export 1 after select/lock/face.
    home_helper = find_unique(home,prefix)
    for f, item, space, accepts in [(False,0,True,True),(False,1,True,True),
                                       (True,1,True,True),(False,0,False,True),
                                       (False,0,True,False)]:
        initial = {ROD_FLAG} if f else set()
        for source, addr, expects_map in ((blob,helper,True),(home,home_helper,False)):
            s = execute(source,addr,State(flags=initial.copy(),bag={OLD_ROD:item},
                                          space=space,accepts_item=accepts))
            expect_new = not f and not item and space and accepts
            assert s.bag[OLD_ROD] == item + int(expect_new)
            assert (ROD_FLAG in s.flags) == (f or item != 0 or expect_new)
            # The new receipt must never claim an item that failed to enter the bag.
            receipt = 28 if expects_map else 3
            assert (("msg",receipt) in s.events) == expect_new
            assert (1 in s.maps) == expects_map
            if expect_new:
                assert s.events.index(("item",OLD_ROD)) < s.events.index(("flag",ROD_FLAG))
    calls = [
        i for i in range(len(blob)-5)
        if blob[i:i+2] == p("H",26)
        and i+6+struct.unpack_from("<i",blob,i+2)[0] == helper
    ]
    assert len(calls) == 4, calls  # direct, 4-position scene, unexpected + legacy
    print("Guide: 5 inventory/flag/space/grant-result cases x 2 entry points; 4 scene callsites; Map Card only outdoors PASS")


def objects(blob):
    nbg, = struct.unpack_from("<I",blob)
    pos = 4 + nbg*20
    n, = struct.unpack_from("<I",blob,pos)
    pos += 4
    obs = list(struct.iter_unpack("<HHHHHHhHHHhhHHl",blob[pos:pos+32*n]))
    return {o[0]:o for o in obs}


TARGETS = {30:{7},35:{12},57:{3,9},94:{2},114:{17},115:{3},302:{2},335:{6},341:{1}}
def check_events(event, original_event=None):
    total = 0
    for mid, ids in TARGETS.items():
        obs = objects(event(mid))
        for i in ids:
            assert obs[i][1] == DEDE_TAG, (mid,i,obs[i])
            if original_event:
                old = objects(original_event(mid))[i]
                assert old[1] == MARILL_TAG and obs[i][:1]+obs[i][2:] == old[:1]+old[2:]
            total += 1
    o = objects(event(60))[1]
    assert o[1] == EEVEE_TAG and o[4] == GIFT_FLAG and o[5] == 8
    assert o[2] == 3 and o[10:14] == (0,1,10,7)
    print(f"{total} Dedenne map objects and home Eevee object/flag/movement PASS")


def check_capture(blob):
    # item_vars POke Ball, 25 + callstd std_give_item_verbose
    signature = p("HHHHHHHH",41,ITEM_VAR,4,41,QTY_VAR,25,20,2033)
    find_unique(blob,signature)
    assert p("HHHHHHHH",41,ITEM_VAR,4,41,QTY_VAR,5,20,2033) not in blob
    print("Capture tutorial: compiled 25 Poké Balls grant, no old 5 grant PASS")


def check_fisher(blob):
    a,b = get_entry(blob,1),get_entry(blob,2)
    target=blob[a:b]
    assert p("HB",45,5) in target and p("HH",20,2033) not in target
    assert p("HH",32,ROD_FLAG) not in target
    print("Route32 fisher only explains fishing; no item grant PASS")


def check_story_timing(script):
    """R3: each visible cry box/guide receipt is gated by a real button."""
    # The cry and box opcodes are adjacent: no sound wait before the box.
    for i, species, msg in ((842,752,33),(845,133,46),(849,752,4)):
        find_unique(script(i), p("HHHHBHHH",76,species,0,45,msg,77,50,53))
    # Standalone attention cries in the route tutorial/Goldenrod are not
    # dialogue boxes. Keep their original audio timing, don't invent text.
    for i in (93,225):
        find_unique(script(i), p("HHHH",76,752,0,77))
    guide, home = script(850), script(855)
    assert guide.count(p("HBHH",45,0,50,53)) == 3
    find_unique(guide,p("HBHH",45,9,50,53))
    find_unique(guide,p("HBHH",45,25,50,53))
    find_unique(home,p("HBHH",45,1,50,53))
    # The actual new local receipt (not a subsequent pocket message) is
    # displayed throughout the fanfare and waits until the player advances.
    for source,msg in ((guide,28),(home,3)):
        find_unique(source,p("HHHH",125,OLD_ROD,1,RESULT))
        find_unique(source,p("HHHBHHH",78,1186,45,msg,79,50,53))
    # Map Card registration/fanfare then explicit button, separate town map
    # acknowledgement. All farewells already wait before departure.
    find_unique(guide,p("HHBHHHBHBHH",79,145,1,50,53,190,0,45,11,50,53))
    assert guide.count(p("HBHH",45,26,50,53)) == 4
    print("R3 story: 3 concurrent cry boxes + 2 cues; all 4 guide pathways, Old Rod and Map Card button gates PASS")


def check_story_dialogue():
    plan=json.loads(Path(__file__).with_name("chapter1_dialogue.json").read_text())
    elm, mr=plan["543"], plan["377"]
    assert mr["0"]["text"] == mr["1"]["text"]
    assert elm["36"]["text"] == elm["37"]["text"]
    assert "Steven Stone" not in elm["4"]["text"]
    assert "Steven Stone" in mr["3"]["text"]
    assert "stone began to glow" in mr["3"]["text"] and "close to the Egg" in mr["3"]["text"]
    assert "Steven Stone" in elm["35"]["text"] and "close to the Egg" in elm["35"]["text"]
    assert "Steven Stone left" in elm["106"]["text"] and "Mega Stone" in elm["106"]["text"]
    assert not any(re.search(r"[-‐‑‒–—]",entry["text"]) for entry in elm.values())
    for archive,msg in (("550","28"),("554","3")):
        assert plan[archive][msg]["text"] == "You obtained the Old Rod!"
    print("R3 dialogue: coherent first Steven reveal, natural punctuation and receipt text PASS")
    # R8: explicit script button gate must be the only terminal gate.
    # Internal paragraph pauses still advance pages; receipts retain
    # their explicit waits. Check every Guide message actually used.
    text_dir=Path(__file__).resolve().parents[2]/"data/text/custom"
    guide=(text_dir/"550.txt").read_text().splitlines()
    home=(text_dir/"554.txt").read_text().splitlines()
    for archive,lines,ids in (("550",guide,(0,9,10,11,25,26,27,28)),
                              ("554",home,(0,1,2,3))):
        for msg in ids:
            assert not lines[msg].endswith((r"\r",r"\f",r"\n")), (archive,msg,"redundant terminal gate")
    for msg_id,internal in ((0,1),(9,1),(11,0)):
        entry=plan["550"][str(msg_id)]
        assert entry["remove_terminal_pause"] is True
        assert entry["text"].count("\r")==internal
        assert not entry["text"].endswith(("\r","\f","\n"))
    assert "{STRVAR_1 3, 0, 0}" in plan["550"]["11"]["text"]
    # Home advice intentionally remains multi-page.
    assert home[0].count(r"\r")==5
    print("R8 Guide: no redundant terminal pauses; internal pages and all distinct receipts preserved PASS")


def expected_dedenne_r3(i, a):
    """Exact original-byte transform for the authored timing changes."""
    if i == 849:
        old=p("HBHHHH",45,4,76,183,0,77)
        new=p("HHHHBH",76,752,0,45,4,77)
        find_unique(a,old)
        return a.replace(old,new)
    if i == 842:
        # New 2-byte wait_button plus 2-byte alignment immediately before
        # the final movement tables. Three export pointers and two internal
        # movement displacements shift by those exact amounts.
        b=bytearray(a)
        for at, before, after in ((0x34,0xd0,0xd4),(0x38,0xe1,0xe5),
                                  (0x3c,0xf4,0xf8),(0x16d5,0x1b,0x1d),
                                  (0x16df,0x1d,0x1f)):
            assert b[at] == before
            b[at] = after
        assert b[0x16c6:0x16c8] == p("H",183)
        b[0x16c6:0x16c8] = p("H",752)
        b[0x16f0:0x16f0] = b"\x00\x00"
        b[0x16cf:0x16cf] = p("H",50)
        return bytes(b)
    raise AssertionError(i)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom",nargs="?",type=Path)
    parser.add_argument("--assembled-dir",type=Path)
    parser.add_argument("--original",type=Path)
    args=parser.parse_args()
    assert bool(args.rom) != bool(args.assembled_dir)
    if args.assembled_dir:
        root=args.assembled_dir
        def script(i): return (root/f"s{i:05d}.bin").read_bytes()
        def event(i):
            f,=root.glob(f"e{i:03d}_*.bin")
            return f.read_bytes()
    else:
        r=ndspy.rom.NintendoDSRom.fromFile(str(args.rom))
        ss=ndspy.narc.NARC(r.getFileByName("a/0/1/2")).files
        es=ndspy.narc.NARC(r.getFileByName("a/0/3/2")).files
        def script(i): return ss[i]
        def event(i): return es[i]
    original_event=None
    if args.original:
        r=ndspy.rom.NintendoDSRom.fromFile(str(args.original))
        orig=ndspy.narc.NARC(r.getFileByName("a/0/3/2")).files
        original_scripts=ndspy.narc.NARC(r.getFileByName("a/0/1/2")).files
        def original_event(i): return orig[i]
        for i in (93,842,849,225):
            a, b = original_scripts[i], script(i)
            if i in (842,849):
                assert b == expected_dedenne_r3(i,a), i
            else:
                if i == 225:
                    # R8 adds export 9 after the nine original exports.
                    # The header grows four bytes. Undo only that relocation;
                    # the complete old tutorial/NPC script body must still
                    # match the historical exact original-ROM change set.
                    assert get_entry(b,9)==len(a)+4
                    assert b[40:42]==a[36:38]
                    old_header=struct.pack("<9I",*(o-4 for o in struct.unpack_from("<9I",b)))
                    assert len(b)>len(a)+4
                    b=old_header+b[40:len(a)+4]
                changes = sorted((x,y) for x,y in zip(a,b) if x != y)
                expected = [(183,240),(0,2)] + ([(5,25)] if i == 225 else [])
                assert len(a) == len(b) and changes == sorted(expected), (i,changes)
        print("Four Marill/capture scripts: exact original-ROM R3 byte deltas PASS")
    check_mom(script(845))
    check_guide(script(850),script(855))
    check_events(event,original_event)
    check_capture(script(225))
    check_fisher(script(233))
    check_story_timing(script)
    check_story_dialogue()


if __name__=="__main__":
    main()
