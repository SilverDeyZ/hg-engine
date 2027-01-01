"""R5 egg cadence and Rock Smash fossil economy, actual compiled ARM code.

The live game remains a separate controller QA gate. These executable fixtures
provide ordinary service stubs (calendar, native save getters, party fields,
archive read and RNG), not live RAM writes or synthetic gameplay.
"""
import argparse
from collections import Counter, deque
from pathlib import Path
import struct
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R5, UC_ARM_REG_SP, UC_ARM_REG_PC, UC_ARM_REG_LR
from test_revision_engine import cpu, invoke, words, STACK, STOP

FIELD=0x03003000
SAVE=0x03004000
PARTY=0x03005000
MON=0x03006000
LOC=0x03007000
ENV=0x03002000
EGGDAY=0x03001000
REGS=(UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)

BASE_TABLES=(
    (39,28,93,72,73,75,74,91),
    (72,74,101,39,73,75,103,29),
    (39,88,89,72,74,100,100,106),
)
POOLS={1:(101,102,103,99,100,105,104),
       2:(572,573,710,711,1105,1106,1107,1108)}
QUALITY=(25,20,10,10,10,10,10,5)
FOSSIL_SLOTS={1:{2,6},2:{5,6}}
ODDS_ABILITIES={21,42,51}
QUALITY_ABILITIES={32,105}


def hook_services(u, funcs):
    def handler(u,address,size,user):
        a,b,c=[u.reg_read(reg) for reg in REGS]
        value=funcs[address](a,b,c)
        u.reg_write(UC_ARM_REG_R0,value or 0)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    for address in funcs:
        u.hook_add(UC_HOOK_CODE,handler,begin=address,end=address)


def test_eggs(u,old_arm):
    # Only four halfwords are changed by the egg patch; actual surrounding
    # native loop instructions (including egg production and hatch exits) exact.
    a=0x0206ccd8;b=0x0206ce40
    data=bytearray(u.mem_read(a,b-a))
    old=bytearray(old_arm[a-0x02000000:b-0x02000000])
    expected={0x0206ccf8:bytes.fromhex('2020'),
              0x0206cd06:bytes.fromhex('1d20'),
              0x0206cd12:bytes.fromhex('2020'),
              0x0206cdbc:bytes.fromhex('3dd3')}
    for addr,half in expected.items():
        off=addr-a
        assert bytes(data[off:off+2])==half,(hex(addr),data[off:off+2].hex())
        data[off:off+2]=old[off:off+2]
    assert data==old
    ctx={"counter":0,"day":2,"month":1,"penalty":0,"party":[]}
    def set_counter(a,b,c): ctx['counter']=b&255
    def set_parents(a,b,c):u.mem_write(b,struct.pack('<II',0x03001100,0x03001200))
    def get_mon(a,b,c):
        m=ctx['party'][(a-MON)//0x100]
        return {76:int(m['egg']),173:int(m['egg']),3:int(m.get('bad',False)),
                9:m['friend'],10:m.get('ability',0)}[b]
    def set_mon(a,b,c):
        assert b==9
        ctx['party'][(a-MON)//0x100]['friend']=struct.unpack('<I',u.mem_read(c,4))[0]
    funcs={
        0x0206c1c8:set_parents,0x0206e640:lambda a,b,c:0,
        0x020292f8:lambda a,b,c:0, # no parents, no stored daycare egg
        0x02029314:lambda a,b,c:ctx['counter'],
        0x0202933c:set_counter,0x0205560c:lambda a,b,c:ctx['day'],
        0x02055600:lambda a,b,c:ctx['month'],
        0x02055670:lambda a,b,c:ctx['penalty'],
        0x02074640:lambda a,b,c:len(ctx['party']),
        0x02074644:lambda a,b,c:MON+b*0x100,
        0x0206e540:get_mon,0x0206ec40:set_mon,
    }
    hook_services(u,funcs)
    for month,day,penalty,threshold in ((1,2,0,32),(12,25,0,29),(12,25,1,32)):
        ctx.update(month=month,day=day,penalty=penalty)
        assert invoke(u,0x0206ccd8,(FIELD,0,0,0))==threshold
        for ability,delta in ((0,1),(40,2),(49,2)):
            for counter in range(256):
                ctx['counter']=counter
                ctx['party']=[{'egg':False,'friend':200,'ability':ability},
                              {'egg':True,'friend':10},
                              {'egg':True,'friend':1},
                              {'egg':True,'friend':4,'bad':True},
                              {'egg':True,'friend':20,'ability':49},
                              {'egg':True,'friend':5}]
                result=invoke(u,0x0206cd1c,(EGGDAY,PARTY,FIELD,0))
                reached=counter+1>=threshold
                assert result==0
                assert ctx['counter']==(0 if reached else counter+1)
                assert [m['friend'] for m in ctx['party']]==([200,10-delta,0,4,20-delta,5-delta]
                    if reached else [200,10,1,4,20,5])
    # A ready egg triggers once at a cycle boundary. Simulate the existing
    # normal hatch task clearing its egg bit; the next egg can hatch later.
    ctx.update(month=1,day=2,penalty=0,counter=31,party=[
        {'egg':True,'friend':0},{'egg':True,'friend':0}])
    assert invoke(u,0x0206cd1c,(EGGDAY,PARTY,FIELD,0))==1
    assert ctx['counter']==0
    ctx['party'][0]['egg']=False
    for _ in range(31):assert invoke(u,0x0206cd1c,(EGGDAY,PARTY,FIELD,0))==0
    assert invoke(u,0x0206cd1c,(EGGDAY,PARTY,FIELD,0))==1
    ctx['party'][1]['egg']=False
    for _ in range(32):assert invoke(u,0x0206cd1c,(EGGDAY,PARTY,FIELD,0))==0
    print('2304 actual HandleDaycareStep counter/ability/calendar scenarios; old counters, no underflow, bad egg skip, sequential native hatch triggers PASS')


def test_fossils(u,symbols,archive,old_archive):
    assert archive==old_archive,'Rock Smash map odds table changed'
    assert struct.unpack('<HH',archive[113])==(30,1)
    assert struct.unpack('<HH',archive[342])==(25,2)
    table=bytes(u.mem_read(symbols['RockSmashItemTable'],48))
    assert struct.unpack('<24H',table)==sum(BASE_TABLES,())
    u.mem_write(symbols['gFieldSysPtr'],struct.pack('<I',FIELD))
    u.mem_write(FIELD+12,struct.pack('<I',SAVE))
    u.mem_write(FIELD+32,struct.pack('<I',LOC))
    ctx={'ability':0,'egg':False,'rng':deque(),'draws':0}
    def rand(a,b,c):
        ctx['draws']+=1
        assert ctx['rng'],'unexpected extra RNG draw'
        return ctx['rng'].popleft()
    def archive_read(a,b,c):
        assert b==255
        u.mem_write(a,bytes(archive[c]))
    def get_mon(a,b,c):
        assert a==MON
        return {76:int(ctx['egg']),10:ctx['ability']}[b]
    funcs={0x0201fd44:rand,0x02007508:archive_read,
           0x02074904:lambda a,b,c:PARTY,
           0x02074644:lambda a,b,c:MON,
           0x0206e540:get_mon}
    hook_services(u,funcs)

    def run_rng(addr,args,samples):
        ctx['rng']=deque(samples);ctx['draws']=0
        value=invoke(u,addr,args)
        assert not ctx['rng'],('not all RNG samples consumed',addr,args,ctx['rng'])
        return value,ctx['draws']

    quality=Counter()
    for roll in range(100):
        value,draws=run_rng(symbols['DrawRockSmashIdx'],(FIELD,0,0,0),[roll])
        assert draws==1
        quality[value]+=1
    assert tuple(quality[i] for i in range(8))==QUALITY

    maps=[i for i,row in enumerate(archive) if struct.unpack('<HH',row)[0]]+[0,540]
    cases=0
    for mapid in maps:
        base,tableid=struct.unpack('<HH',archive[mapid]) if mapid<540 else (50,0)
        u.mem_write(LOC,struct.pack('<I',mapid))
        for ability,egg in [(0,False),(21,False),(42,False),(51,False),(21,True),(32,False)]:
            ctx.update(ability=ability,egg=egg)
            for follower in (0,1):
                odds=min(100,base+5*(ability in ODDS_ABILITIES and not egg)+5*follower)
                for roll in range(100):
                    u.mem_write(ENV,struct.pack('<7I',follower,0,0,0,0,0,0))
                    rescue=(tableid==1 and odds<=roll<odds+19 or
                            tableid==2 and odds<=roll<odds+24)
                    expected=bool(base and (roll<odds or rescue))
                    found,draws=run_rng(symbols['CheckRockSmashItemDrop'],(FIELD,ENV,0,0),[roll] if base else [])
                    assert bool(found)==expected,(mapid,tableid,ability,egg,follower,roll,found,expected)
                    assert draws==int(bool(base))
                    if found:
                        a,b=struct.unpack('<HH',u.mem_read(ENV+16,4))
                        assert a==base and b==(tableid+2 if rescue else tableid),(a,b,mapid,roll)
                    cases+=1

    # Original quality bonus is unchanged. Every non-fossil outcome uses
    # the same table value and no additional RNG. Pool draw is uniform.
    for tableid in range(3):
        for slot in range(10):
            for ability,egg in ((0,False),(32,False),(105,False),(32,True)):
                ctx.update(ability=ability,egg=egg)
                q=min(7,slot+int(ability in QUALITY_ABILITIES and not egg))
                if q in FOSSIL_SLOTS.get(tableid,set()):
                    for i,want in enumerate(POOLS[tableid]):
                        actual,draws=run_rng(symbols['DetermineRockSmashItem'],(tableid,slot,0,0),[i])
                        assert actual==want and draws==1
                else:
                    actual,draws=run_rng(symbols['DetermineRockSmashItem'],(tableid,slot,0,0),[])
                    assert actual==BASE_TABLES[tableid][q] and draws==0
    for tableid in (1,2):
        for q in range(8):
            for i,want in enumerate(POOLS[tableid]):
                actual,draws=run_rng(symbols['DetermineRockSmashItem'],(tableid+2,q,0,0),[i])
                assert actual==want and draws==1
    actual,draws=run_rng(symbols['DetermineRockSmashItem'],(3,0,0,0),[7,15,4])
    assert actual==POOLS[1][4] and draws==3
    for t in (5,99):
        actual,draws=run_rng(symbols['DetermineRockSmashItem'],(t,0,0,0),[])
        assert actual==0 and draws==0
    # Native state-2 reward task invokes DrawRockSmashIdx, retains its
    # original +1 quality shift, then calls the existing custom trampoline
    # (which applies the second existing +1 shift) and writes item in R2.
    # Exercise that real ABI, including internal rescue IDs 3 and 4.
    # This catches a hidden rejection at the old vanilla switch boundary.
    starts=(0,25,45,55,65,75,85,95)
    tasks=0
    for tableid in range(5):
        for slot,roll in enumerate(starts):
            for ability in (0,32,105):
                ctx.update(ability=ability,egg=False,draws=0)
                u.mem_write(ENV,struct.pack('<7I',0,ability,0,0,tableid<<16,0,0))
                q=min(7,slot+(2 if ability in QUALITY_ABILITIES else 0))
                pool=tableid-2 if tableid in (3,4) else tableid
                is_fossil=tableid in (3,4) or q in FOSSIL_SLOTS.get(tableid,set())
                ctx['rng']=deque([roll,0] if is_fossil else [roll])
                u.reg_write(UC_ARM_REG_R0,FIELD)
                u.reg_write(UC_ARM_REG_R5,ENV)
                u.reg_write(UC_ARM_REG_SP,STACK)
                u.reg_write(UC_ARM_REG_LR,STOP|1)
                u.emu_start(0x02204e05,0x02204e66,count=5000)
                assert u.reg_read(UC_ARM_REG_PC)==0x02204e66
                assert u.reg_read(UC_ARM_REG_SP)==STACK
                assert not ctx['rng']
                expected=POOLS[pool][0] if is_fossil else BASE_TABLES[tableid][q]
                assert u.reg_read(UC_ARM_REG_R2)==expected,(tableid,slot,ability,q,expected)
                tasks+=1
    print(tasks,'actual native reward task paths: original two quality shifts, rescue IDs reach the installed trampoline and reward continuation PASS')
    print(cases,'actual drop-roll paths across all loot maps/abilities/follower cases; one original RNG roll, no non-fossil changes, pool draws/rejection PASS')
    print('No-battle: Ruins 24% non-fossil + 25% fossil + 51% empty; Cliff 20% non-fossil + 29% fossil + 51% empty. Base physical fossil odds 20% and 20.3%. Original quality odds exact.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('rom',type=Path,help='Integrated ROM, or R4.1 base for isolated fixtures')
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--r6',action='store_true',help='R6 encounter slots validated independently; retain fossil rate and unrelated byte checks')
    p.add_argument('--offsets',type=Path,default=Path('offsets.ini'))
    p.add_argument('--isolated-arm9',type=Path)
    p.add_argument('--isolated-field-bin',type=Path)
    p.add_argument('--isolated-symbols',type=Path)
    a=p.parse_args()
    rom,old=(NintendoDSRom.fromFile(str(x)) for x in (a.rom,a.baseline))
    u=cpu(rom,[129])
    if a.isolated_arm9:
        u.mem_write(0x02000000,a.isolated_arm9.read_bytes())
    test_eggs(u,old.loadArm9().sections[0].data)
    u=cpu(rom,[1,129,131])
    if a.isolated_field_bin:
        assert a.isolated_symbols
        u.mem_write(0x023c8000,a.isolated_field_bin.read_bytes())
        symbols={}
        for line in a.isolated_symbols.read_text().splitlines():
            f=line.split()
            if len(f)==3:symbols[f[2]]=int(f[0],16)
        # Isolated-link fixture is at a different address; adapt only these
        # two ordinary hook literal targets in the fake Unicorn CPU. On a
        # fully compiled candidate, execute actual installed pointers as-is.
        for addr,name in ((0x02204e2c,'DetermineRockSmashItem_hook'),(0x02204e90,'DrawRockSmashIdx')):
            u.mem_write(addr,struct.pack('<I',symbols[name]|1))
    else:
        symbols=words(a.offsets)
    for mapid,bank,rate in ((113,9,20),(342,83,30)):
        assert rom.loadArm9().sections[0].data[0xf6be0+mapid*24]==bank
        a0=NARC(old.getFileByName('a/0/3/7')).files[bank]
        a1=NARC(rom.getFileByName('a/0/3/7')).files[bank]
        if a.r6:
            # R6 changes rock species/levels; Ruins also changes rods. Exact
            # new slots and all other bytes are checked against R5 in the R6 suite.
            assert a0[:120]==a1[:120] and a0[194:]==a1[194:]
            if bank==83:
                assert a0[128:]==a1[128:]
        else:
            assert a0==a1
        assert a1[2]==rate,(mapid,bank,rate)
    test_fossils(u,symbols,NARC(rom.getFileByName('a/2/5/3')).files,
                 NARC(old.getFileByName('a/2/5/3')).files)


if __name__=='__main__':
    main()
