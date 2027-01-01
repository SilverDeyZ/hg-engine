"""Update only explicitly designed Chapter 1 trainers, preserving unauthored text and other data."""
import argparse,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
PLAN=json.loads((HERE/'chapter1_trainers.json').read_text())['trainers']

def constants(filename,prefix):
    return set(re.findall(r'^#define\s+'+prefix+r'([A-Z0-9_]+)\s+', (ROOT/'include/constants'/filename).read_text(),re.M))

def generate(check=False):
    species=constants('species.h','SPECIES_')
    moves=constants('moves.h','MOVE_')
    items=constants('item.h','ITEM_')
    classes=constants('trainerclass.h','TRAINERCLASS_')
    path=ROOT/'data/Trainers.c'
    s=path.read_text()
    assert len({t['id'] for t in PLAN})==len(PLAN)
    for t in PLAN:
        pat=rf'^    \[{t["id"]}\] = \{{(.*?)(?=^    \[\d+\] = \{{|\Z)'
        m=re.search(pat,s,re.M|re.S)
        assert m,t
        allowed_names = {t["name"],t.get("previous_name",t["name"])}
        current_name = re.search(r'\.name = "([^"]+)"',m.group(0))
        assert current_name and current_name[1] in allowed_names,t
        b=m.group(0)
        b,n=re.subn(r'\.name = "[^"]+"',lambda _:f'.name = "{t["name"]}"',b,count=1)
        assert n==1,t["id"]
        assert 1<=len(t['party'])<=6
        explicit=any('moves' in mon for mon in t['party'])
        held=any('item' in mon for mon in t['party'])
        if explicit: assert all('moves' in mon for mon in t['party'])
        types=[]
        if explicit:types.append('TRAINER_DATA_TYPE_MOVES')
        if held:types.append('TRAINER_DATA_TYPE_ITEMS')
        dtype=' | '.join(types) or 'TRAINER_DATA_TYPE_NOTHING'
        b=re.sub(r'(\.trainerType = ).*?,',lambda m:m.group(1)+dtype+',',b,count=1)
        if 'trainer_class' in t:
            cls=t['trainer_class']
            assert cls in classes,cls
            b,n=re.subn(r'(\.trainerClass = ).*?,',lambda m:m.group(1)+'TRAINERCLASS_'+cls+',',b,count=1)
            assert n==1,t['id']
        if 'text' in t:
            # These are authored in-game strings; encode literal HGSS
            # control sequences exactly as used in the C trainer tables.
            for kind,text in t['text'].items():
                assert kind in ('INTRO','LOSE','AFTER'),kind
                assert all(len(line)<=38 for line in re.split(r'\\[nrf]',text))
                pattern=rf'(\.type = TRMSG_{kind},\n\s*\.text = )"(?:[^"\\]|\\.)*",'
                b,n=re.subn(pattern,lambda m:m.group(1)+json.dumps(text,ensure_ascii=False)+',',b)
                assert n==1,(t['id'],kind)
        if t.get('expert_ai'):
            b=re.sub(r'(\.aiFlags = ).*?,',r'\1F_TRAINER_EXPERT_AI,',b,count=1)
        body='        .party = {\n'
        for mon in t['party']:
            assert mon['species'] in species and 1<=mon['level']<=(54 if t['id'] in (279,280,510) else 18 if t['id'] in (49,27,60,18,57,26,56,383) else 17 if t['id'] in (147,151,154) else 15),mon
            assert mon.get('ability',1) in (1,2)
            body+='            {\n                .ivs = '+str(t['ivs'])+',\n'
            body+='                .abilitySlot = TRAINER_POKEMON_ABILITY_'+str(mon.get('ability',1))+',\n'
            body+='                .level = '+str(mon['level'])+',\n                .species = SPECIES_'+mon['species']+',\n'
            if held:
                item=mon.get('item','NONE')
                assert item in items,item
                body+='                .item = ITEM_'+item+',\n'
            if explicit:
                ms=mon['moves']
                assert 1<=len(ms)<=4 and set(ms)<=moves,ms
                body+='                .moves = { '+', '.join('MOVE_'+a for a in ms+['NONE']*(4-len(ms)))+' },\n'
            body+='                .ballSeal = 0,\n            },\n'
        body+='        },'
        b,n=re.subn(r'        \.party = \{.*?^        \},',lambda _:body,b,count=1,flags=re.M|re.S)
        assert n==1,t
        s=s[:m.start()]+b+s[m.end():]
    if check:
        assert s==path.read_text(),"Stale chapter 1 trainer data"
    else:path.write_text(s)
    print(f'{len(PLAN)} trainer variants, {sum(len(t["party"]) for t in PLAN)} Pokemon; Falkner six, max Lv15; Route32 Lv13–18; Route46 Lv14–17; Nora rematches Lv34/40/54')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');generate(p.parse_args().check)
