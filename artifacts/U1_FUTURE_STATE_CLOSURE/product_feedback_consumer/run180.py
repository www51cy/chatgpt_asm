"""One fixed original-opening candidate compared to sealed §178.
§179 actual source comparisons are preflight evidence; no tuning/search.
"""
import csv,gzip,hashlib,json,sys,time,traceback
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=T.parents[2]
P=T.parent/'productive_contribution_carry'; Q=T.parent/'carry_function_causal'
RAW=P/'run178'; OUT=T/'run180'
sys.path.insert(0,str(P))
from run178 import exact,row,enc,load,H,write,gz
from checkpoint import capture_checkpoint,_canonical_bytes,_decode,verify_checkpoint
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool,combine

def preflight():
    for line in (RAW/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split(None,1);p=RAW/name
        assert H(p.read_bytes() if p.exists() else gzip.decompress((RAW/(name+'.gz')).read_bytes()))==sha,name
    rows=list(csv.DictReader((Q/'source_compare179.csv').open()));assert len(rows)==66 and all(r['source_equal']=='True' for r in rows)
    evidence=load(Q/'evidence179.json');assert evidence['same_source_receipts']==66 and evidence['different_write_addresses']==66 and evidence['native_child_slots']==[0,0]
    for arm,prefix in [('keep','keep'),('withdraw','withdraw')]:
        e=load(Q/'run179'/'recovered'/arm/'events.json.gz');ds=[r for r in e['delivery_events'] if r['kind']=='advance']
        assert len(ds)==66
        for r,d in zip(rows,ds):
            s=d['source'];assert [int(r[k]) for k in ('write_tick',prefix+'_address',prefix+'_read_tick',prefix+'_pc',prefix+'_ptr',prefix+'_value')]==[d['tick'],d['address'],s['tick'],s['pc'],s['ptr'],s['value']]
    for a in range(3):
        for b in range(3):assert (combine(a,b)-b)%3==a and (combine(a,b)-a)%3==b
    base=load(RAW/'start.json.gz');s=_decode(verify_checkpoint(base)['pool_state']);assert base['payload']['next_tick']==0 and len(s['_input_tape'])==68488
    p=exact(base,s,ProductiveContributionCarryPool);p.__class__=ProductFeedbackConsumerPool;p.feedback_pending={};p.feedback_products={};p.feedback_events=[]
    start=capture_checkpoint(p,run_id='180-opening');z=_decode(start['payload']['pool_state']);assert z.pop('feedback_pending')=={} and z.pop('feedback_products')=={} and z.pop('feedback_events')==[] and z==s
    p=exact(start,s,ProductFeedbackConsumerPool)
    pre=dict(input_commit='ad31358d49456c9ba3eb346fb4bdf70bff9d4103',source_sha256=H((ROOT/'engineering/candidates/u1_product_feedback_consumer.py').read_bytes()),runner_sha256=H(Path(__file__).read_bytes()),control_start=base['sha256'],candidate_start=start['sha256'],input_tape_sha256=start['payload']['input_tape_sha256'],prior_csv_rows=len(rows),mro=start['payload']['pool_mro'],algebra_cases=9)
    return p,s,start,pre

def run():
    p,s,start,pre=preflight();spec=load(T/'protocol180.json');assert all(spec[k]==v for k,v in pre.items())
    OUT.mkdir(exist_ok=False);write(OUT/'preflight.json',pre);gz(OUT/'start.json.gz',_canonical_bytes(start));offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    attempted=done=peak=0;first=None;first_diff=None;t0=time.monotonic();error=None
    try:
        with gzip.open(RAW/'states.jsonl.gz','rt') as ref,gzip.open(OUT/'states.jsonl.gz','wt') as f,gzip.open(OUT/'attempts.jsonl.gz','wt') as j:
            for tick in range(68488):
                if not any(n.live for n in p.nodes.values()):break
                old=json.loads(next(ref));assert old[0]==tick
                before=len(p.trace)+len(p.flow_events);j.write(enc(['attempt',tick])+'\n');attempted+=1
                p.step(tick);done+=1;j.write(enc(['done',tick])+'\n');a=[tick,row(p)];f.write(enc(a)+'\n')
                if first is None:
                    hits=[r for r in p.feedback_events if r['kind']=='consume'];first=hits[0]['tick'] if hits else None
                if a!=old and first_diff is None:first_diff=tick
                assert first is not None or a==old,('pre-consumption divergence',tick)
                peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert peak<=p.capacity and len(p.nodes)<=p.capacity
                if done%8192==0:print(enc(dict(done=done,first=first,first_diff=first_diff)),flush=True)
        end=capture_checkpoint(p,run_id='180-terminal');gz(OUT/'end.json.gz',_canonical_bytes(end));events={k:v[offsets[k]:] for k,v in vars(p).items() if isinstance(v,list)};gz(OUT/'events.json.gz',_canonical_bytes(events))
        status=dict(state='COMPLETE',attempted=attempted,done=done,peak_slots=peak,first_consume=first,first_state_difference=first_diff,terminal=end['sha256'],births=[x[:5] for x in events['events'] if x[0]=='BIRTH'],feedback_captures=sum(r['kind']=='capture' for r in p.feedback_events),feedback_consumes=sum(r['kind']=='consume' for r in p.feedback_events),elapsed_seconds=round(time.monotonic()-t0,3))
    except BaseException as e:
        status=dict(state='FAIL',attempted=attempted,done=done,peak_slots=peak,first_consume=first,first_state_difference=first_diff,error=repr(e),traceback=traceback.format_exc());error=e
    write(OUT/'status.json',status)
    names=[]
    for f in sorted(OUT.iterdir()):
        n=f.name;data=f.read_bytes()
        if n.endswith('.gz') and n not in ('states.jsonl.gz','events.json.gz'):n=n[:-3];data=gzip.decompress(data)
        names.append(f'{H(data)}  {n}\n')
    (OUT/'SHA256SUMS').write_text(''.join(names));print(enc(status),flush=True)
    if error:raise error
if __name__=='__main__':
    if sys.argv[1:]==['--preflight']:
        _,_,_,pre=preflight();write(T/'protocol180.json',pre);print(enc(pre))
    else:run()
