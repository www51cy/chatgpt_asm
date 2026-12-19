"""Verify the inherited rule-carry admission gap, without machine steps."""
import collections,gzip,json
from run108 import P,enc,read_checkpoint
D=P/'run108';out={}
for a in ('106-105-105','106-105-106'):
 d=D/a;ev=json.load(gzip.open(d/'events.json.gz'));rows=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));caps=[x for x in ev['address_events'] if x['kind']=='capture' and x['pair']==[1,2]];counts=collections.Counter()
 for t,ns in rows.items():
  for n in ns:
   if n[0]==2:assert n[3][45:48]==[None]*3
 for x in caps:
  t=x['tick'];r=45+(x['token'][1]-48)%3;ns={n[0]:n for n in rows[t]};assert ns[2][3][r] is None and ns[1][3][r] in (0,1,2);counts[r]+=1
 assert len(caps)==52 and not [x for x in ev['rule_carries'] if x[1]==[1,2]]
 out[a]=dict(captures=len(caps),blank_target_counts=dict(counts),all_three_blank_at_each_observed_child_row=True)
print(enc(out))
