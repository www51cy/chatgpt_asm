import sys,json,copy,types,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'dependency/nl71'))
from audit_relay import T52,state_sha,sha
from asm_core.experiments.nl15_full_state_panel_audit import restore_state,snapshot_state
S=json.loads((R/'dependency/results/P11_checkpoint.json').read_text());assert state_sha(S)=='d70266e8d5f35390099caa0458d8bfbdd2084f8161b9b6984665893dab35057d'
assert sha(T52.encode())=='3087ba71f3a4f9654cca4aff8b50a546aec363f7dc9a0c98145ca8b5a375053a'
def node(p):
 n=p.nodes[39];return {'content':list(n.mem[:48]),'program':list(n.mem[48:]),'pc':n.pc,'exec':[n.pc,n.ptr,n.reg,n.child,n.live,n.halt,n.fault]}
def run(edit):
 p=restore_state(copy.deepcopy(S),T52);rows=[];phase={};origlaw=p._update_states;origorder=p.instruction_order;origisa=p._instr_loop
 def law(self,t):
  origlaw(t);phase['law']=node(self)
 def order(self,t):
  ids=origorder(t);phase['gate_native']=node(self)
  if t==591066 and edit:assert self.nodes[39].mem[71]==0;self.nodes[39].mem[71]=2
  phase['gate']=node(self);return ids
 def isa(self,t,ids):
  origisa(t,ids);phase['isa']=node(self)
 p._update_states=types.MethodType(law,p);p.instruction_order=types.MethodType(order,p);p._instr_loop=types.MethodType(isa,p)
 for t in range(591020,591901):
  phase={};g=len(p.generic_writes);f=len(p.flow_events);e=len(p.events);w=len(p.selfwrites_all);p.step(t)
  snap=snapshot_state(p);rows.append(dict(tick=t,phases=phase,gate=p.generic_writes[g:],flow=p.flow_events[f:],events=p.events[e:],selfwrites=p.selfwrites_all[w:],trace=list(p.trace),snapshot=snap))
  p.trace.clear();p.copy_writes.clear();p.uid_before.clear();p.uid_after.clear()
 return rows
A,B=run(False),run(True);results={}
for key in ('content','program','pc','exec'):
 d=[(a['tick'],phase) for a,b in zip(A,B) for phase in ('law','gate_native','gate','isa') if a['phases'][phase][key]!=b['phases'][phase][key]]
 if not d:results[key]={"no_difference":True};continue
 last=d[-1]; phases=['law','gate_native','gate','isa']; idx=4*(last[0]-591020)+phases.index(last[1])+1;t=591020+idx//4;ph=phases[idx%4];a=A[t-591020];b=B[t-591020];results[key]={'first_difference':d[0],'last_difference':last,'first_equal_after_last':(t,ph),'natural':{k:a[k] for k in ('gate','flow','selfwrites','trace')},'edited':{k:b[k] for k in ('gate','flow','selfwrites','trace')}}
for key in A[0]['snapshot']:
 d=[a['tick'] for a,b in zip(A,B) if a['snapshot'][key]!=b['snapshot'][key]]
 if d:results['snapshot_'+key]=[d[0],d[-1],len(d)]
(R/'recovery_ledger.json').write_text(json.dumps({'natural':A,'reversal':B},separators=(',',':')));(R/'recovery_summary.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
