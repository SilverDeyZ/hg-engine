"""Reload an actual HGSS battery .sav in a fresh DeSmuME process.
Uses a clean, writable per-test XDG config with raw .sav under desmume/.
This is the emulator's normal raw-save loading path; the API import alone
did not survive startup on this py-desmume build. Does not edit the save.
Observe Continue/gameplay before reporting success.
"""
import argparse
import json
import os
import shutil
from pathlib import Path
from playtest_session import DeSmuME, actions, field_telemetry, digest
from read_party_telemetry import read_party


def main(rom, save, out, state_symbol, commands):
    if save.stat().st_size!=524288: raise ValueError("Expected 512 KiB HGSS raw battery save")
    out.mkdir(parents=True,exist_ok=False)
    config=out.resolve()/"config"
    (config/"desmume").mkdir(parents=True)
    for name in ("home","data","cache"): (out/name).mkdir()
    os.environ.update(HOME=str((out/"home").resolve()),XDG_CONFIG_HOME=str(config),
                      XDG_DATA_HOME=str((out/"data").resolve()),XDG_CACHE_HOME=str((out/"cache").resolve()))
    dest=config/"desmume"/(rom.stem+".sav")
    shutil.copyfile(save,dest)
    assert digest(dest)==digest(save)
    emu=DeSmuME()
    try:
        emu.open(str(rom.resolve()),auto_resume=True)
        emu.volume_set(0)
        actions(emu,commands)
        emu.screenshot().save(out/"screen.png")
        state=out/"step.dst";emu.savestate.save_file(str(state.resolve()))
        try: field=field_telemetry(emu,state_symbol)
        except (ValueError,TypeError): field=None
        try: trainer=read_party(emu)
        except (ValueError,TypeError): trainer=None
        result={"kind":"controller-only","status":"complete","rom_sha256":digest(rom),"state_sha256":digest(state),
                "from_battery_save_sha256":digest(save),"actions":commands,"field":field,"trainer":trainer}
        (out/"manifest.json").write_text(json.dumps(result,indent=2)+"\n")
        print(json.dumps(result))
    finally: emu.destroy()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path);p.add_argument("save",type=Path);p.add_argument("out",type=Path)
    p.add_argument("--field-symbol",type=lambda s:int(s,0))
    p.add_argument("--commands",nargs="+",default=["720","A:4:2:120","300"])
    a=p.parse_args();main(a.rom,a.save,a.out,a.field_symbol,a.commands)
