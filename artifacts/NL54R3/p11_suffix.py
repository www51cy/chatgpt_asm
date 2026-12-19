"""Same natural tape, existing R2 three arms; independent post-tick projection replay."""
import sys,json,copy,types,csv
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'dependency/nl71'))
from audit_relay import T52,state_sha,sha
from asm_core.experiments.nl15_full_state_panel_audit import restore_state,snapshot_state
S=json.loads((R/'dependency/results/P11_checkpoint.json').read_text());assert state_sha(S)=='d70266e8d5f35390099caa0458d8bfbdd2084f8161b9b6984665893dab35057d'
START=591020;END=620112;MILESTONES={591065,591066,591067,591598,591749,591750,591811,608680,620112}
def run(label):
 p=restore_state(copy.deepcopy(S),T52);assert state_sha(snapshot_state(p))==state_sha(S)
 if label=='birth_edit':p.nodes[39].mem[1]=1
 if label=='reversal':
  native=p.instruction_order
  def order(self,t):
   ids=native(t)
   if t==591066:assert self.nodes[39].mem[71]==0;self.nodes[39].mem[71]=2
   return ids
  p.instruction_order=types.MethodType(order,p)
 births=[];milestones={};revivals=[];last_r=0
 with (R/(label+'_suffix.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['tick','snapshot_sha','uid39_content_sha','uid39_program_sha','uid39_exec','active_steps_39','faults','births'])
  for t in range(START,END+1):
   e=len(p.events);p.step(t);s=snapshot_state(p);n=p.nodes.get(39);ev=[]
   for a in p.events[e:]:
    if a[0]=='BIRTH':ev.append([a[1],a[2],a[3],sha(bytes(a[5])),list(p.nodes[a[3]].mem)])
   births.extend(ev)
   for a in p.revivals[last_r:]:
    if a['uid']==39:revivals.append(a)
   last_r=len(p.revivals)
   w.writerow([t,state_sha(s),sha(bytes(n.mem[:48])) if n else '',sha(bytes(n.mem[48:])) if n else '',json.dumps([n.pc,n.ptr,n.reg,n.child,n.live,n.halt,n.fault]) if n else '',p.active_steps[39],p.faults,len(births)])
   if t in MILESTONES:milestones[str(t)]=s
   p.trace.clear();p.copy_writes.clear();p.uid_before.clear();p.uid_after.clear()
 return dict(label=label,births=births,milestones=milestones,revivals=revivals,final_snapshot=snapshot_state(p),ticks=END-START+1)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=3) as ex:r=list(ex.map(run,['natural','reversal','birth_edit']))
 a,b,c=r
 assert a['births']==b['births'] and a['final_snapshot']==b['final_snapshot']
 assert [(x[0],x[1],x[2]) for x in a['births']]==[(608680,39,41),(620112,41,42)]
 assert [(x[0],x[1],x[2]) for x in c['births']]==[(605956,39,41)]
 def read(name):
  with (R/(name+'_suffix.csv')).open() as f:return list(csv.DictReader(f))
 x,y,z=map(read,['natural','reversal','birth_edit']);d=[int(u['tick']) for u,v in zip(x,y) if u['snapshot_sha']!=v['snapshot_sha']];d2=[int(u['tick']) for u,v in zip(x,z) if u['snapshot_sha']!=v['snapshot_sha']];assert d[-1]==591749
 t='591750';s=dict(paired_differing_ticks=len(d),last_difference=d[-1],birth_edit_differing_ticks=len(d2),birth_edit_last_difference=d2[-1],birth_edit_snapshot_fields_at_merge=[k for k in a['milestones'][t] if a['milestones'][t][k]!=c['milestones'][t][k]],natural_revivals=[v for v in a['revivals'] if v['tick']>=591750][:3],reversal_revivals=[v for v in b['revivals'] if v['tick']>=591750][:3],birth_chains={v['label']:[u[:4] for u in v['births']] for v in r},post_merge_observed_steps_differ=any(u['active_steps_39']!=v['active_steps_39'] for u,v in zip(x,y) if int(u['tick'])>=591750))
 (R/'p11_suffix_ledger.json').write_text(json.dumps(r,separators=(',',':')));(R/'p11_suffix_summary.json').write_text(json.dumps(s,indent=2));print(json.dumps(s,indent=2))
