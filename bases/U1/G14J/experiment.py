import json, hashlib, collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from run import tape,DriftProbe
from asm_core.experiments.nl13_content_contribution import select_controls
from asm_core._bootstrap.isa import decode_code
CASES=['A','R1','T3','P','C','G1','G1R','G2','G2R','L','LC']
PRODUCT=(35,36,37,38,39,41)
class Probe(DriftProbe):
 def __init__(self,k):
  super().__init__(tape(k if k in ('R1','T3') else 'A'));self.k=k;self.edits=[];self.target=[];self.veto=[]
 def _veto_gate(self,ordinal,tick,uid,pc,address,old,val,digest,would_commit):
  if uid==5 and ((self.k in ('G1','G1R') and tick==67525) or (self.k in ('G2','G2R') and tick==68045)):
   self.veto.append([tick,uid,address,old,val,would_commit]);return True
  return super()._veto_gate(ordinal,tick,uid,pc,address,old,val,digest,would_commit)
 def _instr_loop(self,t,order):
  for uid in order:
   n=self.nodes.get(uid)
   capture=n is not None and n.live and not n.halt and not n.fault and 0<=n.pc<11 and ((uid==5 and 67525<=t<=68116) or (uid==6 and t in (75092,76248)))
   if capture:
    code=list(n.mem[48+4*n.pc:52+4*n.pc]); row=[t,uid,n.pc,code,list(decode_code(self._fetch_code(n,n.pc))),n.ptr,n.reg,list(n.mem[:48])]
   super()._instr_loop(t,[uid])
   if capture:self.target.append(row+[n.pc,n.ptr,n.reg])
 def edit(self,t,uid,addresses,delta):
  n=self.nodes[uid]; old=[n.mem[a] for a in addresses]; new=[(v+delta)%3 for v in old]
  for a,v in zip(addresses,new):n.mem[a]=v
  self.edits.append([t,uid,list(addresses),old,new])
def main(k):
 p=Probe(k);bm={};h=160000 if k in ('A','R1','T3') else 100000
 for t in range(h):
  if (k,t) in [('G1R',67526),('G2R',68046)] and p.veto:
   _,u,a,old,new,_=p.veto[-1];n=p.nodes[u];assert n.mem[a]==old;n.mem[a]=new;p.edits.append([t,u,[a],[old],[new]])
  ec=len(p.events);p.step(t)
  for e in p.events[ec:]:
   if e[0]=='BIRTH':bm[str(e[3])]=list(p.nodes[e[3]].mem)
  if t==64287 and k in ('P','C'):
   assert p.nodes[5].mem[14]==p.nodes[5].mem[36]==2;p.edit(t,5,(14,36) if k=='P' else (6,7),1)
  if t==70462 and k in ('L','LC'):
   a=PRODUCT if k=='L' else select_controls(p.nodes[6].mem[:48],PRODUCT,set(PRODUCT));p.edit(t,6,a,1)
 out=dict(case=k,horizon=h,events=p.events,birthmem=bm,copy_writes=p.copy_writes,removed=p.removed,edits=p.edits,veto=p.veto,target=p.target,gate=[w for w in p.generic_writes if w['uid'] in (5,6) and 64287<=w['tick']<=76254],tape_sha=p.input_tape_sha256)
 Path(k+'.json').write_text(json.dumps(out,separators=(',',':')))
 print(k,len(bm),len(p.copy_writes),len(p.veto),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(main,CASES))
