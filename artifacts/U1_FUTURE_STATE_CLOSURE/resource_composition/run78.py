#!/usr/bin/env python3
"""§78 one candidate natural run; compare to sealed native baseline, no replay."""
import gzip,hashlib,json,sys,os,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):
    sys.path.insert(0,str(x))
from asm_core.bootstrap import BootstrapPool
from asm_core.state import candidate_step
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_resource_composition import ResourceCompositionPool,PROFILE
from checkpoint import capture_checkpoint,write_checkpoint
P=json.loads((HERE/'../u1_evo/natural75.json').read_text())
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def ns(pool): return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(pool.nodes.items())]
def streamhash(p):
    h=hashlib.sha256()
    with gzip.open(p,'rb') as f:
        for block in iter(lambda:f.read(1<<20),b''): h.update(block)
    return h.hexdigest()
def main():
    assert sys.flags.optimize==0
    mf=ROOT/'bases/U1/G14J_mirror.sha256'
    assert sha(mf.read_bytes())==P['frozen_manifest_sha256']
    for line in mf.read_text().splitlines():
        digest,rel=line.split(maxsplit=1)
        assert sha((ROOT/'bases/U1/G14J'/rel.strip()).read_bytes())==digest,rel
    for rel,digest in json.loads((HERE/'protocol78.json').read_text())['source_sha256'].items(): assert sha((ROOT/rel).read_bytes())==digest,rel
    raw=(ROOT/P['input']['path']).read_bytes(); tape=raw.decode('utf-8')
    budget=P['budget']['candidate_attempts']
    assert sha(raw)==P['input']['sha256'] and len(tape)==budget
    base=ROOT/P['baseline']['source']
    for key,name in [('states_hash','base_u1_states.jsonl.gz'),('events_hash','base_u1_events.json.gz')]:
        assert streamhash(base/name)==P['baseline'][key],key
    kw=dict(capacity=3,ttl=40000,budget=budget,input_law='widened',reference=False,input_tape=tape)
    pool=ResourceCompositionPool(P['shared']['seed'],**kw)
    native=BootstrapPool(P['shared']['seed'],**kw)
    assert type(pool) is ResourceCompositionPool and pool.step_fn is native.step_fn is candidate_step
    assert ns(pool)==ns(native) and pool._next_tick==0
    assert pool.profile_record()['profile']==PROFILE and native.profile_record()['configuration_matches_defaults']
    a,b=vars(pool),vars(native)
    assert set(a)==set(b)|{'order_events','resource_events'}
    for k in b:
        if k not in ('nodes','rng'): assert a[k]==b[k],k
    assert pool.rng.getstate()==native.rng.getstate()
    out=HERE/'run78';out.mkdir(exist_ok=False)
    (out/'identity.json').write_text(enc(dict(profile=pool.profile_record(),mro=[c.__module__+':'+c.__qualname__ for c in type(pool).mro()],baseline=P['baseline'],input_sha=sha(raw))))
    init={k:len(v) for k,v in vars(pool).items() if isinstance(v,list)}
    statehash=hashlib.sha256(); issued=done=0; status='NOT_STARTED'; failure=None
    with (out/'attempts.jsonl').open('x',encoding='utf-8') as ledger,gzip.open(out/'states.jsonl.gz','wt',encoding='utf-8',newline='\n',compresslevel=1) as sf:
        def emit(x):
            ledger.write(enc(x)+'\n');ledger.flush();
            if x['event']=='arm_end' or (x['event']=='done' and x['n']%256==0): os.fsync(ledger.fileno())
        try:
            write_checkpoint(out/'initial.json',capture_checkpoint(pool,run_id='resource78-initial'))
            for t in range(budget):
                if not any(n.live for n in pool.nodes.values()): status='NO_LIVE';break
                issued+=1;emit(dict(event='attempt',tick=t,n=issued))
                pool.step(t)
                done+=1;line=enc([t,ns(pool)])+'\n';sf.write(line);statehash.update(line.encode('utf-8'))
                emit(dict(event='done',tick=t,n=issued))
                if t in (4096,16384): write_checkpoint(out/f'cp_{t}.json',capture_checkpoint(pool,run_id=f'resource78-{t}'))
            else: status='BUDGET_COMPLETE'
            write_checkpoint(out/'end.json',capture_checkpoint(pool,run_id='resource78-end'))
        except BaseException as exc:
            status='EXCEPTION';failure=traceback.format_exc();emit(dict(event='failure',n=issued,error=str(exc)))
        finally:
            emit(dict(event='arm_end',status=status,issued=issued,done=done))
    logs={k:v[init.get(k,0):] for k,v in vars(pool).items() if isinstance(v,list)}
    eraw=enc(logs).encode('utf-8')
    with gzip.open(out/'events.json.gz','wb',compresslevel=1) as f:f.write(eraw)
    births=[x for x in logs['events'] if x[0]=='BIRTH']
    res=dict(status=status,issued=issued,done=done,states_hash=statehash.hexdigest(),events_hash=sha(eraw),births=births,ledger_sizes={k:len(v) for k,v in logs.items()},terminal=ns(pool),failure=failure)
    (out/'result.json').write_text(enc(res))
    (out/'SHA256SUMS').write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n' for f in sorted(out.iterdir()) if f.is_file()))
    return 0 if status in ('BUDGET_COMPLETE','NO_LIVE') else 2
if __name__=='__main__': raise SystemExit(main())
