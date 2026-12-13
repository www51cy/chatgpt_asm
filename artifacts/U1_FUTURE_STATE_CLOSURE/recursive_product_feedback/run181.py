"""Fixed original-opening §181 vs archived §180. Reuses §178 exact helper
contract (constructor, restore, matrix observation, checkpoint byte equality).
No §178 control is used: §180 raw is the direct control, not a new audit of §180.
"""
import csv,gzip,hashlib,json,time,traceback,sys
from pathlib import Path
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,restore_checkpoint,verify_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool,combine
from engineering.candidates.u1_recursive_product_feedback import RecursiveProductFeedbackPool
T=Path(__file__).resolve().parent; ROOT=T.parents[2]; P=T.parent/'product_feedback_consumer'; RAW=P/'run180'; OUT=T/'run181'
def H(x):return hashlib.sha256(x).hexdigest()
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def load(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def write(p,x):p.write_text(enc(x)+'\n',encoding='utf-8')
def gz(p,data):p.write_bytes(gzip.compress(data,mtime=0))
def row(p):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(p.nodes.items())]
def exact(cp,s,cls):
    p=cls(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape'])
    p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only']
    restore_checkpoint(p,cp)
    assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
    rows,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='initial' if p._next_tick==0 else 'post_tick')
    assert [list(x) for x in memory_rows_to_matrix(rows)[1]]==[n.mem for _,n in sorted(p.nodes.items())]
    assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
    return p

def preflight():
    for line in (RAW/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split(None,1);p=RAW/name
        assert H(p.read_bytes() if p.exists() else gzip.decompress((RAW/(name+'.gz')).read_bytes()))==sha,name
    base=load(RAW/'start.json.gz');s=_decode(verify_checkpoint(base)['pool_state']);assert base['payload']['next_tick']==0 and len(s['_input_tape'])==68488
    end=load(RAW/'end.json.gz');q=exact(end,s,ProductFeedbackConsumerPool);assert q._next_tick==68488
    mat=load(P/'matrix180.json');assert {x['uid']:x['new'] for x in mat}=={n.uid:n.mem for n in q.nodes.values()}
    events=load(RAW/'events.json.gz');captures=[r for r in events['feedback_events'] if r['kind']=='capture'];consumes=[r for r in events['feedback_events'] if r['kind']=='consume']; ds=[d for d in events['delivery_events'] if d['kind']=='advance' and 'feedback_product' in d['source']]
    rows=list(csv.DictReader((P/'feedback180.csv').open()));assert len(rows)==len(captures)==len(consumes)==len(ds)==8
    for r,d in zip(rows,ds):
        hit=d['source']['feedback_product']; assert hit in consumes and any({k:v for k,v in c.items() if k!='kind'}==hit['product'] for c in captures)
        assert int(r['write_tick'])==d['tick'] and int(r['write_address'])==d['address'] and int(r['write_value'])==d['source']['value']==combine(hit['native'],hit['product']['value'])
        assert any(t['tick']==d['tick'] and t['uid']==d['pair'][0] and t['child']==d['pair'][1] and t['op']==2 and t['arg']==0 and t['ptr']==d['address'] and t['reg']==d['source']['value'] for t in events['trace'])
    p=exact(base,s,ProductFeedbackConsumerPool);p.__class__=RecursiveProductFeedbackPool
    start=capture_checkpoint(p,run_id='181-opening');assert _decode(start['payload']['pool_state'])==s
    p=exact(start,s,RecursiveProductFeedbackPool)
    return p,s,start,dict(input_commit='ca24b819382b2d58d264336c0c82660a61714b05',source_sha256=H((ROOT/'engineering/candidates/u1_recursive_product_feedback.py').read_bytes()),runner_sha256=H(Path(__file__).read_bytes()),control_start=base['sha256'],candidate_start=start['sha256'],input_tape_sha256=start['payload']['input_tape_sha256'],mro=start['payload']['pool_mro'],baseline_raw=7,baseline_csv=8,baseline_matrix=sum(len(x['new']) for x in mat),budget=68488)

def run():
    p,s,start,pre=preflight();assert pre==load(T/'protocol181.json')
    OUT.mkdir(exist_ok=False);write(OUT/'preflight.json',pre);gz(OUT/'start.json.gz',_canonical_bytes(start));offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    attempted=done=peak=0;first=None;first_diff=None;t0=time.monotonic();error=None
    try:
        with gzip.open(RAW/'states.jsonl.gz','rt') as ref,gzip.open(OUT/'states.jsonl.gz','wt') as f,gzip.open(OUT/'attempts.jsonl.gz','wt') as j:
            for tick in range(68488):
                assert any(n.live for n in p.nodes.values())
                old=json.loads(next(ref));assert old[0]==tick
                before=len(p.trace)+len(p.flow_events);j.write(enc(['attempt',tick])+'\n');attempted+=1
                p.step(tick);done+=1;j.write(enc(['done',tick])+'\n');a=[tick,row(p)];f.write(enc(a)+'\n')
                if first is None:
                    hits=[r for r in p.feedback_events if r['kind']=='consume' and r['product'].get('recapture')];first=hits[0]['tick'] if hits else None
                if a!=old and first_diff is None:first_diff=tick
                assert first is not None or a==old,('pre-recursive-consumption divergence',tick)
                peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert peak<=p.capacity and len(p.nodes)<=p.capacity
                if done%8192==0:print(enc(dict(done=done,first=first,first_diff=first_diff)),flush=True)
            assert not ref.read()
        end=capture_checkpoint(p,run_id='181-terminal');exact(end,s,RecursiveProductFeedbackPool);gz(OUT/'end.json.gz',_canonical_bytes(end));events={k:v[offsets[k]:] for k,v in vars(p).items() if isinstance(v,list)};gz(OUT/'events.json.gz',_canonical_bytes(events))
        status=dict(state='COMPLETE',attempted=attempted,done=done,peak_slots=peak,first_recursive_consume=first,first_state_difference=first_diff,terminal=end['sha256'],births=[x[:5] for x in events['events'] if x[0]=='BIRTH'],elapsed_seconds=round(time.monotonic()-t0,3))
    except BaseException as e:
        status=dict(state='FAIL',attempted=attempted,done=done,peak_slots=peak,first_recursive_consume=first,first_state_difference=first_diff,error=repr(e),traceback=traceback.format_exc());error=e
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
        _,_,_,pre=preflight();write(T/'protocol181.json',pre);print(enc(pre))
    else:run()
