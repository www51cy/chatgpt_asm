"""Independent ledger checks, not an additional simulation."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
def load(n):return json.loads((R/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for line in (R/'dependency/SOURCE_SUBSET.sha256').read_text().splitlines():
 h,n=line.split('  ',1);assert sha(R/'dependency'/n)==h,n
assert sha(R/'dependency/results/P59_checkpoint.json')=='d2145bacda4ab64a55c2b5e1a64cbbea6784488be5f047e5aa7674c1e3aec270'
n=load('natural.json');ref=next(x for x in load('r3_reference.json') if x['label']=='natural')
assert n['births']==[[*b[:3],b[4]] for b in ref['births']];assert n['final_snapshot']==ref['final_snapshot'];assert n['events']==ref['events']
for a in ('sham','late_sham'):
 x=load(a+'.json');assert all(x[k]==n[k] for k in n if k not in ('label','edits')),a
out=[]
for u,b,g,f in [(60,829810,832033,832834),(61,835728,838257,841411)]:
 z=[v for v in n['gates'] if v['uid']==u];assert z[0]['tick']==g and (z[0]['old'],z[0]['new'])==(0,1)
 digest=bytes.fromhex(z[0]['state_sha256']);assert (int.from_bytes(digest[:8],'big')%27,int.from_bytes(digest[8:16],'big')%92,int.from_bytes(digest[16:24],'big')%3)==(0,90,1)
 assert min(v[0] for v in n['fetches'] if v[1]==u)==f
 assert all(v[0]>=g for v in n['reads'] if v[1]==u)
 assert all(v['tick']>=g for v in n['writes'] if v['writer']==u)
 assert all(v['tick']>=g for v in n['selfwrites'] if v['writer']==u)
 out.append(dict(uid=u,birth=b,cover=g,first_pc10_fetch=f,birth_to_cover=g-b,cover_to_fetch=f-g))
for a,targets in [('edit60',{60}),('edit61',{61}),('both',{60,61})]:
 x=load(a+'.json');assert set(v[1] for v in x['edits'])==targets
 assert all(x[k]==n[k] for k in n if k not in ('label','edits','gates','states')),a
 # Gate records differ only for the first common overwrite of each edited cell.
 assert len(x['gates'])==len(n['gates'])
 for p,q in zip(n['gates'],x['gates']):
  if p==q:continue
  assert p['uid'] in targets and p['tick']==next(v['cover'] for v in out if v['uid']==p['uid'])
  assert p['new']==q['new']==1 and p['state_sha256']==q['state_sha256'] and p['old']==0 and q['old']==1
 # Compare sparse change logs by reconstructing piecewise-constant states at the union of recorded ticks.
 for u in (60,61):
  p={v[0]:v[2] for v in n['states'] if v[1]==u};q={v[0]:v[2] for v in x['states'] if v[1]==u};sp=sq=None
  for t in sorted(p.keys()|q.keys()):
   if t in p:sp=p[t]
   if t in q:sq=q[t]
   if sp==sq:continue
   o=next(v for v in out if v['uid']==u);assert u in targets and o['birth']<=t<o['cover'],(a,u,t)
   assert sp[0]==0 and sq[0]==1 and sp[1:]==sq[1:],(a,u,t,sp,sq)
assert n['reads']==[[859454,60,2,1,0,0]]
raw,reg=load('late_raw1.json'),load('late_reg1.json')
for a,v in [(n,0),(raw,1),(reg,1)]:
 w=[w for w in a['writes'] if w['source_tick']==859454];assert len(w)==1
 q=w[0];assert (q['tick'],q['writer'],q['recipient'],q['address'],q['source_op'],q['source_address'],q['source_value'],q['write_value'],q['actual_read'])==(859458,60,62,90,1,90,v,v,True)
assert raw['births']==n['births'][:2] and reg['births'][:2]==n['births'][:2]
assert raw['final_snapshot']['tick']==859533
assert reg['births'][2][:3]==n['births'][2][:3]
diffs=[[i,a,b] for i,(a,b) in enumerate(zip(n['births'][2][3],reg['births'][2][3])) if a!=b];assert diffs==[[1,2,0],[90,0,1]]
res=dict(primary_ticks=8*43484,source_files=99,material_windows=out,baseline_births=[v[:3] for v in n['births']],birth_edit_effect='none on recorded downstream operations, birth records or terminal projection',late_read=[859454,60,90,0],late_write=[859458,60,62,90],late_raw_births=len(raw['births']),late_register_births=len(reg['births']),late_register_birth_differences=diffs,scope='fixed input/window, recorded channels, NL15 terminal projection; birth ledgers before diagnostic edit; not full-state equivalence')
(R/'verification.json').write_text(json.dumps(res,indent=2));print('PASS',res['primary_ticks'],json.dumps(res))
