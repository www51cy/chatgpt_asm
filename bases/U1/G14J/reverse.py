import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from experiment import Probe
from asm_core._bootstrap.isa import decode_code
class Observe(Probe):
 def __init__(self):super().__init__('A');self.fetch=[]
 def _instr_loop(self,t,order):
  for uid in order:
   n=self.nodes.get(uid)
   if 70462<t<100000 and n and n.live and not n.halt and not n.fault and 0<=n.pc<11 and uid>=6:
    self.fetch.append([t,uid,n.pc,list(n.mem[48+4*n.pc:52+4*n.pc]),list(decode_code(self._fetch_code(n,n.pc))),n.ptr,n.reg])
   super()._instr_loop(t,[uid])
def run(k):
 p=Observe();bm={};edits=[]
 for t in range(100000):
  ec=len(p.events);p.step(t)
  for e in p.events[ec:]:
   if e[0]=='BIRTH':bm[str(e[3])]=list(p.nodes[e[3]].mem)
  if t==70462 and k!='base':
   a=35 if k=='withdraw' else 0; n=p.nodes[6]; old=n.mem[a];n.mem[a]=(old+1)%3;edits.append([t,6,a,old,n.mem[a]])
 out=dict(events=p.events,birthmem=bm,copy_writes=p.copy_writes,removed=p.removed,target=p.target,gate=p.generic_writes,fetch=p.fetch,edits=edits,tape_sha=p.input_tape_sha256)
 Path(k+'.json').write_text(json.dumps(out,separators=(',',':'))); print(k,len(bm),len(p.copy_writes),edits,flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=3) as e:list(e.map(run,['base','withdraw','control']))
