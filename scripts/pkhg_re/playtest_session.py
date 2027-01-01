"""Long-lived DeSmuME playtest controller. JSON lines over stdin; no RAM writes.

Start from a validated playtest_step fixture. Each input group creates a
directory with screen.png, step.dst and a manifest. Use "quit" to stop.
Use --replay (a JSON list of {"id":...,"actions":[...]}) to repeat groups.
"""
import argparse
import json
import sys
import struct
from plan_field_path import World
from pathlib import Path
from playtest_step import DeSmuME, Keys, keymask, digest
from read_party_telemetry import read_party


def actions(emu, commands, frameskip=0):
    def frames(n):
        if not 0 <= n <= 10000:
            raise ValueError("Invalid frame count")
        for i in range(n):
            # CPU and input still advance every frame; suppress intermediate rendering only.
            # Always render the final two frames of an action segment.
            if frameskip and i < n-2 and i % (frameskip+1):
                emu.skip_next_frame()
            emu.cycle(False)
    for action in commands:
        if action.isnumeric():
            frames(int(action))
        else:
            verb, *args = action.split(":")
            if verb == "touch":
                x, y, delay = map(int, args)
                if not (0 <= x < 256 and 0 <= y < 192):
                    raise ValueError("Invalid touch position")
                emu.input.touch_set_pos(x, y); frames(4)
                emu.input.touch_release(); frames(delay)
            else:
                count, hold, delay = map(int,args)
                if not 0 < count <= 100:
                    raise ValueError("Invalid count")
                mask=keymask(getattr(Keys, "KEY_"+verb))
                for _ in range(count):
                    emu.input.keypad_add_key(mask); frames(hold)
                    emu.input.keypad_rm_key(mask); frames(delay)


def field_telemetry(emu, symbol):
    """Read-only telemetry from linked hg-engine FieldSystem pointer and structs.
    Best effort: may be unavailable outside overworld; no RAM modification.
    """
    if symbol is None: return None
    def read(p):
        if not 0x02000000 <= p <= 0x023ffffc or p % 4:
            raise ValueError("Pointer outside DS main RAM")
        return emu.memory.read(p,p,4,False)
    fs=read(symbol)
    loc=read(fs+0x20); av=read(fs+0x40); obj=read(av+0x30)
    map_id=read(loc)
    x,z=read(obj+0x64),read(obj+0x6c)
    direction=read(obj+0x28)
    if map_id>=1000 or x>=4096 or z>=4096 or direction>=4:
        raise ValueError("Not a plausible field location")
    return {"map":map_id,"x":x,"z":z,"facing":direction}


def run(rom, state, root, replay, field_symbol=None, frameskip=0):
    rom_hash = digest(rom)
    old=json.loads((state.parent/"manifest.json").read_text())
    state_hash=digest(state)
    if old["rom_sha256"]!=rom_hash or old["status"]!="complete" or old["kind"]!="controller-only":
        raise ValueError("Incompatible starting fixture")
    if old.get("files",{}).get(state.name,old.get("state_sha256"))!=state_hash:
        raise ValueError("Fixture integrity failure")
    root.mkdir(parents=True, exist_ok=True)
    emu=DeSmuME()
    try:
        emu.open(str(rom.resolve())); emu.volume_set(0)
        emu.savestate.load_file(str(state.resolve()))
        def info():
            try: return field_telemetry(emu,field_symbol)
            except (ValueError,TypeError): return None
        def party_info():
            try: return read_party(emu)
            except (ValueError,TypeError,struct.error): return None
        print("READY", json.dumps({"field":info(),"trainer":party_info()}), flush=True)
        source=state
        worlds={}
        directions={"UP":(0,-1,0),"DOWN":(0,1,1),"LEFT":(-1,0,2),"RIGHT":(1,0,3)}
        def walk_to(goal, matrix, avoid, executed):
            """Static path, verified after each controller run; stop at unexpected movement.
            No teleportation, RAM writes, or automated battle handling."""
            if matrix not in worlds: worlds[matrix]=World(str(rom),matrix)
            start=info()
            if not start: raise ValueError("Field unavailable")
            runs=worlds[matrix].find((start["x"],start["z"]),tuple(goal),{tuple(a) for a in avoid})
            observations=[]
            def issue(command):
                actions(emu,[command],frameskip);executed.append(command)
                return info()
            for direction,count in runs:
                dx,dz,facing=directions[direction]
                before=info()
                if not before: break
                expected=(before["x"]+dx*count,before["z"]+dz*count)
                if before["facing"]!=facing:
                    now=issue(f"{direction}:1:8:12")
                else: now=before
                for attempt in range(2):
                    if not now: break
                    left=(expected[0]-now["x"])*dx+(expected[1]-now["z"])*dz
                    if left<=0 or left>count: break
                    if (now["x"]-expected[0])*dz!=(now["z"]-expected[1])*dx: break
                    now=issue(f"{direction}:1:{left*16}:24")
                reached=bool(now and (now["x"],now["z"])==expected)
                observations.append({"direction":direction,"count":count,"expected":expected,"actual":now,"reached":reached})
                if not reached: break
            return {"goal":goal,"runs":runs,"observations":observations}
        def advance(req):
            nonlocal source,state_hash
            name=req["id"]
            if not name.isalnum():
                raise ValueError("Unsafe step name")
            commands=list(req.get("actions",[]))
            if not isinstance(commands,list) or not all(isinstance(x,str) for x in commands):
                raise ValueError("Invalid actions")
            out=root/name
            out.mkdir(exist_ok=False)
            try:
                actions(emu,commands,frameskip)
                walk=None
                if "walk" in req:
                    w=req["walk"]; walk=walk_to(w["goal"],w.get("matrix",0),w.get("avoid",[]),commands)
                emu.screenshot().save(out/"screen.png")
                dst=out/"step.dst"; emu.savestate.save_file(str(dst.resolve()))
                if not dst.stat().st_size: raise RuntimeError("Empty state")
                result={"rom_sha256":rom_hash,"kind":"controller-only","status":"complete",
                        "from_state_sha256":state_hash,"state_sha256":digest(dst),"actions":commands,"driver":"session","frameskip":frameskip,"field":info(),"trainer":party_info(),"walk":walk}
                (out/"manifest.json").write_text(json.dumps(result,indent=2)+"\n")
                source=dst; state_hash=result["state_sha256"]
                print("DONE",name,json.dumps({"field":result["field"],"trainer":result["trainer"],"walk":walk}),flush=True)
            except Exception:
                emu.savestate.load_file(str(source.resolve()))
                raise
        if replay:
            data=json.loads(replay.read_text())
            for req in data: advance(req)
        else:
            for line in sys.stdin:
                if line.strip()=="quit": break
                try:
                    req=json.loads(line)
                    if "export" in req:
                        name=req["export"]
                        if not name.isalnum(): raise ValueError("Invalid export name")
                        dest=root/(name+".sav")
                        if dest.exists(): raise ValueError("Save evidence already exists")
                        if not emu.backup.export_file(str(dest.resolve())) or not dest.stat().st_size:
                            raise RuntimeError("Battery save export failed")
                        print("EXPORTED",name,dest.stat().st_size,digest(dest),flush=True)
                    else: advance(req)
                except Exception as e: print("ERROR",str(e),flush=True)
    finally:
        emu.destroy()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("state",type=Path)
    p.add_argument("root",type=Path)
    p.add_argument("--replay",type=Path)
    p.add_argument("--field-symbol",type=lambda s:int(s,0),help="gFieldSysPtr symbol from this build map (optional read-only telemetry)")
    p.add_argument("--frameskip",type=int,choices=range(0,6),default=0,help="Skip intermediate rendering only; 0 for full render")
    a=p.parse_args()
    run(a.rom,a.state,a.root,a.replay,a.field_symbol,a.frameskip)
