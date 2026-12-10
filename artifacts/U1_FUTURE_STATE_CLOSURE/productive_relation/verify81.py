"""Verify the one natural candidate and engineering witness; no machine steps."""
import gzip,json,hashlib,collections,itertools
from pathlib import Path
p=Path(__file__).resolve().parent; root=p.parents[2]; old=p.parent/'organization_expression'; a=p/'candidate'; b=old/'candidate'
H=lambda x:hashlib.sha256(x).hexdigest()
for d in (a,b):
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h
 r=json.loads((d/'result.json').read_text());assert r['done']==r['issued']==68488 and r['status']=='BUDGET_COMPLETE'
 for name,key in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/name).read())==r[key]
 with (d/'attempts.jsonl').open() as f:
  for t in range(68488):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1)
   assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
  assert json.loads(next(f))==dict(event='arm_end',status='BUDGET_COMPLETE',issued=68488,done=68488);assert not f.read()
A=json.load(gzip.open(a/'events.json.gz'));B=json.load(gzip.open(b/'events.json.gz'));assert not A['lease_address_events'];assert {k:v for k,v in A.items() if k!='lease_address_events'}==B
raw8=collections.defaultdict(list)
for e in A['trace']:
 if (e['op'],e['arg'])==(1,8):raw8[e['tick']].append(e)
# Prior validated pairs reconstructed from actual copy checks strictly before tick.
# Prior node row is not the pre-ISA state; label this as a projection screen.
checks=collections.defaultdict(list)
for e in A['copy_checks']:
 if e['actual_read'] and e['writer']!=e['recipient']:checks[e['tick']].append((e['writer'],e['recipient']))
validated=set(); prior={};counts=collections.Counter();examples=[];n=0
with gzip.open(a/'states.jsonl.gz','rt') as f,gzip.open(b/'states.jsonl.gz','rt') as g:
 for l,r in itertools.zip_longest(f,g):
  assert l==r and l is not None
  t,ns=json.loads(l);assert t==n and len(ns)<=3;n+=1
  for e in raw8.get(t,[]):
   counts['raw8_reads']+=1; key=(e['uid'],e['child']); child=prior.get(e['child']);
   if key in validated:counts['prior_validated_pair']+=1
   if key in validated and child and not child[5] and any(v is None for v in child[3]):
    counts['prior_pending_incomplete_validated']+=1;examples.append([t,*key])
  prior={x[0]:x for x in ns};validated.update(checks.get(t,[]))
assert n==68488
x=json.loads((p/'fixture81.json').read_text());assert x['isa_slots']==18 and x['machine_steps']==0
assert x['candidate']['ptr']==62 and x['candidate']['reg']==1 and x['candidate']['child'][62]==1
assert x['control']['child']==x['lease_removal']['child'] and x['control']['ptr']==50
out=dict(ticks=n,raw_hashes_verified=True,old_ledgers_equal=len(B),node_rows_equal=n,activation_count=0,raw8_screen=dict(counts),prior_pending_examples=examples,fixture=dict(slots=18,control_ptr=50,candidate_ptr=62,removed_ptr=50,control_reg=0,candidate_reg=1,removed_reg=0),births=[e[:5] for e in A['events'] if e[0]=='BIRTH'],machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
