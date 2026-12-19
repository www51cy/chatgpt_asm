"""Zero-step A verification of the §182 common prefix and four fixed-physics arms."""
from run182 import *
from checkpoint import _decode,_canonical_bytes
from collections import Counter

def attempts(path,a,b):
 with gzip.open(path,'rt') as f:
  for t in range(a,b):
   assert json.loads(next(f))==['attempt',t]
   assert json.loads(next(f))==['done',t]
  assert not f.read()
 return 2*(b-a)
def slots(e,uid):return sorted([x for k in ('trace','flow_events') for x in e[k] if x['uid']==uid],key=lambda x:x['tick'])
def main():
 c=load(O/'common.json.gz');s=_decode(verify_checkpoint(c)['pool_state']);p=exact(c,s,ProductFeedbackConsumerPool);assert p._next_tick==S['cut'];old=load(P/'events.json.gz');off={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
 assert all(enc(getattr(p,k))==enc(old[k][:n]) for k,n in off.items())
 raw=load(O/'prefix.json.gz');ss=_decode(verify_checkpoint(raw)['pool_state']);exact(raw,ss,ProductFeedbackConsumerPool)
 ar=attempts(O/'common_attempts.jsonl.gz',S['source_prefix'],S['cut'])
 allframes={}; allslots={}; result={}; lastrows={}; hist={}
 with gzip.open(P/'states.jsonl.gz','rt') as f:
  for l in f:
   t,r=json.loads(l)
   if t in (24230,25355,25356,25365,25366,25369):hist[t]={x[0]:x for x in r}
   if S['source_prefix']<=t<S['end_exclusive']:allframes[t]=r
   if t>=S['end_exclusive']:break
 with gzip.open(O/'common_states.jsonl.gz','rt') as f:
  for t in range(S['source_prefix'],S['cut']):assert json.loads(next(f))==[t,allframes[t]]
  assert not f.read()
 def dec(mem,pc):return decode_instruction(mem,pc)
 roles=[]
 for x in S['factors']:
  t=x['write_tick'];a=x['address'];pc=(a-48)//4;m0=hist[t-1][8][3];m1=hist[t][8][3];assert m0[a]==x['old'] and m1[a]==x['new'];roles.append(dict(tick=t,address=a,old_word=dec(m0,pc),new_word=dec(m1,pc)))
 assert dec(hist[24230][8][3],7)[0]==1 and dec(hist[25369][8][3],7)[0]==1
 for arm in S['arms']:
  d=O/arm;st=load(d/'start.json.gz');en=load(d/'end.json.gz');sp=exact(st,s,ProductFeedbackConsumerPool);ep=exact(en,s,ProductFeedbackConsumerPool);assert ep._next_tick==S['end_exclusive'];assert st['payload']['pool_state']==c['payload']['pool_state'] and st['payload']['rng_state']==c['payload']['rng_state']
  expected=row(p)
  for keep,x in zip(arm,S['factors']):
   if keep=='0':next(r for r in expected if r[0]==8)[3][x['address']]=x['old']
  assert row(sp)==expected
  ar+=attempts(d/'attempts.jsonl.gz',S['cut'],S['end_exclusive'])
  e=load(d/'events.json.gz');assert all(enc(getattr(ep,k)[n:])==enc(e[k]) for k,n in off.items())
  with gzip.open(d/'states.jsonl.gz','rt') as f:
   for t in range(S['cut'],S['end_exclusive']):
    n,r=json.loads(next(f));assert n==t
    if arm=='11':assert r==allframes[t]
   assert not f.read();assert r==row(ep)
  lastrows[arm]=r
  if arm=='11':
   for k in ('trace','flow_events','events','copy_checks','selfwrites_all','delivery_events'):
    assert enc(e[k])==enc([x for x in old[k][off[k]:] if (x[1] if isinstance(x,list) else x.get('tick',-1))<S['end_exclusive']]),k
  allslots[arm]=slots(e,8)
  b=[x for x in e['events'] if x[0]=='BIRTH'];m=next(r[3] for r in row(ep) if r[0]==9)
  cert=Counter((x['source']['pc'],x['recipient']) for x in e['copy_checks'] if x['actual_read'] and x['writer']==8 and x['source'])
  changed=[x for x in e['selfwrites_all'] if x['writer']==8 and x['band']=='program' and x['changed']]
  result[arm]=dict(births=[x[:5] for x in b],child9_coverage=sum(x is not None for x in m),child9_content=sum(x is not None for x in m[:48]),child9_program=sum(x is not None for x in m[48:]),changed_program_selfwrites=len(changed),certified_old_read7_to_child9=cert[7,9],certified_new_read0_to_self8=cert[0,8],uid8_slots=len(allslots[arm]),deliveries_9_10=sum(x['kind']=='advance' and x['pair']==[9,10] for x in e['delivery_events']),grants=[x for x in e['delivery_events'] if x['kind']=='grant'])
 assert ar==2*S['budget']
 for arm in S['arms'][1:]:
  q=next((a,b) for a,b in zip(allslots['11'],allslots[arm]) if a!=b);result[arm]['first_slot_difference']=q
 def interaction(key):return result['11'][key]-result['10'][key]-result['01'][key]+result['00'][key]
 y={a:len(result[a]['births']) for a in S['arms']}; out=dict(attempt_done_rows=ar,common_steps=S['cut']-S['source_prefix'],arm_steps=S['end_exclusive']-S['cut'],checkpoint_restore='PASS',matrix_noninterference='PASS',keep_rows_and_six_ledgers='PASS',roles=roles,old_read7_present_at_birth=True,arms=result,birth_count_interaction=y['11']-y['10']-y['01']+y['00'],child9_coverage_interaction=interaction('child9_coverage'),scope='One-time two-trit post-history intervention. Both content values are necessary conditional on this cut and realized fixed window; role-specific mediation not isolated because trits are also data. No claim of independent D or original-opening new machine.')
 write(T/'audit182.json',out);print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
