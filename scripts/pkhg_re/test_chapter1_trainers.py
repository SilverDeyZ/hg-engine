"""Read the actual compiled NARC trainer header/party records."""
import argparse,json,re,struct
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC
from generate_chapter1_trainers import ROOT, HERE, PLAN, generate

def values(file,prefix):
    return {a:int(b,0) for a,b in re.findall(r'^#define\s+'+prefix+r'([A-Z0-9_]+)\s+(0x[0-9a-fA-F]+|[0-9]+)\b',(ROOT/'include/constants'/file).read_text(),re.M)}

def test(path):
    generate(check=True)
    rom=NintendoDSRom.fromFile(path)
    def narc(name):return NARC(rom.files[rom.filenames.idOf(name)])
    headers=narc('a/0/5/5')
    parties=narc('a/0/5/6')
    species=values('species.h','SPECIES_')
    moves=values('moves.h','MOVE_')
    items=values('item.h','ITEM_')
    classes=values('trainerclass.h','TRAINERCLASS_')
    sprites={k:int(v) for k,v in re.findall(r'^\.equ (SPRITE_\w+),\s*(\d+)',(ROOT/'asm/include/sprites.inc').read_text(),re.M)}
    events=narc('a/0/3/2')
    for t in PLAN:
        h=headers.files[t['id']];p=parties.files[t['id']]
        if "trainer_class" in t:
            assert struct.unpack_from("<H",h,1)[0]==classes[t["trainer_class"]],t["id"]
        if "overworld" in t:
            spec=t["overworld"]; data=events.files[spec["event"]]
            n=struct.unpack_from("<I",data)[0]; at=4+20*n
            nob=struct.unpack_from("<I",data,at)[0]; at+=4
            objs=list(struct.iter_unpack("<HHHHHHhHHHhhHHl",data[at:at+nob*32]))
            obj,=[o for o in objs if o[0]==spec["object"]]
            assert (obj[1],obj[3],obj[5])==(sprites[spec["sprite"]],1,t["id"]+2999),t["id"]
        assert h[3]&0x7f==len(t['party']),t['id']
        expected_flags=(1 if any('moves' in m for m in t['party']) else 0)|(2 if any('item' in m for m in t['party']) else 0)
        assert h[0]==expected_flags,(t['id'],h[0],expected_flags)
        pos=0
        for m in t['party']:
            iv,ability,lvl,mon_id=struct.unpack_from('<BBHH',p,pos);pos+=6
            assert (iv,ability,lvl,mon_id)==(t['ivs'],0x20 if m.get('ability',1)==2 else 0,m['level'],species[m['species']]),(t['id'],m)
            if h[0]&2:
                item,=struct.unpack_from('<H',p,pos);pos+=2
                assert item==items[m.get('item','NONE')],(t['id'],m)
            if h[0]&1:
                actual=struct.unpack_from('<4H',p,pos);pos+=8
                ms=m['moves']+['NONE']*(4-len(m['moves']))
                assert actual==tuple(moves[x] for x in ms),(t['id'],m)
            seal,=struct.unpack_from('<H',p,pos);pos+=2
            assert seal==0
        assert pos==len(p),(t['id'],pos,len(p))
    # Pinned base map event archive indices: Sprout 1F/2F/3F, Violet Gym.
    # Source initial map headers were audited at arm9 table 0xf6be0; the
    # compiled event archive is read here so no separate base checkout is needed.
    event_indices = {110:107,155:150,156:151,135:131}
    expected = {110:{43},155:{51,52},156:{53,54,55},135:{29,50}}
    ev=narc('a/0/3/2')
    covered=set()
    for map_id, index in event_indices.items():
        e=ev.files[index]
        nbg=struct.unpack_from('<I',e)[0]
        pos=4+nbg*20
        nob=struct.unpack_from('<I',e,pos)[0]
        pos+=4
        obs=struct.iter_unpack('<HHHHHHhHHHhhHHl',e[pos:pos+nob*32])
        actual={o[5]-2999 for o in obs if o[3]==1 and 3000<=o[5]<4000}
        assert actual==expected[map_id], (map_id,actual,expected[map_id])
        covered |= actual
    # Li and Falkner are scripted bosses, not standard trainer objects.
    assert covered | {20,290} <= {t['id'] for t in PLAN}
    print('Sprout Tower and Violet Gym standard trainer object coverage PASS')
    print(f'{len(PLAN)} trainer variants; {sum(len(t["party"]) for t in PLAN)} Pokemon: compiled party data PASS')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('rom',nargs='?',default='test.nds');test(parser.parse_args().rom)
