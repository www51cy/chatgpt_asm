import json,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from execute import Test
class Joint(Test):
 def __init__(self,k):super().__init__('V' if k[0]=='0' else 'B');self.k=k;self.late=[];self.exposures=[]
 def _instr_loop(self,t,order):
  for uid in order:
   n=self.nodes.get(uid);child=self.nodes.get(n.child) if n else None;live=bool(child and child.live);b=len(self.copy_writes)
   super()._instr_loop(t,[uid])
   if t>=90133 and live:
    for w in self.copy_writes[b:]:
     if w['address']>=48 and w['old_value']!=w['write_value']:
      assert child.uid==w['recipient'] and child.mem[w['address']]==w['write_value'];self.exposures.append(w)
      if self.k[1]=='0':child.mem[w['address']]=w['old_value'];self.late.append(w)
def run(k):
 p=Joint(k);bm={}
 for t in range(160000):
  ec=len(p.events);p.step(t)
  for e in p.events[ec:]:
   if e[0]=='BIRTH':bm[str(e[3])]=list(p.nodes[e[3]].mem)
 d=dict(events=p.events,birthmem=bm,copy_writes=p.copy_writes,selfwrites=p.selfwrites_all,removed=p.removed,gate=p.generic_writes,exposures=p.exposures,late=p.late,interventions=p.interventions,loads=p.loads,final=[dict(uid=n.uid,live=n.live,mem=n.mem,pc=n.pc,ptr=n.ptr,reg=n.reg) for n in p.nodes.values()]);Path(k+'.json').write_text(json.dumps(d,separators=(',',':')));print(k,len(bm),len(p.copy_writes),len(p.selfwrites_all),len(p.exposures),len(p.late),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,['11','10','01','00']))
