"""One fixed original-opening candidate compared with independently reproduced §173."""
import csv,gzip,hashlib,json,sys,time,traceback
from pathlib import Path
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,restore_checkpoint,verify_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_waiting_source_writer import WaitingSourceWriterPool
from engineering.candidates.u1_delivery_address_bridge import DeliveryAddressBridgePool
T=Path(__file__).resolve().parent
R=T.parents[2]
RAW=T.parent/'waiting_source_writer/run173'
OUT=T/'run177'
def H(x):return hashlib.sha256(x).hexdigest()
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def load(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def write(p,x):p.write_text(enc(x)+'\n',encoding='utf-8')
def gz(p,data):p.write_bytes(gzip.compress(data,mtime=0))
def row(m):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(m.nodes.items())]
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
    spec=load(T/'protocol177.json');m=load(R/'.bridge-manifest.json');assert m['commit']==spec['input_commit'] and m['complete']
    for e in m['entries']:
        data=(R/e['path']).read_bytes();assert H(data)==e['sha256'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==e['sha'],e['path']
    for line in (RAW/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split(None,1);p=RAW/name;assert H(p.read_bytes() if p.exists() else gzip.decompress((RAW/(name+'.gz')).read_bytes()))==sha,name
    E=load(RAW/'events.json.gz');base=load(RAW/'start.json.gz');s=_decode(verify_checkpoint(base)['pool_state']);assert base['payload']['next_tick']==0 and len(s['_input_tape'])==spec['max_steps']==68488
    # Consume the actual preceding derived CSV, not report values.
    a=list(csv.DictReader((T/'projection174.csv').open()));b=list(csv.DictReader((T/'transfers176_phase.csv').open()));assert len(a)==len(b)==90
    actual={(d['tick'],d['address'],d['source']['value']):d for d in E['delivery_events'] if d['kind']=='advance' and d['pair']==[13,14]}
    for x,y in zip(a,b):
        k=tuple(int(x[n]) for n in ('write_tick','actual_address','value'));assert k in actual and k==tuple(int(y[n]) for n in ('write_tick','factual','value'))
    fixture=load(T/'fixture175.json');assert all((r[0],r[4],r[3]) in actual for r in fixture['rows'])
    # The two original joint consumers are distinct and the following real delivery supplies a new bridge opportunity.
    old=[]
    for d in E['address_events']:
        if d['kind']!='consume':continue
        hits=[x for x in E['delivery_events'] if x['kind']=='advance' and x['pair']==d['pair'] and x['tick']==d['tick'] and x['address']==d['token'][1]]
        assert len(hits)==1; x=hits[0];assert d['result']==(d['native']+d['token'][1])%92 and x['target']==(x['address']+x['stride'])%92
        old.append(dict(address=d,delivery=x))
    p=exact(base,s,WaitingSourceWriterPool);p.__class__=DeliveryAddressBridgePool;p.delivery_address_events=[]
    start=capture_checkpoint(p,run_id='177-opening');z=_decode(start['payload']['pool_state']);assert z.pop('delivery_address_events')==[] and z==s
    p=exact(start,s,DeliveryAddressBridgePool)
    return p,s,start,dict(protocol_sha256=H((T/'protocol177.json').read_bytes()),source_sha256=H((R/'engineering/candidates/u1_delivery_address_bridge.py').read_bytes()),runner_sha256=H(Path(__file__).read_bytes()),control_start=base['sha256'],candidate_start=start['sha256'],input_tape_sha256=start['payload']['input_tape_sha256'],old_joint_events=old,prior_csv_rows=90,prior_fixture_rows=len(fixture['rows']),mro=start['payload']['pool_mro'])

def run():
    p,s,start,pre=preflight();OUT.mkdir(exist_ok=False);write(OUT/'preflight.json',pre);gz(OUT/'start.json.gz',_canonical_bytes(start));offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    attempted=done=peak=0;first=None;first_diff=None;t0=time.monotonic();error=None
    try:
        with gzip.open(RAW/'states.jsonl.gz','rt') as ref,gzip.open(OUT/'states.jsonl.gz','wt') as f,gzip.open(OUT/'attempts.jsonl.gz','wt') as j:
            for tick in range(68488):
                if not any(n.live for n in p.nodes.values()):break
                old=json.loads(next(ref));assert old[0]==tick
                before=len(p.trace)+len(p.flow_events);j.write(enc(['attempt',tick])+'\n');attempted+=1
                p.step(tick);done+=1;j.write(enc(['done',tick])+'\n');a=[tick,row(p)];f.write(enc(a)+'\n')
                if p.delivery_address_events and first is None:first=p.delivery_address_events[0]['tick']
                if a!=old and first_diff is None:first_diff=tick
                assert first is not None or a==old,('pre-formation divergence',tick)
                peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert peak<=p.capacity and len(p.nodes)<=p.capacity
                if done%4096==0:print(enc(dict(done=done,first=first,first_diff=first_diff)),flush=True)
        end=capture_checkpoint(p,run_id='177-terminal');exact(end,s,DeliveryAddressBridgePool);gz(OUT/'end.json.gz',_canonical_bytes(end));events={k:v[offsets[k]:] for k,v in vars(p).items() if isinstance(v,list)};gz(OUT/'events.json.gz',_canonical_bytes(events))
        status=dict(state='COMPLETE',attempted=attempted,done=done,peak_slots=peak,first_formation=first,first_state_difference=first_diff,terminal=end['sha256'],births=[x[:5] for x in events['events'] if x[0]=='BIRTH'],formations=len(events['delivery_address_events']),elapsed_seconds=round(time.monotonic()-t0,3))
    except BaseException as e:
        status=dict(state='FAIL',attempted=attempted,done=done,peak_slots=peak,first_formation=first,first_state_difference=first_diff,error=repr(e),traceback=traceback.format_exc());error=e
    write(OUT/'status.json',status)
    names=[]
    for f in sorted(OUT.iterdir()):
        n=f.name;data=f.read_bytes()
        if n.endswith('.gz') and n not in ('states.jsonl.gz','events.json.gz'):n=n[:-3];data=gzip.decompress(data)
        names.append(f'{H(data)}  {n}\n')
    (OUT/'SHA256SUMS').write_text(''.join(names));print(enc(status),flush=True)
    if error:raise error
if __name__=='__main__':
    if sys.argv[1:]==['--preflight']:print(enc(preflight()[3]))
    else:run()
