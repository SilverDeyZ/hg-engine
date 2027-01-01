"""R4 Route30 strict binary delta regression against frozen First Flight R3.

Use --generated-dir for isolated trainerdatagen members and r30.bin;
--compiled checks the actual integrated ROM. No other trainers changed.
"""
import argparse
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC

ROOT=Path(__file__).resolve().parents[2]
R3_HASH="ee885f701f4e688846b34302cc436f22ba0b1f66ae2800b0c0309f7eea4d7886"
LEVELS={8:(5,6),47:(5,6),249:(5,5,6)}
R5_ROUTE32={49:((9,10),(13,14)),27:((10,11),(13,14)),60:((10,10,11),(14,14,15)),18:((11,11,12,12),(14,15,14,15)),57:((11,12),(15,16)),26:((10,12),(15,16)),56:((11,12),(16,17)),383:((12,12,13),(16,16,18))}
R7_ROUTE46={147:((17,),(16,)),151:((17,14),(17,15)),154:((13,13,13,13,13),(14,14,15,15,16))}
CLASSES={8:(2,5),47:(2,3),249:(6,14),279:(2,5),280:(2,5),510:(2,5)}
SPRITES={1:(320,12),3:(318,344),4:(317,346),5:(317,319),8:(317,346)}
R8_IDS=set(CLASSES)
R8_TEXT_IDS={8,47,249}
R8_OLD_PARTIES={
    8: bytes.fromhex("14 00 05 00 c5 02 00 00 14 00 06 00 13 00 00 00"),
    47: bytes.fromhex("14 00 05 00 2c 02 00 00 14 00 06 00 8c 01 00 00"),
    249: bytes.fromhex("14 00 05 00 ca 02 00 00 14 00 05 00 09 01 00 00 14 00 06 00 0d 00 00 00"),
    279: bytes.fromhex("00 00 22 00 14 00 00 00"),
    280: bytes.fromhex("00 00 28 00 14 00 a2 00 62 00 9e 00 b8 00 00 00"),
    510: bytes.fromhex("00 00 36 00 14 00 9e 00 62 00 a4 00 1b 01 00 00"),
}
R8_PLAN={t["id"]:t for t in json.loads((ROOT/"scripts/pkhg_re/chapter1_trainers.json").read_text())["trainers"] if t["id"] in R8_IDS}
def constants(path,prefix):
    import re
    return {k:int(v,0) for k,v in re.findall(r"^#define\s+"+prefix+r"([A-Z0-9_]+)\s+(0x[0-9a-fA-F]+|[0-9]+)\b",(ROOT/"include/constants"/path).read_text(),re.M)}
def r8_party(i,old,header):
    assert old==R8_OLD_PARTIES[i],i
    t=R8_PLAN[i]
    mons=constants("species.h","SPECIES_")
    moves=constants("moves.h","MOVE_")
    assert header[0]==int(any("moves" in m for m in t["party"]))
    result=bytearray()
    for m in t["party"]:
        result.extend(struct.pack("<BBHH",t["ivs"],0,m["level"],mons[m["species"]]))
        if header[0]&1:
            result.extend(struct.pack("<4H",*(moves[x] for x in m["moves"])))
        result.extend(b"\0\0")
    return bytes(result)

STAGED_SPRITES={6:(996,1112),7:(995,1113)}
KINDS={0:"INTRO",1:"LOSE",2:"AFTER"}


def rows(rom,name):
    return NARC(rom.getFileByName(name)).files


def revised_party(i, old, header):
    if i in R8_IDS:
        return r8_party(i,old,header)
    if i in R5_ROUTE32:
        prior,new=R5_ROUTE32[i]
    elif i in R7_ROUTE46:
        prior,new=R7_ROUTE46[i]
    else:
        return old
    assert header[0]==0 and len(old)==8*len(prior), i
    assert header[3]&0x7f==len(prior)
    expected=bytearray(old)
    for j,(lvl,target) in enumerate(zip(prior,new)):
        assert struct.unpack_from("<H",old,j*8+2)[0]==lvl,(i,j)
        struct.pack_into("<H",expected,j*8+2,target)
    return bytes(expected)


def revised_header(i, old):
    if i not in CLASSES:
        return old
    expected=bytearray(old)
    prior,new=CLASSES[i]
    assert struct.unpack_from("<H",old,1)[0]==prior,i
    struct.pack_into("<H",expected,1,new)
    assert old[3] & 0x7f == (1 if i in (279,280,510) else 3 if i==249 else 2)
    expected[3] = (old[3] & 0x80) | len(R8_PLAN[i]["party"])
    return bytes(expected)


def revised_route30_event(old):
    """Exact seven cumulative graphics IDs, including R8 Doctor/live/staged trainers."""
    nbg,=struct.unpack_from("<I",old)
    base=4+20*nbg
    nob,=struct.unpack_from("<I",old,base)
    base+=4
    result=bytearray(old)
    seen=set()
    for j in range(nob):
        pos=base+32*j
        oid,sprite,movement,trainer,flag,script=struct.unpack_from("<6H",old,pos)
        if oid in SPRITES:
            prior,new=SPRITES[oid]
            assert sprite==prior
            assert (trainer,flag,script)=={1:(0,0,11),3:(1,0,3248),4:(1,409,3007),5:(1,0,3046),8:(0,406,1)}[oid]
            struct.pack_into("<H",result,pos+2,new)
            seen.add(oid)
        elif oid in STAGED_SPRITES:
            prior,new=STAGED_SPRITES[oid]
            assert sprite==prior and trainer==0 and script==0 and flag==406
            struct.pack_into("<H",result,pos+2,new)
            seen.add(oid)
    assert seen==set(SPRITES)|set(STAGED_SPRITES)
    return bytes(result)


def message_records(blob):
    """Decrypt HGSS per-message words without splitting embedded CR/LF controls.

    Same algorithm as tools/source/msgenc/MessagesConverter.h. This keeps
    even a message with a literal CRLF as exactly one indexed record.
    """
    count,key=struct.unpack_from("<HH",blob)
    records=[]
    for i in range(1,count+1):
        mask=(765*i*key)&0xffff
        mask|=mask<<16
        offset,length=struct.unpack_from("<II",blob,4+8*(i-1))
        offset^=mask
        length^=mask
        assert offset>=4+8*count and offset+2*length<=len(blob)
        seed=(i*596947)&0xffff
        raw=struct.unpack_from(f"<{length}H",blob,offset)
        rec=[]
        for code in raw:
            rec.append(code^seed)
            seed=(seed+18749)&0xffff
        records.append(tuple(rec))
    return records


def check_headers(h0,p0,h1,p1):
    assert len(h0)==len(h1)==len(p0)==len(p1)==747
    for i,(a,b,c,d) in enumerate(zip(h0,h1,p0,p1)):
        assert b==revised_header(i,a),("header",i)
        assert d==revised_party(i,c,a),("party",i)
        if i in LEVELS or i in R5_ROUTE32 or i in R7_ROUTE46:
            assert struct.unpack_from("<I",b,12)[0]&7==7
    for i in (279,280,510):
        assert struct.unpack_from("<H",h1[i],1)[0]==5 and h1[i][3]&0x7f==2
        assert struct.unpack_from("<I",h1[i],12)[0]&7==7
    assert struct.unpack_from("<H",h1[4],1)[0]==6 # Wade remains Bug Catcher
    print("747 exact headers/parties; R8 six revised Route30 records, R5/R7 level upgrades, Red AI and Wade preserved PASS")


def check_text(mapping0,offsets0,mapping1,offsets1,text0,text1,names0,names1,msgenc):
    # Stable trainer message map/order/record counts; exactly 6 names change.
    assert mapping0==mapping1 and offsets0==offsets1
    plan={t["id"]:t for t in json.loads((ROOT/"scripts/pkhg_re/chapter1_trainers.json").read_text())["trainers"]}
    a,b=message_records(text0),message_records(text1)
    names_a,names_b=message_records(names0),message_records(names1)
    assert len(names_a)==len(names_b)==747
    assert {i for i,(a,b) in enumerate(zip(names_a,names_b)) if a!=b}==R8_IDS
    pairs=list(struct.iter_unpack("<HH",mapping1))
    assert len(a)==len(b)==len(pairs)
    changed_indices=[j for j,(i,typ) in enumerate(pairs) if i in R8_TEXT_IDS and typ in KINDS]
    assert len(changed_indices)==9 and {pairs[j] for j in changed_indices}=={(i,k) for i in R8_TEXT_IDS for k in KINDS}
    # Re-encode just the nine manifest text entries with the actual msgenc
    # tool, then compare decrypted records rather than relying on a lossy
    # text delimiter. All remaining records are exact.
    with tempfile.TemporaryDirectory() as t:
        temp=Path(t)
        txt=temp/"expected.txt"
        dest=temp/"expected.bin"
        txt.write_text("\n".join(plan[pairs[j][0]]["text"][KINDS[pairs[j][1]]] for j in changed_indices)+"\n")
        subprocess.run([str(msgenc),"-e","-c",str(ROOT/"charmap.txt"),str(txt),str(dest)],
                       check=True,stdout=subprocess.DEVNULL)
        expected_records=message_records(dest.read_bytes())
        order=sorted(R8_IDS)
        txt.write_text("\n".join("{TRNAME}"+plan[i]["name"] for i in order)+"\n")
        subprocess.run([str(msgenc),"-e","-c",str(ROOT/"charmap.txt"),str(txt),str(dest)],
                       check=True,stdout=subprocess.DEVNULL)
        assert [names_b[i] for i in order]==message_records(dest.read_bytes())
    assert len(expected_records)==9
    expected=dict(zip(changed_indices,expected_records))
    for j,(prior,current) in enumerate(zip(a,b)):
        if j in expected:
            assert current==expected[j] and current!=prior,(pairs[j],j)
        else:
            assert current==prior,(pairs[j],j)
    print(f"{len(a)} trainer messages: only 9 authored changes, 6 name changes, exact map/offsets PASS")


def generated(dir,msgenc):
    # Use the same trainerdatagen + msg_cat + msgenc build route,
    # without assembling or modifying a complete ROM.
    subprocess.run([sys.executable,str(ROOT/"scripts/msg_cat.py"),str(dir/"text")],check=True)
    for i in (728,729):
        subprocess.run([str(msgenc),"-e","-c",str(ROOT/"charmap.txt"),
                        str(dir/f"text/{i}.txt"),str(dir/f"{i}.bin")],
                       check=True,stdout=subprocess.DEVNULL)
    h=[(dir/f"h/5_{i:03}").read_bytes() for i in range(747)]
    p=[(dir/f"p/6_{i:03}").read_bytes() for i in range(747)]
    return h,p,(dir/"r30.bin").read_bytes(),(dir/"m/7_0").read_bytes(),(dir/"o/1_0").read_bytes(),(dir/"728.bin").read_bytes(),(dir/"729.bin").read_bytes()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline",type=Path,required=True)
    parser.add_argument("--msgenc",type=Path,default=ROOT/"tools/msgenc")
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--compiled",type=Path)
    mode.add_argument("--generated-dir",type=Path)
    a=parser.parse_args()
    with a.baseline.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==R3_HASH
    old=NintendoDSRom.fromFile(str(a.baseline))
    h0,p0=rows(old,"a/0/5/5"),rows(old,"a/0/5/6")
    ev0=rows(old,"a/0/3/2")[31]
    m0,o0=rows(old,"a/0/5/7")[0],rows(old,"a/1/3/1")[0]
    txt0=rows(old,"a/0/2/7")
    if a.compiled:
        rom=NintendoDSRom.fromFile(str(a.compiled))
        h1,p1=rows(rom,"a/0/5/5"),rows(rom,"a/0/5/6")
        ev1=rows(rom,"a/0/3/2")[31]
        m1,o1=rows(rom,"a/0/5/7")[0],rows(rom,"a/1/3/1")[0]
        txt1=rows(rom,"a/0/2/7")
        text,names=txt1[728],txt1[729]
    else:
        h1,p1,ev1,m1,o1,text,names=generated(a.generated_dir,a.msgenc.resolve())
    check_headers(h0,p0,h1,p1)
    assert ev1==revised_route30_event(ev0), "Route30 event not exact"
    print("Route30 event member31: R8 trainer/Doctor and staged Bunnelby/Lillipup sprite IDs only; flags, scripts, drops and positions exact PASS")
    check_text(m0,o0,m1,o1,txt0[728],text,txt0[729],names,a.msgenc.resolve())


if __name__=="__main__":main()
