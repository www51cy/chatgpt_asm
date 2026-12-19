import csv, json, sys, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from asm_core.experiments.nl71_product_relay_continuation import TAPE as T71
from asm_core.experiments.nl53_uid42_continuation import TAPE as T53
from asm_core.experiments.nl52_stage9_product_relay import TAPE as T52
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.experiments.nl15_full_state_panel_audit import snapshot_state,state_sha
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
def rows(n,kind):
 with next((ROOT/n/'asm_core/tests').glob(n+'*_'+kind+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(n,name,obj):
 (OUT/(n+'_'+name+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False))
def sha(x):return hashlib.sha256(x).hexdigest()
class Audit(DriftProbe):
 def __init__(self,tape,watch):
  super().__init__(tape);self.watch=watch;self.active={};self.reads=[];self.lastread={};self.lastwrite={};self.births=[];self.products=[];self.snapshots={}
 def before(self,ids=None):
  return {u:{a:self.nodes[u].mem[a] for a in aa} for u,aa in self.active.items() if u in self.nodes and (ids is None or u in ids)}
 def after(self,b,t,phase):
  for u,aa in b.items():
   node=self.nodes.get(u)
   if node is None:continue
   for a,v in aa.items():
    if node.mem[a]!=v:
     s=self.active[u][a];s['changes']+=1
     if s['first_change'] is None:s['first_change']=[t,phase,v,node.mem[a]]
 def _update_states(self,t):
  b=self.before();super()._update_states(t);self.after(b,t,'state_law')
 def _gate_node(self,node,t):
  b=self.before({node.uid});r=super()._gate_node(node,t);self.after(b,t,'gate');return r
 def _instr_loop(self,t,order):
  for u in order:
   node=self.nodes.get(u);b=self.before({u,node.child} if node else {u});ee=len(self.events);ww=len(self.copy_writes);tt=len(self.trace)
   mem=tuple(node.mem) if node and node.live and u in self.watch else None
   super()._instr_loop(t,[u]);self.after(b,t,'ISA')
   if len(self.trace)>tt:
    e=self.trace[-1];op,arg=e['op'],e['arg'];a=arg if op==6 and arg<8 else e['ptr'];node=self.nodes.get(u)
    if op in (1,6) and node is not None:
     r=dict(uid=u,tick=t,op=op,arg=arg,address=a,pre_reg=e['reg'],post_reg=node.reg,pre_memory=mem[a] if mem is not None and 0<=a<92 else None)
     if u in self.active and a in self.active[u]:
      r.update(self.active[u][a]);self.reads.append(dict(r))
     self.lastread[u]=r
   for w in self.copy_writes[ww:]:
    src=self.lastread.get(u);self.lastwrite[(w['recipient'],w['address'])]=(dict(w),dict(src) if src else None)
   for e in self.events[ee:]:
    if e[0]!='BIRTH':continue
    _,tick,parent,child,gen,program=e[:6];m=list(self.nodes[child].mem)
    self.births.append(dict(tick=tick,parent=parent,child=child,generation=gen,program_sha=sha(bytes(program)),memory=m))
    for a in range(92):
     rec=self.lastwrite.get((child,a))
     if rec is None:continue
     w,s=rec
     if s and w['writer']==parent and w['source_tick']==s['tick'] and w['source_op']==s['op'] and a!=s['address'] and w['old_value']!=w['write_value']:
      self.products.append(dict(tick=tick,parent=parent,child=child,address=a,source=s['address'],source_tick=s['tick'],source_op=s['op'],source_value=s['post_reg'],source_pre_reg=s['pre_reg'],write_tick=w['tick'],write_value=w['write_value'],birth_value=m[a],retained_value=int(m[a]==w['write_value']),source_matches=int(s['post_reg']==w['write_value']),old_value=w['old_value']))
    if child in self.watch:self.active[child]={a:dict(birth_value=m[a],birth_tick=tick,changes=0,first_change=None) for a in self.watch[child]}
def run(n):
 tape={'nl52':T52,'nl53':T53,'nl71':T71}[n];watch=defaultdict(set)
 if n=='nl71':watch[59].update(range(85,92));watch[58].add(0)
 else:
  for r in rows(n,'products'):
   if int(r['child']) in {38,39,41,42,43,44,45}:watch[int(r['child'])].add(int(r['address']))
 p=Audit(tape,watch);print(n,len(tape),sha(tape.encode()),flush=True)
 for t in range(len(tape)):
  p.step(t)
  if n=='nl71' and t in (814525,816048):p.snapshots[str(t)]=state_sha(snapshot_state(p))
  if t%100000==99999:print(n,t+1,len(p.births),flush=True)
  # These four collections are output-only in the audited MRO. Preserve all physical/lease fields and actual copy_checks.
  p.trace.clear();p.uid_before.clear();p.uid_after.clear();p.copy_writes.clear()
 actual=[(b['tick'],b['parent'],b['child'],b['program_sha']) for b in p.births]
 expected=[(int(r['tick']),int(r['parent']),int(r['child']),r['program_sha']) for r in rows(n,'seals') if r['run_id']=='natural_full_replay']
 summary=dict(name=n,tape_sha=sha(tape.encode()),ticks=len(tape),birth_count=len(actual),expected_count=len(expected),birth_program_match=actual==expected,end_nodes=len(p.nodes),end_live=sum(i.live for i in p.nodes.values()),snapshot_sha=p.snapshots)
 save(n,'births',p.births);save(n,'products',p.products);save(n,'reads',p.reads)
 lookup={(r['uid'],r['tick'],r['address']):r for r in p.reads};products={(r['child'],r['address']):r for r in p.products}
 if n!='nl71':
  links=[]
  for old in rows(n,'material_links'):
   target=int(old['uid']);a=int(old['source_address']);rt=int(old['source_tick']);prod=products.get((target,int(old['target_address'])));reader=prod['parent'] if prod else -1;r=lookup.get((reader,rt,a));prior=products.get((reader,a))
   link=dict(old);link.update(reader=reader,source_event_matches=bool(prod and prod['source_tick']==rt and prod['source']==a),actual_post_reg=r['post_reg'] if r else None,actual_pre_reg=r['pre_reg'] if r else None,source_birth_value=r.get('birth_value') if r else None,changed_since_birth=r.get('changes') if r else None,first_change=r.get('first_change') if r else None,prior_product_retained=prior['retained_value'] if prior else None,target_birth_value=prod['birth_value'] if prod else None,target_write_value=prod['write_value'] if prod else None,strict_value_continuity=bool(prod and prior and r and prod['source_tick']==rt and prod['source']==a and prior['retained_value'] and prod['retained_value'] and r['changes']==0 and r['post_reg']==r['birth_value']==prod['write_value']))
   links.append(link)
  save(n,'links',links);summary['links']=len(links);summary['strict_links']=sum(x['strict_value_continuity'] for x in links)
 else:
  rr=[r for r in p.reads if r['uid']==59 and 816048<r['tick']<=829810];strict=[r for r in rr if r['post_reg']==r['birth_value'] and r['changes']==0];summary.update(address_hits=len(rr),strict_reads=len(strict),strict_addresses=dict(Counter(r['address'] for r in strict)),later_program_products=[r for r in p.products if r['parent']>=59 and r['address']>=48 and r['retained_value'] and r['source_matches']],uid59_program_products=[r for r in p.products if r['child']==59 and r['address']>=48])
 save(n,'summary',summary);print('DONE',json.dumps(summary,ensure_ascii=False),flush=True)
if __name__=='__main__':run(sys.argv[1])
