"""One fixed continuous natural segment from authenticated stage-02 terminal. No reset, same physical source."""
import gzip,hashlib,json,os,sys,time
from pathlib import Path
import prepare_origin as p
import relative_kernel as k
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
OUT=HERE/'natural_continue_03'
AUTH='M1R-NATURAL-ORG-03-68488'
START=136976
START_SHA='ecf2b8a43c59458f6447eeaf3b558beea95793eb7a3c5e4fdccf7cfe95c83d65'
CHUNK=2048
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def emit(path,o):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w') as f:
        f.write(canon(o)+'\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def ck(c,s):
    return k.checkpoint(c,s)
def verify_pins():
    pins=json.loads((HERE/'organization_execution_pins.json').read_text())
    for name,h in pins['sources'].items():
        assert sha((ROOT/name).read_bytes())==h,name
    return pins
def prepare(source):
    pins=verify_pins()
    c,_,tape,result=p.prepare(source) # zero-step input and physical pins only
    raw=(HERE/'natural_continue_02/end.json').read_text()
    assert sha(raw.encode())==START_SHA
    c2,s=k.restore(raw);assert c2==c and s.tick==s.cursor==START
    assert ck(c,s)==raw
    assert len(tape)==68488
    old=json.loads((HERE/'natural_continue_02/result.json').read_text())
    assert old['reason']=='BUDGET' and old['committed']==old['attempted']==68488 and old['last_tick']==START and old['remaining_budget']==0
    audit=json.loads((HERE/'natural_continue_02/audit_result.json').read_text())
    assert audit['status']=='FULL_CONTINUATION_LEDGER_RECONSTRUCTED' and audit['metrics']['verified_ticks']==68488 and audit['end_tick']==START
    result=dict(result,continuation_checkpoint_sha256=START_SHA,start_tick=START,input_period='one exact repeat of original 68488 Unicode scalars, no claim of independent information',end_tick_cap=START+len(tape))
    return pins,c,s,tape,result
def execute(source,authority):
    assert authority==AUTH
    pins,c,s,tape,prepared=prepare(source)
    OUT.mkdir(exist_ok=False) # never resume or rerun
    identity=dict(auth=AUTH,authorization_context='single-executor continuation of prior authenticated terminal; one fixed original-input period, no reset',pins=pins,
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
                    run_id=AUTH,start_tick=START,natural_calls=attempted,old_native_calls=0)
        emit(OUT/'result.json',report)
        # Ledger digests are in manifest; hash attempt log and endpoints.
        ap=OUT/'attempts.jsonl';raw=ap.read_bytes()
        (OUT/'attempts.jsonl.gz').write_bytes(gzip.compress(raw,compresslevel=5,mtime=0))
        emit(OUT/'attempts_identity.json',dict(logical_sha256=sha(raw),gzip_sha256=sha((OUT/'attempts.jsonl.gz').read_bytes())))
        ap.unlink()
        print('terminal',reason,attempted,committed,'seconds',report['elapsed_seconds'],flush=True)
if __name__=='__main__':
    if sys.argv[1]=='prepare-only':
        _,c,s,tape,result=prepare(sys.argv[2]);print(canon(result))
    elif sys.argv[1]=='execute':
        execute(sys.argv[2],sys.argv[3])
    else:raise SystemExit('invalid mode')
