"""Zero-step acceptance of complete original opening; preserve old ledgers and verify actual certificate."""
from run189 import *
from checkpoint import _decode
import csv

def nodes(cp):
 return [[_decode(n)[k] for k in ('uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault')] for n in cp['payload']['nodes']]

def main():
 spec=load(T/'protocol189.json');assert spec['runner']==H(Path(__file__).with_name('run189.py').read_bytes()) and spec['source']==H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes())
 for l in (RAW/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=RAW/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes()))==h,n
 st=load(O/'start.json.gz');verify_checkpoint(st);assert st['sha256']==spec['start'] and base['sha256']==spec['base'];p=_decode(st['payload']['pool_state']);assert p.pop('transport_certificates')=={} and p.pop('transport_certificate_events')==[] and p==s;assert st['payload']['nodes']==base['payload']['nodes'] and st['payload']['rng_state']==base['payload']['rng_state']
 total=0;peak=0;prev=nodes(st);segments=[]
 with gzip.open(RAW/'states.jsonl.gz','rt') as ref:
  for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
   d=O/f'seg{i:02d}';status=load(d/'status.json');assert status['start']==a and status['done']==b and status['different_node_ticks']==0 and status['first_difference'] is None
   cp=load(d/'end.json.gz');verify_checkpoint(cp);assert cp['payload']['next_tick']==b;peak=max(peak,status['peak'])
   with gzip.open(d/'attempts.jsonl.gz','rt') as log,gzip.open(d/'states.jsonl.gz','rt') as f:
    for t in range(a,b):
     assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t];total+=2
     r=json.loads(next(f));v=json.loads(next(ref));assert r==v and r[0]==t;prev=r[1]
    assert not log.read() and not f.read() and prev==nodes(cp)
   segments.append(dict(start=a,end=b,peak=status['peak'],births=len(status['births']),checkpoint=cp['sha256']))
  assert not ref.read()
 oldcp=load(RAW/'end.json.gz');old=load(RAW/'events.json.gz');e=load(O/'events.json.gz');assert len(old)==48 and all(e[k]==v for k,v in old.items())
 assert set(e)-set(old)=={'transport_certificate_events'}
 p=_decode(cp['payload']['pool_state']);q=_decode(oldcp['payload']['pool_state']);assert all(p[k]==v for k,v in q.items()) and set(p)-set(q)=={'transport_certificates','transport_certificate_events'} and p['transport_certificates']=={}
 assert all(enc(p[k])==enc(v) for k,v in e.items()) and nodes(cp)==nodes(oldcp) and cp['payload']['rng_state']==oldcp['payload']['rng_state']
 cert,release=e['transport_certificate_events'];assert cert['kind']=='certify' and release['kind']=='release' and release['certificate']=={k:v for k,v in cert.items() if k!='kind'}
 pair=cert['pair'];ds=[x for x in e['delivery_events'] if x['kind']=='advance' and x['pair']==pair];i=next(i for i,x in enumerate(ds) if x['tick']==cert['tick'] and x['address']==cert['address']);d=ds[i];before=ds[i-1];src=cert['source'];assert d['source']==src and src['op']==1 and 'feedback_product' not in src and 48<=src['ptr']<92 and 48<=d['address']<92 and src['ptr']!=d['address'];assert before['target']==d['address'] and before['stride']==d['stride']==cert['stride'] and before['tick']==cert['previous_tick'] and before['address']==cert['previous_address'];assert any(x['uid']==pair[0] and x['tick']==src['tick'] and x['pc']==src['pc'] and x['ptr']==src['ptr'] and x['op']==1 for x in e['trace']);assert any(x['uid']==pair[0] and x['child']==pair[1] and x['tick']==d['tick'] and x['op']==2 and x['arg']==0 and x['ptr']==d['address'] and x['reg']==src['value'] for x in e['trace']);assert any(x['writer']==pair[0] and x['recipient']==pair[1] and x['tick']==d['tick'] and x['ptr']==d['address'] and x['source']==src and not x['actual_read'] for x in e['copy_checks']);assert any(x['kind']=='contract' and x['pair']==pair and x['tick']<cert['tick'] for x in e['production_role_events'])
 births=[x for x in e['events'] if x[0]=='BIRTH'];grants=[x for x in e['delivery_events'] if x['kind']=='grant'];adv=sum(x['kind']=='advance' for x in e['delivery_events']);feedback=sum(x['kind']=='consume' for x in e['feedback_events']);m=next(r[3] for r in nodes(cp) if r[0]==14);roles=next(x['cells'] for x in e['production_role_events'] if x['kind']=='contract' and x['pair']==pair)
 assert total==2*spec['budget'];assert (len(births),len(grants),adv,feedback,peak)==(13,5,1414,8,3)
 out=dict(steps=spec['budget'],attempt_done_rows=total,old_ledger_classes=len(old),old_ledger_entries=sum(map(len,old.values())),old_pool_state_equal=True,old_node_trajectory_equal=True,rng_equal=True,segments=segments,births=len(births),grants=len(grants),advances=adv,feedback=feedback,peak=peak,certificate=cert,release_tick=release['tick'],terminal_certificate_count=len(p['transport_certificates']),content=sum(v is not None for v in m[:48]),program=sum(v is not None for v in m[48:]),missing=[i for i,v in enumerate(m) if v is None],roles=sum(m[i]==v for i,v in roles),boundary='Fixed original opening, no interventions; unchanged old trajectory and state. Natural certificate formation only, no additional observed old-state effect or grant, no recursive accumulation or independent D.')
 write(T/'evidence189.json',out);write(T/'matrix189.json',dict(control=nodes(oldcp),candidate=nodes(cp)))
 with (T/'certificate189.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['tick','kind','parent','child','source_tick','source_address','destination','stride']);w.writerow([cert['tick'],'certify',*pair,src['tick'],src['ptr'],cert['address'],cert['stride']]);w.writerow([release['tick'],'release',*pair,src['tick'],src['ptr'],cert['address'],cert['stride']])
 with (O/'SHA256SUMS').open('w') as f:
  for z in sorted(O.rglob('*')):
   if z.is_file() and z.name!='SHA256SUMS':
    n=str(z.relative_to(O));b=z.read_bytes()
    if z.name in ('start.json.gz','end.json.gz','attempts.jsonl.gz'):n=n[:-3];b=gzip.decompress(b)
    f.write(H(b)+'  '+n+'\n')
 print(enc(out),flush=True)
if __name__=='__main__':main()
