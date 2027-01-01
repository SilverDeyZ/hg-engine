"""R4 field HM tests: compiled script paths and installed native instructions.

Script interpreter fixtures model normal game services; never modify a native save
or live emulator. Real controller-only QA is separately documented.
"""
import argparse
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R4, UC_ARM_REG_R6, UC_ARM_REG_LR, UC_ARM_REG_PC
from test_revision_engine import cpu, invoke

# direct entry, party-menu entry, badge, effect, denial message
HMS = [(0,7,1,'cut',2),(1,8,0,'smash',4),(2,9,6,'strength',9),
       (3,10,2,'climb',22),(4,11,3,'surf',36),(5,12,7,'waterfall',26),
       (16,17,5,'whirlpool',31)]


def execute(data, entry, badges, *, alive=1, lead=4, choice=0, escort=0,
            move_slot=6, follower=0, mode=0, active=False):
    pc=entry*4+4+struct.unpack_from('<i',data,entry*4)[0]
    v={0x8000:5}; history=[]; stack=[]; equal=False
    def read(fmt):
        nonlocal pc
        result=struct.unpack_from('<'+fmt,data,pc)
        pc+=struct.calcsize('<'+fmt)
        return result[0] if len(result)==1 else result
    for _ in range(300):
        op=read('H')
        if op==2: return history
        if op in (96,97,104,609,746,747,53,50): continue
        if op in (73,98,99): read('H'); continue
        if op==3: read('HH'); continue
        if op==101: read('H'); history.append('hide'); continue
        if op in (22,26):
            d=read('i')
            if op==26: stack.append(pc)
            pc+=d; continue
        if op==27: pc=stack.pop(); continue
        if op==28:
            cond,d=read('Bi')
            assert cond in (1,5)
            if equal==(cond==1): pc+=d
            continue
        if op in (17,18):
            a,b=read('HH'); equal=v.get(a,0)==(v.get(b,0) if op==18 else b); continue
        if op==41:
            a,b=read('HH'); v[a]=b; continue
        if op==45: history.append(('msg',read('B'))); continue
        if op==294:
            b,a=read('HH'); history.append(('badge',b)); v[a]=int(bool(badges & (1<<b))); continue
        if op==357:
            a,exclude=read('HH'); assert exclude==6; v[a]=alive; continue
        if op==748: v[read('H')]=choice; continue
        if op==299: v[read('H')]=escort; continue
        if op==529: v[read('H')]=lead; continue
        if op==187: v[read('H')]=mode; continue
        if op==730: v[read('H')]=follower; continue
        if op==727: v[read('H')]=lead; continue
        if op==141:
            a,m=read('HH'); assert m==249; history.append('optional-move-lookup'); v[a]=move_slot; continue
        if op==560:
            a,b=read('HH'); history.append(('effect',('cut','smash')[a])); v[b]=1; continue
        if op==753:
            a,b,c=read('HHH'); history.append(('loot',v[a])); v[b]=0; v[c]=0; continue
        if op==400:
            act=read('B')
            if act==2: v[read('H')]=int(active)
            elif act==1: history.append(('effect','strength'))
            else: raise AssertionError(act)
            continue
        if op in (177,178,179,182):
            slot=v[read('H')]; assert slot==lead; history.append(('effect',{177:'climb',178:'surf',179:'waterfall',182:'whirlpool'}[op])); continue
        raise AssertionError(('unexpected opcode',entry,op,pc))
    raise AssertionError('script failed to terminate')


def script_tests(data):
    for direct,menu,badge,effect,denied in HMS:
        for entry in (direct,menu):
            for mask in range(256):
                result=execute(data,entry,mask)
                assert ('badge',badge) in result,(entry,result)
                if mask&(1<<badge):
                    assert ('effect',effect) in result,(entry,mask,result)
                    if effect in ('cut','smash'): assert 'hide' in result
                    if effect=='smash': assert ('loot',0) in result
                else:
                    assert ('msg',denied) in result and not any(isinstance(x,tuple) and x[0]=='effect' for x in result),(entry,mask,result)
            assert ('msg',35) in execute(data,entry,1<<badge,alive=0)
            if effect in ('surf','climb'):
                assert ('effect',effect) not in execute(data,entry,1<<badge,escort=1)
            if effect=='strength':
                r=execute(data,entry,1<<badge,active=True)
                assert ('msg',10) in r and ('effect',effect) not in r
        assert ('effect',effect) not in execute(data,direct,1<<badge,choice=1)
    assert ('loot',1) in execute(data,1,1,move_slot=4)
    assert ('loot',0) in execute(data,1,1,move_slot=4,mode=1)
    assert ('loot',0) in execute(data,1,1,move_slot=4,follower=1)
    print('3584 compiled direct/menu badge-mask paths; cancel, empty party, escort, safe nonzero lead, active Strength, native rock-loot fixtures PASS')


def native_tests(old,rom):
    a=bytes(rom.loadArm9().sections[0].data); o=bytes(rom.loadArm9Overlays([1])[1].data)
    before=bytes(old.loadArm9Overlays([1])[1].data)
    base=0x021e5900
    def at(addr,n): return o[addr-base:addr-base+n]
    # Validate exact native menu callback badge value, and unchanged Fly callback
    for addr,r in [(0x020681d8,6),(0x020683e8,2),(0x02068884,5)]:
        assert a[addr-0x02000000:addr-0x02000000+2]==bytes([r,0x21])
    assert at(0x021e753c,16)==bytes.fromhex('06e0'+'c046'*7)
    for alloc,poll in [(0x21f219e,0x21f2214),(0x21f269e,0x21f26b2),(0x21f29a8,0x21f29c6),(0x21f2b90,0x21f2baa),(0x21f2e12,0x21f2e26)]:
        assert at(alloc,4)==bytes.fromhex('c046c046')
        assert at(poll,4)==bytes.fromhex('0120c046')
        for addr in (alloc,poll):
            # Adjacent task instructions retained.
            assert at(addr-4,4)==before[addr-base-4:addr-base]
            assert at(addr+4,4)==before[addr-base+4:addr-base+8]
    # Execute the actual ARM hook with normal game service stubs.
    u=cpu(rom,[129])
    badge_mask=[0]; calls=[]
    services={0x020272b0:0x03004000,0x02028e9c:0x03005000,
              0x02028f98:None,0x020665b4:None}
    def handler(u,address,size,user):
        r0,r1,r2=[u.reg_read(i) for i in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]
        if address==0x02028f98:
            assert r0==0x03005000 and r1==6
            value=int(bool(badge_mask[0]&64))
        elif address==0x020665b4:
            assert r0==0x03006000 and r2==0x962
            calls.append(r1); value=1
        else: value=services[address]
        u.reg_write(UC_ARM_REG_R0,value)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    for addr in services: u.hook_add(UC_HOOK_CODE,handler,begin=addr,end=addr)
    for mask in range(256):
        badge_mask[0]=mask
        for action in (0,1,2):
            calls.clear()
            expected=int(action==0 or bool(mask&64))
            assert invoke(u,0x020668c0,(0x03006000,action,0,0))==expected
            assert calls==([action] if expected else [])
    # Automatic downward Waterfall path: execute actual compiled Thumb
    # flag calculation and its conditional OR, keeping unrelated flags intact.
    w=cpu(rom,[1])
    mask=[0]
    w.mem_write(0x0300400c,struct.pack('<I',0x03005000))
    def service(u,address,size,user):
        r0,r1=u.reg_read(UC_ARM_REG_R0),u.reg_read(UC_ARM_REG_R1)
        if address==0x02028e9c:
            assert r0==0x03005000
            value=0x03006000
        else:
            assert r0==0x03006000 and r1==7
            value=int(bool(mask[0]&128))
        u.reg_write(UC_ARM_REG_R0,value)
        u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
    for addr in (0x02028e9c,0x02028f98):
        w.hook_add(UC_HOOK_CODE,service,begin=addr,end=addr)
    for m in range(256):
        mask[0]=m
        w.reg_write(UC_ARM_REG_R4,0x03004000)
        w.reg_write(UC_ARM_REG_R6,0x41)
        w.emu_start(0x021e6bb7,0x021e6bca,count=50)
        assert w.reg_read(UC_ARM_REG_PC)==0x021e6bca
        assert w.reg_read(UC_ARM_REG_R6)==(0x41|(2 if m&128 else 0))
    print('256 actual automatic Waterfall native flag paths require Rising alone PASS')
    print('768 installed Strength ARM-hook cases (clear always, set/check Glacier only), native menu badge immediates, Surf dispatch and 5 popup-skip callsites PASS')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('rom',type=Path)
    p.add_argument('baseline',type=Path)
    a=p.parse_args()
    rom,old=(NintendoDSRom.fromFile(str(x)) for x in (a.rom,a.baseline))
    seq=NARC(rom.getFileByName('a/0/1/2')).files
    script_tests(seq[146])
    native_tests(old,rom)
