"""One fixed matched withdrawal of the latest live builder candidate, no new physics."""
import sys,gzip,json
from pathlib import Path
T=Path(__file__).resolve().parent
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact,row,enc,H,load,gz,write,RAW
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as C
O=T/'run187'; S=T/'protocol187.json'; START=64435; CUT=65254; END=68488; PAIR=(12,13)
def ranked(b):return sorted(((when,ptr,src,stride) for ptr,(when,src,stride) in b.items()),reverse=True)
def prepare():
 for l in (RAW/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=RAW/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes()))==h,n
 cp=load(T/'input_64435.json.gz');s=_decode(verify_checkpoint(cp)['pool_state']);p=exact(cp,s,C);assert p._next_tick==START
 e=load(RAW/'events.json.gz');assert all(enc(v)==enc(e[k][:len(v)]) for k,v in vars(p).items() if isinstance(v,list))
 r=load(T/'replay187.json');g=next(x for x in r['grants'] if x['pair']==list(PAIR));assert g['tick']==CUT and g['winner']==[64579,69,38,31] and g['candidates'][1]==[64574,84,27,57] and not r['promotions']
 spec=dict(input_commit='543ddda0b5921b523e863878eebab97f658def1f',physics='unchanged ProductFeedbackConsumerPool',start=START,cut=CUT,end=END,budget=CUT-START+2*(END-CUT),input_sha256=H((T/'input_64435.json.gz').read_bytes()),prefix_sha=cp['sha256'],runner=H(Path(__file__).read_bytes()),pair=list(PAIR),winner=g['winner'],runner_up=g['candidates'][1],intervention='once remove only maximal existing builder record before actual birth; retain all material, other state, RNG and physics; no ongoing inhibition',primary='actual birth, grant, subsequent real delivery and production; compare old/native abilities; not natural reactivation',boundary='manager-selected last witnessed birth with ranked candidates; no time/address search, no new rule, no extension or rerun')
 write(S,spec);print(enc(spec),flush=True)
def run(arm):
 spec=load(S);assert H(Path(__file__).read_bytes())==spec['runner'];O.mkdir(exist_ok=True)
 initial=load(T/'input_64435.json.gz');s=_decode(verify_checkpoint(initial)['pool_state']); e=load(RAW/'events.json.gz'); ref={}
 with gzip.open(RAW/'states.jsonl.gz','rt') as f:
  for l in f:
   t,r=json.loads(l)
   if START<=t<END:ref[t]=r
 a,b=(START,CUT) if arm=='common' else (CUT,END); cp=initial if arm=='common' else load(O/'common/end.json.gz');p=exact(cp,s,C);assert p._next_tick==a
 if arm!='common':
  assert ranked(p.relation_builders[PAIR])[0:2]==[tuple(spec['winner']),tuple(spec['runner_up'])]
  if arm=='withdraw':del p.relation_builders[PAIR][spec['winner'][1]]
 d=O/arm;d.mkdir(exist_ok=False);st=capture_checkpoint(p,run_id='187-'+arm);gz(d/'start.json.gz',_canonical_bytes(st));exact(st,s,C)
 if arm=='withdraw':
  x=_decode(cp['payload']['pool_state']);y=_decode(st['payload']['pool_state']);del x['relation_builders'][PAIR][spec['winner'][1]];assert x==y and cp['payload']['nodes']==st['payload']['nodes'] and cp['payload']['rng_state']==st['payload']['rng_state']
 peak=0;diff=0;first=None;offs={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
 with gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as f:
  for t in range(a,b):
   n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
   if r!=ref[t]:
    diff+=1
    if first is None:first=t
   if arm!='withdraw':assert r==ref[t]
 end=capture_checkpoint(p,run_id='180-terminal' if arm=='keep' else '187-end-'+arm);gz(d/'end.json.gz',_canonical_bytes(end));exact(end,s,C);ev={k:v for k,v in vars(p).items() if isinstance(v,list)};gz(d/'events.json.gz',_canonical_bytes(ev))
 if arm=='common':
  assert all(enc(v)==enc(e[k][:len(v)]) for k,v in ev.items());assert ranked(p.relation_builders[PAIR])[0:2]==[tuple(spec['winner']),tuple(spec['runner_up'])]
 if arm=='keep':assert _canonical_bytes(end)==_canonical_bytes(load(RAW/'end.json.gz')) and enc(ev)==enc(e)
 status=dict(arm=arm,start=a,end=b,steps=b-a,peak=peak,different_node_ticks=diff,first_difference=first,parity='PASS' if arm!='withdraw' else None);write(d/'status.json',status);print(enc(status),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:run(sys.argv[1])
