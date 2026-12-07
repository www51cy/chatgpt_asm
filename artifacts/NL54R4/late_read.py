import sys,json,copy,types,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'dependency/nl71'))
from audit_relay import T71,state_sha,sha
from asm_core.experiments.nl15_full_state_panel_audit import restore_state,snapshot_state
S=json.loads((R/'dependency/results/P59_checkpoint.json').read_text());assert state_sha(S)=='a987906836771bc8e0c2588e501733d2b4a5b088d5200966ca5ac35f092601d3'
START,END=816049,859532; TARGET={60,61}; ARMS=['late_sham','late_raw1','late_reg1']
def run(label):
 p=restore_state(copy.deepcopy(S),T71);orig=p._instr_loop;fetch=p._fetch_code; rows=[];births=[];edits=[];fetches=[];reads=[];writes=[];flow=[];first={}; states=[]
 def snap(u):
  n=p.nodes.get(u);return [n.mem[90],n.pc,n.ptr,n.reg,n.live,n.halt,n.fault] if n else None
 def ff(self,n,pc):
  v=fetch(n,pc)
  if n.uid in TARGET and n.live and pc==10:fetches.append([self._next_tick,n.uid,list(n.mem[88:92]),list(v)])
  return v
 def isa(self,t,order):
  for u in order:
   n=self.nodes.get(u); pre=snap(u); tt=len(self.trace); fl=len(self.flow_events); e=len(self.events); w=len(self.copy_writes)
   if u==60 and t==859454 and label=='late_raw1':
    assert pre[0]==0 and pre[1]==2 and pre[2]==90; n.mem[90]=1;edits.append([t,u,0,1,'raw_pre_ISA'])
   orig(t,[u]); n=self.nodes.get(u)
   if u==60 and t==859454 and label in ('late_sham','late_reg1'):
    assert n.reg==0 and self.reg_source[u]['value']==0 and self.reg_source[u]['tick']==t
    v=int(label=='late_reg1');n.reg=v;self.reg_source[u]['value']=v;edits.append([t,u,0,v,'post_READ'])
   for v in self.events[e:]:
    if v[0]=='BIRTH':
     ch=v[3];births.append([t,v[2],ch,list(self.nodes[ch].mem)])
     if ch in TARGET and (label=='sham' or label=='both' or label=='edit'+str(ch)):
      assert self.nodes[ch].mem[90]==0; self.nodes[ch].mem[90]=0 if label=='sham' else 1;edits.append([t,ch,0,self.nodes[ch].mem[90]])
   if u in TARGET:
    for v in self.trace[tt:]:
     op,arg=v['op'],v['arg']; addr=arg if op==6 and arg<=7 else v['ptr']
     if op in (1,6) and addr==90 and n:reads.append([t,u,v['pc'],op,pre[0],n.reg])
     if v['pc']==10:rows.append([t,u,'trace',v,snap(u)])
    for v in self.flow_events[fl:]:
     if v['pc']==10:rows.append([t,u,'flow',v,snap(u)])
    writes.extend(self.copy_writes[w:])
 p._fetch_code=types.MethodType(ff,p);p._instr_loop=types.MethodType(isa,p)
 gates=[];selfwrites=[];prev={}
 for t in range(START,END+1):
  g=len(p.generic_writes);w=len(p.selfwrites_all);p.step(t)
  gates.extend(v for v in p.generic_writes[g:] if v['uid'] in TARGET and v['address']==90)
  selfwrites.extend(v for v in p.selfwrites_all[w:] if v['writer'] in TARGET and v['ptr']==90)
  for u in TARGET:
   x=snap(u)
   if x!=prev.get(u):states.append([t,u,x]);prev[u]=x
  p.trace.clear();p.copy_writes.clear();p.uid_before.clear();p.uid_after.clear()
 result=dict(label=label,births=births,edits=edits,fetches=fetches,reads=reads,actual_pc10=rows,writes=writes,gates=gates,selfwrites=selfwrites,states=states,final_snapshot=snapshot_state(p),events=p.events)
 (R/(label+'.json')).write_text(json.dumps(result,separators=(',',':')));print(label,[(x[0],x[1],x[2]) for x in births],len(fetches),len(reads),len(rows),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=5) as ex:list(ex.map(run,ARMS))
