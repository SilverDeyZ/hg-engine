"""Produce First Flight text archives from Alex's original ROM; verify unchanged entries."""
import argparse
import hashlib
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path

import ndspy.narc
import ndspy.rom

ROOT = Path(__file__).resolve().parents[2]
PLAN = Path(__file__).with_name("chapter1_dialogue.json")

def decode(path, out):
    subprocess.run([str(ROOT/"tools/msgenc"), "-d", "-c", str(ROOT/"charmap.txt"), str(out), str(path)],
                   check=True, stdout=subprocess.DEVNULL)
    data = out.read_bytes()
    assert data.endswith(b"\r\n"), path
    return [x.decode("utf-8") for x in data[:-2].split(b"\r\n")]

def encode(lines):
    return ("\n".join(s.replace("\n",r"\n").replace("\r",r"\r").replace("\f",r"\f") for s in lines)+"\n").encode()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--original", type=Path, default=ROOT/"rom.nds")
    p.add_argument("--compiled", type=Path)
    p.add_argument("--check", action="store_true")
    args=p.parse_args()
    original=ndspy.rom.NintendoDSRom.fromFile(str(args.original))
    archives=ndspy.narc.NARC(original.files[original.filenames.idOf("a/0/2/7")]).files
    compiled=None
    if args.compiled:
        r=ndspy.rom.NintendoDSRom.fromFile(str(args.compiled))
        compiled=ndspy.narc.NARC(r.files[r.filenames.idOf("a/0/2/7")]).files
    plan=json.loads(PLAN.read_text())
    keys=dict(s.split(",") for s in (ROOT/"data/text/keys.csv").read_text().splitlines() if "," in s)
    total=0
    with tempfile.TemporaryDirectory() as d:
        a=Path(d)/"a.bin"; b=Path(d)/"b.txt"; c=Path(d)/"c.bin"
        for archive, changes in plan.items():
            assert not (ROOT/f"data/text/{archive}.txt").exists(), "engine-managed text"
            blob=archives[int(archive)]
            a.write_bytes(blob)
            original_text=decode(a,b)
            assert len(original_text)==struct.unpack_from("<H",blob)[0]
            changed=original_text.copy()
            for idx, change in changes.items():
                i=int(idx)
                new=change["text"]
                if i >= len(original_text):
                    assert i==len(changed) and change.get("append") is True, (archive,i)
                    assert all(token=="{YESNO 0}" for token in re.findall(r"\{[^}]+\}",new)), (archive,i,"unexpected appended controls")
                    changed.append("")
                else:
                    old=original_text[i]
                    assert hashlib.sha256(old.encode()).hexdigest()==change["original_sha256"], (archive,i)
                    assert re.findall(r"\{[^}]+\}",old)==re.findall(r"\{[^}]+\}",new), (archive,i,"control tokens")
                    if change.get("remove_terminal_pause"):
                        # Explicitly authorized exception: a terminal text
                        # printer pause followed by script wait_button is a
                        # double input. Keep all other terminal controls.
                        assert (archive, i) in {("550", 0), ("550", 9), ("550", 11)}
                        assert old.endswith("\r") and not new.endswith(("\r","\f","\n")), (archive,i,"terminal pause removal")
                    else:
                        assert old.endswith("\r")==new.endswith("\r"), (archive,i,"terminal control")
                assert all(len(re.sub(r"\{[^}]+\}","PLAYER",line))<=38 for line in re.split("[\n\r\f]",new)), (archive,i,"line length")
                changed[i]=new
                total+=1
            expected=encode(changed)
            target=ROOT/f"data/text/custom/{archive}.txt"
            if args.check or args.compiled:
                assert target.read_bytes().replace(b"\r\n", b"\n")==expected, target
            else:
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(expected)
            subprocess.run(["python3",str(ROOT/"tools/source/dumptools/validate_text_archive.py"),str(ROOT/"charmap.txt"),str(target)],check=True,stdout=subprocess.DEVNULL)
            subprocess.run([str(ROOT/"tools/msgenc"),"-e","-c",str(ROOT/"charmap.txt"),"-k",keys[archive],str(target),str(c)],check=True,stdout=subprocess.DEVNULL)
            assert decode(c,b)==changed, (archive,"roundtrip")
            if compiled is not None:
                a.write_bytes(compiled[int(archive)])
                assert decode(a,b)==changed, (archive,"compiled")
            print(f"{archive}: {len(changes)} changes, {len(changed)} messages, all unchanged entries preserved")
    print(f"{total} authored messages across {len(plan)} archives")
if __name__=="__main__":
    main()
