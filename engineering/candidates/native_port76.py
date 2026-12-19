"""Fixed native UID1 first reproduction window; offline proposals only."""
import gzip,json,hashlib,sys
from collections import Counter
from pathlib import Path
from asm_core.state import flat,unpack,candidate_step,reference_step
from paired_port import paired_step
p=Path('artifacts/U1_FUTURE_STATE_CLOSURE'); spec=json.loads((p/'u1_evo/natural75.json').read_text()); b=p/'result_relay/runs68/base_u1'
H=lambda x:hashlib.sha256(x).hexdigest()
for name,key in [('events.json.gz','events_hash'),('states.jsonl.gz','states_hash')]:assert H(gzip.open(b/('base_u1_'+name)).read())==spec['baseline'][key]
m=Path('bases/U1/G14J_mirror.sha256');assert H(m.read_bytes())==spec['frozen_manifest_sha256']
for l in m.read_text().splitlines():
 h,f=l.split();assert H((m.parent/'G14J'/f).read_bytes())==h
T=Path(spec['input']['path']).read_text();assert H(T.encode())==spec['input']['sha256']
E=json.load(gzip.open(b/'base_u1_events.json.gz')); births=[x for x in E['events'] if x[0]=='BIRTH'];lo=next(x[1] for x in births if x[3]==1);hi=next(x[1] for x in births if x[2]==1)
G={x['tick']:x for x in E['generic_writes']+E['blocks'] if x['uid']==1 and lo<x['tick']<=hi}; R={x['tick']:x for x in E['trace'] if x['uid']==1 and x['op']==1 and lo<x['tick']<=hi}
def proposal(x):
 d=hashlib.sha256(bytes(x)).digest();return None if int.from_bytes(d[:8],'big')%27 else (int.from_bytes(d[8:16],'big')%92,int.from_bytes(d[16:24],'big')%3)
c=Counter();examples={};rows=[];prev=None
for line in gzip.open(b/'base_u1_states.jsonl.gz','rt'):
 t,ns=json.loads(line)
 if t>hi:break
 if lo<t<=hi:
  z=unpack(prev[3][:48]);n=flat(candidate_step(z,T[t]));assert n==flat(reference_step(z,T[t]));o=flat(paired_step(z,T[t]));g,h=proposal(n),proposal(o);rec=G.get(t);assert g==(None if rec is None else (rec['address'],rec['new']))
  c['ticks']+=1;c['native_gate']+=g is not None;c['candidate_gate']+=h is not None
  active=[i for i,(a,b) in enumerate(zip(z.base.T,z.rule)) if (a,b)==(1,2)];c['active_ticks']+=bool(active);c['active_ports']+=len(active)
  dif=[i for i in range(48) if n[i]!=o[i]];c['changed_ticks']+=bool(dif);c['both_nonzero_ports']+=sum(n[14*i+5]!=o[14*i+5] and n[14*i+6]!=o[14*i+6] for i in active)
  c['gate_changed']+=g!=h;c['gate_lost']+=g is not None and h is None;c['gate_added']+=g is None and h is not None;c['gate_retargeted']+=g is not None and h is not None and g!=h
  c['native_blocks']+=rec in E['blocks'] if rec else False
  c['selector_residual_ports']+=sum(n[14*i+6]!=o[14*i+6] for i in active)
  read=R.get(t);c['recorded_reads']+=bool(read)
  if read and read['ptr'] in dif:
   c['read_address_overlap']+=1
   if g is None and h is None:
    c['read_overlap_both_gate_off']+=1
    examples.setdefault('read_overlap',dict(tick=t,ptr=read['ptr'],native=n[read['ptr']],candidate=o[read['ptr']]))
  if g!=h:examples.setdefault('gate_difference',dict(tick=t,native=g,candidate=h,changed=dif))
  rows.append([t,active,dif,g,h,read['ptr'] if read else None])
 prev=next((n for n in ns if n[0]==1),None)
assert c['ticks']==hi-lo
print(json.dumps(dict(window=[lo+1,hi],counts=c,examples=examples,rows_sha256=H(json.dumps(rows,separators=(',',':')).encode())),sort_keys=True))
