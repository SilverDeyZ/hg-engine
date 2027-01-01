"""Exact R9->R10 allowlist and byte-level provenance for the frozen Tide/Violet revision."""
import argparse,hashlib
from ndspy.rom import NintendoDSRom
from ndspy.narc import NARC

R9_SHA="e11b3257bc0081d2e3e7985b26d111f3aeb45341156acda7de4091ce59677f17"
EXPECTED={
 "a/0/1/2":(965,{965:"fe2c81136757624329b9bb6e6a6dfb102fbd2f2d1dec4e9b91c27cbcd7e00d90",966:"df704a51a0cb9676c09bebb49916f7516272afa89991eb16ab7ef44b8391837f"}),
 "a/0/2/7":(854,{279:"0b82f6ea88a21fdca9a4e9ecc8975221479360135a4a649c994a46ef4879c830",854:"70d8f62615aac67c729d4a6897be2cd26cf64b33820d08238d5a1332cf607132"}),
 "a/0/3/2":(491,{64:"4965d1422bbd58c17af36f4399d045419ee612b7330eeb171095d7c35e0cc079",491:"ecf62962f93056057eec4b10762a31ac2611dee6a29779761264ae7055d3b8af"}),
 "a/0/4/1":(288,{288:"9fc25fddb43f5cd069a4860a32a6044c4817635e4a2b00bd86169d3f3184e798"}),
 "a/0/6/5":(676,{4:"2c4fc21f927b9a245a1918596e88b310fed5780f8a3e771d33beaf50197c2edb",22:"79c299c942186710f41214130758bc5a6a85332f77b3a9a4b1f11cb62604ea21",24:"d38ab8864d01eaa309ed098bf19814ec35daa52c16a8cf36cd02990444d1525c",676:"ebbd71c45f2cf7151702084b0591f544a58096b5babd18f616830b09e334dbf3"})
}
HEADER538_OFFSET=0xf6be0+24*538
HEADER538=bytes.fromhex("ff540f002001c503c603560331043104eb01ebb40003b8ee")
def sha(x):return hashlib.sha256(x).hexdigest()
def verify(baseline,compiled):
 with open(baseline,"rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==R9_SHA
 a,b=[NintendoDSRom.fromFile(str(x)) for x in (baseline,compiled)]
 assert a.arm7==b.arm7 and a.arm9OverlayTable==b.arm9OverlayTable and a.arm7OverlayTable==b.arm7OverlayTable
 assert str(a.filenames)==str(b.filenames) and a.iconBanner==b.iconBanner
 assert len(a.files)==len(b.files)==538
 aa,bb=[r.loadArm9().sections for r in (a,b)]
 assert len(aa)==len(bb)
 for i,(x,y) in enumerate(zip(aa,bb)):
  assert (x.ramAddress,x.bssSize,len(x.data))==(y.ramAddress,y.bssSize,len(y.data))
  expect=bytes(x.data)
  if i==0:expect=expect[:HEADER538_OFFSET]+HEADER538+expect[HEADER538_OFFSET+24:]
  assert bytes(y.data)==expect,("ARM9",i)
 changed={i for i,(x,y) in enumerate(zip(a.files,b.files)) if x!=y}
 want={a.filenames.idOf(n) for n in EXPECTED}
 # Known GCC schedule variation, independent MOV r1,r4 and LDR r2,[r4,r3].
 if 142 in changed:
  u,v=[bytes(r.loadArm9Overlays([142])[142].data) for r in (a,b)]
  assert u[12224:12228]==bytes.fromhex("e2582100")
  assert v==u[:12224]+bytes.fromhex("2100e258")+u[12228:]
  want.add(142)
 assert changed==want,changed^want
 for n,(count,expected) in EXPECTED.items():
  au,av=[NARC(r.getFileByName(n)) for r in (a,b)]
  u,v=au.files,av.files
  added={i for i in expected if i>=count}
  assert added==set(range(count,count+len(added)))
  assert len(u)==count and len(v)==count+len(added),(n,len(u),len(v))
  assert {i for i,(x,y) in enumerate(zip(u,v)) if x!=y}==set(expected)-added,n
  assert count in expected and all(sha(v[i])==h for i,h in expected.items()),n
 print("PASS R10 complete ROM allowlist: header538, 5 archives exact members/additions, 538 files; ARM7/overlay tables/other bytes intact; only known overlay142 instruction scheduling optional.")
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",required=True);p.add_argument("--compiled",required=True);a=p.parse_args()
 verify(a.baseline,a.compiled)
