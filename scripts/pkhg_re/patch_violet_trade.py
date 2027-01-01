"""Patch Violet City's NPC trade in the extracted personal ROM, reproducibly.

The NARC is never versioned: use the original trade 0, replace the two species
only, preserve every other field and member, and allow repeated builds.
"""
from pathlib import Path
import argparse
import struct
from ndspy.narc import NARC

ORIGINAL = (95, 25, 20, 25, 15, 15, 15, 5, 48926, 0, 0, 0, 0, 0,
            9711, 156, 0, 0, 2, 69, 0)
REVISED = (263, *ORIGINAL[1:19], 263, ORIGINAL[20])


def replace(narc):
    assert len(narc.files) == 13 and all(len(m) == 84 for m in narc.files)
    existing = struct.unpack("<21I", narc.files[0])
    if existing == REVISED:
        return False
    assert existing == ORIGINAL, "Unexpected Violet NPC trade record; inspect before replacing."
    narc.files[0] = struct.pack("<21I", *REVISED)
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    narc = NARC.fromFile(str(args.archive))
    others = tuple(narc.files[1:])
    if replace(narc):
        out = narc.save()
        check = NARC(out)
        assert tuple(check.files[1:]) == others
        assert struct.unpack("<21I", check.files[0]) == REVISED
        args.archive.write_bytes(out)
    print("Violet trade: Zigzagoon -> Galarian Zigzagoon, record 0 verified; other trades preserved")


if __name__ == "__main__":
    main()
