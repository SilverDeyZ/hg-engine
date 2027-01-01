"""Verify pilot encounter tables and both regional dex archives in a built ROM."""
import re
import struct
from sys import argv
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from generate_early_routes import ROOT, HERE, PLAN, PERIODS, generate

def test(path):
    order=generate(check=True)
    ids={m[0]:int(m[1]) for m in re.findall(r"#define\s+SPECIES_([A-Z0-9_]+)\s+(\d+)\b", (ROOT/"include/constants/species.h").read_text())}
    encounters={m[0]:int(m[1]) for m in re.findall(r"(ENCDATA_[A-Z0-9_]+)\s*=\s*(\d+)", (ROOT/"include/constants/encounter_tables.h").read_text())}
    rom=NintendoDSRom.fromFile(path)
    def narc(name):
        return NARC(rom.files[rom.filenames.idOf(name)])
    land=narc("a/0/3/7")
    for r in PLAN["routes"]:
        b=land.files[encounters[r["id"]]]
        assert list(b[8:20])==r["levels"], (r["route"],"levels")
        for i,p in enumerate(PERIODS):
            actual=struct.unpack_from("<12H",b,20+24*i)
            expected=tuple(ids[m] for m in r[p])
            assert actual==expected,(r["route"],p,actual,expected)
        print("Route",r["route"],"all 36 species slots and 12 levels PASS")
    dex=narc("a/1/3/8").files[0]
    sort=narc("a/2/1/4").files[12]
    expected=tuple(ids[m] for m in order)
    assert len(sort)==len(expected)*2, (len(sort),len(expected))
    assert struct.unpack("<"+"H"*len(expected),sort)==expected
    for i,mon_id in enumerate(expected,1):
        assert struct.unpack_from("<H",dex,mon_id*2)[0]==i,(mon_id,i)
    print(f"Both dex archives: {len(order)} correctly ordered entries PASS")

if __name__=="__main__": test(argv[1] if len(argv)>1 else "test.nds")
