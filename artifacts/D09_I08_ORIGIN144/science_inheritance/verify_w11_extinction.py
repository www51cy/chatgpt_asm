"""Frozen source guard argument and actual W11 terminal AGE witness, no new machine step."""
import base64,gzip,json
from pathlib import Path
from cloud_scan import packet,J,H,decode
P=Path(__file__).resolve().parent
m=json.loads((P/'W11_manifest.json').read_bytes());ms=H((P/'W11_manifest.json').read_bytes())
assert ms=='75a658eb35a314df9175b7e6c476654751ea4924b9f876efc8412f21358132d9'
u=json.loads((P/'unified_manifest.json').read_bytes())['candidate_files_sha256']
sources={}
for f in ('d04_word.js','d04_word_rom.js','d04_isa_rom.js','d04_composition.js','D04_ARCHITECTURE_CONTRACT.json'):
 x=(P/('w11_'+f)).read_bytes();assert H(x)==u[f];sources[f]=H(x)
assert H((P/'resident_machine.js').read_bytes())=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'
rom=(P/'w11_d04_word_rom.js').read_text();isa=(P/'w11_d04_isa_rom.js').read_text()
# Auditable fixed source witnesses, not automated JS theorem proving.
assert "store('input_scalar',u=>u.r(0));store('phase',1)" in rom
assert "f==='active_mask'?2n:1n" in rom
assert "emit('BR',u=>!u.r(18)?inputTail:undefined)" in rom
assert "test(u=>!u.r(16),()=>ageTail)" in rom and ">=40000n" in rom
assert 'emit("JZ",R(0),"tail");emit("LD",0,"m",F.status,2)' in rom
assert "emit('LD','v','j',G.active_mask[0],1);no('v','end')" in isa
assert "ld('v','a','status');eq('v','v',2);no('v','end')" in isa
assert "store('tick_cursor',u=>u.r(0));store('phase',0)" in rom
raw=(P/'W11_718081.jsonl.gz').read_bytes();f=next(f for f in m['files'] if f['sha']==H(raw));assert f['chunks']==[H(raw)] and f['size']==len(raw)
lines=gzip.decompress(raw).splitlines(keepends=True);assert len(lines)==272
prev=None;w=None
def snap(r):
 p=packet(r['state']);raw=base64.b64decode(r['state']['image']);bus=int.from_bytes(raw[64:543],'little')
 for j,x in enumerate(p):
  x['bornTick']=(bus>>(2665+387*j+323))&((1<<64)-1);x['nonhole']=sum(v!=3 for v in x.pop('cells'))
 return dict(unit=r['index'],tick=r['tick'],slots=p)
for n,line in enumerate(lines,718081):
 r=json.loads(line);assert r['index']==n and H(J(r['state']))==r['after'];packet(r['state'])
 if prev:assert r['prev']==prev[1] and r['before']==prev[0]['after']
 if n==718123:
  a,b=snap(prev[0]),snap(r);x,y=a['slots'],b['slots'];assert r['tick']==42242 and r['phase']==3 and r['slot']==1
  assert x[1]['epoch']==1 and x[1]['status'] in (2,3) and x[1]['bornTick']==2242 and r['tick']-x[1]['bornTick']==40000
  assert x[0]['epoch']==2 and x[0]['status']==1 and x[0]['nonhole']==0 and decode(x[0]['parent'])==(1,1) and decode(x[1]['child'])==(0,2)
  assert x[2]['status']==0 and all(z['status']==0 and z['nonhole']==0 for z in y)
  e=next(z for z in r['events'] if z['op']=='SLOTS');assert e['before']==[[z['epoch'],z['status']] for z in x] and e['after']==[[z['epoch'],z['status']] for z in y]
  w=dict(unit=n,tick=r['tick'],before=a,after=b,events=r['events'],priorRowSHA=prev[1],rowSHA=H(line),beforeStateSHA=r['before'],afterStateSHA=r['after'])
 if n>=718123:assert all(z['status']==0 for z in packet(r['state']))
 prev=(r,H(line))
assert w
out=dict(sourceHead='493d6e8015536c65fffbd2505391e71cd0be3d91',manifest=ms,segment=f,verifiedRows=272,extinction=w,sourceHashes=sources,engineSHA=H((P/'resident_machine.js').read_bytes()),endTick=45056,emptyTailUnitsExpected=765952-718123+1,proof='At a phase-0 legal boundary with all resident statuses zero, ADMIT changes input/phase only; SNAPSHOT derives zero active/occupied masks; INPUT skips inactive, AGE skips unoccupied, GATE skips inactive, ISA skips inactive/non-executable, FINISH only changes globals. The resident wrapper prepares only an active executable ISA actor and clears absent histories. Hence occupancy zero is invariant for these frozen natural transitions from a legal phase-0 empty boundary, under any admitted input, absent external founder injection or rule replacement. This is a source-guard induction, not automated full ROM refinement. The witnessed partial AGE boundary has no active occupied successors in its actual tail; full raw scan must independently confirm this.',boundary='Finite natural trajectory extinction, not universal impossibility of other initial conditions or other candidates.')
(P/'W11_EXTINCTION_VERIFIED.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS',w['tick'],w['unit'],w['before']['slots'][0]['nonhole'],'empty tail expected',out['emptyTailUnitsExpected'])
