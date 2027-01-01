"""Check compiled trainer school data and ARM EV hook (not a real battle test)."""
import argparse
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import (
    UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,
    UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,
    UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC,
)
LEVELS=[10,16,22,30,36,41,46,52,58]
REGS=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,
      UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7]

def parse_offsets(p):
    return dict((a.rstrip(":"),int(b,16)) for a,b in (s.split() for s in p.read_text().splitlines()))

def test(path, offsets):
    rom=NintendoDSRom.fromFile(str(path))
    def narc(n):return NARC(rom.files[rom.filenames.idOf(n)]).files
    h=narc("a/0/5/5");p=narc("a/0/5/6")
    assert len(h)==len(p)==747
    for i,lv in enumerate(LEVELS,738):
        assert h[i][0]==1 and struct.unpack_from("<H",h[i],1)[0]==138 and h[i][3]==1
        assert struct.unpack_from("<4H",h[i],4)==(0,0,0,0)
        assert struct.unpack_from("<BBHH4HH",p[i])==(0,0,lv,581,45,39,270,287,0)
    print("Nine Audino trainer tiers: compiled data PASS")
    # Locate first command of school training routine: closemsg, check Badge Rising.
    school=narc("a/0/1/2")[862]
    prefix=struct.pack("<HHHH",53,294,7,0x800C)
    starts=[i for i in range(len(school)) if school[i:i+8]==prefix]
    assert len(starts)==1,starts
    def simulate(badges,won):
        pc=starts[0];v={};cmp=0;trainer=None;healed=False;messages=[]
        def take(fmt):
            nonlocal pc
            a=struct.unpack_from("<"+fmt,school,pc)
            pc+=struct.calcsize("<"+fmt);return a
        for _ in range(100):
            op,=take("H")
            if op==53 or op==50 or op==97:pass
            elif op==294:
                badge,var=take("HH");v[var]=int(badge<badges)
            elif op==17:
                var,value=take("HH");cmp=int(v[var]==value)
            elif op==28:
                condition,offset=take("Bi");assert condition==1
                if cmp:pc+=offset
            elif op==22:
                offset,=take("i");pc+=offset
            elif op==41:
                var,value=take("HH");v[var]=value
            elif op==213:
                tr,partner,can_lose,mode=take("HHBB")
                assert (partner,can_lose,mode)==(0,1,0)
                trainer=v[tr]
            elif op==220:
                var,=take("H");v[var]=won
            elif op==282:healed=True
            elif op==45:
                msg,=take("B");messages.append(msg)
            elif op==2:return trainer,healed,messages
            else:raise AssertionError((hex(pc),op))
        raise AssertionError("training script did not end")
    for badges in range(9):
        for won in (0,1):
            assert simulate(badges,won)==(738+badges,True,[37 if won else 38])
    print("18 compiled school script paths, badge tiers and healing PASS")

    gfx=narc("a/0/5/8")
    assert len(gfx)>=139*5
    assert gfx[138*5:139*5]==gfx[34*5:35*5], "class art mismatch"
    print("Instructor class art reused without changing original class PASS")
    symbols=parse_offsets(offsets)
    ov=rom.loadArm9Overlays([12,129,130])
    def read(addr,n):
        for o in ov.values():
            if o.ramAddress<=addr and addr+n<=o.ramAddress+len(o.data):
                return bytes(o.data[addr-o.ramAddress:addr-o.ramAddress+n])
        raise AssertionError(hex(addr))
    prize=symbols["PrizeMoney"]
    rows=[struct.unpack("<HH",read(prize+i*4,4)) for i in range(139)]
    assert rows[-1]==(138,0)
    assert len({a for a,b in rows})==139
    for a in (0x0223FBD0,0x0223FBD4,0x0223FBDC):assert read(a,1)==b"\x8b"
    print("Dedicated zero-prize entry and all three loop bounds PASS")
    hook=symbols["PkhgReTrainingEvHook"];flag=symbols["gPkhgReNoTrainingEV"]
    assert read(0x022463F0,8)==b"\x00\x4c\x20\x47"+struct.pack("<I",hook|1)
    # Run the exact original function prologue and installed hook; for regular
    # battles, stop before the original first downstream EV data call.
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    u.mem_map(0x02200000,0x200000)
    for o in ov.values():u.mem_write(o.ramAddress,bytes(o.data))
    stack=0x03000000;u.mem_map(stack,0x1000);sp=stack+0x800
    ret=0x023ff000
    args=(0x03000100,2,581,0,0x44444444,0x55555555,0x66666666,0x77777777)
    for no_ev in (0,1,0):
        u.mem_write(flag,bytes([no_ev]))
        for reg,val in zip(REGS,args):u.reg_write(reg,val)
        u.reg_write(UC_ARM_REG_SP,sp);u.reg_write(UC_ARM_REG_LR,ret|1)
        stop=ret if no_ev else 0x022463F8
        u.emu_start(0x022463E9,stop,count=60)
        assert u.reg_read(UC_ARM_REG_PC)==stop
        if no_ev:
            assert u.reg_read(UC_ARM_REG_SP)==sp
            assert [u.reg_read(x) for x in REGS[4:]]==list(args[4:])
        else:
            assert u.reg_read(UC_ARM_REG_SP)==sp-64
            assert [u.reg_read(x) for x in REGS[:4]]==[581,0,5,0]
            assert u.reg_read(UC_ARM_REG_R4)==0
            assert struct.unpack("<II",u.mem_read(sp-64,8))==args[:2]
    print("EV hook normal → training → normal: exact ROM code and preserved frame PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--offsets",type=Path,default=Path("offsets.ini"))
    a=p.parse_args();test(a.rom,a.offsets)
