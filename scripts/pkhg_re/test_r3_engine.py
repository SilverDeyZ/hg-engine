"""R3 compiled options, Apricorn RNG/capacity and actual bytecode regressions.

Unicorn fixtures stub only script context variable services and RNG input;
native modulo, inventory capacity and item increment routines execute.
The bytecode interpreter covers branches; actual playtest is separate.
"""
import argparse,struct,json
from collections import Counter
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from ndspy.codeCompression import decompress
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_PC,UC_ARM_REG_LR
from test_revision_engine import cpu,invoke

def options(rom,base):
    a,b=decompress(rom.arm9),decompress(base.arm9)
    assert a[0x2acc8:0x2accc]==b[0x2acc8:0x2accc] and a[0x2acce:0x2acf4]==b[0x2acce:0x2acf4]
    assert a[0x2accc:0x2acce]==b'\x01\x43'
    assert a[0x2ad90:0x2adac]==b[0x2ad90:0x2adac] # getter and setter preserved
    u=cpu(rom,[]);p=0x03003000
    def memset(u,address,size,user):
        r0,r1,r2=[u.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
        u.mem_write(r0,bytes([r1&255])*r2)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    u.hook_add(UC_HOOK_CODE,memset,begin=0x020d4994,end=0x020d4994)
    for init in (0,0xffff,0xa5a5):
        u.mem_write(p,struct.pack('<H',init));invoke(u,0x0202aca8,(p,0,0,0))
        assert struct.unpack('<H',u.mem_read(p,2))[0]==0x41
        assert invoke(u,0x0202ad90,(p,0,0,0))==1
        invoke(u,0x0202ad98,(p,0,0,0));assert invoke(u,0x0202ad90,(p,0,0,0))==0
        invoke(u,0x0202ad98,(p,1,0,0));assert invoke(u,0x0202ad90,(p,0,0,0))==1
    print('Actual new-game Options constructor defaults SET; original getter and setter, both toggle paths PASS')

def commands(rom):
    u=cpu(rom,[]);ctx=0x03003000;fsys=0x03004000;box=0x03005000;result=0x03006000
    u.mem_write(ctx+0x80,struct.pack('<I',fsys));u.mem_write(fsys+12,struct.pack('<I',0x03007000))
    queue=[];values={};seed=[0]
    # actual native modulo and inventory count/add run; fixture services only.
    def hook(u,address,size,user):
        r1=u.reg_read(UC_ARM_REG_R1)
        if address==0x0203fe2c:v=queue.pop(0)
        elif address==0x02040374:v=result
        elif address==0x020403ac:v=values.get(r1,r1)
        elif address==0x0201fd44:v=seed[0]
        elif address==0x02031b14:v=box
        else:raise AssertionError(hex(address))
        u.reg_write(UC_ARM_REG_R0,v);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    for a in (0x0203fe2c,0x02040374,0x020403ac,0x0201fd44,0x02031b14):
        u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
    counts=Counter()
    for x in range(65536):
        queue[:]=[0x8005,4];seed[0]=x
        invoke(u,0x02044d8c,(ctx,0,0,0))
        v=struct.unpack('<H',u.mem_read(result,2))[0];assert v==x%4 and not queue
        counts[v]+=1
    assert counts=={i:16384 for i in range(4)}
    print('Actual random command380: 65,536 RNG inputs, four equal residues; discard3 then +1 unbiased PASS')
    for kind in range(7):
        for qty in (1,2,3):
            for count in (0,95,96,97,98,99):
                data=bytearray(7);data[kind]=count;u.mem_write(box,bytes(data))
                queue[:]=[0x8000,0x8005,0x800c];values.update({0x8000:kind,0x8005:qty})
                invoke(u,0x0204bd04,(ctx,0,0,0))
                ok=count+qty<=99
                assert struct.unpack('<H',u.mem_read(result,2))[0]==ok
                if ok:data[kind]+=qty
                assert u.mem_read(box,7)==bytes(data) and not queue
    print('Native command625: 126 actual capacity/quantity fixtures, seven colors; no partial grants or overflow PASS')

def simulate(b,rolls,has_box=True,available=True,space=True):
    pc=4+struct.unpack_from('<I',b)[0];vars={};cmp=False;messages=[];grants=[];animations=0;fanfare=0;stat=0
    rolls=iter(rolls)
    def take(fmt):
        nonlocal pc
        s=struct.Struct('<'+fmt);v=s.unpack_from(b,pc);pc+=s.size;return v
    def get(v):return vars.get(v,v)
    for _ in range(100):
        op,=take('H')
        if op==2:return messages,grants,animations,fanfare,stat
        if op in (96,104,53,79,50,97):pass
        elif op==73:take('H')
        elif op==45:messages.append(take('B')[0])
        elif op==128:
            item,qty,var=take('HHH');assert item==468 and qty==1;vars[var]=int(has_box)
        elif op==623:
            var,=take('H');vars[var]=int(available);animations+=1
        elif op==624:
            var,=take('H');vars[var]=3
        elif op==380:
            var,bound=take('HH');assert bound==4;vars[var]=next(rolls)
        elif op==39:
            var,delta=take('HH');vars[var]+=get(delta)
        elif op==17:
            var,value=take('HH');cmp=get(var)==value
        elif op==28:
            cond,off=take('Bi');assert cond==1
            if cmp:pc+=off
        elif op==22:
            off,=take('i');pc+=off
        elif op==190:take('B')
        elif op==626:take('BH')
        elif op==625:
            kind,qty,var=take('HHH');assert get(kind)==3
            vars[var]=int(space)
            if space:grants.append(get(qty))
        elif op==515:
            assert take('H')[0]==1;stat+=1
        elif op==78:
            take('H');fanfare+=1
        elif op==3:take('HH')
        else:raise AssertionError((op,pc))
    raise AssertionError('nontermination')

def scripts(rom,base,engine_candidate=None):
    a,b=[NARC(r.getFileByName('a/0/1/2')).files for r in (base,rom)]
    if engine_candidate is None: assert [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==[150]
    else: assert b[150]==NARC(engine_candidate.getFileByName('a/0/1/2')).files[150]
    a,b=[NARC(r.getFileByName('a/0/2/7')).files for r in (base,rom)]
    if engine_candidate is None: assert [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==[23]
    else: assert b[23]==NARC(engine_candidate.getFileByName('a/0/2/7')).files[23]
    assert struct.unpack_from('<H',b[23])[0]==10
    sc=NARC(rom.getFileByName('a/0/1/2')).files[150]
    for qty,msg in ((1,3),(2,8),(3,9)):
        assert simulate(sc,[3,3,qty-1])==([0,1,msg,4],[qty],1,1,1)
        assert simulate(sc,[qty-1],space=False)==([0,1,6],[],1,0,0)
    assert simulate(sc,[],has_box=False)==([0,7],[],0,0,0)
    assert simulate(sc,[],available=False)==([0,2],[],1,0,0)
    print('Compiled Apricorn member150: all three amounts & exact messages, full box, no box, empty tree, rejection loop PASS')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('rom');p.add_argument('baseline');p.add_argument('original');p.add_argument('--engine-candidate',help='Integrated build: compare exact Apricorn members against the preserved engine-only candidate');a=p.parse_args()
    rom,base,original=[NintendoDSRom.fromFile(x) for x in (a.rom,a.baseline,a.original)]
    arm,orig=decompress(rom.arm9),decompress(original.arm9)
    assert arm[0xe26:0xe2a]==bytes.fromhex('e062c046') and arm[0xc3c:0xc54]==orig[0xc3c:0xc54]
    print('Global FPS exact original store + NOP and original SDK bytes PASS')
    options(rom,base);commands(rom);scripts(rom,base,NintendoDSRom.fromFile(a.engine_candidate) if a.engine_candidate else None)
