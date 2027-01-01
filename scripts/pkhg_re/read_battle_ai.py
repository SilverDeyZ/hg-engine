"""Read actual trainer ID and AI header flags from a completed battle snapshot.

No emulated RAM writes, no controller advancement; cross-ROM state rejected.
BattleSystem layout: trainer IDs 0xa0, four Trainer headers at 0xac, 0x34 stride,
AI flags at +0x0c. A screenshot of an active trainer battle should accompany
this evidence. AI think bits are transient; this verifies runtime header flags.
"""
import argparse,json
from pathlib import Path
from playtest_step import DeSmuME,digest

def test(rom,state,symbol,trainer,mask):
    manifest=json.loads((state.parent/'manifest.json').read_text())
    assert manifest['rom_sha256']==digest(rom)
    assert manifest['state_sha256']==digest(state)
    assert manifest['kind']=='controller-only' and manifest['status']=='complete'
    e=DeSmuME()
    try:
        e.open(str(rom.resolve())); e.volume_set(0)
        e.savestate.load_file(str(state.resolve()))
        def rd(p,w=4):
            assert 0x02000000<=p<=0x02400000-w and p%w==0
            return e.memory.read(p,p,w,False)
        bs=rd(symbol)
        battle_type=rd(bs+0x2c)
        assert battle_type&1,'not a trainer battle'
        ids=[rd(bs+0xa0+2*i,2) for i in range(4)]
        masks=[rd(bs+0xac+0x34*i+0xc) for i in range(4)]
        assert trainer in ids
        assert masks[ids.index(trainer)]==mask,(ids,masks)
        return {'rom_sha256':manifest['rom_sha256'],'snapshot_sha256':manifest['state_sha256'],
                'battle_type':battle_type,'trainer_ids':ids,'ai_header_masks':masks,
                'expected_trainer':trainer,'expected_mask':mask}
    finally:
        e.destroy()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('rom',type=Path)
    p.add_argument('state',type=Path)
    p.add_argument('--battle-symbol',type=lambda s:int(s,0),required=True)
    p.add_argument('--trainer',type=int,required=True)
    p.add_argument('--mask',type=lambda s:int(s,0),required=True)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    data=test(a.rom,a.state,a.battle_symbol,a.trainer,a.mask)
    if a.output:a.output.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data))
