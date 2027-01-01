"""Compare the tested First Flight ROM and the Chow-only release revision."""
import argparse
import hashlib
import json
import zlib
from pathlib import Path
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC

def verify(oldp, newp):
    old, new = (NintendoDSRom.fromFile(str(p)) for p in (oldp,newp))
    assert len(old.files) == len(new.files)
    assert str(old.filenames) == str(new.filenames)
    metadata = [k for k in old.__dict__ if k not in ('files','filenames') and getattr(old,k) != getattr(new,k)]
    changes = []
    for i,(a,b) in enumerate(zip(old.files,new.files)):
        if a == b:
            continue
        name = old.filenames.filenameOf(i)
        oldn,newn = map(NARC,(a,b))
        assert len(oldn.files) == len(newn.files)
        members = [j for j,(x,y) in enumerate(zip(oldn.files,newn.files)) if x != y]
        changes.append({'file_id':i,'name':name,'members':members,
                        'old_sha256':hashlib.sha256(a).hexdigest(),
                        'new_sha256':hashlib.sha256(b).hexdigest()})
    assert not metadata, metadata
    assert len(changes) == 1 and changes[0]['name'] == 'a/0/5/6' and changes[0]['members'] == [43], changes
    data = newp.read_bytes()
    return {'old_rom_sha256':hashlib.sha256(oldp.read_bytes()).hexdigest(),
            'new_rom_sha256':hashlib.sha256(data).hexdigest(),
            'new_rom_crc32':f'{zlib.crc32(data)&0xffffffff:08X}',
            'all_files_compared':len(old.files),'metadata_differences':metadata,
            'filenames_equal':True,'changes':changes}

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('old',type=Path)
    p.add_argument('new',type=Path)
    p.add_argument('--output',type=Path)
    a = p.parse_args()
    result = verify(a.old,a.new)
    text = json.dumps(result,indent=2)+'\n'
    if a.output:
        a.output.write_text(text)
    print(text)
