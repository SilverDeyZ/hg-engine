"""R10 Tide Cave postbuild integration: source-only checked metadata overlay.

Requires a clean freshly built base containing the exact V3 exterior and V2
decorated interior LandData. Leaves the entire terrain archive untouched.
Never patches source ROM in place; output is a separately named padded ROM.
"""
import argparse, hashlib, json, struct, subprocess, tempfile, zlib
from pathlib import Path
import ndspy.rom, ndspy.narc, ndspy.codeCompression
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/"tide-cave-plan.json").read_text())
A=P["allocation"];X=P["outside"];I=P["inside"]
EXPECTED_EXTERIOR="2c4fc21f927b9a245a1918596e88b310fed5780f8a3e771d33beaf50197c2edb"
EXPECTED_INTERIOR="ebbd71c45f2cf7151702084b0591f544a58096b5babd18f616830b09e334dbf3"
PRECONDITIONS={
    "a/0/4/1": (288, {106:"b3e2a9a05c67a9cbfd98d13975f6feb934e2fa767da9a2c08b58b76779557928"}),
    "a/0/6/5": (677, {4:EXPECTED_EXTERIOR,676:EXPECTED_INTERIOR}),
    "a/0/3/2": (491, {64:"90ca40086e6d1d7d8fcdc7d52f765c56fe9ea888eb1b890e8fe7fbb3bdf968cc"}),
    "a/0/1/2": (965, {259:"fba6a50518e4255ebcefdace7c046f6e16f50d3a76d0db9e83e79ba9843192ae"}),
    "a/0/2/7": (854, {279:"6674940ee08ad167aa67448b37aa7e79f15cfc59facbd864ceb27faa743d9d77"}),
}
REFERENCE_HEADERS={
    538: bytes.fromhex("ff040f0000008b008f0103002d042d04000000a600026000"),
    67: bytes.fromhex("02020f00000052036f022602fb03fb0340007f11000108f6"),
    181: bytes.fromhex("1354df386a003d0042015c0031043104ae00d3b40003b8ee"),
}
# Exactly the metadata from the independently playtested V3 prototype.
REFERENCE_NEW_HEADER=bytes.fromhex("ff540f002001c503c603560331043104eb01ebb40003b8ee")
sha=lambda b:hashlib.sha256(b).hexdigest()
pack=lambda f,*v:struct.pack("<"+f,*v)


def parse_zone(b):
    off=0;parts=[]
    for fmt in ("HHIIII","HHHHHHhHHHhhHHl","HHHHL","8H"):
        n=struct.unpack_from("<I",b,off)[0];off+=4
        s=struct.Struct("<"+fmt)
        parts.append([s.unpack_from(b,off+i*s.size) for i in range(n)])
        off+=n*s.size
    assert not b[off:] or not any(b[off:])
    return parts


def encode_zone(parts):
    raw=b""
    for fmt,rows in zip(("HHIIII","HHHHHHhHHHhhHHl","HHHHL","8H"),parts):
        raw+=pack("I",len(rows))+b"".join(pack(fmt,*row) for row in rows)
    return raw


def obj(row):
    return tuple(row[k] for k in ("id","graphics_id","movement_type","trainer_type","hidden_flag",
       "script","initial_dir","param0","param1","param2","movement_range_x","movement_range_z","x","z","y"))


def warp(row):
    return tuple(row[k] for k in ("x","z","dest_header_id","dest_warp_id","y"))


def gate_and_warps(old, fixed_prop):
    parts=parse_zone(old);assert len(parts[1])==8 and len(parts[2])==5
    delta=json.loads((ROOT/"tide_cave_exterior_events_delta.json").read_text())
    assert not any(r[4]==16 for r in parts[1])
    parts[1].append(obj(delta["append_objects"][0]))
    assert fixed_prop, "Fixed boulder must be native terrain; no Strength event"
    parts[2].append(warp(delta["append_warp"]))
    return encode_zone(parts)


def interior_events():
    e=json.loads((ROOT/"tide_cave_events.json").read_text())
    row=e["object_events"][0].copy();row["id"]=0
    return encode_zone([[],[obj(row)],[warp(e["warp_events"][0])],[]])


def land_parts(raw):
    per,bld,bmd,bdhc,marker,extra=struct.unpack_from("<4I2H",raw)
    assert marker==0x1234 and per==2048 and 20+extra+per+bld+bmd+bdhc==len(raw)
    a=20;end=a+extra;EX=raw[a:end];a=end;end=a+per;PER=raw[a:end]
    a=end;end=a+bld;BLD=raw[a:end];a=end;end=a+bmd;BMD=raw[a:end];BDHC=raw[end:]
    assert BMD[:4]==b"BMD0" and BDHC[:4]==b"BDHC"
    return EX,PER,BLD,BMD,BDHC


def word(raw,x,z):
    return struct.unpack_from("<H",land_parts(raw)[1],2*(z%32*32+x%32))[0]


def script_entry(blob,i):
    return i*4+4+struct.unpack_from("<i",blob,i*4)[0]


def static_script(old):
    # Exact compiled R9 Axew export4, all branch offsets and opcodes intact.
    body=old[script_entry(old,4):]
    end=body.index(pack("3H",219,97,2))+6
    assert not any(body[end:])
    body=body[:end]
    for fmt,before,after in [
         ("HH",(32,1034),(32,1039)),("HH",(30,1034),(30,1039)),
         ("HHH",(76,660,0),(76,7,0)),("HHHB",(589,660,27,0),(589,7,10,0)),
         ("HH",(101,9),(101,0))]:
        b=pack(fmt,*before);a=pack(fmt,*after)
        assert body.count(b)==1,(fmt,b)
        body=body.replace(b,a)
    output=pack("IH",2,0xfd13)+body
    return output+b"\0"*((-len(output))%4)


def guard_scripts(old_static):
    # Native R4 Clair migration pattern: type2 runs before avatar exists;
    # type1 on-frame callback runs after avatar creation and before input.
    # No dialogue/input dependence. Check true Zephyr badge, not badge count.
    temp=0x4004
    result=0x800c
    def conditional(prefix,then):
        # goto_if_eq skips the then block to return END.
        return prefix+pack("HBi",28,1,len(then))+then+pack("H",2)
    check=pack("3H",294,0,result)+pack("3H",17,result,1)
    clear=pack("3H",41,temp,0)
    init=conditional(clear+check,pack("3H",41,temp,1))
    # Fade to black, exact safe ground south of the gate, fade back.
    warp=pack("H",96)+pack("5H",174,6,1,0,0)+pack("H",175)+pack("6H",176,67,0,539,394,1)+pack("5H",174,6,1,1,0)+pack("2H",175,97)
    frame=conditional(clear+check,warp)
    # Existing Squirtle export1 body retained intact, including branch offsets.
    body=old_static[script_entry(old_static,0):]
    # Keep original trailing alignment bytes: never strip a legitimate zero opcode.
    offsets=(14,14+len(body),14+len(body)+len(init))
    output=b"".join(pack("I",offset-4*(i+1)) for i,offset in enumerate(offsets))+pack("H",0xfd13)+body+init+frame
    output+=b"\0"*((-len(output))%4)
    # Type2 export2 (1-based), then type1 table condition VAR_TEMP_x4004==1 -> export3.
    # Same exact format as native level script714; table begins after type terminator.
    level=pack("BHHBI B",2,2,0,1,1,0)+pack("4H",temp,1,3,0)
    level+=b"\0"*((-len(level))%4)
    assert level.hex()=="0202000000010100000000044001000300000000"
    return output,level


def simulate_guard(blob,which,badges,temp_initial=0):
    pc=script_entry(blob,which);variables={0x4004:temp_initial};cmp=False;warps=[];trace=[]
    def read(fmt):
        nonlocal pc
        result=struct.unpack_from("<"+fmt,blob,pc);pc+=struct.calcsize("<"+fmt);return result
    for _ in range(40):
        op,=read("H")
        if op==2:return variables[0x4004],warps,trace
        if op==41:v,n=read("HH");variables[v]=n
        elif op==294:badge,v=read("HH");assert badge==0;variables[v]=int(bool(badges&1))
        elif op==17:v,n=read("HH");cmp=variables[v]==n
        elif op==28:
            condition,offset=read("Bi");assert condition==1
            if cmp:pc+=offset
        elif op==176:warps.append(read("5H"));trace.append("warp")
        elif op==174:trace.append(("fade",read("4H")))
        elif op in (175,96,97):trace.append(op)
        else:raise AssertionError((which,pc,op))
    raise AssertionError("nonterminating badge guard")


def verify_guard(blob,level):
    assert level.hex()=="0202000000010100000000044001000300000000"
    for mask in range(256):
        for initial in (0,1,0xffff):
            pending,warps,trace=simulate_guard(blob,1,mask,initial)
            assert pending==int(not mask&1) and not warps and not trace
            # Test stale frame callback as well, independently rechecks badge.
            cleared,warps,trace=simulate_guard(blob,2,mask,initial)
            assert cleared==0
            assert warps==([] if mask&1 else [(67,0,539,394,1)])
            assert trace==([] if mask&1 else [96,("fade",(6,1,0,0)),175,"warp",("fade",(6,1,1,0)),175,97])


def simulate_static(blob,outcome,already=False):
    pc=script_entry(blob,0);cmp=0;flag=already;events=[];vars={}
    def read(fmt):
        nonlocal pc
        r=struct.unpack_from("<"+fmt,blob,pc);pc+=struct.calcsize("<"+fmt);return r
    for _ in range(60):
        op,=read("H")
        if op==2:return flag,events
        if op in (96,97,104,77):continue
        if op==73:assert read("H")==(1500,)
        elif op==32:assert read("H")==(1039,);cmp=int(flag)
        elif op==28:
            cond,off=read("Bi");assert cond==1
            if cmp==1:pc+=off
        elif op==76:assert read("HH")== (7,0)
        elif op==589:assert read("HHB")== (7,10,0);events.append("battle")
        elif op==683:v,=read("H");vars[v]=outcome
        elif op==17:v,value=read("HH");cmp=int(vars[v]==value)
        elif op==22:off,=read("i");pc+=off
        elif op==30:assert read("H")==(1039,);flag=True;events.append("flag")
        elif op==101:assert read("H")==(0,);events.append("hide")
        elif op==219:events.append("whiteout")
        else:raise AssertionError((op,pc-2))
    raise AssertionError("nonterminating script")


def message_records(blob):
    cnt,key=struct.unpack_from("<HH",blob);rows=[]
    for i in range(1,cnt+1):
        mask=(765*i*key)&65535;mask|=mask<<16
        offset,leng=struct.unpack_from("<II",blob,4+8*(i-1));offset^=mask;leng^=mask
        seed=(i*596947)&65535;rec=[]
        for v in struct.unpack_from(f"<{leng}H",blob,offset):
            rec.append(v^seed);seed=(seed+18749)&65535
        rows.append(tuple(rec))
    return rows


def append_label(msg,msgenc,charmap):
    key=struct.unpack_from("<H",msg,2)[0]
    assert len(message_records(msg))==235
    with tempfile.TemporaryDirectory(prefix="tide-msg-") as d:
        a=Path(d)/"old.bin";t=Path(d)/"old.txt";b=Path(d)/"new.bin";u=Path(d)/"new.txt";v=Path(d)/"cave.bin"
        a.write_bytes(msg)
        subprocess.run([str(msgenc),"-d","-c",str(charmap),str(t),str(a)],check=True,stdout=subprocess.DEVNULL)
        raw=t.read_bytes();assert raw.endswith(b"\r\n")
        t.write_bytes(raw+b"Tide Cave\r\n")
        subprocess.run([str(msgenc),"-e","-c",str(charmap),"-k",hex(key),str(t),str(b)],check=True,stdout=subprocess.DEVNULL)
        u.write_bytes(b"Tide Cave\r\n")
        subprocess.run([str(msgenc),"-e","-c",str(charmap),"-k","0x1234",str(u),str(v)],check=True,stdout=subprocess.DEVNULL)
        old,new=message_records(msg),message_records(b.read_bytes())
        cave=message_records(v.read_bytes())
        assert len(new)==236 and new[:-1]==old and new[-1]==cave[0] and len(cave)==1
        return b.read_bytes(),v.read_bytes()


def header_offset(arm):
    # Find the full table by three independent known rows, not fixed link address.
    anchor=REFERENCE_HEADERS[538]
    matches=[]
    start=0
    while (pos:=arm.find(anchor,start)) != -1:
        base=pos-24*538
        if base>=0 and base+540*24<=len(arm) and all(
            arm[base+24*i:base+24*(i+1)]==b for i,b in REFERENCE_HEADERS.items()):
            matches.append(base)
        start=pos+1
    assert len(matches)==1, ("ambiguous or missing R9 map-header table", matches)
    return matches[0]


def headers(arm, offset):
    return [arm[offset+24*i:offset+24*(i+1)] for i in range(540)]


def compressed_end_offset(arm, rom):
    # Nintendo SDK module magic, with SDK version and compressedStaticEnd directly before it.
    magic=bytes.fromhex("2106c0dedec00621")
    pos=arm.find(magic)
    assert pos>=8 and arm.find(magic,pos+1)==-1
    offset=pos-8
    assert offset+4<=0x4000 and struct.unpack_from("<I",arm,offset)[0]==rom.arm9RamAddress+len(rom.arm9)
    return offset


def map_header(old,cherrygrove):
    t=list(struct.unpack("<BBHHHHHHHHHI",old))
    # Native normal-lit Slowpoke Well B1F template (area84): cave, icon4,
    # same music, battle background and follower/camera behavior.
    assert t[1]==84 and t[3]==106
    t[0]=255;t[3]=A["matrix"];t[4]=A["script"];t[5]=A["level_script"];t[6]=A["message"];t[9]=A["event"]
    t[10]=(t[10]&0xff00)|A["mapsec"]
    # Preserve native template move model; copy Cherrygrove coarse
    # world-map coordinates, not the original Slowpoke Well location.
    t[2]=(t[2]&15)|(struct.unpack_from("<H",cherrygrove,2)[0]&0xfff0)
    return pack("BBHHHHHHHHHI",*t)


def verify_base(rom):
    a=ndspy.codeCompression.decompress(rom.arm9);offset=header_offset(a);h=headers(a,offset)
    n=lambda name:ndspy.narc.NARC(rom.getFileByName(name)).files
    for name,(count,digests) in PRECONDITIONS.items():
        files=n(name)
        assert len(files)==count,(name,len(files),count)
        for idx,digest in digests.items():
            assert sha(files[idx])==digest,(name,idx,sha(files[idx]),digest)
    old=h[538]
    assert struct.unpack_from("<3H",old,6)==(139,399,3) and struct.unpack_from("<H",old,16)[0]==0
    for b in n("a/0/4/1"):
        if len(b)<5:continue
        w,z,has,alt,nl=b[:5]
        if has:assert 538 not in struct.unpack_from(f"<{w*z}H",b,5+nl)
    for b in n("a/0/3/2"):
        p=parse_zone(b);assert all(w[2]!=538 for w in p[2]) and all(o[4]!=1039 for o in p[1])
    for b in n("a/0/1/2"):
        assert all(pack("HH",op,1039) not in b for op in (30,31,32))
    assert all(b[18]!=235 for b in h)
    ow=bytes(rom.loadArm9Overlays([131])[131].data)
    assert ow.count(pack("3H",2507,304,0x4e27))==1
    assert n("a/0/8/1")[304][:4]==b"BTX0"
    return a,h,offset


def main():
    if not __debug__:
        raise RuntimeError("Run without Python -O; precondition checks must not be disabled")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,required=True)
    p.add_argument("--expected-base-sha",required=True,help="SHA256 of the freshly built staging base")
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--msgenc",type=Path,required=True)
    p.add_argument("--charmap",type=Path,required=True)
    args=p.parse_args()
    assert not args.out.exists() and not args.out.with_suffix(".json").exists()
    assert args.out.resolve()!=args.base.resolve()
    base_digest=sha(args.base.read_bytes())
    assert base_digest==args.expected_base_sha, "staging base SHA256 mismatch"
    rom=ndspy.rom.NintendoDSRom.fromFile(str(args.base))
    arm,h,table_offset=verify_base(rom)
    land=ndspy.narc.NARC(rom.getFileByName("a/0/6/5")).files
    exterior,interior=land[4],land[676]
    assert word(exterior,539,391)==0x046e
    assert word(exterior,539,392)==word(exterior,539,393)==0x0521
    assert word(exterior,538,392)&0x8000
    assert word(exterior,540,392)&0x8000
    assert word(interior,15,28)==0x0a6f and not word(interior,15,27)&0x8000 and word(interior,15,29)&0x8000
    assert not word(interior,17,11)&0x8000 and not word(interior,17,12)&0x8000
    new_header=map_header(h[181],h[67])
    assert new_header==REFERENCE_NEW_HEADER
    arm2=bytearray(arm);off=table_offset+24*538;arm2[off:off+24]=new_header
    print("Compressing checked R10 metadata ARM9...",flush=True)
    compressed=bytearray(ndspy.codeCompression.compress(bytes(arm2),isArm9=True))
    # Nintendo ARM9 module parameter compressedStaticEnd is an absolute
    # address, and ndspy's compressor leaves the uncompressed 0x4000 prefix.
    # Correct the pointer for the new compressed length.
    end_addr=rom.arm9RamAddress+len(compressed)
    module_end_offset=compressed_end_offset(arm,rom)
    struct.pack_into("<I",compressed,module_end_offset,end_addr)
    struct.pack_into("<I",arm2,module_end_offset,end_addr)
    assert ndspy.codeCompression.decompress(bytes(compressed))==bytes(arm2)
    rom.arm9=bytes(compressed)
    def archive(path):
        return ndspy.narc.NARC(rom.getFileByName(path))
    def put(path,n):
        rom.setFileByName(path,n.save())
    path="a/0/4/1";n=archive(path);assert len(n.files)==288
    name=b"m_tide"
    n.files.append(bytes((1,1,0,0,len(name)))+name+pack("H",676));put(path,n)
    path="a/0/3/2";n=archive(path);assert len(n.files)==491
    old_exterior=n.files[64];new_exterior=gate_and_warps(old_exterior,True)
    n.files[64]=new_exterior;n.files.append(interior_events());put(path,n)
    path="a/0/1/2";n=archive(path);assert len(n.files)==965
    newscript,level=guard_scripts(static_script(n.files[259]))
    verify_guard(newscript,level)
    n.files.extend((newscript,level));put(path,n)
    for result in range(7):
        flag,events=simulate_static(newscript,result)
        assert flag==(result in (1,4))
        assert events==["battle"]+(["flag","hide"] if result in (1,4) else ["whiteout"] if result in (2,3) else [])
        assert simulate_static(newscript,result,True)==(True,[])
    path="a/0/2/7";n=archive(path);assert len(n.files)==854
    n.files[279],cavemsg=append_label(n.files[279],args.msgenc,args.charmap)
    n.files.append(cavemsg);put(path,n)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    # Match native make output convention: preserve device capacity and FF pad.
    data=rom.save(updateDeviceCapacity=False)
    assert len(data)<=args.base.stat().st_size== (128*1024 << rom.deviceCapacity)
    with args.out.open("xb") as f:
        f.write(data)
        pad=args.base.stat().st_size-len(data)
        while pad:
            n=min(pad,1024*1024);f.write(b"\xff"*n);pad-=n
    verify_result(args.base,args.out,exterior,interior,newscript,bytes(arm2),new_header,table_offset,module_end_offset,base_digest)
    print("R10 staging ROM:",args.out,sha(args.out.read_bytes()),flush=True)


def verify_result(base,out,exterior,interior,script,arm,header,table_offset,module_end_offset,base_digest):
    old=ndspy.rom.NintendoDSRom.fromFile(str(base));new=ndspy.rom.NintendoDSRom.fromFile(str(out))
    expected={"a/0/4/1":([],1),"a/0/3/2":([64],1),"a/0/1/2":([],2),"a/0/2/7":([279],1)}
    files={old.filenames.idOf(name) for name in expected}
    assert len(old.files)==len(new.files) and {i for i,(a,b) in enumerate(zip(old.files,new.files)) if a!=b}==files
    assert old.arm7==new.arm7 and old.arm9PostData==new.arm9PostData
    assert old.arm9OverlayTable==new.arm9OverlayTable and old.arm7OverlayTable==new.arm7OverlayTable
    assert ndspy.codeCompression.decompress(new.arm9)==arm
    oldarm=ndspy.codeCompression.decompress(old.arm9)
    expected_arm=bytearray(oldarm)
    struct.pack_into("<I",expected_arm,module_end_offset,new.arm9RamAddress+len(new.arm9))
    expected_arm[table_offset+24*538:table_offset+24*539]=header
    assert bytes(expected_arm)==arm
    assert old.deviceCapacity==new.deviceCapacity and base.stat().st_size==out.stat().st_size
    a=headers(oldarm,table_offset);b=headers(arm,table_offset)
    assert [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==[538] and b[538]==header
    for name,(changed,added) in expected.items():
        a=ndspy.narc.NARC(old.getFileByName(name)).files;b=ndspy.narc.NARC(new.getFileByName(name)).files
        assert len(b)==len(a)+added and [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==changed
    n=lambda name:ndspy.narc.NARC(new.getFileByName(name)).files
    assert n("a/0/6/5")[4]==exterior and n("a/0/6/5")[676]==interior
    assert n("a/0/1/2")[965]==script
    verify_guard(script,n("a/0/1/2")[966])
    oldev=ndspy.narc.NARC(old.getFileByName("a/0/3/2")).files
    a=parse_zone(oldev[64]);b=parse_zone(n("a/0/3/2")[64]);c=parse_zone(n("a/0/3/2")[491])
    assert a[0]==b[0] and a[3]==b[3] and b[1][:8]==a[1] and b[2][:5]==a[2]
    assert b[1][8]==(8,85,0,0,16,10001,0,0,0,0,0,0,539,393,0)
    assert len(b[1])==9
    assert b[2][5]==(539,391,538,0,0)
    assert c==[[],[(0,2507,0,0,1039,1,1,0,0,0,0,0,17,11,0)],[(15,28,67,5,0)],[]]
    refs=[(i,x) for i,ev in enumerate(n("a/0/3/2")) for x in parse_zone(ev)[2] if x[2]==538]
    assert refs==[(64,(539,391,538,0,0))]
    assert sha(base.read_bytes())==base_digest
    report={"kind":"R10 Tide Cave metadata postbuild staging","base_sha256":sha(base.read_bytes()),"rom_sha256":sha(out.read_bytes()),
        "changed_header":538,"old_header_hex":headers(oldarm,table_offset)[538].hex(),"new_header_hex":header.hex(),
        "allocation":A,"changed_archives":{k:{"changed_members":v[0],"new_members":v[1]} for k,v in expected.items()},
        "exterior_sha256":sha(exterior),"interior_sha256":sha(interior),"fixed_prop":True,
        "static_script_sha256":sha(script),"native_script_outcome_vm":"all 7 + completed PASS","entry_badge_guard_vm":"all 256 badge masks x3 stale temp states PASS",
        "both_warp_events":"exact; no other warp references header538",
        "base_rom_unchanged":True,"terrain_archive_unchanged":True,"device_capacity":new.deviceCapacity,"size_bytes":out.stat().st_size,"crc32":f"{zlib.crc32(out.read_bytes()):08X}","full_build":False}
    out.with_suffix(".json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2),flush=True)


if __name__=="__main__":main()
