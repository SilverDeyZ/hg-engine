"""Advance a ROM-hash-bound DeSmuME playtest with real controller input.

Use a new output directory for each named step. Never changes input states.
Actions: frames (integer), KEY:count:hold:delay, touch:x:y:delay.
No game memory writes. Screenshot and manifest are evidence, not assertions.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from desmume.controls import Keys, keymask
from desmume.emulator import DeSmuME


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def run(rom, state, out, actions):
    manifest = json.loads((state.parent / "manifest.json").read_text())
    rom_hash = digest(rom)
    if manifest["rom_sha256"] != rom_hash:
        raise ValueError("Savestate belongs to another ROM build")
    if manifest["kind"] != "controller-only" or manifest["status"] != "complete":
        raise ValueError("Not a completed controller-only replay")
    state_hash = digest(state)
    expected = manifest.get("files", {}).get(state.name, manifest.get("state_sha256"))
    if expected != state_hash:
        raise ValueError("Savestate failed manifest integrity check")
    out.mkdir(parents=True, exist_ok=False)
    emu = DeSmuME()
    try:
        emu.open(str(rom.resolve()))
        emu.volume_set(0)
        emu.savestate.load_file(str(state.resolve()))

        def frames(n):
            if not 0 <= n <= 10000:
                raise ValueError("Invalid frame count")
            for _ in range(n):
                emu.cycle(False)

        for action in actions:
            if action.isnumeric():
                frames(int(action))
                continue
            verb, *args = action.split(":")
            if verb == "touch":
                x, y, delay = map(int, args)
                if not (0 <= x < 256 and 0 <= y < 192):
                    raise ValueError("Touch outside DS lower screen")
                emu.input.touch_set_pos(x, y)
                frames(4)
                emu.input.touch_release()
                frames(delay)
            else:
                count, hold, delay = map(int, args)
                if not 0 < count <= 100:
                    raise ValueError("Invalid repeat count")
                mask = keymask(getattr(Keys, "KEY_" + verb))
                for _ in range(count):
                    emu.input.keypad_add_key(mask)
                    frames(hold)
                    emu.input.keypad_rm_key(mask)
                    frames(delay)
        emu.screenshot().save(out / "screen.png")
        dst = out / "step.dst"
        emu.savestate.save_file(str(dst.resolve()))
        if not dst.stat().st_size:
            raise RuntimeError("Empty output savestate")
        result = {"rom_sha256": rom_hash, "kind": "controller-only",
                  "status": "complete", "from_state_sha256": state_hash,
                  "state_sha256": digest(dst), "actions": actions}
        (out / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result))
    finally:
        emu.destroy()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom", type=Path)
    p.add_argument("state", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("actions", nargs="+")
    a = p.parse_args()
    run(a.rom, a.state, a.out, a.actions)
