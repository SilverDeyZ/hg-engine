"""Headless boot, memory and savestate checks for a compiled pkHG-Re ROM."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from desmume.emulator import DeSmuME

def snapshot(emu):
    frame = emu.screenshot().convert("RGB")
    return sha256(frame.tobytes()).hexdigest(), len(frame.getcolors(frame.width * frame.height))

def test(rom):
    start = monotonic()
    emu = DeSmuME()
    try:
        emu.open(str(Path(rom).resolve()))
        emu.volume_set(0)
        frames = []
        for i in range(720):
            emu.cycle(False)
            if (i + 1) % 120 == 0:
                frames.append(snapshot(emu))
        assert len({h for h, _ in frames}) >= 2 and max(n for _, n in frames) > 10, "No visible boot progression"
        print("Boot: 720 frames PASS", flush=True)
        with TemporaryDirectory(prefix="pkhg-smoke-") as temp:
            state = str(Path(temp) / "smoke.dst")
            emu.savestate.save_file(state)
            assert Path(state).stat().st_size > 0
            for _ in range(60):
                emu.cycle(False)
            forward = snapshot(emu)[0]
            emu.savestate.load_file(state)
            for _ in range(60):
                emu.cycle(False)
            assert snapshot(emu)[0] == forward, "Savestate replay was not reproducible"
        print("Savestate replay: 60 frames reproducible PASS", flush=True)
        address = 0x02FFF81C  # hg-engine's upstream battle-test communication hole
        old = emu.memory.read(address, address, 4, False)
        try:
            emu.memory.write_long(address, 0x5A17C0DE)
            assert emu.memory.read(address, address, 4, False) == 0x5A17C0DE
        finally:
            emu.memory.write_long(address, old)
        assert emu.memory.read(address, address, 4, False) == old
        print("ARM9 memory read/write/restore PASS", flush=True)
        print(f"All smoke checks passed in {monotonic() - start:.2f}s", flush=True)
    finally:
        emu.destroy()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", nargs="?", default="test.nds")
    test(parser.parse_args().rom)
