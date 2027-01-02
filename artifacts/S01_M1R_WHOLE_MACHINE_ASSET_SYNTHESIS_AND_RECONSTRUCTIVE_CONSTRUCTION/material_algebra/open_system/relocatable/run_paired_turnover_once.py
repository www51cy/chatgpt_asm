"""Single paired continuation; sole transition call reused from previous runner."""
import gzip,hashlib,json,os,sys,time
from pathlib import Path
import prepare_origin as p
import relative_kernel as k
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
PAIR=HERE/'paired_turnover_05'
AUTH='M1R-PAIRED-TURNOVER-05'
START=205464
CHUNK=2048
BUDGET=8192
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def emit(path,o):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w') as f:
        f.write(canon(o)+'\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def ck(c,s):return k.checkpoint(c,s)
def prepare(source):
    pins=json.loads((HERE/'pair_turnover_pins.json').read_text())
    for name,h in pins['sources'].items():assert sha((ROOT/name).read_bytes())==h,name
    c,_,tape,_=p.prepare(source)
    seed=json.loads((HERE/'causal_g12_04/next_paired_turnover_seed.json').read_text())
    assert seed['start']==START and seed['end_cap']==START+BUDGET and seed['total_max']==16384
    tape=tape[:BUDGET]
    assert len(tape)==BUDGET and sha(''.join(map(chr,tape)).encode())==seed['tape_slice_utf8_sha256']
    key='factual' if ARM=='natural' else 'counterfactual'
    path=HERE/seed[key+'_checkpoint_path'];raw=path.read_text()
    assert sha(raw.encode())==seed[key+'_sha256']==START_SHA
    c2,s=k.restore(raw);assert c2==c and s.tick==s.cursor==START and ck(c,s)==raw
    previous=json.loads((path.parent/'result.json').read_text())
    assert previous['terminal_sha256']==START_SHA and previous['remaining_budget']==0 and previous['reason']=='BUDGET'
    result=dict(arm=ARM,source_checkpoint=str(path.relative_to(HERE)),start_checkpoint_sha256=START_SHA,start_tick=START,end_cap=START+BUDGET,tape_slice_sha256=seed['tape_slice_utf8_sha256'],budget=BUDGET,prior_candidate_calls=0)
    return pins,c,s,tape,result
def execute(source,authority):
    assert authority==AUTH
    pins,c,s,tape,prepared=prepare(source)
    OUT.mkdir(exist_ok=False) # never resume or rerun
    identity=dict(auth=AUTH,authorization_context='paired turnover continuation; exact prior endpoint and same input; no edits or replay',pins=pins,
                  initial=prepared,runner=sha(Path(__file__).read_bytes()),python=sys.version,
                  host_identity_sha256=sha(os.uname().nodename.encode()),budget=len(tape),chunk=CHUNK)
    emit(OUT/'identity.json',identity)
    start=ck(c,s);(OUT/'start.json').write_text(start)
    assert sha(start.encode())==START_SHA
    clock=time.monotonic();attempted=0;committed=0;reason='BUDGET';failure=None;segments=[]
    current=None;segment_first=None;segment_count=0;last_raw=start;logical=None
    attempts=(OUT/'attempts.jsonl').open('w',buffering=1)
    def finish_segment():
        nonlocal current,segment_count
        if current is None:return
        current.close()
        name=f'ledger_{segment_first:05d}.jsonl.gz'
        old=OUT/(name+'.partial')
        target=OUT/name;old.rename(target)
        segment=dict(file=name,first_tick=segment_first,count=segment_count,logical_sha256=logical.hexdigest(),
                     gzip_sha256=sha(target.read_bytes()),end_checkpoint_sha256=sha(last_raw.encode()))
        segments.append(segment)
        emit(OUT/'progress.json',dict(attempted=attempted,committed=committed,segments=segments))
        current=None;segment_count=0
    try:
        while s.tick<START+len(tape):
            if all(b.status==k.FREE for b in s.bodies):
                reason='EXTINCTION';break
            t=s.tick
            if current is None:
                segment_first=t;logical=hashlib.sha256();segment_count=0
                current=gzip.GzipFile(filename=str(OUT/f'ledger_{t:05d}.jsonl.gz.partial'),mode='wb',compresslevel=4,mtime=0)
            before=last_raw;token=tape[s.cursor-START]
            attempts.write(canon(dict(phase='attempt',tick=t,token=token,before_sha=sha(before.encode())))+'\n')
            attempted+=1
            out,event=k.advance(c,s,token) # sole candidate transition call
            after=ck(c,out)
            # Preserve full actual event, state and pre/post digests. Before
            # state is the previous row after or initial root, no information loss.
            record=dict(tick=t,before_sha=sha(before.encode()),after_sha=sha(after.encode()),after=k.state_image(out),event=event)
            raw=(canon(record)+'\n').encode();current.write(raw);logical.update(raw);segment_count+=1
            attempts.write(canon(dict(phase='return',tick=t,status=event['status'],after_sha=record['after_sha']))+'\n')
            if event['status']!='COMMIT':
                reason=event['status'];break
            assert out.tick==t+1 and out.cursor==s.cursor+1
            s=out;committed+=1;last_raw=after
            if committed%CHUNK==0:
                finish_segment()
                assert k.restore(last_raw)==(c,s)
                print('progress',s.tick,'continued',committed,'seconds',round(time.monotonic()-clock,1),'statuses',[b.status for b in s.bodies],flush=True)
        if all(b.status==k.FREE for b in s.bodies):reason='EXTINCTION'
    except BaseException as ex:
        reason='EXCEPTION';failure=repr(ex);raise
    finally:
        attempts.flush();os.fsync(attempts.fileno());attempts.close()
        finish_segment()
        (OUT/'end.json').write_text(last_raw)
        report=dict(reason=reason,failure=failure,attempted=attempted,committed=committed,segments=segments,
                    last_tick=s.tick,last_cursor=s.cursor,terminal_sha256=sha(last_raw.encode()),
                    elapsed_seconds=round(time.monotonic()-clock,3),remaining_budget=len(tape)-attempted,
                    run_id=AUTH,start_tick=START,counterfactual_calls=attempted if ARM=='intervened' else 0,natural_calls=attempted if ARM=='natural' else 0,old_native_calls=0)
        emit(OUT/'result.json',report)
        # Ledger digests are in manifest; hash attempt log and endpoints.
        ap=OUT/'attempts.jsonl';raw=ap.read_bytes()
        (OUT/'attempts.jsonl.gz').write_bytes(gzip.compress(raw,compresslevel=5,mtime=0))
        emit(OUT/'attempts_identity.json',dict(logical_sha256=sha(raw),gzip_sha256=sha((OUT/'attempts.jsonl.gz').read_bytes())))
        ap.unlink()
        print('terminal',reason,attempted,committed,'seconds',report['elapsed_seconds'],flush=True)

def main():
    global OUT,START_SHA,ARM
    authority=sys.argv[2];assert authority==AUTH
    auth=json.loads((HERE/'pair_turnover_authorization.json').read_text())
    assert auth['run_id']==AUTH and auth['max_each']==8192 and auth['max_total']==16384 and auth['user_message']=='继续下一步'
    seed=json.loads((HERE/'causal_g12_04/next_paired_turnover_seed.json').read_text())
    arms=[('natural',seed['factual_sha256']),('intervened',seed['counterfactual_sha256'])]
    for ARM,START_SHA in arms:prepare(sys.argv[1])
    PAIR.mkdir(exist_ok=False)
    emit(PAIR/'pair_identity.json',dict(run_id=AUTH,authorization=auth,runner_sha256=sha(Path(__file__).read_bytes()),seed_sha256=sha((HERE/'causal_g12_04/next_paired_turnover_seed.json').read_bytes()),arms=arms,maximum_calls=16384))
    for ARM,START_SHA in arms:
        OUT=PAIR/ARM
        execute(sys.argv[1],authority)
        r=json.loads((OUT/'result.json').read_text())
        assert r['reason'] in ('BUDGET','EXTINCTION'),r
    results={a:json.loads((PAIR/a/'result.json').read_text()) for a,_ in arms}
    emit(PAIR/'pair_result.json',dict(run_id=AUTH,arms={a:{k:r[k] for k in ('attempted','committed','reason','last_tick','terminal_sha256','remaining_budget','natural_calls','counterfactual_calls')} for a,r in results.items()},total_calls=sum(r['attempted'] for r in results.values()),maximum_calls=16384))
if __name__=='__main__':main()
