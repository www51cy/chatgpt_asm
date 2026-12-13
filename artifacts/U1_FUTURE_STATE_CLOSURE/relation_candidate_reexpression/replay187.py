"""Read-only reconstruction of actual relation-builder updates and grants."""
import sys, gzip, json, csv, math
from pathlib import Path
from collections import defaultdict, Counter
T=Path(__file__).resolve().parent
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import load,write,H,enc,RAW
from checkpoint import _decode,verify_checkpoint
from engineering.candidates.u1_effective_source_inheritance import effective_source_address
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as C

def main():
 for l in (RAW/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=RAW/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes()))==h,n
 e=load(RAW/'events.json.gz'); start=_decode(verify_checkpoint(load(RAW/'start.json.gz'))['pool_state']); end=_decode(verify_checkpoint(load(RAW/'end.json.gz'))['pool_state'])
 p=C.__new__(C);p.relation_builders=start['relation_builders'].copy(); p.trace=[]
 checks=defaultdict(list); births=defaultdict(list); traces=defaultdict(list); grants={(r['tick'],r['producer'],r['uid']):r for r in e['delivery_events'] if r['kind']=='grant'}
 for r in e['copy_checks']:checks[r['tick']].append(r)
 for r in e['events']:
  if r[0]=='BIRTH':births[r[1]].append(r)
 for r in e['trace']:traces[r['tick']].append(r)
 changes=[];promotions=[];gb=[];n=0; observed_grants=set(); prev_rank={}
 def rank(b):return sorted(((when,ptr,source,stride) for ptr,(when,source,stride) in b.items()),reverse=True)
 with gzip.open(RAW/'states.jsonl.gz','rt') as f:
  for line in f:
   t,rows=json.loads(line); p.trace.extend(traces[t]); ids={r[0] for r in rows}
   for r in checks[t]:
    k=(r['writer'],r['recipient']);old=rank(p.relation_builders.get(k,{}));p._update_relation_builder(r);new=rank(p.relation_builders.get(k,{}));n+=1
    if old!=new:
     q=dict(tick=t,pair=k,address=r['ptr'],before=old[0] if old else None,after=new[0] if new else None,old_size=len(old),new_size=len(new),source=r['source'])
     changes.append(q)
     if old and new and new[0] in old[1:]:
      q=dict(q,old_rank=old.index(new[0])+1,former=old[0]);promotions.append(q);prev_rank[(k,new[0])]=q
   for r in births[t]:
    k=tuple(r[2:4]);b=rank(p.relation_builders.pop(k,{}));g=grants.get((t,*k));
    if b:
     assert g and (g['relation_tick'],g['destination'],g['source'],g['stride'])==b[0],(r,b,g)
     observed_grants.add((t,*k));gb.append(dict(tick=t,pair=k,winner=b[0],candidates=b,prior_promotion=prev_rank.get((k,b[0]))))
    else:assert g is None,(r,g)
   for k in list(p.relation_builders):
    if not set(k)<=ids:del p.relation_builders[k]
 assert observed_grants==set(grants)
 assert p.relation_builders==end['relation_builders'], (p.relation_builders,end['relation_builders'])
 result=dict(copy_checks=n,updates=len(changes),promotions=promotions,grants=gb,terminal_builders=[dict(pair=k,candidates=rank(b)) for k,b in p.relation_builders.items()],scope='zero-step actual compiler replay from original ledger; rank revival is not by itself effective production; grants and terminal builders independently matched')
 write(T/'replay187.json',result)
 print('checks',n,'updates',len(changes),'promotions',len(promotions),'grants',len(gb));print('promoted grants',[(x['tick'],x['pair'],x['winner'],x['prior_promotion']) for x in gb]); print('promotions',[(x['tick'],x['pair'],x['before'],x['after']) for x in promotions])
if __name__=='__main__':main()
