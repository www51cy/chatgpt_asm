"""Single natural G18 distinct producer joint-source continuation; fixed previous endpoint."""
import gzip,hashlib,json,os,sys,time
from pathlib import Path
import prepare_origin as p
import relative_kernel as k
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
OUT=HERE/'g18_joint_source_natural_14'
AUTH='M1R-G18-JOINT-SOURCE-14-32372'
START=295490
CHUNK=2048
BUDGET=32372
START_SHA='a8ad4fb28c54c4f183b7f201bc0325db116203769d234167d39ec0711f10ede7'
ARM='natural'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def emit(path,o):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w') as f:
        f.write(canon(o)+'\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def ck(c,s):return k.checkpoint(c,s)
def prepare(source):
    pins=json.loads((HERE/'g18_joint_source_pins.json').read_text())
    for name,h in pins['sources'].items():assert sha((ROOT/name).read_bytes())==h,name
    auth=json.loads((HERE/'g18_joint_source_authorization.json').read_text())
    assert auth['run_id']==AUTH and auth['max_total']==BUDGET and auth['user_message']=='继续下一步'
    c,_,tape,_=p.prepare(source)
    seed=json.loads((HERE/'g17_continuity_causal_13/next_g18_joint_source_natural_seed.json').read_text())
    assert seed['start']==START and seed['end_cap']==START+BUDGET==327862 and seed['budget']==BUDGET
    assert seed['input_parts']==[dict(cycle=5,start=21538,end=53910)]
    tape=tape[21538:53910]
    assert len(tape)==BUDGET and sha(''.join(map(chr,tape)).encode())==seed['tape_slice_utf8_sha256']
    path=(HERE/'g17_continuity_causal_13'/seed['checkpoint_path']).resolve();raw=path.read_text()
    assert sha(raw.encode())==seed['checkpoint_sha256']==START_SHA
    c2,s=k.restore(raw);assert c2==c and s.tick==s.cursor==START and ck(c,s)==raw
    previous=json.loads((path.parent/'result.json').read_text())
    assert previous['terminal_sha256']==START_SHA and previous['remaining_budget']==0 and previous['reason']=='BUDGET'
    assert [(i,b.epoch) for i,b in enumerate(s.bodies) if b.status]==[(0,8),(1,9),(2,10)]
    assert [b.born+c.ttl+1 for b in s.bodies]==[323766,331141,332091]
    assert [b.status for b in s.bodies]==[2,2,3] and len(seed["exact_sole_producer_versions_alive_at_cut"])==72
    assert seed['status']=='ZERO_TRANSITION_G18_DISTINCT_WRITER_JOINT_BIRTH_OWN_USE_PREPARED_NOT_AUTHORIZED'
    assert seed["candidate_sha256"]==p.CANDIDATE and seed["native_calls"]==0 and not seed["authorized"]
    result=dict(arm=ARM,source_checkpoint=str(path.relative_to(HERE)),start_checkpoint_sha256=START_SHA,start_tick=START,end_cap=START+BUDGET,tape_slice_sha256=seed['tape_slice_utf8_sha256'],budget=BUDGET,prior_candidate_calls=0)
    return pins,c,s,tape,result
def execute(source,authority):
    assert authority==AUTH
    pins,c,s,tape,prepared=prepare(source)
    OUT.mkdir(exist_ok=False) # never resume or rerun
    identity=dict(auth=AUTH,authorization_context='single natural continuation of exact G18 distinct-producer joint-use proposal; same original cycle five input, no edits or replay',pins=pins,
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


if __name__=='__main__':
    if sys.argv[1]=='prepare-only':prepare(sys.argv[2])
    else:execute(sys.argv[1],sys.argv[2])
