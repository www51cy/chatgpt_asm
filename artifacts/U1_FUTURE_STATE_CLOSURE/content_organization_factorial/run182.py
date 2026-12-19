"""Fixed four-arm material-version intervention, exact same §180 physics."""
import sys, json, gzip, hashlib, csv
from pathlib import Path
T=Path(__file__).resolve().parent
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact, row, enc, H, load, gz, write
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool
from asm_core._bootstrap.isa import decode_instruction
P=T.parent/'product_feedback_consumer'/'run180'; O=T/'run182'; S=load(T/'protocol182.json')
assert S['budget']==S['cut']-S['source_prefix']+len(S['arms'])*(S['end_exclusive']-S['cut'])

def main():
 O.mkdir(exist_ok=False)
 raw=T/'prefix_24576.json.gz'; assert H(gzip.decompress(raw.read_bytes()))=='1360107b6ad31459e0e8d45701348f24086e0392c3ac04e19747f60cd72d75ba'
 for l in (P/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=P/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((P/(n+'.gz')).read_bytes()))==h,n
 old=load(P/'events.json.gz'); cp=load(raw); s=_decode(verify_checkpoint(cp)['pool_state']); assert cp['payload']['next_tick']==S['source_prefix']
 p=exact(cp,s,ProductiveContributionCarryPool)
 for k,v in vars(p).items():
  if isinstance(v,list): assert enc(v)==enc(old[k][:len(v)]),k
 p.__class__=ProductFeedbackConsumerPool;p.feedback_pending={};p.feedback_products={};p.feedback_events=[]
 ref={}
 with gzip.open(P/'states.jsonl.gz','rt') as f:
  for l in f:
   t,r=json.loads(l)
   if S['source_prefix']-1<=t<S['end_exclusive']:ref[t]=r
   if t==S['end_exclusive']-1:break
 assert row(p)==ref[S['source_prefix']-1]
 st=capture_checkpoint(p,run_id='182-prefix'); exact(st,s,ProductFeedbackConsumerPool); gz(O/'prefix.json.gz',_canonical_bytes(st))
 with gzip.open(O/'common_attempts.jsonl.gz','wt') as a,gzip.open(O/'common_states.jsonl.gz','wt') as f:
  for t in range(S['source_prefix'],S['cut']):
   a.write(enc(['attempt',t])+'\n');p.step(t);a.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');assert r==ref[t],t
 c=capture_checkpoint(p,run_id='182-common');exact(c,s,ProductFeedbackConsumerPool);gz(O/'common.json.gz',_canonical_bytes(c));offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
 for k,n in offsets.items(): assert enc(getattr(p,k))==enc(old[k][:n]),k
 for f in S['factors']:
  assert p.nodes[8].mem[f['address']]==f['new']; assert any(x['tick']==f['write_tick'] and x['writer']==8 and x['ptr']==f['address'] and x['old']==f['old'] and x['new']==f['new'] for x in p.selfwrites_all)
 print('common verified',c['sha256'],sum(offsets.values()),flush=True)
 results=[]; matrices=[]; copies=[]
 for arm in S['arms']:
  d=O/arm;d.mkdir();p=exact(c,s,ProductFeedbackConsumerPool);pre=row(p); changes=[]
  for keep,f in zip(arm,S['factors']):
   if keep=='0': p.nodes[8].mem[f['address']]=f['old'];changes.append(f['address'])
  start=capture_checkpoint(p,run_id='182-'+arm);exact(start,s,ProductFeedbackConsumerPool);gz(d/'start.json.gz',_canonical_bytes(start));assert start['payload']['rng_state']==c['payload']['rng_state'] and start['payload']['pool_state']==c['payload']['pool_state']
  assert [i for x,y in zip(pre,row(p)) if x[0]==8 for i,(a,b) in enumerate(zip(x[3],y[3])) if a!=b]==changes
  first=None;peak=0
  with gzip.open(d/'attempts.jsonl.gz','wt') as a,gzip.open(d/'states.jsonl.gz','wt') as f:
   for t in range(S['cut'],S['end_exclusive']):
    n=len(p.trace)+len(p.flow_events);a.write(enc(['attempt',t])+'\n');p.step(t);a.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
    if r!=ref[t] and first is None:first=t
    if arm=='11':assert r==ref[t],t
  end=capture_checkpoint(p,run_id='182-end-'+arm);exact(end,s,ProductFeedbackConsumerPool);gz(d/'end.json.gz',_canonical_bytes(end));events={k:getattr(p,k)[n:] for k,n in offsets.items()};gz(d/'events.json.gz',_canonical_bytes(events))
  if arm=='11':
   for k,v in events.items(): assert enc(v)==enc([x for x in old[k][offsets[k]:] if (x[1] if isinstance(x,list) else x.get('tick',-1))<S['end_exclusive']]) if k in ('trace','flow_events','events','copy_checks','selfwrites_all','delivery_events') else True,k
  births=[x[:5] for x in events['events'] if x[0]=='BIRTH']; reads={str(pc):sum(x['uid']==8 and x['op']==1 and x['pc']==pc for x in events['trace']) for pc in (0,7)}
  checks=[x for x in events['copy_checks'] if x['writer']==8 and x['actual_read'] and x.get('source')];
  for x in checks:copies.append({'arm':arm,'tick':x['tick'],'recipient':x['recipient'],'write_pc':x['pc'],'address':x['ptr'],'source_tick':x['source']['tick'],'source_pc':x['source']['pc'],'value':x['source']['value']})
  counts={str(pc):sum(x['source']['pc']==pc and x['recipient']==9 for x in checks) for pc in (0,7)}
  selfcounts={str(pc):sum(x['source']['pc']==pc and x['recipient']==8 for x in checks) for pc in (0,7)}
  s0=dict(arm=arm,steps=S['end_exclusive']-S['cut'],first_node_difference=first,peak=peak,births=births,reads=reads,certified_child_copies=counts,certified_self_copies=selfcounts,pc1_alloc=sum(x['uid']==8 and x['pc']==1 and x['op']==0 for x in events['trace']),deliveries_9_10=sum(x['kind']=='advance' and x['pair']==(9,10) for x in events['delivery_events']),nodes=[dict(uid=n.uid,live=n.live,coverage=sum(x is not None for x in n.mem)) for n in p.nodes.values()]);results.append(s0);write(d/'status.json',s0);matrices.append(dict(arm=arm,nodes=row(p)));print(enc(s0),flush=True)
 write(T/'evidence182.json',dict(protocol=S,prefix_ledger_entries=sum(offsets.values()),common_sha=c['sha256'],results=results));write(T/'matrix182.json',matrices)
 with (T/'copies182.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(copies[0]));w.writeheader();w.writerows(copies)
if __name__=='__main__':main()
