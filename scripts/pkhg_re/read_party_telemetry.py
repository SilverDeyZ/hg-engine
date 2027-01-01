"""Read-only HGSS/hg-engine party and trainer telemetry for QA.
Offsets are from include/save.h, include/constants/save.h, include/pokemon.h,
rom.ld, and original ARM9 functions 02074904 (block 2) and 02028E9C
(block 1 + 4). Reject invalid structures and Pokemon checksum failures.
"""
import itertools
import struct

SAVE_SYMBOL=0x021D2228
HEADER_BASE=0x2F014
DYNAMIC_BASE=0x10
PARTY_RECORD_SIZE=0xEC


def decrypt(data, seed):
    out=bytearray(data)
    for off in range(0,len(data),2):
        seed=(0x41c64e6d*seed+0x6073)&0xffffffff
        struct.pack_into("<H",out,off,struct.unpack_from("<H",data,off)[0]^(seed>>16))
    return out


def decode_mon(data):
    if len(data)!=PARTY_RECORD_SIZE: raise ValueError("Bad party record length")
    pid,lock,checksum=struct.unpack_from("<IHH",data)
    if lock&4: raise ValueError("Pokemon checksum failed in game")
    body=data[8:136] if lock&2 else decrypt(data[8:136],checksum)
    if sum(struct.unpack("<64H",body))&0xffff!=checksum:
        raise ValueError("Pokemon checksum mismatch")
    order=list(itertools.permutations(range(4)))[((pid>>13)&31)%24]
    a=body[32*order.index(0):32*(order.index(0)+1)]
    b=body[32*order.index(1):32*(order.index(1)+1)]
    species,item,ot,exp=struct.unpack_from("<HHII",a)
    tail=data[136:] if lock&1 else decrypt(data[136:],pid)
    level=tail[4]
    hp,maxhp=struct.unpack_from("<HH",tail,6)
    if not 1<=species<=1200 or not 1<=level<=100 or not 0<=hp<=maxhp<=1000:
        raise ValueError("Implausible party record")
    return {"species":species,"held_item":item,"exp":exp&0x1fffff,"level":level,
            "hp":hp,"max_hp":maxhp,"evs":list(a[16:22]),"moves":list(struct.unpack_from("<4H",b))}


def read_party(emu):
    def read_u32(p):
        if not 0x02000000<=p<=0x023ffffc or p%4: raise ValueError("Pointer out of RAM")
        return emu.memory.read(p,p,4,False)
    def read_bytes(p,n):
        if not 0x02000000<=p<=0x023fffff or p+n>0x02400000: raise ValueError("Invalid RAM region")
        # py-desmume upper bound is exclusive.
        return emu.memory.read(p,p+n,1,False)
    save=read_u32(SAVE_SYMBOL)
    def block(i):
        addr=save+HEADER_BASE+i*16
        bid,size,off=struct.unpack("<III",read_bytes(addr,12))
        if bid!=i or not size or off+size>0x2f000:
            raise ValueError("Unexpected save block header")
        return read_bytes(save+DYNAMIC_BASE+off,size)
    profile=block(1)[4:36]
    money=struct.unpack_from("<I",profile,20)[0]
    badges=profile[26]
    party=block(2)
    max_count,count=struct.unpack_from("<II",party)
    if max_count!=6 or not 0<=count<=6 or len(party)<8+count*PARTY_RECORD_SIZE:
        raise ValueError("Unexpected party size")
    mons=[decode_mon(party[8+i*PARTY_RECORD_SIZE:8+(i+1)*PARTY_RECORD_SIZE]) for i in range(count)]
    return {"money":money,"johto_badges_mask":badges,"party":mons}
