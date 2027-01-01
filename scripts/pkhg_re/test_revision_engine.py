"""First Flight revision: data diffs and executable ARM shiny/evolution checks.

The item evolution fixtures stub only normal game services (mon fields, archive
read, allocator, level cap); the actual compiled overlay and NARC rows execute.
These are not samples of natural encounters or a full game UI evolution.
"""
import argparse
from collections import Counter
from pathlib import Path
import random
import struct
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from test_r4_route30 import revised_header, revised_party
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC

REGS=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)
STACK=0x03008000
STOP=0x0300F000
TABLE=0x03001000
METHOD=0x03002000

def words(path):
    return dict((a.rstrip(':'),int(b,16)) for a,b in (s.split() for s in path.read_text().splitlines()))

def rows(rom,name):
    return NARC(rom.getFileByName(name)).files

def test_data(old,rom):
    h0,h1=rows(old,'a/0/5/5'),rows(rom,'a/0/5/5')
    assert len(h0)==len(h1)==747
    p0,p1=rows(old,'a/0/5/6'),rows(rom,'a/0/5/6')
    assert len(p0)==len(p1)==747
    for i,(a,b) in enumerate(zip(p0,p1)):
        assert b==revised_party(i,a,h0[i]),('unexpected trainer party diff',i)
    counts=Counter()
    for i,(a,b) in enumerate(zip(h0,h1)):
        ai0=struct.unpack_from('<I',a,12)[0]
        ai1=struct.unpack_from('<I',b,12)[0]
        exempt=i==0 or 738<=i<=746
        assert ai1==(ai0 if exempt else ai0|7),(i,ai0,ai1)
        expected=revised_header(i,a)
        assert expected[:12]==b[:12] and expected[16:]==b[16:],('header diff',i)
        counts['changed']+=ai0!=ai1
        counts['ordinary']+=not exempt
    assert struct.unpack_from('<I',h1[260],12)[0]==7
    assert all(struct.unpack_from('<I',h1[i],12)[0]==0 for i in range(738,747))
    print('Trainer expert baseline',dict(counts),'only six Route30 R8 identities/parties and 8 Route32 R5 and 3 Route46 R7 party level upgrades, supplemental flags preserved; 10 exceptions PASS')
    e0,e1=rows(old,'a/0/3/4'),rows(rom,'a/0/3/4')
    assert len(e0)==len(e1) and [i for i,(a,b) in enumerate(zip(e0,e1)) if a!=b]==[133]
    expected={85:470,849:471,83:135,84:134,82:136,107:750,80:196,81:197}
    eo=list(struct.iter_unpack('<HHH',e1[133][:54]))
    assert {item:target for method,item,target in eo if method==7}==expected
    assert eo[-1]==(0,0,0) and all(method==7 for method,_,_ in eo[:-1])
    print('Eevee sole evolution record changed, eight stones, no alternate old routes PASS')
    return e1,expected

def cpu(rom,overlay_ids):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    u.mem_map(0x01ff0000,0x410000)
    u.mem_map(0x027e0000,0x10000)
    u.mem_map(0x03000000,0x10000)
    for s in rom.loadArm9().sections:
        u.mem_write(s.ramAddress,bytes(s.data))
    for o in rom.loadArm9Overlays(overlay_ids).values():
        u.mem_write(o.ramAddress,bytes(o.data))
    return u

def invoke(u,address,args):
    for reg,val in zip(REGS,args):
        u.reg_write(reg,val)
    u.reg_write(UC_ARM_REG_SP,STACK)
    u.reg_write(UC_ARM_REG_LR,STOP|1)
    u.mem_write(STACK,struct.pack('<I',METHOD))
    u.emu_start(address|1,STOP,count=5000)
    assert u.reg_read(UC_ARM_REG_PC)==STOP,hex(u.reg_read(UC_ARM_REG_PC))
    assert u.reg_read(UC_ARM_REG_SP)==STACK
    return u.reg_read(UC_ARM_REG_R0)

def test_shiny(rom,symbols):
    u=cpu(rom,[129])
    calc=symbols['CalcShininessByOtIdAndPersonality']
    hook=0x02070068
    # Execute the actual installed public ARM9 hook, not a Python approximation.
    ot=0xAF231234
    a=(ot>>16)^(ot&0xffff)
    results=0
    for xor in range(65536):
        pid=0x45670000|(a^0x4567^xor)
        actual=invoke(u,hook,(ot,pid,0,0))
        assert actual==int(xor<128),(xor,actual)
        results+=actual
    assert results==128
    # Also execute the compiled forced-shiny helper, with a fixed normal RNG stub.
    fixed=[0]
    def rng(u,address,size,user):
        if address==0x0201fd44:
            u.reg_write(UC_ARM_REG_R0,fixed[0])
            u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE,rng,begin=0x0201fd44,end=0x0201fd44)
    rand=random.Random(512)
    force=symbols['GenerateShinyPIDKeepSubstructuresIntact']
    for n in range(512):
        otid,pid=rand.getrandbits(32),rand.getrandbits(32)
        fixed[0]=n
        new=invoke(u,force,(otid,pid,0,0))
        assert (new&0x3e000)==(pid&0x3e000)
        assert invoke(u,calc,(otid,new,0,0))==1
    # Already shiny at XOR127 remains unchanged, the exact boundary.
    pid=0x45670000|(a^0x4567^127)
    assert invoke(u,force,(ot,pid,0,0))==pid
    print('Actual ARM9 shiny hook: 65,536 XOR values, exactly 128 shiny; 513 forced-PID/substructure cases PASS')

def test_evolution(rom,symbols,evo,expected):
    # Actual normal and battle overlays, as selected by the public GetMonEvolution wrapper.
    for overlay,entry in [(133,0x023c0400),(134,0x021fbe60)]:
        u=cpu(rom,[129,overlay])
        mon={0:0x12345678,5:133,6:0,9:255,20:0,112:0,161:15}
        def simulate_external(u,address,size,user):
            r=[u.reg_read(reg) for reg in REGS]
            returned=True
            if address==0x0206e540: value=mon.get(r[1],0)
            elif address==0x02077d88: value=0
            elif address==symbols['PokeOtherFormMonsNoGet']: value=r[0]
            elif address==0x0201aa8c: value=TABLE
            elif address==0x02007508:
                assert r[1]==34 and r[2]==133,(r[1],r[2])
                u.mem_write(r[0],bytes(evo[r[2]][:54]));value=r[0]
            elif address==0x0201ab0c: value=0
            elif address==symbols['GetLevelCap']: value=22
            else: returned=False
            if returned:
                u.reg_write(UC_ARM_REG_R0,value)
                u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
        for addr in (0x0206e540,0x02077d88,symbols['PokeOtherFormMonsNoGet'],0x0201aa8c,0x02007508,0x0201ab0c,symbols['GetLevelCap']):
            u.hook_add(UC_HOOK_CODE,simulate_external,begin=addr,end=addr)
        for context in (2,3):
            for item,target in expected.items():
                assert invoke(u,entry,(0,0x03003000,context,item))==target,(overlay,context,item)
            assert invoke(u,entry,(0,0x03003000,context,0))==0
        # With high friendship and the old Fairy trigger removed, no level-up evolution.
        assert invoke(u,entry,(0,0x03003000,0,0))==0
        print('Compiled evolution overlay',overlay,'all 8 stones x item check/use, no-item and no level-up path PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('rom',type=Path)
    p.add_argument('baseline',type=Path)
    p.add_argument('--offsets',type=Path,default=Path('offsets.ini'))
    a=p.parse_args()
    old,rom=map(lambda x:NintendoDSRom.fromFile(str(x)),(a.baseline,a.rom))
    evo,expected=test_data(old,rom)
    symbols=words(a.offsets)
    test_shiny(rom,symbols)
    test_evolution(rom,symbols,evo,expected)
