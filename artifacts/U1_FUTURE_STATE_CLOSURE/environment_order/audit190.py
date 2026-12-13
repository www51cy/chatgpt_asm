"""Zero-step evidence audit for the fixed environment contrast."""
from run190 import *
from checkpoint import _decode
from engineering.candidates.u1_effective_source_inheritance import effective_source_address
from collections import defaultdict
import csv

def nodes(cp):
 return [[_decode(n)[k] for k in ('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')] for n in cp['payload']['nodes']]

def main():
 spec=load(T/'protocol190.json'); assert spec['source']==H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes()) and spec['runner']==H((T/'run190.py').read_bytes())
 prefix=load(B/'seg06/end.json.gz'); st=load(O/'start.json.gz'); verify_checkpoint(prefix);verify_checkpoint(st); assert (prefix['sha256'],st['sha256'])==(spec['prefix'],spec['start'])
 x=_decode(prefix['payload']['pool_state']); y=_decode(st['payload']['pool_state']); old=x.pop('_input_tape');new=y.pop('_input_tape');assert transform(old)==new and x.pop('input_tape_sha256')==spec['base_tape'] and y.pop('input_tape_sha256')==spec['tape'] and x==y
 assert st['payload']['nodes']==prefix['payload']['nodes'] and st['payload']['rng_state']==prefix['payload']['rng_state'] and st['payload']['pool_mro']==prefix['payload']['pool_mro']
 total=0;diff=0;first=None;peak=0;segments=[]
 for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
  d=O/f'seg{i:02d}'; cp=load(d/'end.json.gz');verify_checkpoint(cp);status=load(d/'status.json');assert (status['start'],status['done'],cp['payload']['next_tick'])==(a,b,b);peak=max(peak,status['peak']);local_diff=0;local_first=None
  with gzip.open(B/f'seg{i+7:02d}/states.jsonl.gz','rt') as ref,gzip.open(d/'attempts.jsonl.gz','rt') as log,gzip.open(d/'states.jsonl.gz','rt') as f:
   for t in range(a,b):
    assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t];total+=2
    t0,r=json.loads(next(f));t1,q=json.loads(next(ref));assert t0==t1==t
    if r!=q:
     assert t>=SWITCH;diff+=1;local_diff+=1
     if first is None:first=t
     if local_first is None:local_first=t
   assert not log.read() and not f.read() and not ref.read() and r==nodes(cp)
  assert (local_first,local_diff)==(status['first_difference'],status['different_node_ticks']);segments.append(dict(start=a,end=b,checkpoint=cp['sha256'],differences=local_diff,peak=status['peak']))
 olde=load(B/'events.json.gz');e=load(O/'events.json.gz');p=_decode(cp['payload']['pool_state']);assert all(enc(p[k])==enc(v) for k,v in e.items())
 for k,v in x.items():
  if isinstance(v,list):assert enc(v)==enc(e[k][:len(v)])==enc(olde[k][:len(v)])
 births=lambda z:[x for x in z['events'] if x[0]=='BIRTH']; grants=lambda z:[x for x in z['delivery_events'] if x['kind']=='grant'];adv=lambda z:[x for x in z['delivery_events'] if x['kind']=='advance'];fb=lambda z:sum(x['kind']=='consume' for x in z['feedback_events'])
 assert births(e)[:12]==births(olde)[:12] and grants(e)[:4]==grants(olde)[:4]
 cert,release=e['transport_certificate_events'];assert cert['kind']=='certify' and release['kind']=='release' and release['certificate']=={k:v for k,v in cert.items() if k!='kind'} and not p['transport_certificates']
 trace=defaultdict(list);checks=defaultdict(list)
 for r in e['trace']:trace[(r['tick'],r['uid'])].append(r)
 for r in e['copy_checks']:checks[(r['tick'],r['writer'],r['recipient'],r['ptr'])].append(r)
 rows=[];chain=[]
 for pair in [(12,13),(13,14),(14,15)]:
  ds=[d for d in adv(e) if tuple(d['pair'])==pair];assert ds
  for d in ds:
   src=d['source'];assert d['target']==(d['address']+d['stride'])%92
   assert any(r['op']==2 and r['arg']==0 and r['child']==pair[1] and r['ptr']==d['address'] and r['reg']==src['value'] for r in trace[(d['tick'],pair[0])])
   assert any(r['op']==src['op'] and r['pc']==src['pc'] and r['ptr']==src['ptr'] for r in trace[(src['tick'],pair[0])])
   rows.append(dict(tick=d['tick'],parent=pair[0],child=pair[1],stride=d['stride'],address=d['address'],target=d['target'],source_tick=src['tick'],source_op=src['op'],source_pc=src['pc'],source_ptr=src['ptr'],value=src['value']))
  g=next((g for g in grants(e) if g['uid']==pair[1]),None)
  if g:
   d=next(d for d in ds if d['tick']==g['relation_tick'] and d['address']==g['destination']);c=next(c for c in checks[(d['tick'],*pair,d['address'])] if c['source']==d['source']);assert effective_source_address(c,e['trace'])==g['source'] and (g['destination']-g['source'])%92==g['stride']
  chain.append(dict(pair=pair,stride=ds[0]['stride'],advances=len(ds),distinct=len({d['address'] for d in ds}),first=ds[0]['tick'],last=ds[-1]['tick'],grant=g))
 ds=[d for d in adv(e) if d['pair']==cert['pair']];i=next(i for i,d in enumerate(ds) if d['tick']==cert['tick'] and d['address']==cert['address']);d=ds[i];pr=ds[i-1];assert d['source']==cert['source'] and d['source']['op']==1 and 48<=d['source']['ptr']<92 and 48<=d['address']<92 and d['source']['ptr']!=d['address'] and pr['target']==d['address'] and pr['stride']==d['stride'] and pr['tick']==cert['previous_tick'];assert any(c['source']==d['source'] and not c['actual_read'] for c in checks[(d['tick'],*d['pair'],d['address'])]);assert any(c['pair']==d['pair'] and c['kind']=='contract' and c['tick']<d['tick'] for c in e['production_role_events'])
 # The formation WRITE has a real same-tick READ in the trace, not its pre-slot register value.
 oldcp=load(B/'seg08/end.json.gz');verify_checkpoint(oldcp);assert total==2*spec['budget'] and (first,diff,peak)==(SWITCH,4200,3)
 out=dict(steps=spec['budget'],attempt_done_rows=total,first_difference=first,different_node_ticks=diff,segments=segments,peak=peak,births=[len(births(olde)),len(births(e))],birth_prefix_equal=12,births_after_change=[b[:5] for b in births(e)[12:]],grants=[len(grants(olde)),len(grants(e))],advances=[len(adv(olde)),len(adv(e))],feedback=[fb(olde),fb(e)],tokens=[len(olde['delivery_address_events']),len(e['delivery_address_events'])],branches=[len(olde['relation_branch_events']),len(e['relation_branch_events'])],branch_predicate_differences=sum(r['native_hit']!=r['relation_hit'] for r in e['relation_branch_events']),certificate=cert,release_tick=release['tick'],same_address_first=next(c['tick'] for c in e['copy_checks'] if (c['writer'],c['recipient'])==(12,13) and c['actual_read']),chain=chain,ledger_classes=len(e),ledger_entries=sum(map(len,e.values())),terminal=[dict(uid=n[0],parent=n[1],gen=n[2],live=n[5],halt=n[10],coverage=sum(v is not None for v in n[3])) for n in nodes(cp)],boundary='One environment ordering contrast under unchanged physics; new grant-use-grant-use chain observed, old feedback absent, no matched certificate or mechanism withdrawal; no demonstrated cumulative joint functional retention.')
 write(T/'evidence190.json',out);write(T/'matrix190.json',dict(control=nodes(oldcp),candidate=nodes(cp)))
 with (T/'delivery190.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 with (O/'SHA256SUMS').open('w') as f:
  for z in sorted(O.rglob('*')):
   if z.is_file() and z.name!='SHA256SUMS':
    n=str(z.relative_to(O));b=z.read_bytes()
    if z.name in ('start.json.gz','end.json.gz','attempts.jsonl.gz'):n=n[:-3];b=gzip.decompress(b)
    f.write(H(b)+'  '+n+'\n')
 print(enc(out),flush=True)
if __name__=='__main__':main()
