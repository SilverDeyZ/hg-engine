"""Actual UI smoke test: fresh game to Elm, then select each Hoenn starter.
Requires py-desmume, Pillow, tesseract. Run on a clean ROM with no existing save.
This is a deterministic controller-input replay, not memory injection.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

from desmume.controls import Keys, keymask
from desmume.emulator import DeSmuME

# Exact observed controller sequence from the 2026-12-29 First Flight build.
# Groups preserve the replay boundary at which DeSmuME was reopened.
GROUPS = [
    "720 A:4:2:120",
    "touch:128:153:120",
    "A:6:2:90",
    "A:12:2:80",
    "A:10:4:100",
    "touch:217:70:80 A:8:2:100",
    "300",
    "LEFT:1:40:5 UP:1:25:100",
    "LEFT:1:14:100 A:12:2:75",
    "DOWN:1:8:5 LEFT:1:8:5 UP:1:15:90",
    "DOWN:1:16:30 LEFT:1:16:30 UP:1:32:100",
    "RIGHT:1:8:20 UP:1:30:100",
    "LEFT:1:20:120 A:20:2:50",
    "DOWN:1:60:120",
    "DOWN:1:80:100",
    "DOWN:1:20:160",
    "DOWN:1:18:15 LEFT:1:90:100",
    "240 A:6:2:70",
    "LEFT:1:80:60",
    "DOWN:1:24:10 LEFT:1:90:60",
    "LEFT:1:100:25 UP:1:60:90",
    "240",
    "UP:1:70:160",
    "ocr:elm_dialogue",
    "A:26:2:30",
    "RIGHT:1:32:10 UP:1:16:30 A:1:2:160",
    "RIGHT:1:32:20 UP:1:2:20 A:1:2:180",
    "UP:1:20:25 A:1:2:180",
    "save:starter_menu touch:75:34:100",
    "touch:180:33:100 touch:75:34:100",
    "touch:128:111:100 touch:128:111:120",
    "180 ocr:mudkip_received",
    "load:starter_menu touch:128:111:100",
    "touch:180:33:120",
    "touch:128:111:120 touch:128:111:240 ocr:torchic_received",
    "load:starter_menu touch:128:111:100 touch:128:111:120 touch:128:111:240 ocr:treecko_received",
]
EXPECTED={
    "elm_dialogue":("Professor Elm","Come closer","something rare"),
    "mudkip_received":("received Mudkip","Professor Elm"),
    "torchic_received":("received Torchic","Professor Elm"),
    "treecko_received":("received Treecko","Professor Elm"),
}

def worker(rom, out, directory, i):
    save=directory/"step.dst"
    emu=DeSmuME()
    try:
        emu.open(str(rom.resolve()))
        emu.volume_set(0)
        if i:emu.savestate.load_file(str(save))
        def frames(n):
            for _ in range(n):emu.cycle(False)
        for action in GROUPS[i].split():
            if action.isnumeric():
                frames(int(action));continue
            verb,*args=action.split(":")
            if verb=="touch":
                x,y,n=map(int,args)
                emu.input.touch_set_pos(x,y);frames(4)
                emu.input.touch_release();frames(n)
            elif verb in ("save","load"):
                p=str(directory/(args[0]+".dst"))
                if verb=="save":emu.savestate.save_file(p)
                else:emu.savestate.load_file(p)
            elif verb=="ocr":
                name=args[0]
                im=emu.screenshot()
                im.save(out/(name+".png"))
                crop=im.crop((6,149,240,184)).resize((936,140))
                path=out/(name+"_text.png")
                crop.save(path)
                txt=subprocess.run(["tesseract",str(path),"stdout","--psm","6"],check=True,capture_output=True,text=True).stdout
                assert all(x in txt for x in EXPECTED[name]),(name,txt)
                print(name,txt.strip().replace("\n"," / "),"PASS",flush=True)
            else:
                count,hold,delay=map(int,args)
                m=keymask(getattr(Keys,"KEY_"+verb))
                for _ in range(count):
                    emu.input.keypad_add_key(m);frames(hold)
                    emu.input.keypad_rm_key(m);frames(delay)
        emu.savestate.save_file(str(save))
    finally:
        emu.destroy()

def run(rom, out, keep_states=False, branch="all"):
    indices=list(range(len(GROUPS))) if branch=="all" else list(range(29))+[35]
    checks=[]
    out.mkdir(parents=True,exist_ok=True)
    if keep_states:
        fixtures=out/"fixtures"
        fixtures.mkdir(exist_ok=False)
        with rom.open("rb") as rf:
            digest=hashlib.file_digest(rf,"sha256").hexdigest()
        (fixtures/"manifest.json").write_text(json.dumps({"rom_sha256":digest,"kind":"controller-only","status":"incomplete"},indent=2))
    with TemporaryDirectory(prefix="pkhg-selection-") as d:
        for n,i in enumerate(indices,1):
            # py-desmume's native global state is not safely reinitialized in
            # one Python interpreter. A fresh process matches the manual run.
            subprocess.run([sys.executable,__file__,str(rom.resolve()),"--output",str(out.resolve()),
                            "--worker",str(i),"--state-dir",d],check=True,capture_output=False)
            for action in GROUPS[i].split():
                if action.startswith("ocr:"):
                    name=action.split(":")[1]
                    checks.append(name)
                    if keep_states:
                        shutil.copyfile(Path(d)/"step.dst",fixtures/(name+".dst"))
            print(f"Controller group {n}/{len(indices)}",flush=True)
        if keep_states:
            manifest=fixtures/"manifest.json"
            m=json.loads(manifest.read_text())
            files={}
            for path in sorted(fixtures.glob("*.dst")):
                with path.open("rb") as sf:
                    files[path.name]=hashlib.file_digest(sf,"sha256").hexdigest()
            m.update(status="complete",assertions=checks,groups=len(indices),files=files,branch=branch)
            manifest.write_text(json.dumps(m,indent=2)+"\n")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--output",type=Path,default=Path("build/pkhg-starter-playtest"))
    p.add_argument("--keep-states",action="store_true",help="Keep ROM-hash-bound actual UI checkpoints for later playtest.")
    p.add_argument("--branch",choices=["all","treecko"],default="all",help="Replay just the Treecko path; does not verify other starters.")
    p.add_argument("--worker", type=int)
    p.add_argument("--state-dir",type=Path)
    a=p.parse_args()
    assert shutil.which("tesseract"),"tesseract required"
    if a.worker is not None:
        worker(a.rom,a.output,a.state_dir,a.worker)
    else:
        run(a.rom,a.output,a.keep_states,a.branch)
