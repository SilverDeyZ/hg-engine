"""Strict R5 opening delta, based on released R4.1.

Compiled mode validates actual ROM resources; generated mode checks individually
assembled members and the compiled overworld table without building the ROM.
The sound choice is the native Options menu's SEQ_SE_DP_SELECT (1500).
"""
import argparse
import hashlib
import struct
import subprocess
import tempfile
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from test_opening_revision import check_mom
from test_r4_route30 import message_records
from test_r8_route30_healer import verify_healer_script

R41_HASH = "7d53340c165051cee93e87c8e92c36911a8dbed69d048a0a27d96afed526533c"
def row(tag, species):
    return struct.pack("<3H", tag, 297 + species, 0x4E27)
PRE = row(1050, 752) + row(1051, 133)
NEW = row(1112, 709) + row(1113, 556)
# Dynamic followers start at 2500 + species. The first is Bulbasaur.
NEXT = row(2501, 1)

def resources(rom, path):
    return NARC(rom.getFileByName(path)).files

def verify_event(old, new):
    expected = bytearray(old)
    nbg, = struct.unpack_from("<I", old)
    start = 4 + nbg*20
    nob, = struct.unpack_from("<I", old, start)
    # R4.1 -> R5 staged mons + R8 healer/live trainer graphics.
    changes = {1:(320,12,0,0,11),3:(345,344,1,0,3248),
               4:(317,346,1,409,3007),5:(146,319,1,0,3046),
               6:(996,1112,0,406,0),7:(995,1113,0,406,0),
               8:(317,346,0,406,1)}
    seen = set()
    for i in range(nob):
        pos = start + 4 + i*32
        oid, tag, movement, trainer, flag, script = struct.unpack_from("<6H", old, pos)
        if oid in changes:
            prior,revised,expected_trainer,expected_flag,expected_script=changes[oid]
            assert (tag,trainer,flag,script)==(prior,expected_trainer,expected_flag,expected_script)
            struct.pack_into("<H", expected, pos+2, revised)
            seen.add(oid)
    assert seen == set(changes) and bytes(expected) == new
    print("Route30 cumulative exact seven graphic tags, all event bytes preserved PASS")


def verify_text(old, new, expected):
    a, b, c = map(message_records, (old, new, expected))
    assert len(a)==14 and len(b)==len(c)==16
    # R5 msg0 and R8 appended healer texts14/15; existing remaining
    # logical records are exactly preserved.
    assert b==c and b[0]!=a[0] and b[1:14]==a[1:]
    print("Route30 archive375 exact msg0 and appended healer texts14/15 PASS")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,required=True)
    parser.add_argument("--msgenc",type=Path,default=Path(__file__).resolve().parents[2]/"tools/msgenc")
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compiled",type=Path)
    mode.add_argument("--generated-dir",type=Path)
    args=parser.parse_args()
    with args.baseline.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest() == R41_HASH
    old=NintendoDSRom.fromFile(str(args.baseline))
    old_event=resources(old,"a/0/3/2")[31]
    old_msg=resources(old,"a/0/2/7")[375]
    old_ow=bytes(old.loadArm9Overlays([131])[131].data)
    assert old_ow.count(PRE+NEXT)==1
    old_gfx = resources(old,"a/0/8/1")
    for i in (297+709,297+556):
        assert len(old_gfx[i])>0
    root=Path(__file__).resolve().parents[2]
    source=root/"data/text/custom/375.txt"
    assert source.read_text().splitlines()[0] == r"Go, BUNNELBY!\nTackle!\r"
    with tempfile.TemporaryDirectory() as d:
        dest=Path(d)/"expected.bin"
        subprocess.run([str(args.msgenc.resolve()),"-e","-c",str(root/"charmap.txt"),"-k","0x4b1f",str(source),str(dest)],check=True,stdout=subprocess.DEVNULL)
        exp_text=dest.read_bytes()
    if args.compiled:
        rom=NintendoDSRom.fromFile(str(args.compiled))
        event=resources(rom,"a/0/3/2")[31]
        msg=resources(rom,"a/0/2/7")[375]
        mom=resources(rom,"a/0/1/2")[845]
        ow=bytes(rom.loadArm9Overlays([131])[131].data)
        new_gfx=resources(rom,"a/0/8/1")
        for i in (297+709,297+556):
            assert new_gfx[i]==old_gfx[i],i
        # R8 changes only the last native export (doctor script11), while
        # staged encounter, phone calls, other dialogues and header remain exact.
        old_scripts=resources(old,"a/0/1/2")
        new_scripts=resources(rom,"a/0/1/2")
        verify_healer_script(old_scripts[227],new_scripts[227])
        assert old_scripts[472]==new_scripts[472]
    else:
        path=args.generated_dir
        event=(path/"r30.bin").read_bytes()
        msg=(path/"375.bin").read_bytes()
        mom=(path/"mom.bin").read_bytes()
        ow=(path/"ow.bin").read_bytes()
    verify_event(old_event,event)
    verify_text(old_msg,msg,exp_text)
    check_mom(mom)
    assert ow.count(PRE+NEW+row(1114,660)+row(1115,231)+NEXT)==1  # R7 Axew, R8 Phanpy
    assert ow.count(row(1112,709))==1 and ow.count(row(1113,556))==1
    # Confirm both tags map to the same resource used by dynamic followers.
    assert ow.count(row(2500+709,709)) == 1 and ow.count(row(2500+556,556)) == 1
    print("Static graphics tags 1112/1113 map to the same existing Bunnelby/Lillipup overworld resources as their followers PASS")

if __name__=="__main__":
    main()
