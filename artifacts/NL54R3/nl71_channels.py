import sys,json,copy,types
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'dependency/nl71'))
from audit_relay import T71,state_sha,sha
from asm_core.experiments.nl15_full_state_panel_audit import restore_state,snapshot_state
S=json.loads((R/'dependency/results/P59_checkpoint.json').read_text());assert state_sha(S)=='a987906836771bc8e0c2588e501733d2b4a5b088d5200966ca5ac35f092601d3'
START=816049;END=859532;UID=59
ARMS=[('natural',None,None),('whole_cell_1',1,None),('data_sham',None,('data',0)),('data_1',None,('data',1)),('fetch_sham',None,('fetch',0)),('fetch_1',None,('fetch',1))]
def run(arm):
 label,cell,policy=arm;p=restore_state(copy.deepcopy(S),T71);assert state_sha(snapshot_state(p))==state_sha(S)
 if cell is not None:assert p.nodes[UID].mem[90]==0;p.nodes[UID].mem[90]=cell
 origfetch=p._fetch_code;origisa=p._instr_loop;reads=[];fetches=[];births=[];gates=[]
 def fetch(self,n,pc):
  word=tuple(origfetch(n,pc));new=word
  if n.uid==UID and pc==10:
   if policy and policy[0]=='fetch' and n.mem[90]==0 and word[2]==0:new=word[:2]+(policy[1],)+word[3:]
   fetches.append([self._next_tick,list(n.mem[88:92]),list(word),list(new)])
  return new
 def isa(self,t,order):
  for u in order:
   k=len(self.trace);origisa(t,[u]);n=self.nodes.get(u)
   if u==UID and n is not None and len(self.trace)>k:
    e=self.trace[-1];op,arg=e['op'],e['arg'];addr=arg if op==6 and arg<=7 else e['ptr']
    if op in (1,6) and addr==90:
     old=n.reg;new=old
     if policy and policy[0]=='data' and old==0 and n.mem[90]==0:
      new=policy[1];rec=self.reg_source[u];assert rec['tick']==t and rec['op']==op and rec['value']==old
      n.reg=new;rec['value']=new
     reads.append([t,e['pc'],op,n.mem[90],old,new])
 p._fetch_code=types.MethodType(fetch,p);p._instr_loop=types.MethodType(isa,p)
 for t in range(START,END+1):
  e=len(p.events);g=len(p.generic_writes);p.step(t)
  for x in p.events[e:]:
   if x[0]=='BIRTH':births.append([x[1],x[2],x[3],sha(bytes(x[5])),list(p.nodes[x[3]].mem)])
  gates.extend(x for x in p.generic_writes[g:] if x['uid']==UID and x['address']==90)
  p.trace.clear();p.copy_writes.clear();p.uid_before.clear();p.uid_after.clear()
 r=dict(label=label,births=births,reads=reads,fetches=fetches,gates=gates,final_snapshot=snapshot_state(p),events=p.events,ticks=END-START+1)
 print(label,[(b[0],b[1],b[2]) for b in births],len(reads),len(fetches),flush=True);return r
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=3) as ex:r=list(ex.map(run,ARMS))
 a={x['label']:x for x in r};n=a['natural'];assert [(b[0],b[1],b[2]) for b in n['births']]==[(829810,59,60),(835728,59,61),(859532,60,62)]
 for k in ('data_sham','fetch_sham'):
  for f in ('births','reads','fetches','gates','final_snapshot','events'):assert a[k][f]==n[f],(k,f)
 (R/'nl71_ledger.json').write_text(json.dumps(r,separators=(',',':')))
 s=[]
 for x in r:
  s.append(dict(label=x['label'],births=[b[:4] for b in x['births']],reads=len(x['reads']),read_changed=sum(y[4]!=y[5] for y in x['reads']),fetch_calls=len(x['fetches']),fetch_ticks=len(set(y[0] for y in x['fetches'])),fetch_changed_calls=sum(y[2]!=y[3] for y in x['fetches']),first_read_change=next((y for y in x['reads'] if y[4]!=y[5]),None),first_fetch_change=next((y for y in x['fetches'] if y[2]!=y[3]),None),gates=x['gates'],snapshot_sha=state_sha(x['final_snapshot'])))
 (R/'nl71_summary.json').write_text(json.dumps(s,indent=2));print('PASS natural chain, both shams; tape sha',sha(T71.encode()))
