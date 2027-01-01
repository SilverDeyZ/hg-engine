"""R9 Aroma Lady + Route32 Fisherman: source branch and later bytecode QA."""
import argparse
from pathlib import Path
from struct import unpack_from
import json
import re

ROOT=Path(__file__).resolve().parents[2]
S=ROOT/"data/scr_seq/scr_seq_00233_R32PC0101.s"
FLAG="FLAG_PKHG_RE_R9_QWILFISH_MYSTIC_WATER"
FLAG_ID=1038


def quest_source():
    text=S.read_text()
    assert re.findall(r"^scrdef (\w+)$",text,re.M)==[
        f"scr_seq_R32PC0101_{i:03}" for i in range(4)]
    body=text.split("scr_seq_R32PC0101_001:\n",1)[1].split("scr_seq_R32PC0101_002:",1)[0]
    lines=[]; labels={}
    for line in body.splitlines():
        line=line.split("//",1)[0].strip()
        if not line:continue
        if line.endswith(":"):
            labels[line[:-1]]=len(lines)
        else:lines.append(line)
    return lines,labels


def simulate_source(party,flag,space,grant_ok,quantity):
    """Execute the quest's real source command/label graph, stub native services."""
    lines,labels=quest_source()
    pc=0;result=0;equal=False;lock=False;messages=[];grants=0
    for _ in range(100):
        op,*args=lines[pc].replace(","," ").split();pc+=1
        if op=="lockall": lock=True
        elif op=="releaseall": lock=False
        elif op=="goto_if_set":
            assert args[0]==FLAG
            if flag:pc=labels[args[1]]
        elif op=="count_party_mons_of_species":
            assert args==["VAR_SPECIAL_RESULT","SPECIES_QWILFISH"]
            result=sum(sp==211 and not egg for sp,egg,hp in party)
        elif op=="hasspaceforitem":
            assert args==["ITEM_MYSTIC_WATER","1","VAR_SPECIAL_RESULT"]
            result=int(space)
        elif op=="giveitem":
            assert args==["ITEM_MYSTIC_WATER","1","VAR_SPECIAL_RESULT"]
            assert space and not flag and any(sp==211 and not egg for sp,egg,hp in party)
            result=int(grant_ok)
            if grant_ok:quantity+=1;grants+=1
        elif op=="setflag":
            assert args==[FLAG] and grants==1
            flag=True
        elif op=="compare":
            assert args[0]=="VAR_SPECIAL_RESULT"
            equal=result==int(args[1])
        elif op in ("goto_if_eq","goto_if_ne"):
            if equal==(op=="goto_if_eq"):pc=labels[args[0]]
        elif op=="goto":pc=labels[args[0]]
        elif op=="npc_msg":messages.append(int(args[0]))
        elif op in ("play_se","faceplayer","wait_button","closemsg","play_fanfare","wait_fanfare"):
            pass
        elif op=="end":
            assert not lock
            return flag,quantity,tuple(messages)
        else:raise AssertionError(op)
    raise AssertionError("Quest did not terminate")


def exports(b):
    return [(i+1)*4+unpack_from("<I",b,4*i)[0] for i in range(4)]


def simulate_binary(b,party,flag,space,grant_ok,quantity):
    """Execute the actual compiled quest field commands once authorized/built."""
    starts=exports(b);pc=starts[1];result=0;equal=False;lock=False;messages=[];grants=0
    lo,hi=pc,starts[2]
    def take(fmt):
        nonlocal pc
        vals=unpack_from("<"+fmt,b,pc)
        pc+=__import__("struct").calcsize("<"+fmt)
        return vals[0] if len(vals)==1 else vals
    for _ in range(100):
        assert lo<=pc<hi
        op=take("H")
        if op==96:lock=True
        elif op==97:lock=False
        elif op==32:
            assert take("H")==FLAG_ID
            equal=flag
        elif op==632:
            assert take("HH")== (0x800c,211)
            result=sum(sp==211 and not egg for sp,egg,hp in party)
        elif op==127:
            assert take("HHH")== (243,1,0x800c)
            result=int(space)
        elif op==125:
            assert take("HHH")== (243,1,0x800c)
            assert space and not flag and any(sp==211 and not egg for sp,egg,hp in party)
            result=int(grant_ok)
            if grant_ok:quantity+=1;grants+=1
        elif op==30:
            assert take("H")==FLAG_ID and grants==1
            flag=True
        elif op==17:
            var,expected=take("HH");assert var==0x800c
            equal=result==expected
        elif op==28:
            cond,offset=take("Bi")
            assert cond in (1,5)
            if equal==(cond==1):pc+=offset
        elif op==22:
            offset=take("i");pc+=offset
        elif op==45:messages.append(take("B"))
        elif op in (73,78):take("H")
        elif op in (104,50,53,79):pass
        elif op==2:
            assert not lock
            return flag,quantity,tuple(messages)
        else:raise AssertionError(("Unexpected quest opcode",op,hex(pc-2)))
    raise AssertionError("Compiled quest did not terminate")


def cases(run):
    parties=[[],[(211,True,0)],[(25,False,8)],[(25,False,8),(211,True,0)],
             [(211,False,0)],[(25,False,8),(211,False,9)],
             [(211,False,10),(211,False,15)]]
    n=0
    for party in parties:
        has_qwilfish=any(sp==211 and not egg for sp,egg,hp in party)
        for flag in (False,True):
            for space in (False,True):
                for grant_ok in (False,True):
                    for old in (0,2):
                        if flag:want=(True,old,(14,))
                        elif not has_qwilfish:want=(False,old,(5,))
                        elif not space:want=(False,old,(15,))
                        elif not grant_ok:want=(False,old,(12,15))
                        else:want=(True,old+1,(12,13))
                        assert run(party,flag,space,grant_ok,old)==want,(party,flag,space,grant_ok,old)
                        n+=1
    party=[(211,False,10)]
    assert run(party,False,False,False,0)==(False,0,(15,))
    flag,item,msg=run(party,False,True,True,0)
    assert (flag,item,msg)==(True,1,(12,13))
    assert run([],flag,True,True,item)==(True,1,(14,))
    print(f"Fisherman {n} branch cases + retry/repeat PASS (only hatched party Qwilfish, grant result, no duplicate or party mutation)")


def source():
    from test_r8_route30_healer import source as old_healer_source
    old_healer_source()
    plan=json.loads((ROOT/"scripts/pkhg_re/chapter1_dialogue.json").read_text())
    for i in (14,15):
        assert not plan["375"][str(i)]["text"].endswith(("\r","\n","\f"))
    lines=(ROOT/"data/text/custom/381.txt").read_text().splitlines()
    assert len(lines)==16
    assert set(plan["381"])=={"5","12","13","14","15"}
    for i,e in plan["381"].items():
        text=e["text"]
        assert not text.endswith(("\r","\n","\f"))
        assert lines[int(i)]==text.replace("\r",r"\r").replace("\n",r"\n").replace("\f",r"\f")
    assert f".equ {FLAG}, {FLAG_ID}" in (ROOT/"asm/include/flags.inc").read_text()
    cases(simulate_source)


def compiled(baseline,candidate):
    from ndspy.rom import NintendoDSRom
    from ndspy.narc import NARC
    from test_r4_route30 import message_records
    old,new=[NintendoDSRom.fromFile(str(p)) for p in (baseline,candidate)]
    def members(r,path):return NARC(r.getFileByName(path)).files
    a,b=[members(r,"a/0/1/2") for r in (old,new)]
    assert a[227]==b[227] and a[472]==b[472], "Aroma Lady heal bytecode must stay exact"
    ao,bo=exports(a[233]),exports(b[233])
    assert a[233][ao[0]:ao[1]]==b[233][bo[0]:bo[1]]
    assert a[233][ao[2]:ao[3]]==b[233][bo[2]:bo[3]]
    # Last simple NPC export only has optional zero alignment padding.
    last=a[233][ao[3]:ao[3]+19]
    assert b[233][bo[3]:bo[3]+19]==last and b[233][bo[3]+19:]==b"\0"*((-(bo[3]+19))%4)
    assert a[478]==b[478]
    cases(lambda *args:simulate_binary(b[233],*args))
    e0,e1=[members(r,"a/0/3/2") for r in (old,new)]
    assert e0[163]==e1[163], "Fisherman zone must remain byte-identical"
    pos=4+20*unpack_from("<I",e0[31])[0]
    count=unpack_from("<I",e0[31],pos)[0]
    for j in range(count):
        off=pos+4+32*j
        if unpack_from("<H",e0[31],off)[0]==1:
            assert e0[31][off+2:off+4]==b"\x63\x00" and e1[31][off+2:off+4]==b"\x0c\x00"
            assert e0[31][off:off+2]+e0[31][off+4:off+32]==e1[31][off:off+2]+e1[31][off+4:off+32]
            break
    else:raise AssertionError("Doctor/Aroma object not found")
    msg0,msg1=[members(r,"a/0/2/7") for r in (old,new)]
    x,y=[message_records(m[375]) for m in (msg0,msg1)]
    assert len(x)==len(y)==16 and x[:14]==y[:14]
    for i in (14,15):
        assert x[i][-2]==0x25bc and y[i][-2] not in (0x25bc,0x25bd,0xe000)
    x,y=[message_records(m[381]) for m in (msg0,msg1)]
    assert len(x)==12 and len(y)==16 and x[:5]==y[:5] and x[6:]==y[6:12]
    assert x[5]!=y[5]
    print("Compiled exact unchanged healer bytecode, terminal controls, other Fisherman exports/event/text records PASS")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--baseline",type=Path)
    p.add_argument("--compiled",type=Path)
    args=p.parse_args()
    source()
    if args.compiled:
        assert args.baseline
        compiled(args.baseline,args.compiled)
