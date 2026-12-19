import json,hashlib
from pathlib import Path
from reverse import Observe
from concurrent.futures import ProcessPoolExecutor
class Test(Observe):
 def __init__(self,k):super().__init__();self.arm=k;self.interventions=[];self.loads=[]
 def _veto_gate(self,ordinal,tick,uid,pc,address,old,val,digest,would_commit):
  if self.arm in ('V','R') and (tick,uid,address,old,val)==(76475,6,60,0,2):
   assert would_commit;self.interventions.append([tick,'veto',uid,address,old,val]);return True
  return super()._veto_gate(ordinal,tick,uid,pc,address,old,val,digest,would_commit)
 def _instr_loop(self,t,order):
  for uid in order:
   n=self.nodes.get(uid);hit=n and uid==6 and 76475<=t<78841 and n.live and not n.halt and not n.fault and n.pc==3 and list(n.mem[60:64])==[2,0,2,0]
   if hit:old=n.reg;v=n.mem[6]
   super()._instr_loop(t,[uid])
   if hit:
    self.loads.append([t,v,n.reg]);assert n.reg==v
    if self.arm=='L':
     self.interventions.append([t,'reg',uid,n.reg,old]);n.reg=old
 def run(self):
  bm={}
  for t in range(100000):
   if self.arm=='R' and t==76476:
    n=self.nodes[6];assert n.mem[60]==0;n.mem[60]=2;self.interventions.append([t,'restore',6,60,0,2])
   ec=len(self.events);self.step(t)
   for e in self.events[ec:]:
    if e[0]=='BIRTH':bm[str(e[3])]=list(self.nodes[e[3]].mem)
  return dict(events=self.events,birthmem=bm,copy_writes=self.copy_writes,removed=self.removed,target=self.target,gate=self.generic_writes,fetch=self.fetch,edits=[],tape_sha=self.input_tape_sha256,loads=self.loads,interventions=self.interventions,selfwrites=self.selfwrites_all,final=[dict(uid=n.uid,live=n.live,mem=n.mem,pc=n.pc,ptr=n.ptr,reg=n.reg) for n in self.nodes.values()])
def run(k):
 d=Test(k).run();Path(k+'.json').write_text(json.dumps(d,separators=(',',':')));print(k,len(d['birthmem']),len(d['copy_writes']),len(d['loads']),len(d['interventions']),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,['B','V','R','L']))
