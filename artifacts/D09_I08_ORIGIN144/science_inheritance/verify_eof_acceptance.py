"""Cross-check read-only EOF observation against actual receipt chain and terminal segment.
No target machine code or dynamics. Source manifest/objects already bound by verify_eof_tail.py."""
import argparse,base64,gzip,hashlib,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
p=argparse.ArgumentParser()
p.add_argument('--archive',type=Path,required=True)
p.add_argument('--terminal-segment',type=Path,required=True)
p.add_argument('--observer-zip',type=Path)
a=p.parse_args()
read=lambda name:json.loads((a.archive/name).read_bytes())
e=read('EOF_TAIL_VERIFIED.json');w=read('W12_W17_RECEIPTS_VERIFIED.json');s=read('W11_VERIFIED.json');art=read('EOF_ARTIFACT_IDENTITY.json')
if a.observer_zip:assert H(a.observer_zip.read_bytes())==art['digest'][7:]
assert H((a.archive/'EOF_TAIL_VERIFIED.json').read_bytes())==(a.archive/'EOF_SHA256SUMS').read_text().split()[0]
assert e['windowBoundaries'][0]['unit']==s['units'] and e['windowBoundaries'][0]['rawSHA']==s['rawSHA']
for x,y in zip(w['windows'],e['windowBoundaries'][1:],strict=True):
 assert x['receipt']['last']==y['unit'] and x['receipt']['rawSHA']==y['rawSHA'] and x['globals']==y['globals']
r=gzip.decompress(a.terminal_segment.read_bytes()).splitlines(keepends=True);assert len(r)==137
prev=None
for line in r:
 q=json.loads(line);st=q['state'];assert H(J(st))==q['after'] and H(base64.b64decode(st['image']))==st['digest']
 if prev:assert q['prev']==prev[0] and q['before']==prev[1]
 prev=(H(line),q['after'])
assert q['state']['digest']==e['finalImage'] and H(r[-1])==e['finalRowHash']
n=e['verifiedTailRows']+s['emptyTailUnits'];assert n==e['units']-s['emptyStart']+1==446175
assert e['counts']=={'SLOTS':398345} and e['endpointSlots']==[[2,0],[1,0],[1,0]]
f=read('EOF_FINAL_ACCEPTANCE.json')
assert f['finalRawSHA']==e['rawSHA'] and f['totalUnits']==e['units']==1164297 and f['totalRawSegments']==e['segments']==4281 and f['directEOFSegmentRows']==len(r) and f['directEOFSegmentSHA256']==H(a.terminal_segment.read_bytes())
assert f['observedArtifactId']==art['id'] and f['observedArtifactSHA256']==art['digest'][7:] and f['observerRun']==art['workflow_run']['id']
assert f['continuousEmptyUnitRecords']==n and f['extinctionUnit']==s['emptyStart'] and f['afterExtinctionTicks']==68488-42242
for k in ('completeBirths','firstfills','postbirthFetches','postbirthWrites'):assert f[k]==s[k]
print('PASS: 6 exact receipt raw hashes, 137 direct final-chain rows, 446175 continuous empty records')
