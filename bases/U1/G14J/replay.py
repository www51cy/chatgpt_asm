import json
from pathlib import Path
from joint import Joint
p=Joint('11');bm={}
for t in range(160000):
 ec=len(p.events);p.step(t)
 for e in p.events[ec:]:
  if e[0]=='BIRTH':bm[str(e[3])]=list(p.nodes[e[3]].mem)
d=dict(events=p.events,birthmem=bm,copy_writes=p.copy_writes,selfwrites=p.selfwrites_all,removed=p.removed,gate=p.generic_writes,exposures=p.exposures,late=p.late,interventions=p.interventions,loads=p.loads,final=[dict(uid=n.uid,live=n.live,mem=n.mem,pc=n.pc,ptr=n.ptr,reg=n.reg) for n in p.nodes.values()])
d=json.loads(json.dumps(d));r=json.loads(Path('ref11.json').read_text());assert d==r
print('PASS all',len(d),'historical exported fields; trace',len(p.trace),flush=True)
Path('trace.json').write_text(json.dumps([e for e in p.trace if e['uid']>=9],separators=(',',':')))
