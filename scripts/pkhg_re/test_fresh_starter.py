"""Fresh girl -> Mom -> Treecko -> native save/reload release regression.

Controller inputs derived from the successful R4.1 playtest, not savestates.
The separate test_fresh_boot.py covers both gender bedroom paths.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from test_fresh_boot import BOOT, INTRO

STEPS = [
    ("bedroom", INTRO["girl"], 64),
    ("stairs", ["LEFT:1:40:5", "UP:1:25:100", "LEFT:1:14:100", "UP:1:16:120", "200", "RIGHT:1:16:40", "UP:1:8:100"], 64),
    ("downstairs", ["UP:1:8:120", "LEFT:1:8:120", "180"], 63),
    ("mom", ["A:14:2:85"], 63),
    ("dialogue", ["DOWN:1:64:240", "300", "A:5:2:100", "300"], 63),
    ("exit", ["DOWN:1:64:300", "300"], 60),
    ("dedenne", ["600", "LEFT:1:56:120", "600"], 60),
    ("lab_approach", ["LEFT:1:16:24", "UP:1:24:24"], 60),
    ("lab", ["LEFT:1:32:24", "UP:1:16:180", "300"], 61),
    ("elm", ["UP:1:56:120", "A:9:2:80", "A:1:2:100"], 61),
    ("starter_approach", ["A:4:2:100", "RIGHT:1:32:24", "UP:1:16:40", "A:1:2:160"], 61),
    ("starter_select", ["touch:128:111:120", "touch:128:111:120", "180"], 61),
    ("starter", ["touch:128:111:240", "A:5:2:100", "touch:217:70:100", "A:12:2:75"], 61),
    ("save", ["touch:124:75:100", "A:1:2:100", "A:1:2:100", "1800"], 61),
]

def worker(rom, out, symbol):
    out.mkdir(exist_ok=False)
    for key, name in [("HOME","home"),("XDG_CONFIG_HOME","config"),
                      ("XDG_DATA_HOME","data"),("XDG_CACHE_HOME","cache")]:
        path=out/name; path.mkdir(); os.environ[key]=str(path.resolve())
    os.environ.setdefault("SDL_VIDEODRIVER","dummy")
    os.environ.setdefault("SDL_AUDIODRIVER","dummy")
    from playtest_step import DeSmuME, digest
    from playtest_session import actions, field_telemetry
    from read_party_telemetry import read_party
    emu=DeSmuME()
    evidence={"kind":"fresh-controller-only", "rom_sha256":digest(rom), "steps":[]}
    try:
        emu.open(str(rom.resolve())); emu.volume_set(0)
        actions(emu, BOOT, 5)
        for label, commands, map_id in STEPS:
            actions(emu, commands, 5)
            if label=="lab":
                for _ in range(8):
                    pos=field_telemetry(emu,symbol)
                    if pos["map"]==61: break
                    assert pos["map"]==60, pos
                    if pos["x"]>684: key="LEFT"
                    elif pos["x"]<684: key="RIGHT"
                    elif pos["z"]>393: key="UP"
                    else: key="DOWN"
                    extra=[f"{key}:1:8:120"]
                    actions(emu,extra,5)
                    commands=commands+extra
            screenshot=emu.screenshot()
            screenshot.save(out/(label+".png"))
            field=field_telemetry(emu,symbol); trainer=read_party(emu)
            print(label, field, trainer["party"], flush=True)
            assert field["map"]==map_id, (label, field)
            assert len(screenshot.getcolors(1_000_000))>100, label
            assert trainer["johto_badges_mask"]==0, trainer
            if label in ("starter","save"):
                assert len(trainer["party"])==1, trainer
                assert trainer["party"][0]["species"]==252 and trainer["party"][0]["level"]==5, trainer
            else:
                assert not trainer["party"], trainer
            evidence["steps"].append({"name":label,"actions":commands,"field":field,"trainer":trainer})
        dest=out/"FreshStarter.sav"
        assert emu.backup.export_file(str(dest.resolve())), "native export failed"
        assert dest.stat().st_size==524288, dest.stat().st_size
        evidence["native_sha256"]=digest(dest)
    finally:
        emu.destroy()
    (out/"manifest.json").write_text(json.dumps(evidence,indent=2)+"\n")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--field-symbol",type=lambda s:int(s,0))
    p.add_argument("--worker",action="store_true",help=argparse.SUPPRESS)
    a=p.parse_args()
    symbol=a.field_symbol
    if symbol is None:
        symbol=next(int(line.split()[1],16) for line in Path("offsets.ini").read_text().splitlines() if line.startswith("gFieldSysPtr:"))
    if a.worker:
        worker(a.rom,a.output,symbol); return
    a.output.mkdir(parents=True,exist_ok=False)
    run=subprocess.run([sys.executable,__file__,str(a.rom.resolve()),"--output",str(a.output/"fresh"),"--field-symbol",hex(symbol),"--worker"],capture_output=True,text=True,timeout=600)
    output=run.stdout+"\n"+run.stderr
    (a.output/"fresh.log").write_text(output)
    print(output,flush=True)
    assert run.returncode==0 and "undefined instruction" not in output.lower(), run.returncode
    run=subprocess.run([sys.executable,str(Path(__file__).with_name("load_battery_save.py")),str(a.rom.resolve()),str(a.output/"fresh"/"FreshStarter.sav"),str(a.output/"reload"),"--field-symbol",hex(symbol)],capture_output=True,text=True,timeout=300)
    output=run.stdout+"\n"+run.stderr
    (a.output/"reload.log").write_text(output)
    print(output,flush=True)
    assert run.returncode==0 and "undefined instruction" not in output.lower(), run.returncode
    first=json.loads((a.output/"fresh"/"manifest.json").read_text())
    second=json.loads((a.output/"reload"/"manifest.json").read_text())
    assert second["trainer"]==first["steps"][-1]["trainer"], second
    assert second["field"]==first["steps"][-1]["field"], second
    assert second["from_battery_save_sha256"]==first["native_sha256"], second
    print("Fresh start, Mom, Treecko, actual native save and independent reload PASS")

if __name__=="__main__":
    main()

