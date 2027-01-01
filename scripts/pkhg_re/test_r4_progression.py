"""R4 progression regression. Uses assembled field-script bytecode, not RAM writes.

Requires the frozen R3 baseline ROM and either targeted assembled members or
the integrated R4 candidate. Real controller QA remains separate.
"""
import argparse
import json
import struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from plan_field_path import World
from test_violet_revision import parse_zone

FRONT=1043
ASIDE=1055
VENDOR_FLAG=355
RESULT=0x800C


def narc(r,name): return NARC(r.getFileByName(name)).files


def entry(b,i):
    return 4*i+4+struct.unpack_from("<i",b,4*i)[0]


def evaluate(b,i,*,badges=0,flags=(),variables=None,choice=0,space=True,money=200,weekday=1,previous_map=0,coords=(670,160)):
    pc=entry(b,i); stack=[]; cmp=0
    vars=dict(variables or {}); flags=set(flags); messages=[]; gifts=[]; hides=[]; shows=[]; stdcalls=[]; warps=[]
    def val(x):return vars.get(x,0) if x>=0x4000 else x
    def take(fmt):
        nonlocal pc
        z=struct.Struct("<"+fmt);v=z.unpack_from(b,pc);pc+=z.size;return v
    for _ in range(600):
        op,=take("H")
        if op==2:
            assert not stack
            return dict(flags=flags,vars=vars,messages=messages,gifts=gifts,hides=hides,shows=shows,money=money,stdcalls=stdcalls,warps=warps)
        if op in (50,53,96,97,104,175,746,747):pass
        elif op==73:take("H")
        elif op==45:messages.append(take("B")[0])
        elif op==30:flags.add(take("H")[0])
        elif op==31:flags.discard(take("H")[0])
        elif op==32:cmp=0 if take("H")[0] in flags else -1
        elif op==17:
            x,y=take("HH");cmp=(val(x)>y)-(val(x)<y)
        elif op==18:
            x,y=take("HH");cmp=(val(x)>val(y))-(val(x)<val(y))
        elif op==28:
            cond,offset=take("Bi")
            assert 0<=cond<=5
            if (cmp<0,cmp==0,cmp>0,cmp<=0,cmp>=0,cmp!=0)[cond]:pc+=offset
        elif op==22:
            offset,=take("i");pc+=offset
        elif op==26:
            offset,=take("i");stack.append(pc);pc+=offset
        elif op==27:pc=stack.pop()
        elif op==41:
            x,y=take("HH");vars[x]=y
        elif op==42:
            x,y=take("HH");vars[x]=val(y)
        elif op==39:
            x,y=take("HH");vars[x]=val(x)+val(y)
        elif op==294:
            badge,dest=take("HH");vars[dest]=int(bool(badges&(1<<badge)))
        elif op==484:vars[take("H")[0]]=weekday
        elif op==445:vars[take("H")[0]]=previous_map
        elif op==105:
            x,z=take("HH");vars[x],vars[z]=coords
        elif op==174:take("4H")
        elif op==176:
            m,unused,x,z,facing=take("5H");warps.append((val(m),unused,val(x),val(z),val(facing)))
        elif op==748:vars[take("H")[0]]=choice
        elif op==127:
            x,y,dest=take("HHH");vars[dest]=int(space)
        elif op==112:
            dest,amount=take("HI");vars[dest]=int(money>=amount)
        elif op==111:money-=take("I")[0]
        elif op==100:shows.append(take("H")[0])
        elif op==101:hides.append(take("H")[0])
        elif op==20:
            sid=take("H")[0];stdcalls.append(sid)
            if sid==2033:
                assert space;gifts.append((val(0x8004),val(0x8005)))
            else: assert sid in (2009,2039),sid
        else:raise AssertionError((i,hex(pc-2),op))
    raise AssertionError("script did not terminate")


def verify_events(old,new,baseline):
    for i in (43,84,86):
        a,b=parse_zone(old[i]),parse_zone(new[i])
        assert a[0]==b[0] and a[2]==b[2]
        if i==43:
            assert a[3]==b[3]
            assert a[1][-1]==(0,328,15,0,87,65535,1,0,0,0,0,0,540,175,0)
            assert b[1]==a[1][:-1]  # duplicate only, not trainer ID0
        elif i==84:
            assert a[3]==[(2,540,176,1,2,0,0,16506)] and b[3]==[]
            expected=a[1].copy();expected[0]=(*expected[0][:12],536,177,0)
            assert b[1]==expected
        else:
            expected=a[1].copy()
            expected[0]=(*expected[0][:4],FRONT,*expected[0][5:])
            expected[6]=(*expected[6][:4],ASIDE,*expected[6][5:])
            assert b[1]==expected and a[3]==b[3]
    for raw in old:
        assert not any(r[4] in (FRONT,ASIDE) for r in parse_zone(raw)[1])
    # Sole incoming Gym warp, no alternate path on adjacent tiles.
    incoming=[(i,r) for i,b in enumerate(new) for r in parse_zone(b)[2] if r[2]==141]
    assert incoming==[(86,(668,151,141,0,0))]
    w=World(str(baseline),0)
    assert w.permission(668,152)==0x400
    assert all(w.permission(x,z)&0x8000 for x,z in ((668,150),(667,151),(669,151)))
    assert not w.permission(536,177)&0x8000
    assert all(not w.permission(x,175)&0x8000 for x in range(537,543))
    # Route44 border remains walkable with vendor on the bottom edge,
    # and the original three rows of automatic blocking are gone.
    w.find((539,175),(542,175),{(536,177)})
    print("3 exact event changes; existing Rocket/Lake/Den rows and all warps preserved; sole Gym entrance blocked physically")


def verify_guard(old,new):
    scenarios=0
    for mask in range(256):
        for kanto in (0,0x55,0xFF):
            for stale in ((),(FRONT,),(ASIDE,),(FRONT,ASIDE)):
                legacy={512,513,514,515}
                flags=legacy|set(stale)
                opts=dict(badges=mask|(kanto<<8),flags=flags,variables={0x40C4:1},weekday=2)
                before=evaluate(old,5,**opts)
                after=evaluate(new,5,**opts)
                opens=mask.bit_count()>=7
                assert (FRONT in after["flags"])==opens
                assert (ASIDE in after["flags"])!=opens
                assert after["vars"][0x4003]==mask.bit_count()
                assert after["vars"][0x4004]==int(not opens)
                assert before["flags"]-set(stale)==after["flags"]-{FRONT,ASIDE}
                assert all(after["vars"][k]==v for k,v in before["vars"].items())
                # Front guard interaction double-checks current badges,
                # independently of stale map-load flags.
                front=evaluate(new,0,badges=opts["badges"],flags=flags)
                assert front["messages"]==([1] if opens else [0])
                assert front["hides"]==([0] if opens else [])
                assert front["shows"]==([6] if opens and ASIDE in stale else [])
                if opens:
                    assert FRONT in front["flags"] and ASIDE not in front["flags"]
                else:
                    assert front["flags"]==flags
                scenarios+=1
    # The existing early-return on camera flag and each weekday still work.
    for weekday in range(7):
        for flags in ((),(393,), (512,513,514,515)):
            for state in (0,1,2):
                opts=dict(variables={0x40C4:state},flags=flags,weekday=weekday,badges=0x7F)
                a=evaluate(old,5,**opts);b=evaluate(new,5,**opts)
                assert a["flags"]==b["flags"]-{FRONT,ASIDE}
                assert all(b["vars"][k]==v for k,v in a["vars"].items())
    print(f"{scenarios} actual-bytecode badge/legacy-flag/map-load/front-talk combinations, plus 63 original callback regressions")


def verify_vendor(old,new):
    # Original Rocket takeover callback is preserved byte-for-byte.
    assert old[entry(old,5):entry(old,0)]==new[entry(new,5):entry(new,0)]
    for state in (0,2,5):
        for opts,success in [
            (dict(choice=0),True),(dict(choice=1),False),
            (dict(choice=0xFFFE),False),(dict(choice=0,money=199),False),
            (dict(choice=0,space=False),False),(dict(choice=0,flags=(VENDOR_FLAG,)),False),
        ]:
            r=evaluate(new,0,variables={0x4077:state},**opts)
            assert bool(r["gifts"])==success
            if success:
                assert r["gifts"]==[(504,1)]
                assert r["money"]==0 and VENDOR_FLAG in r["flags"]
            else:
                assert r["money"]==opts.get("money",200)
                assert (VENDOR_FLAG in r["flags"])==(VENDOR_FLAG in opts.get("flags",()))
        r=evaluate(new,1,variables={0x407A:0,0x4077:state})
        assert not r["gifts"] and not r["messages"] and not r["flags"]
    print("18 vendor buy/refuse/cancel/poor/full/repeat branches, old pushback entry no-op, Rocket callback unchanged")


def verify_migration(old_header,new_header,guard,events,baseline):
    # Transition script6 and original phone frame condition preserved.
    assert old_header[:3]==bytes((2,6,0))
    assert new_header[:5]==old_header[:5]
    assert new_header[5]==1
    off=10+struct.unpack_from("<I",new_header,6)[0]
    assert new_header[off:off+14]==struct.pack("<7H",0x4004,1,18,0x407B,1,8,0)
    # No edited Gym exit or added entry warp; recovery is city-only.
    assert (13,87,89,1,0) in parse_zone(events[137])[2]
    w=World(str(baseline),0)
    assert w.permission(668,153)==0x400
    assert all((r[12],r[13])!=(668,153) for r in parse_zone(events[86])[1])
    cases=0
    for mask in (0,1,0x3F,0x7E,0x7F,0xFE,0xFF):
        for prev in (141,89,293):
            for initial in ((),(FRONT,),(ASIDE,),(FRONT,ASIDE)):
                for coords in ((668,151),(668,152),(668,153),(660,160),(674,177),(669,152)):
                    cases+=1
                    opens=mask.bit_count()>=7
                    first=evaluate(guard,5,badges=mask,flags=initial,previous_map=prev)
                    assert first["vars"][0x4004]==int(not opens)
                    assert (FRONT in first["flags"])==(opens or prev==141)
                    assert (ASIDE in first["flags"])!=opens
                    # Frame table does not call this entry when opens is true.
                    pending=first["vars"][0x4004]
                    if not pending:continue
                    a=evaluate(guard,17,badges=mask,flags=first["flags"],variables=first["vars"],coords=coords)
                    assert a["vars"][0x4004]==0
                    needs_exit=coords in ((668,151),(668,152))
                    if needs_exit:
                        assert a["warps"]==[(89,0,668,153,1)] and not a["shows"]
                        # Same-map warp resolves directly to safe coordinates.
                        # Its second map load and frame check must terminate.
                        b=evaluate(guard,5,badges=mask,flags=a["flags"],previous_map=89)
                        c=evaluate(guard,17,badges=mask,flags=b["flags"],variables=b["vars"],coords=(668,153))
                        assert not c["warps"] and FRONT not in c["flags"] and ASIDE in c["flags"]
                        assert c["vars"][0x4004]==0
                    else:
                        assert not a["warps"] and FRONT not in a["flags"] and ASIDE in a["flags"]
                        assert a["shows"]==([0] if prev==141 else [])
    print(f"{cases} migration map-load/doorstep/normal-position/stale-flag cases: no re-entry window or repeat warp")


def audit_ice_path(baseline):
    # Static sliding model: in B2F, the broad arena uses permission 0x20
    # (ice), while ordinary cave tiles use 0x08. The four strength
    # boulders fall from B1F into these exact event coordinates.
    from collections import deque
    w=World(str(baseline),134)
    start=((26,10),(26,11));dest=(16,17)
    def can_reach(rocks):
        def ok(p):
            return 3<=p[0]<=30 and 5<=p[1]<=26 and not w.permission(*p)&0x8000 and p not in rocks
        queue=deque(start);seen=set(start)
        while queue:
            p=queue.popleft()
            if p==dest:return True
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                q=(p[0]+dx,p[1]+dz)
                if not ok(q):continue
                while w.permission(*q)&255==0x20:
                    n=(q[0]+dx,q[1]+dz)
                    if not ok(n):break
                    q=n
                if q not in seen:
                    seen.add(q);queue.append(q)
        return False
    assert not can_reach(set())
    assert can_reach({(12,13),(11,21),(19,10),(20,22)})
    print("Ice Path B2F: static slide model requires fallen boulders (runtime movement QA remains)")

def verify_vendor_price_text():
    # Both offer paths advertise the actual amount charged by opcode111.
    plan=json.loads(Path(__file__).with_name("chapter1_dialogue.json").read_text())["620"]
    lines=(Path(__file__).resolve().parents[2]/"data/text/custom/620.txt").read_text().splitlines()
    for i in (0,3):
        message=plan[str(i)]["text"]
        assert "200 Poké Dollars." in message
        assert message.count("{YESNO 0}")==1
        assert lines[i]==message.replace("\n",r"\n").replace("\r",r"\r")
    print("Both RageCandyBar offers show 200 Poké Dollars, native YESNO controls retained")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline",type=Path,required=True)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--compiled",type=Path)
    g.add_argument("--static-dir",type=Path)
    a=p.parse_args()
    base=NintendoDSRom.fromFile(str(a.baseline))
    e=narc(base,"a/0/3/2");s=narc(base,"a/0/1/2")
    for f in (FRONT,ASIDE):
        assert not any(struct.pack("<HH",op,f) in b for op in (30,31,32) for b in s)
    if a.compiled:
        r=NintendoDSRom.fromFile(str(a.compiled));ev=narc(r,"a/0/3/2");sc=narc(r,"a/0/1/2")
        # Existing map-load tables, Ice Path and Dragon's Den untouched.
        assert s[703]==sc[703]; header=sc[714]
        assert e[137]==ev[137]
        assert all(e[i]==ev[i] for i in (117,223,224,225))
        vendor,guard=sc[930],sc[941]
    else:
        ev=e.copy()
        for i,n in ((43,"043_R44"),(84,"084_T28"),(86,"086_T30")):
            ev[i]=(a.static_dir/(n+".bin")).read_bytes()
        vendor=(a.static_dir/"00930_T28.bin").read_bytes()
        guard=(a.static_dir/"00941_T30.bin").read_bytes()
        header=(a.static_dir/"00714_T30_hdr.bin").read_bytes()
    # Original town map-load table type 2 executes local script6 = entry5.
    assert s[714][:3]==bytes((2,6,0))
    verify_events(e,ev,a.baseline)
    verify_guard(s[941],guard)
    verify_migration(s[714],header,guard,ev,a.baseline)
    verify_vendor(s[930],vendor)
    verify_vendor_price_text()
    audit_ice_path(a.baseline)

if __name__=="__main__":main()
