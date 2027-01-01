"""Requires ndspy and unicorn==2.1.4; tests 500 rolls in a compiled ROM."""
from collections import Counter
from struct import pack
from sys import argv
from ndspy.rom import NintendoDSRom
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_SP, UC_ARM_REG_PC
SELECTORS = {
    "Walking": (0x022476A0, [10]*8+[5]*4),
    "Surfing": (0x02247734, [40,20,20,10,10]),
    "Fishing": (0x02247778, [40,20,20,10,10]),
    "Rock Smash": (0x022477B0, [70,30]),
    "Headbutt": (0x022477D4, [20,20,20,20,10,10]),
}
def test(path):
    o=NintendoDSRom.fromFile(path).loadArm9Overlays([2])[2]
    assert o.ramAddress==0x02245B80
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    start=o.ramAddress & ~0xfff
    u.mem_map(start,(o.ramAddress+len(o.data)-start+0xfff)&~0xfff)
    u.mem_write(o.ramAddress, bytes(o.data))
    stack,stop=0x03000000,0x023ff000
    u.mem_map(stack,0x1000);u.mem_map(stop,0x1000)
    for name,(a,weights) in SELECTORS.items():
        expected=[i for i,w in enumerate(weights) for _ in range(w)]
        seen=Counter()
        for x in range(100):
            u.mem_write(stack+0x800,pack("<II",0,stop|1))
            u.reg_write(UC_ARM_REG_SP,stack+0x800);u.reg_write(UC_ARM_REG_R0,x)
            u.emu_start(a|1,stop,count=100)
            assert u.reg_read(UC_ARM_REG_PC)==stop
            slot=u.reg_read(UC_ARM_REG_R0)
            assert slot==expected[x],(name,x,slot,expected[x])
            seen[slot]+=1
        assert [seen[i] for i in range(len(weights))]==weights
        print(name,weights,"PASS")
    print("500/500 PASS")
if __name__=="__main__": test(argv[1] if len(argv)>1 else "test.nds")
