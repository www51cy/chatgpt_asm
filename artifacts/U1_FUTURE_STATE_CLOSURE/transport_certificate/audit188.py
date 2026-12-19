"""Zero-step verification of two candidate runs and their §187 controls."""
from run188 import *
from checkpoint import _decode
import csv

def nodes(cp):
 return [[_decode(n)[k] for k in ('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')] for n in cp['payload']['nodes']]

def summary(e,cp):
 p=_decode(cp['payload']['pool_state']); m=next(r[3] for r in nodes(cp) if r[0]==14); pair=[13,14]
 d=[x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==pair]
 c=[x for x in e['copy_checks'] if x['writer']==13 and x['recipient']==14 and x['actual_read']]
 role=next(x['cells'] for x in e['production_role_events'] if x['kind']=='contract' and x['pair']==pair)
 return dict(births=sum(x[0]=='BIRTH' for x in e['events']),advances=len(d),distinct=len({x['address'] for x in d}),feedback=sum(x['kind']=='consume' for x in e['feedback_events']),tokens=len(e['delivery_address_events']),carry=len(e['carry_events']),branches=sum(x['uid']==13 and x['child']==14 for x in e['relation_branch_events']),certified_copy_ticks=[x['tick'] for x in c],validated=(13,14) in p['validated'],content=sum(x is not None for x in m[:48]),program=sum(x is not None for x in m[48:]),missing=[i for i,x in enumerate(m) if x is None],roles=sum(m[i]==v for i,v in role),blocks=len(e['blocks']))

def main():
 spec=load(T/'protocol188.json');assert spec['source']==H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes()) and spec['runner']==H((T/'run188.py').read_bytes());R={};matrix=[];records=[];total=0
 for arm in ('keep','withdraw'):
  old=load(B/arm/'events.json.gz');oldcp=load(B/arm/'end.json.gz');st=load(O/arm/'start.json.gz');cp=load(O/arm/'end.json.gz');e=load(O/arm/'events.json.gz');base=load(B/arm/'start.json.gz');assert st['sha256']==spec['starts'][arm];verify_checkpoint(st);verify_checkpoint(cp)
  s=_decode(st['payload']['pool_state']);assert s.pop('transport_certificates')=={} and s.pop('transport_certificate_events')==[] and s==_decode(base['payload']['pool_state']);assert st['payload']['nodes']==base['payload']['nodes'] and st['payload']['rng_state']==base['payload']['rng_state'];p=_decode(cp['payload']['pool_state']);q=_decode(oldcp['payload']['pool_state']);assert all(enc(p[k])==enc(v) for k,v in e.items())
  prev=nodes(st);first=None;diff=0;count=0
  with gzip.open(O/arm/'attempts.jsonl.gz','rt') as a,gzip.open(O/arm/'states.jsonl.gz','rt') as f,gzip.open(B/arm/'states.jsonl.gz','rt') as g:
   for tick in range(START,END):
    assert json.loads(next(a))==['attempt',tick] and json.loads(next(a))==['done',tick];count+=2
    t,r=json.loads(next(f));u,v=json.loads(next(g));assert t==u==tick
    if r!=v:
     diff+=1
     if first is None:first=t
    prev=r
   assert not a.read() and not f.read() and not g.read() and prev==nodes(cp)
  total+=count
  cert,release=e['transport_certificate_events'];assert cert['kind']=='certify' and release['kind']=='release' and release['certificate']=={k:v for k,v in cert.items() if k!='kind'} and not p['transport_certificates']
  pair=cert['pair'];ds=[x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==pair];i=next(i for i,x in enumerate(ds) if x['tick']==cert['tick'] and x['address']==cert['address']);d=ds[i];before=ds[i-1];src=cert['source'];assert d['source']==src and src['op']==1 and 'feedback_product' not in src and 48<=src['ptr']<92 and 48<=d['address']<92 and src['ptr']!=d['address'];assert before['target']==d['address'] and before['stride']==d['stride']==cert['stride'] and before['tick']==cert['previous_tick'] and before['address']==cert['previous_address'];assert any(x['uid']==pair[0] and x['tick']==src['tick'] and x['pc']==src['pc'] and x['ptr']==src['ptr'] and x['op']==1 for x in e['trace']);assert any(x['uid']==pair[0] and x['child']==pair[1] and x['tick']==d['tick'] and x['op']==2 and x['arg']==0 and x['ptr']==d['address'] and x['reg']==src['value'] for x in e['trace']);assert any(x['writer']==pair[0] and x['recipient']==pair[1] and x['tick']==d['tick'] and x['ptr']==d['address'] and x['source']==src and not x['actual_read'] for x in e['copy_checks']);assert any(x['kind']=='contract' and x['pair']==pair and x['tick']<cert['tick'] for x in e['production_role_events'])
  same_births=[x for x in e['events'] if x[0]=='BIRTH']==[x for x in old['events'] if x[0]=='BIRTH'];assert same_births and e['resource_events']==old['resource_events']
  ledger_diff=[k for k in old if e[k]!=old[k]];state_diff=[k for k in q if not isinstance(q[k],list) and p[k]!=q[k]]
  if arm=='keep':assert not ledger_diff and not state_diff and not diff and nodes(cp)==nodes(oldcp)
  R[arm]=dict(control=summary(old,oldcp),candidate=summary(e,cp),certificate=cert,release_tick=release['tick'],first_difference=first,different_node_ticks=diff,old_ledger_differences=ledger_diff,old_nonlist_differences=state_diff,birth_records_equal=same_births,resource_equal=True)
  if arm=='withdraw':assert R[arm]['candidate']['feedback']==7 and R[arm]['candidate']['certified_copy_ticks']==[67877]
  for token in e['delivery_address_events']:
   carry=next(x for x in e['carry_events'] if x['token']==token['token'] and x['pair']==token['pair']); hit=next(x for x in e['feedback_events'] if x['kind']=='consume' and x['product']['carry_token']==token['token']);capture=hit['product'];assert carry['tick']<=capture['tick']<hit['tick'] and hit['result']==(hit['native']+capture['value'])%3
   delivery=next(x for x in ds if x['tick']==capture['tick'] and x['address']==capture['address']);assert delivery['source']==capture['source']; records.append(dict(arm=arm,token_tick=token['tick'],token_address=token['token'][1],carry_tick=carry['tick'],product_tick=capture['tick'],product_address=capture['address'],consume_tick=hit['tick'],native=hit['native'],operand=capture['value'],result=hit['result']))
  matrix.append(dict(arm=arm,control=nodes(oldcp),candidate=nodes(cp)))
 assert total==2*spec['budget'];write(T/'evidence188.json',dict(steps=spec['budget'],attempt_done_rows=total,arms=R,boundary='Candidate suffixes; old controls reused, genuine cross-address certificate distinct from native same-address validation. Active-key admission changes all consumers. No single-mediator isolation or natural reexpression, no original-opening test or new birth; partial recovery only.'))
 write(T/'matrix188.json',matrix)
 with (T/'feedback188.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
 with (O/'SHA256SUMS').open('w') as f:
  for q in sorted(O.rglob('*')):
   if q.is_file() and q.name!='SHA256SUMS':
    n=str(q.relative_to(O));b=q.read_bytes()
    if q.name in ('start.json.gz','end.json.gz','attempts.jsonl.gz'):n=n[:-3];b=gzip.decompress(b)
    f.write(H(b)+'  '+n+'\n')
 print(enc(R),flush=True)
if __name__=='__main__':main()
