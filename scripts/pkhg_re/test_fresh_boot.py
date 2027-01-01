"""Fresh-game controller-only release gate (both genders; no savestates).

Tests Oak introduction -> shrink -> bedroom rendering, prolonged idle and
real input. Each worker uses an empty, unique HOME/XDG and a separate process.
C-level emulator output is captured and undefined ARM9 instructions fail the
gate. This is the regression for R4's black screen on first New Game.
Full release QA additionally plays through Mom and starter, saves normally,
then reloads its native battery save in a fresh emulator.
"""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

BOOT=["720","A:4:2:120"]
INTRO={
    "boy":["touch:128:153:120","A:6:2:90","A:12:2:80","A:10:4:100",
           "touch:217:70:80","A:8:2:100","300"],
    "girl":["touch:128:153:120","A:6:2:90","A:5:2:80","A:4:2:80",
            "A:3:2:80","touch:190:103:120","touch:65:62:120","A:3:2:100",
            "touch:217:70:80","A:8:2:100","300"],
}
MOVE=["UP:1:16:30","LEFT:1:16:30","DOWN:1:16:30"]


def worker(rom,out,symbol,gender):
    out.mkdir(parents=True,exist_ok=False)
    for key,sub in [('HOME','home'),('XDG_CACHE_HOME','cache'),
                    ('XDG_CONFIG_HOME','config'),('XDG_DATA_HOME','data')]:
        p=out/sub;p.mkdir();os.environ[key]=str(p.resolve())
    os.environ.setdefault("SDL_VIDEODRIVER","dummy")
    os.environ.setdefault("SDL_AUDIODRIVER","dummy")
    from playtest_step import DeSmuME,digest
    from playtest_session import actions,field_telemetry
    from read_party_telemetry import read_party,SAVE_SYMBOL,HEADER_BASE,DYNAMIC_BASE
    emu=DeSmuME()
    evidence={"kind":"fresh-controller-only","rom_sha256":digest(rom),
              "gender":gender,"symbol":hex(symbol),"steps":[]}
    def capture(label,commands):
        actions(emu,commands,5)
        im=emu.screenshot()
        im.save(out/(label+".png"))
        f=field_telemetry(emu,symbol)
        colors=im.getcolors(1_000_000)
        assert colors is not None and len(colors)>100,(label,colors)
        assert f["map"]==64,(label,f)
        info=read_party(emu)
        assert info["johto_badges_mask"]==0 and not info["party"],info
        # include/save.h PlayerProfile.gender is 24 bytes into the profile
        # within save block 1, after its four-byte Options prefix.
        save=emu.memory.read(SAVE_SYMBOL,SAVE_SYMBOL,4,False)
        header=save+HEADER_BASE+16
        bid,size,offset=struct.unpack("<III",emu.memory.read(header,header+12,1,False))
        assert bid==1 and size>=36 and offset+size<=0x2f000
        addr=save+DYNAMIC_BASE+offset+4+24
        actual_gender=emu.memory.read(addr,addr,1,False)
        assert actual_gender==int(gender=="girl"),(gender,actual_gender)
        item={"label":label,"actions":commands,"field":f,"colors":len(colors),
              "player_gender":actual_gender,"trainer":info}
        evidence["steps"].append(item)
        print(label,gender,f,len(colors),"colors",flush=True)
        return f
    try:
        emu.open(str(rom.resolve()));emu.volume_set(0)
        actions(emu,BOOT,5)
        im=emu.screenshot();im.save(out/"boot.png")
        bedroom=capture("bedroom",INTRO[gender])
        assert (bedroom["x"],bedroom["z"])==(6,6),bedroom
        idle=capture("idle",["1200"])
        assert idle==bedroom,(idle,bedroom)
        moved=capture("movement",MOVE)
        assert (moved["x"],moved["z"])!=(idle["x"],idle["z"]),moved
    finally:
        emu.destroy()
    evidence.update(status="complete",initial_actions=BOOT)
    (out/"manifest.json").write_text(json.dumps(evidence,indent=2)+"\n")
    print(gender,"fresh bedroom, idle, input PASS",flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--field-symbol",type=lambda x:int(x,0))
    p.add_argument("--offsets",type=Path,default=Path("offsets.ini"))
    p.add_argument("--gender",choices=("both","boy","girl"),default="both")
    p.add_argument("--worker",action="store_true",help=argparse.SUPPRESS)
    a=p.parse_args()
    symbol=a.field_symbol
    if symbol is None:
        symbol=next(int(line.split()[1],16) for line in a.offsets.read_text().splitlines()
                    if line.startswith("gFieldSysPtr:"))
    if a.worker:
        assert a.gender!="both"
        worker(a.rom,a.output,symbol,a.gender)
        return
    a.output.mkdir(parents=True,exist_ok=False)
    for gender in ("boy","girl") if a.gender=="both" else (a.gender,):
        result=subprocess.run([sys.executable,__file__,str(a.rom.resolve()),
                               "--output",str((a.output/gender).resolve()),
                               "--field-symbol",hex(symbol),"--gender",gender,
                               "--worker"],capture_output=True,text=True,timeout=300)
        combined=result.stdout+"\n"+result.stderr
        (a.output/(gender+".log")).write_text(combined)
        print(combined)
        assert result.returncode==0,(gender,result.returncode)
        assert "undefined instruction" not in combined.lower(),gender
    print("Fresh boot controller release gate PASS")


if __name__=="__main__":
    main()
