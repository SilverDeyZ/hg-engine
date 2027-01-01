"""R8 Red Scale exchange: strict byte delta against the frozen R7 ROM.

Source mode checks the read-only native disassembly and the exact authored
messages without compiling anything. After the user approves a build, pass
--compiled to verify the actual ROM members. A later controller playtest
should cover no Red Scale, decline, full Bag, receipt and repeat/reload.
"""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path

from ndspy.narc import NARC
from ndspy.rom import NintendoDSRom
from test_r4_route30 import message_records

ROOT = Path(__file__).resolve().parents[2]
R7_SHA = "7326b756f90f2dffb18c8c4c5b001e55fc99adbe5f3446084bb49d5b39fb68c1"
SCRIPT = 229
MESSAGE = 377
BASE_SCRIPT_SHA = "c6ae6535a05ace3b8a25deae6cd29695fc06186185281ebf54a0942027a41293"
DUMP_SHA = "784bc766be5d0f1399369295cd54b938fadd6e821755920c9cc6ed4c813cf24b"
LABEL_SHA = "6dc4f3dd40598596b102b5ea06ef381f24c0fe8f0be87cff4ef6d222436da2c5"
REWARD_OFFSET = 0x14A
EXP_SHARE = 216
LUCKY_EGG = 231
RED_SCALE = 478
INDEXES = (16, 17)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def members(rom, path):
    return NARC(rom.getFileByName(path)).files


def decode(blob, msgenc):
    # Read-only decode of an existing ROM message member, not a build.
    with tempfile.TemporaryDirectory() as d:
        inp = Path(d)/"in.bin"
        out = Path(d)/"out.txt"
        inp.write_bytes(blob)
        subprocess.run([str(msgenc), "-d", "-c", str(ROOT/"charmap.txt"),
                        str(out), str(inp)], check=True, stdout=subprocess.DEVNULL)
        data = out.read_bytes()
    assert data.endswith(b"\r\n")
    return [s.decode("utf-8") for s in data[:-2].split(b"\r\n")]


def expected_text(old):
    changed = old.copy()
    for i in INDEXES:
        assert old[i].endswith("from Professor Oak. {YESNO 0}")
        changed[i] = old[i].replace("Exp. Share", "Lucky Egg").replace(
            "from Professor Oak. {YESNO 0}",
            "from Professor Oak.\rA Pokémon holding it earns more\nExp. Points. {YESNO 0}")
    return changed


def verify_source(old_text):
    script = ROOT/"data/scr_seq/scr_seq_00229_R30R0201.s"
    labels = ROOT/"data/scr_seq/include/event_R30R0201.inc"
    source = script.read_bytes()
    assert source.count(b"goto_if_no_item_space ITEM_LUCKY_EGG, 1, _0194") == 1
    assert sha(source.replace(b"ITEM_LUCKY_EGG", b"ITEM_EXP_SHARE")) == DUMP_SHA
    assert sha(labels.read_bytes()) == LABEL_SHA
    text = (ROOT/"data/text/custom/377.txt").read_text().splitlines()
    assert text == [s.replace("\r",r"\r").replace("\n",r"\n").replace("\f",r"\f")
                    for s in expected_text(old_text)]
    plan = json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())["377"]
    for i in INDEXES:
        assert plan[str(i)]["original_sha256"] == sha(old_text[i].encode())
        assert plan[str(i)]["text"] == expected_text(old_text)[i]
    assert "Steven Stone" in plan["3"]["text"]
    print("Source: native script dump exactly one reward substitution; two messages only PASS")


def expected_script(old):
    assert len(old) == 1116 and sha(old) == BASE_SCRIPT_SHA
    # setvar x8004,216; setvar x8005,1; hasspaceforitem x8004,x8005,result.
    # The same variables are consumed by the existing std_give_item_verbose.
    signature = struct.pack("<9H", 41, 0x8004, EXP_SHARE, 41, 0x8005, 1,
                           127, 0x8004, 0x8005)
    assert old.count(signature) == 1
    assert old.find(signature) + 4 == REWARD_OFFSET
    new = bytearray(old)
    struct.pack_into("<H", new, REWARD_OFFSET, LUCKY_EGG)
    return bytes(new)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", required=True, type=Path)
    p.add_argument("--msgenc", type=Path, default=ROOT/"tools/msgenc")
    p.add_argument("--compiled", type=Path)
    args = p.parse_args()
    with args.baseline.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest() == R7_SHA
    old = NintendoDSRom.fromFile(str(args.baseline))
    old_scripts = members(old,"a/0/1/2")
    old_message = members(old,"a/0/2/7")[MESSAGE]
    old_text = decode(old_message,args.msgenc.resolve())
    verify_source(old_text)
    expected = expected_script(old_scripts[SCRIPT])
    if args.compiled:
        candidate = NintendoDSRom.fromFile(str(args.compiled))
        new_scripts = members(candidate,"a/0/1/2")
        # Exact byte delta: stock entrypoints, yes/no branch, full Bag
        # branch, flags, receipt, Red Scale removal, Oak/Orb and opening
        # scenes remain byte-identical.
        assert new_scripts[SCRIPT] == expected
        assert new_scripts[474] == old_scripts[474]  # callback header
        assert members(candidate,"a/0/3/2")[139] == members(old,"a/0/3/2")[139]
        assert new_scripts[860] == old_scripts[860]  # Violet scientist Exp. Share
        new_message = members(candidate,"a/0/2/7")[MESSAGE]
        a,b = map(message_records,(old_message,new_message))
        assert len(a)==len(b)
        assert {i for i,(x,y) in enumerate(zip(a,b)) if x!=y} == set(INDEXES)
        assert decode(new_message,args.msgenc.resolve()) == expected_text(old_text)
        print("Compiled ROM: member229 exact operand, Violet scientist and Mr. Pokémon events preserved, two exact text records PASS")
    else:
        print("R7 script and source verified; compiled ROM intentionally not tested")


if __name__ == "__main__":
    main()
