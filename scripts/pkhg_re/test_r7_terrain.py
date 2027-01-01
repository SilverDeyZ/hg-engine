"""Executable R7 terrain regression against the final compiled ROM."""
import argparse
from pathlib import Path
from struct import pack, unpack_from
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC
from patch_bridge_fishing import CALL, ORIGINAL, thumb_bl

RAM = 0x02000000
FS, LOC, AV, OBJ = 0x02300000, 0x02301000, 0x02302000, 0x02303000
STOP, STACK = 0x023F0000, 0x023F9000


def decode_bl(address, data):
    lo, hi = unpack_from("<HH", data)
    assert lo & 0xF800 == 0xF000 and hi & 0xF800 == 0xF800
    imm = ((lo & 0x7FF) << 11) | (hi & 0x7FF)
    if imm & (1 << 21):
        imm -= 1 << 22
    return address + 4 + imm*2


def exercise(arm9, wrapper_address, wrapper, wrapper_base, field_symbol):
    u = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    u.mem_map(RAM, 0x400000)
    u.mem_write(RAM, arm9)
    u.mem_write(wrapper_base, wrapper)

    def put(address, value):
        u.mem_write(address, pack("<I", value))

    def call(address, behavior):
        u.reg_write(UC_ARM_REG_R0, behavior)
        u.reg_write(UC_ARM_REG_SP, STACK)
        u.reg_write(UC_ARM_REG_LR, STOP|1)
        u.emu_start(address|1, STOP, count=500)
        assert u.reg_read(UC_ARM_REG_PC) == STOP, hex(address)
        return u.reg_read(UC_ARM_REG_R0)

    def field_context(mapid, x, z, facing, null=False):
        put(field_symbol, 0 if null else FS)
        put(FS+0x20, LOC)
        put(FS+0x40, AV)
        put(LOC, mapid)
        put(AV+0x30, OBJ)
        put(OBJ+0x64, x)
        put(OBJ+0x6C, z)
        put(OBJ+0x28, facing)

    # All original water results including nonzero values, null FieldSystem,
    # and incorrect map are preserved, not just the ordinary 0x10 water.
    field_context(47,653,338,0,True)
    original = [call(ORIGINAL, i) for i in range(256)]
    for i, expected in enumerate(original):
        assert call(wrapper_address, i) == expected, (i, expected)
    field_context(48,653,338,0)
    for i, expected in enumerate(original):
        assert call(wrapper_address, i) == expected, (i, expected)

    cases = 0
    for mapid in (47,48):
        for x in range(650,657):
            for z in range(337,342):
                for facing in range(4):
                    field_context(mapid,x,z,facing)
                    allowed = mapid==47 and x in (653,654) and (z,facing) in ((338,0),(340,1))
                    for behavior in (0,0x10,0x15,0x02,0x70):
                        expected = original[behavior] or (behavior==0 and allowed)
                        assert call(wrapper_address,behavior)==expected, (mapid,x,z,facing,behavior,expected)
                        cases += 1
    print(f"{cases+512} executable wrapper cases PASS; exact four bridge positions/facings only")


def verify(rompath, baseline, field_symbol, r8=False,r9=False):
    r, old = NintendoDSRom.fromFile(str(rompath)), NintendoDSRom.fromFile(str(baseline))
    arm9 = bytes(r.loadArm9().sections[0].data)
    original_arm9 = bytes(old.loadArm9().sections[0].data)
    off = CALL-RAM
    target = decode_bl(CALL,arm9[off:off+4])
    assert target != ORIGINAL
    assert arm9[off-6:off] == original_arm9[off-6:off]
    assert arm9[off+4:off+16] == original_arm9[off+4:off+16]
    resident = r.loadArm9Overlays([129])[129]
    assert resident.ramAddress <= target < resident.ramAddress + len(resident.data)
    exercise(arm9,target,bytes(resident.data),resident.ramAddress,field_symbol)

    # Native direct Surf still invokes the unchanged original predicate.
    a,b = (x.loadArm9Overlays([1])[1] for x in (old,r))
    surf = 0x021F20D0-a.ramAddress
    assert bytes(a.data[surf:surf+4])==bytes(b.data[surf:surf+4])
    assert decode_bl(0x021F20D0,bytes(b.data[surf:surf+4]))==ORIGINAL
    if r8:
        from test_r8_cherrygrove import verify_terrain
        verify_terrain(old,r,r9)
    else:
        assert old.getFileByName("a/0/6/5")==r.getFileByName("a/0/6/5"), "land permissions changed"
    # Dark Cave event member only removed the native Strength object, all
    # existing Rock Smash objects, hidden items, warps and triggers untouched.
    event = "a/0/3/2"
    old_member,new_member = [NARC(x.getFileByName(event)).files[169] for x in (old,r)]
    pos=4+unpack_from("<I",old_member)[0]*20
    n=unpack_from("<I",old_member,pos)[0]
    obj=unpack_from("<HHHHHHhHHHhhHHl",old_member,pos+4)
    assert (obj[0],obj[1],obj[5],obj[-3],obj[-2])==(0,84,10002,28,20)
    assert new_member==old_member[:pos]+pack("<I",n-1)+old_member[pos+4+32:]
    print("Native Surf unchanged; Dark Cave one Strength boulder only PASS" + ("; R8 terrain exact" if r8 else "; land NARC unchanged"))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("rom",type=Path)
    parser.add_argument("--baseline",type=Path,required=True)
    parser.add_argument("--field-symbol",type=lambda x:int(x,0),required=True)
    parser.add_argument("--r8",action="store_true")
    parser.add_argument("--r9",action="store_true")
    args=parser.parse_args()
    verify(args.rom,args.baseline,args.field_symbol,args.r8,args.r9)
