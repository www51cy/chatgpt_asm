"""Zero-step matched-history audit. Existing common state, same environment, real old ledgers."""
from run191 import *
from checkpoint import _decode
import csv

def nodes(cp):
 return [[_decode(n)[k] for k in ('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')] for n in cp['payload']['nodes']]

def common(a,b):
 verify_checkpoint(a);verify_checkpoint(b)
 p=_decode(a['payload']['pool_state']);q=_decode(b['payload']['pool_state']);assert set(q)-set(p)=={'transport_certificates','transport_certificate_events'} and all(q[k]==v for k,v in p.items())
 for k in ('nodes','rng_state','next_tick','input_tape_sha256'):assert a['payload'][k]==b['payload'][k]
 return p,q

def main():
 spec=load(T/'protocol191.json');assert spec['source']==H(source.read_bytes()) and spec['runner']==H((T/'run191.py').read_bytes())
 for folder in (B,O):
  if not (folder/'SHA256SUMS').exists():continue
  for l in (folder/'SHA256SUMS').read_text().splitlines():
   h,n=l.split(None,1);q=folder/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((folder/(n+'.gz')).read_bytes()))==h,n
 st=load(O/'start.json.gz');ref=load(B/'start.json.gz');assert (st['sha256'],ref['sha256'])==(spec['start'],spec['reference']);p,q=common(st,ref);assert q['transport_certificates']=={} and q['transport_certificate_events']==[]
 total=0;segments=[]
 for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
  d=O/f'seg{i:02d}';r=B/f'seg{i:02d}';cp=load(d/'end.json.gz');bc=load(r/'end.json.gz');p,q=common(cp,bc);status=load(d/'status.json');assert (status['start'],status['done'],cp['payload']['next_tick'])==(a,b,b) and status['first_difference'] is None and status['different_node_ticks']==0
  with gzip.open(d/'attempts.jsonl.gz','rt') as log,gzip.open(d/'states.jsonl.gz','rt') as f,gzip.open(r/'states.jsonl.gz','rt') as g:
   for tick in range(a,b):
    assert json.loads(next(log))==['attempt',tick] and json.loads(next(log))==['done',tick];total+=2
    x=json.loads(next(f));y=json.loads(next(g));assert x==y and x[0]==tick
   assert not log.read() and not f.read() and not g.read() and x[1]==nodes(cp)
  segments.append(dict(start=a,end=b,checkpoint=cp['sha256'],common_pool_fields=len(p),peak=status['peak'],births=len(status['births'])))
 e=load(O/'events.json.gz');f=load(B/'events.json.gz');assert all(v==f[k] and enc(v)==enc(p[k]) for k,v in e.items()) and set(f)-set(e)=={'transport_certificate_events'} and q['transport_certificates']=={}
 cert,release=f['transport_certificate_events'];assert cert['kind']=='certify' and release['kind']=='release' and cert['tick']<release['tick'];assert total==2*spec['budget']
 births=[x[:5] for x in e['events'] if x[0]=='BIRTH'];grants=[x for x in e['delivery_events'] if x['kind']=='grant'];adv=[x for x in e['delivery_events'] if x['kind']=='advance'];chain=[]
 for pair in [(12,13),(13,14),(14,15)]:
  ds=[d for d in adv if tuple(d['pair'])==pair];assert ds and all(d['target']==(d['address']+d['stride'])%92 for d in ds)
  g=next((x for x in grants if x['uid']==pair[1]),None);chain.append(dict(pair=pair,stride=ds[0]['stride'],advances=len(ds),distinct=len({d['address'] for d in ds}),grant=g))
  if g:assert any(d['tick']==g['relation_tick'] and d['address']==g['destination'] for d in ds) and (g['destination']-g['source'])%92==g['stride']
 first_copy=next(x['tick'] for x in e['copy_checks'] if x['writer']==12 and x['recipient']==13 and x['actual_read']);first_branch=next(x['tick'] for x in e['relation_branch_events'] if x['uid']==12 and x['child']==13)
 out=dict(steps=spec['budget'],attempt_done_rows=total,different_node_ticks=0,common_pool_fields=len(p),old_ledger_classes=len(e),old_ledger_entries=sum(map(len,e.values())),segments=segments,births=births,grants=len(grants),advances=len(adv),branches=len(e['relation_branch_events']),feedback=sum(x['kind']=='consume' for x in e['feedback_events']),certificate_tick=cert['tick'],release_tick=release['tick'],native_first_copy=first_copy,first_relation_branch=first_branch,chain=chain,boundary='Matched whole-candidate contrast on one fixed input, not general equivalence or isolated historical operand withdrawal; common old observations equal, no demonstrated certificate necessity for this natural succession.')
 write(T/'evidence191.json',out);write(T/'matrix191.json',dict(control=nodes(cp),candidate=nodes(bc)))
 with (T/'chain191.csv').open('w',newline='') as h:
  w=csv.writer(h);w.writerow(['parent','child','stride','advances','distinct','grant_tick','next_stride']);w.writerows([(*r['pair'],r['stride'],r['advances'],r['distinct'],r['grant']['tick'] if r['grant'] else '',r['grant']['stride'] if r['grant'] else '') for r in chain])
 with (O/'SHA256SUMS').open('w') as h:
  for z in sorted(O.rglob('*')):
   if z.is_file() and z.name!='SHA256SUMS':
    n=str(z.relative_to(O));v=z.read_bytes()
    if z.name in ('start.json.gz','end.json.gz','attempts.jsonl.gz'):n=n[:-3];v=gzip.decompress(v)
    h.write(H(v)+'  '+n+'\n')
 print(enc(out),flush=True)
if __name__=='__main__':main()
