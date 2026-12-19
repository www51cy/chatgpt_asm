import json
from pathlib import Path
from joint import Joint
from concurrent.futures import ProcessPoolExecutor
from asm_core._bootstrap.isa import decode_code
ref=json.loads(Path('ref11.json').read_text())
def run(k):
 p=Joint('11');bm={};edit=None
 for t in range(160000):
  ec=len(p.events);p.step(t)
  for e in p.events[ec:]:
   if e[0]=='BIRTH':bm[str(e[3])]=list(p.nodes[e[3]].mem)
  if t==120351:
   assert list(p.nodes[10].mem)==ref['birthmem']['10'];assert all(bm[u]==ref['birthmem'][u] for u in bm);assert json.loads(json.dumps(p.events))==[e for e in ref['events'] if e[1]<=t]
   a=81 if k=='W' else 83;n=p.nodes[10];before=list(n.mem[80:84]);assert before==[0,2,2,2];assert n.mem[a]==2;n.mem[a]=0;edit=[t,10,a,2,0,before,list(n.mem[80:84])]
 d=dict(events=p.events,birthmem=bm,copy_writes=p.copy_writes,selfwrites=p.selfwrites_all,removed=p.removed,gate=p.generic_writes,exposures=p.exposures,late=p.late,interventions=p.interventions,loads=p.loads,final=[dict(uid=n.uid,live=n.live,mem=n.mem,pc=n.pc,ptr=n.ptr,reg=n.reg) for n in p.nodes.values()],edit=edit)
 d=json.loads(json.dumps(d));
 for f in ('events','copy_writes','selfwrites','removed','gate','exposures'):
  ix=(lambda e:e[1]) if f=='events' else (lambda e:e[0]) if f=='removed' else (lambda e:e['tick']);assert [e for e in d[f] if ix(e)<=120351]==[e for e in ref[f] if ix(e)<=120351],f
 Path(k+'.json').write_text(json.dumps(d,separators=(',',':')));print(k,'births',len(bm),'after',[(e[1],e[2],e[3]) for e in d['events'] if e[0]=='BIRTH' and e[1]>120351],'writes',len(d['copy_writes']),'edit',edit,flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=2) as e:list(e.map(run,['W','C']))
