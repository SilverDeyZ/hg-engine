"""Check the compiled reward subroutine's branching with a minimal script VM.
Engine item UI, save flags and actual gameplay still require emulator testing.
Usage: test_starter_stone.py test.nds (or --script path/to/assembled.bin)
"""
import argparse
import struct
from pathlib import Path
import ndspy.rom
import ndspy.narc

FLAG=1041
RESULT=0x800C
ITEM=0x8004
QTY=0x8005
STONES={252:753,255:664,258:752}

def test(blob):
    # First commands of the added subroutine: check flag, branch on set,
    # fetch starter choice. Locate exactly one from the assembled script.
    prefix=struct.pack("<HHHB",32,FLAG,28,1)
    candidates=[i for i in range(len(blob)) if blob[i:i+len(prefix)]==prefix]
    assert len(candidates)==1,candidates
    start=candidates[0]
    assert struct.unpack_from("<HH",blob,start+11)==(206,RESULT)
    callsites=[]
    for i in range(start):
        if blob[i:i+2]==b'\x1a\x00' and i+6+struct.unpack_from("<i",blob,i+2)[0]==start:
            callsites.append(i)
        if blob[i:i+3]==b'\x1d\x00\x04' and i+7+struct.unpack_from("<i",blob,i+3)[0]==start:
            callsites.append(i)
    assert len(callsites)==2,callsites

    def run(starter,flag,space):
        pc=start; vars={}; cmp=0; items=[]; messages=[]; sequence=[]
        def take(fmt):
            nonlocal pc
            v=struct.unpack_from("<"+fmt,blob,pc);pc+=struct.calcsize("<"+fmt);return v
        for _ in range(100):
            (op,)=take("H")
            if op==32:
                assert take("H")== (FLAG,)
                cmp=1 if flag else 0
            elif op==28:
                condition,offset=take("Bi")
                assert condition==1
                if cmp==1:pc+=offset
            elif op==22:
                (offset,)=take("i");pc+=offset
            elif op==206:
                (var,)=take("H");vars[var]=starter
            elif op==17:
                var,value=take("HH");cmp=1 if vars[var]==value else 2 if vars[var]>value else 0
            elif op==41:
                var,value=take("HH");vars[var]=value
            elif op==127:
                iv,qv,rv=take("HHH")
                assert vars[iv] in STONES.values() and vars[qv]==1
                vars[rv]=int(space)
            elif op==20:
                assert take("H")== (2033,)
                assert space and vars[QTY]==1
                items.append(vars[ITEM]); sequence.append(('give',vars[ITEM]))
            elif op==30:
                assert take("H")== (FLAG,)
                assert len(items)==1
                flag=True
            elif op==45:
                (msg,)=take("B");messages.append(msg); sequence.append(('msg',msg))
            elif op in (50,53):
                pass
            elif op==27:
                if items:
                    assert sequence.index(('msg',106)) < sequence.index(('give',items[0])), sequence
                return flag,items,messages
            else:raise AssertionError((pc,op))
        raise AssertionError("did not return")
    for species,item in STONES.items():
        assert run(species,False,True)==(True,[item],[106])
        assert run(species,False,False)==(False,[],[107])
        assert run(species,True,True)==(True,[],[])
        assert run(species,True,False)==(True,[],[])
    assert run(152,False,True)==(False,[],[])
    print("13 reward scenarios passed: matching stone, full bag, retry gate, legacy starter; 2 callsites.")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("rom",nargs="?")
    p.add_argument("--script",type=Path)
    a=p.parse_args()
    if a.script:blob=a.script.read_bytes()
    else:
        r=ndspy.rom.NintendoDSRom.fromFile(a.rom)
        blob=ndspy.narc.NARC(r.files[r.filenames.idOf("a/0/1/2")]).files[843]
    test(blob)
