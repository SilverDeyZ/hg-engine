"""Redirect just the fishing rod's water predicate, not the Surf predicate.

The linker places the wrapper in always-resident overlay 129. ARMIPS restores
the stock BL before each incremental build; this patch accepts only that
exact instruction, then writes a Thumb-1 BL to the generated symbol.
"""
from pathlib import Path
from struct import pack
import argparse
import re

BASE = 0x02000000
CALL = 0x0206510C
ORIGINAL = 0x0205B778


def thumb_bl(address, target):
    displacement = target - (address + 4)
    assert displacement % 2 == 0 and -(1 << 22) <= displacement < (1 << 22)
    imm = displacement >> 1
    return pack("<HH", 0xF000 | ((imm >> 11) & 0x7FF), 0xF800 | (imm & 0x7FF))


def patch(path, symbols):
    text = symbols.read_text()
    matches = re.findall(r"^PkHG_BridgeFishingWater:\s+([0-9A-Fa-f]{8})$", text, re.M)
    assert len(matches) == 1, "Missing/ambiguous generated bridge predicate"
    target = int(matches[0], 16) & ~1
    assert 0x023D8000 <= target < 0x023E0000, "Bridge code must be resident in overlay 129"
    data = bytearray(path.read_bytes())
    offset = CALL - BASE
    assert bytes(data[offset-6:offset]) == bytes.fromhex("60890006000e")
    assert bytes(data[offset+4:offset+8]) == bytes.fromhex("012819d1")
    old = thumb_bl(CALL, ORIGINAL)
    new = thumb_bl(CALL, target)
    assert bytes(data[offset:offset+4]) in (old, new), "Unexpected fishing callsite"
    data[offset:offset+4] = new
    path.write_bytes(data)
    print(f"Route45 bridge fishing BL {CALL:08X} -> {target:08X}; native Surf untouched")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arm9", type=Path)
    p.add_argument("symbols", type=Path)
    a = p.parse_args()
    patch(a.arm9, a.symbols)
