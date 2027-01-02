"""One fixed intervened branch from archived matching checkpoint. No natural rerun."""
import gzip,hashlib,json,os,sys,time
from pathlib import Path
import prepare_origin as p
import relative_kernel as k
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
OUT=HERE/'causal_g12_04'
AUTH='M1R-CAUSAL-G12-04-2724'
START=202740
START_SHA='c6597f9fbdec4040d6c8168380ae0447b17f868c58ae9720bb6c7250e5666292'
CHUNK=2048
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def emit(path,o):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w') as f:
        f.write(canon(o)+'\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def sf_image(raw):return json.loads(raw)["payload"]["state"]
def ck(c,s):
    return k.checkpoint(c,s)
def verify_pins():
    pins=json.loads((HERE/'causal_execution_pins.json').read_text())
    for name,h in pins['sources'].items():
        assert sha((ROOT/name).read_bytes())==h,name
    return pins
def prepare(source):
    pins=verify_pins()
    c,_,full_tape,result=p.prepare(source)
    seed=json.loads((HERE/'natural_continue_03/next_causal_seed.json').read_text())
    assert seed['status']=='ZERO_TRANSITION_MATCHED_CAUSAL_COMPARISON_PREPARED_NOT_AUTHORIZED'
    assert seed['cut_tick']==START and seed['end_tick']==205464 and seed['counterfactual_budget']==2724
    factual=canon(seed['factual_checkpoint']);raw=canon(seed['alternative_checkpoint'])
    assert sha(raw.encode())==START_SHA==seed['alternative_checkpoint_sha256']
    assert sha(factual.encode())==seed['factual_checkpoint_sha256']=='20301de31f36dc57481a03092b22c8e73c51182bc2814eddb2f6d9fff6d0dbe0'
    c2,s=k.restore(raw);c3,sf=k.restore(factual);assert c2==c3==c and s.tick==s.cursor==sf.tick==sf.cursor==START
    assert ck(c,s)==raw and ck(c,sf)==factual
    f=json.loads(factual);a=json.loads(raw);assert seed['edit']==dict(handle=[2,7],field=18,actual=28,prior=5)
    assert f['payload']['state']['bodies'][2]['epoch']==a['payload']['state']['bodies'][2]['epoch']==7
    z=f['payload']['state']['bodies'][2]['trits'];w=a['payload']['state']['bodies'][2]['trits']
    assert sum(z[90+i]*3**i for i in range(5))==28 and sum(w[90+i]*3**i for i in range(5))==5
    w[90:95]=z[90:95];assert f['payload']==a['payload']
    tape=full_tape[START-136976:205464-136976]
    assert len(tape)==2724 and sha(''.join(map(chr,tape)).encode())==seed['fixed_token_utf8_sha256']
    old=json.loads((HERE/'natural_continue_03/result.json').read_text())
    audit=json.loads((HERE/'natural_continue_03/audit_result.json').read_text())
    assert old['reason']=='BUDGET' and old['attempted']==old['committed']==68488 and old['remaining_budget']==0
    assert audit['status']=='FULL_CONTINUATION_LEDGER_RECONSTRUCTED' and audit['metrics']['verified_ticks']==68488
    # Require authenticated factual suffix, including exact cut and future tokens, before new call.
    dh=hashlib.sha256();n=0;found=False;last=None
    for seg in old['segments']:
        if seg['first_tick']+seg['count']<START:continue
        fp=HERE/'natural_continue_03'/seg['file'];assert sha(fp.read_bytes())==seg['gzip_sha256']
        logical=hashlib.sha256();count=0
        for line in gzip.open(fp,'rb'):
            logical.update(line);count+=1;row=json.loads(line)
            if row['tick']+1==START:
                assert row['after_sha']==seed['factual_checkpoint_sha256'] and row['after']==sf_image(factual)
                found=True;last=row['after_sha']
            if row['tick']>=START:
                assert found and row['before_sha']==last and row['tick']==START+n and row['event']['token']==tape[n]
                last=row['after_sha'];dh.update(line);n+=1
        assert count==seg['count'] and logical.hexdigest()==seg['logical_sha256']
    assert n==len(tape) and dh.hexdigest()==seed['factual_suffix_logical_sha256']
    assert last==seed['factual_terminal_sha256']==old['terminal_sha256']
    result=dict(result,alternative_checkpoint_sha256=START_SHA,factual_checkpoint_sha256=seed['factual_checkpoint_sha256'],
                start_tick=START,end_tick_cap=START+len(tape),intervention=seed['edit'],tape_slice_sha256=seed['fixed_token_utf8_sha256'],factual_suffix_sha256=dh.hexdigest())
    return pins,c,s,tape,result
def execute(source,authority):
    assert authority==AUTH
    pins,c,s,tape,prepared=prepare(source)
    OUT.mkdir(exist_ok=False) # never resume or rerun
    identity=dict(auth=AUTH,authorization_context='single-executor one matched intervened branch, no factual replay or natural continuation',pins=pins,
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
                    run_id=AUTH,start_tick=START,counterfactual_calls=attempted,natural_calls=0,old_native_calls=0)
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
