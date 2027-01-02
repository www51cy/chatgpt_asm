"""Three fixed G18 joint-source restoration branches, single executor, no factual replay."""
import gzip,hashlib,json,os,sys,time
from pathlib import Path
import prepare_origin as p
import relative_kernel as k
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
PAIR=HERE/'g18_joint_factorial_15'
OUT=None
ARM=None
AUTH='M1R-G18-JOINT-FACTORIAL-15-750'
START=324122
START_SHA=None
END=324372
ORDER=('restore_A','restore_B','restore_both')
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
    pins=json.loads((HERE/'g18_joint_factorial_pins.json').read_text())
    for name,h in pins['sources'].items():
        assert sha((ROOT/name).read_bytes())==h,name
    return pins
def prepare(source):
    pins=verify_pins()
    auth=json.loads((HERE/'g18_joint_factorial_authorization.json').read_text())
    assert auth['run_id']==AUTH and auth['max_total']==750 and auth['user_message']=='继续下一步'
    c,_,full_tape,result=p.prepare(source)
    F=HERE/'g18_joint_source_natural_14'
    seed=json.loads((HERE/'g18_joint_source_natural_14/next_g18_joint_factorial_seed.json').read_text())
    assert seed['status']=='ZERO_TRANSITION_G18_JOINT_FACTORIAL_PREPARED_NOT_AUTHORIZED'
    assert (seed['start'],seed['end'],seed['per_arm_budget'],seed['max_total'])==(START,END,250,750)
    factual=canon(seed['arms']['factual']['checkpoint']);raw=canon(seed['arms'][ARM]['checkpoint'])
    assert sha(raw.encode())==START_SHA==seed['arms'][ARM]['sha256']
    assert sha(factual.encode())==seed['arms']['factual']['sha256']
    c2,s=k.restore(raw);c3,sf=k.restore(factual)
    assert c2==c3==c and s.tick==s.cursor==sf.tick==sf.cursor==START
    assert ck(c,s)==raw and ck(c,sf)==factual
    f=json.loads(factual);a=json.loads(raw)
    fs=f['payload']['state']['bodies'];bs=a['payload']['state']['bodies']
    assert [x['status'] for x in fs]==[1,3,3] and [x['epoch'] for x in fs]==[9,9,10]
    assert fs[0]['parent']==[1,9]
    changes=[(0,38,'pending_field38',43,9),(1,5,'g17a_field5',3,36)]
    for slot,field,key,actual,restored in changes:
        z=fs[slot]['trits'];w=bs[slot]['trits'];i=field*5
        assert sum(z[i+h]*3**h for h in range(5))==actual
        desired=restored if ARM in (('restore_A','restore_both') if slot==0 else ('restore_B','restore_both')) else actual
        assert sum(w[i+h]*3**h for h in range(5))==desired==seed['arms'][ARM][key]
        w[i:i+5]=z[i:i+5]
    assert f['payload']==a['payload']
    tape=full_tape[seed['tape_start_offset']:seed['tape_end_exclusive']]
    assert len(tape)==250 and sha(''.join(map(chr,tape)).encode())==seed['tape_utf8_sha256']
    old=json.loads((F/'result.json').read_text());audit=json.loads((F/'audit_result.json').read_text())
    assert old['terminal_sha256']=='52eee09c18d1356379d745322e96aeccc1b64cffbc55fb3e642ba98ae37ac27f'
    assert old['reason']=='BUDGET' and old['attempted']==old['committed']==32372 and old['remaining_budget']==0
    assert audit['status']=='FULL_G18_JOINT_SOURCE_NATURAL_RECONSTRUCTION' and audit['verified_ticks']==32372
    dh=hashlib.sha256();n=0;found=False;last=None
    for seg in old['segments']:
        if seg['first_tick']+seg['count']<START or seg['first_tick']>=END:continue
        fp=F/seg['file'];assert sha(fp.read_bytes())==seg['gzip_sha256']
        logical=hashlib.sha256();count=0
        for line in gzip.open(fp,'rb'):
            logical.update(line);count+=1;row=json.loads(line)
            if row['tick']+1==START:
                assert row['after_sha']==seed['arms']['factual']['sha256'] and row['after']==sf_image(factual)
                found=True;last=row['after_sha']
            if START<=row['tick']<END:
                assert found and row['before_sha']==last and row['tick']==START+n and row['event']['token']==tape[n]
                last=row['after_sha'];dh.update(line);n+=1
        assert count==seg['count'] and logical.hexdigest()==seg['logical_sha256']
    assert n==len(tape) and dh.hexdigest()==seed['factual_suffix_sha256'] and last==seed['factual_end_sha256']
    result=dict(result,arm=ARM,alternative_checkpoint_sha256=START_SHA,factual_checkpoint_sha256=seed['arms']['factual']['sha256'],
                start_tick=START,end_tick_cap=END,intervention={q:seed['arms'][ARM][q] for q in ['pending_field38','g17a_field5']},tape_slice_sha256=seed['tape_utf8_sha256'],factual_suffix_sha256=dh.hexdigest())
    return pins,c,s,tape,result
def execute(source,authority):
    assert authority==AUTH
    pins,c,s,tape,prepared=prepare(source)
    OUT.mkdir(exist_ok=False) # never resume or rerun
    identity=dict(auth=AUTH,arm=ARM,authorization_context='single-executor three matched intervened branches in fixed order, no factual replay or natural continuation',pins=pins,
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
                    run_id=AUTH,arm=ARM,start_tick=START,counterfactual_calls=attempted,natural_calls=0,old_native_calls=0)
        emit(OUT/'result.json',report)
        # Ledger digests are in manifest; hash attempt log and endpoints.
        ap=OUT/'attempts.jsonl';raw=ap.read_bytes()
        (OUT/'attempts.jsonl.gz').write_bytes(gzip.compress(raw,compresslevel=5,mtime=0))
        emit(OUT/'attempts_identity.json',dict(logical_sha256=sha(raw),gzip_sha256=sha((OUT/'attempts.jsonl.gz').read_bytes())))
        ap.unlink()
        print('terminal',reason,attempted,committed,'seconds',report['elapsed_seconds'],flush=True)
def main(source,authority,prepare_only=False):
    global ARM,OUT,START_SHA
    assert authority==AUTH
    seed=json.loads((HERE/'g18_joint_source_natural_14/next_g18_joint_factorial_seed.json').read_text())
    for ARM in ORDER:
        START_SHA=seed['arms'][ARM]['sha256'];OUT=PAIR/ARM
        assert not OUT.exists()
        prepare(source)
    if prepare_only:return
    PAIR.mkdir(exist_ok=False)
    emit(PAIR/'pair_identity.json',dict(run_id=AUTH,order=ORDER,budget=750,source=sha(Path(source).read_bytes()),runner=sha(Path(__file__).read_bytes()),authority=sha((HERE/'g18_joint_factorial_authorization.json').read_bytes()),pins=sha((HERE/'g18_joint_factorial_pins.json').read_bytes()),fact_replay=0,natural_calls=0))
    reports={}
    try:
        for ARM in ORDER:
            START_SHA=seed['arms'][ARM]['sha256'];OUT=PAIR/ARM
            print('ARM',ARM,flush=True)
            execute(source,authority)
            r=json.loads((OUT/'result.json').read_text());reports[ARM]=r
            assert r['reason']=='BUDGET' and r['attempted']==r['committed']==250
    finally:
        for arm in ORDER:
            path=PAIR/arm/'result.json'
            if path.exists():reports[arm]=json.loads(path.read_text())
        emit(PAIR/'pair_result.json',dict(run_id=AUTH,arms=reports,attempted=sum(r['attempted'] for r in reports.values()),committed=sum(r['committed'] for r in reports.values()),remaining_budget=750-sum(r['attempted'] for r in reports.values()),natural_calls=0,fact_replay=0,complete=len(reports)==3 and all(r['committed']==250 for r in reports.values())))
if __name__=='__main__':
    assert sys.argv[1] in ('prepare-only','execute')
    main(sys.argv[2],sys.argv[3],sys.argv[1]=='prepare-only')
