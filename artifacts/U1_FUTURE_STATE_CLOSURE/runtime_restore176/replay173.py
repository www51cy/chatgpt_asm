"""Finite restoration acceptance: replay archived §173 exactly once, no new candidate."""
import gzip,hashlib,json,sys,time,traceback
from pathlib import Path
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,restore_checkpoint,verify_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_waiting_source_writer import WaitingSourceWriterPool

def enc(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(data):return hashlib.sha256(data).hexdigest()
def load(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def write(path,x):
    p=path.with_suffix(path.suffix+'.tmp');p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8');p.replace(path)
def row(pool):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(pool.nodes.items())]
def restore_exact(cp,s):
    p=WaitingSourceWriterPool(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape'])
    # Exact inherited §163 assert_restore convention for the dynamic profile.
    p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only']
    restore_checkpoint(p,cp)
    assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
    rows,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='initial' if p._next_tick==0 else 'post_tick')
    assert [list(x) for x in memory_rows_to_matrix(rows)[1]]==[n.mem for _,n in sorted(p.nodes.items())]
    assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
    return p

def replay(root,out):
    manifest=load(root/'.bridge-manifest.json');assert manifest['complete'] and manifest['commit']=='00b74baffa088914f6ab38f3cb90ea5c247ca89a'
    for e in manifest['entries']:
        data=(root/e['path']).read_bytes();assert len(data)==e['size'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==e['sha'] and digest(data)==e['sha256'],e['path']
    raw=root/'artifacts/U1_FUTURE_STATE_CLOSURE/waiting_source_writer/run173';raw_checks={}
    for line in (raw/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split(None,1);p=raw/name;data=p.read_bytes() if p.exists() else gzip.decompress((raw/(name+'.gz')).read_bytes());assert digest(data)==sha,name;raw_checks[name]=sha
    start,end=load(raw/'start.json.gz'),load(raw/'end.json.gz');s=_decode(verify_checkpoint(start)['pool_state']);verify_checkpoint(end)
    assert start['payload']['next_tick']==0 and end['payload']['next_tick']==68488==s['budget']==len(s['_input_tape'])
    p=restore_exact(start,s);terminal=restore_exact(end,s)
    offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    archived_events=load(raw/'events.json.gz');assert set(archived_events)==set(offsets)
    assert json.loads(enc({k:getattr(terminal,k)[offsets[k]:] for k in offsets}))==archived_events
    out.mkdir(exist_ok=False)
    preflight=dict(kind='engineering runtime restoration acceptance, not a new candidate experiment',input_commit=manifest['commit'],source_tree=manifest['tree'],source_files=len(manifest['entries']),start=start['sha256'],end=end['sha256'],step_fn=start['payload']['step_fn_id'],mro=start['payload']['pool_mro'],raw_checks=raw_checks,max_steps=68488,stop='first mismatch or exactly 68488 original ticks',physics='unchanged',tape_sha256=start['payload']['input_tape_sha256'],manager_decision='one exact archived trajectory replay only; no new candidate or extended budget')
    write(out/'preflight.json',preflight)
    done=0;attempts=0;peak=0;states_hash=hashlib.sha256();expected_hash=hashlib.sha256();started=time.monotonic()
    status=dict(state='RUNNING',attempted=0,done=0);write(out/'status.json',status)
    try:
        with gzip.open(raw/'states.jsonl.gz','rt',encoding='utf-8') as control, gzip.open(out/'states.jsonl.gz','wt',encoding='utf-8') as actual,(out/'attempts.jsonl').open('x',encoding='utf-8',buffering=1) as journal:
            for tick in range(68488):
                expected_line=next(control);expected=json.loads(expected_line);assert expected[0]==tick
                before_slots=len(p.trace)+len(p.flow_events)
                journal.write(enc(['attempt',tick])+'\n');attempts+=1
                p.step(tick)
                journal.write(enc(['done',tick])+'\n');done+=1
                actual_row=[tick,row(p)];actual_line=enc(actual_row)+'\n';actual.write(actual_line)
                states_hash.update(actual_line.encode());expected_hash.update(expected_line.encode())
                if actual_row!=expected:
                    write(out/'mismatch.json',dict(tick=tick,expected=expected,actual=actual_row));raise AssertionError(f'first state mismatch at {tick}')
                peak=max(peak,len(p.trace)+len(p.flow_events)-before_slots);assert peak<=p.capacity and len(p.nodes)<=p.capacity
                if done%1024==0 or done==68488:
                    status=dict(state='RUNNING',attempted=attempts,done=done,peak_slots=peak,elapsed_seconds=round(time.monotonic()-started,3));write(out/'status.json',status);print(enc(status),flush=True)
            assert control.read()==''
        replayed=capture_checkpoint(p,run_id=end['payload']['run_id']);assert _canonical_bytes(replayed)==_canonical_bytes(end),'terminal full checkpoint mismatch'
        assert json.loads(enc({k:getattr(p,k)[offsets[k]:] for k in offsets}))==archived_events,'full event ledger mismatch'
        with gzip.open(out/'end.json.gz','wb') as f:f.write(_canonical_bytes(replayed))
        with gzip.open(out/'events.json.gz','wb') as f:f.write(_canonical_bytes({k:getattr(p,k)[offsets[k]:] for k in offsets}))
        with gzip.open(out/'attempts.jsonl.gz','wb') as f:f.write((out/'attempts.jsonl').read_bytes())
        assert digest((out/'attempts.jsonl').read_bytes())==raw_checks['attempts.jsonl'],'attempt ledger mismatch'
        (out/'attempts.jsonl').unlink()
        status=dict(state='PASS',attempted=attempts,done=done,peak_slots=peak,terminal_sha256=replayed['sha256'],states_logical_sha256=states_hash.hexdigest(),expected_states_logical_sha256=expected_hash.hexdigest(),states_serialization_equal=states_hash.hexdigest()==expected_hash.hexdigest(),full_event_ledger_equal=True,full_checkpoint_equal=True,attempts_equal=True,births=[r[:5] for r in archived_events['events'] if r[0]=='BIRTH'],elapsed_seconds=round(time.monotonic()-started,3));write(out/'status.json',status)
    except BaseException as e:
        status=dict(state='FAIL',attempted=attempts,done=done,peak_slots=peak,error=repr(e),traceback=traceback.format_exc(),elapsed_seconds=round(time.monotonic()-started,3));write(out/'status.json',status);print(enc(status),flush=True);raise
    finally:
        files=[x for x in out.iterdir() if x.is_file() and x.name!='SHA256SUMS'];(out/'SHA256SUMS').write_text(''.join(f'{digest(x.read_bytes())}  {x.name}\n' for x in sorted(files)))
    print(enc(status),flush=True)

if __name__=='__main__':replay(Path(sys.argv[1]),Path(sys.argv[2]))
