"""Exact R8-to-R9 compiled scope across the entire ROM.
Proves all ancillary archives, stock scripts, engine (except independent
instruction scheduling), and overlays stay intact. Lot tests check content.
"""
import argparse
import hashlib
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
R8="81747dbdd3ef6980f48fd9077d00b0c6aa582d318fcd648a18fe8e482b888d6b"
EXPECTED={
    "a/0/1/2":{233,850,857,863},
    "a/0/2/7":{375,381,550,553,555,556,557,559,560,561},
    "a/0/3/2":{31,64,67,69,70,152,153,154,155},
    "a/0/3/7":{5},
    "a/0/6/5":{24},
    "a/1/3/8":{0},
    "a/2/1/4":{12}
}
def main():
    p=argparse.ArgumentParser();p.add_argument("--baseline",required=True,type=Path);p.add_argument("--compiled",required=True,type=Path);c=p.parse_args()
    with c.baseline.open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==R8
    a,b=(NintendoDSRom.fromFile(str(x)) for x in (c.baseline,c.compiled))
    assert a.arm9==b.arm9 and a.arm7==b.arm7 and a.arm9OverlayTable==b.arm9OverlayTable and a.arm7OverlayTable==b.arm7OverlayTable
    changed={i for i,(u,v) in enumerate(zip(a.files,b.files)) if u!=v}
    target={a.filenames.idOf(n) for n in EXPECTED}
    # GCC can reorder two independent instructions in overlay142: mov r1,r4,
    # ldr r2,[r4,r3]. Both forms produce identical registers and flags before
    # the next instruction; no other overlay byte may change.
    if 142 in changed:
        u,v=(bytes(r.loadArm9Overlays([142])[142].data) for r in (a,b))
        assert u[12224:12228]==bytes.fromhex("2100e258")
        assert v==u[:12224]+bytes.fromhex("e2582100")+u[12228:]
        target.add(142)
    assert len(a.files)==len(b.files) and changed==target,changed^target
    for archive,expected in EXPECTED.items():
        u,v=(NARC(r.getFileByName(archive)).files for r in (a,b))
        assert len(u)==len(v) and {i for i,(x,y) in enumerate(zip(u,v)) if x!=y}==expected,archive
    print("R9 complete ROM exact allowlist PASS; native ARM9/ARM7, 964 other scripts minus intended changes, unrelated sprites, HM and progression data preserved.")
if __name__=="__main__":main()
