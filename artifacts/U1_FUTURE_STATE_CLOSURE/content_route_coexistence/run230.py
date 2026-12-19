"""§230 single independent original-start run; unchanged §229 machine physics."""
import os, time
from run229 import *
import run229 as oldrun
O=T/'run230'
RUN='230-content-route-coexistence'

def exact230(cp,cls):
    s=_decode(verify_checkpoint(cp)['pool_state']);p=new(cls,s)
    assert type(s['pair_only']) is bool
    p.pair_only=s['pair_only']
    restore_checkpoint(p,cp)
    assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp
    return p

# Explicitly import private checkpoint helpers (star import excludes them).
from checkpoint import _decode,_canonical_bytes

def atomic(path,b):
    tmp=path.with_name(path.name+'.tmp')
    with tmp.open('wb') as f:
        f.write(b);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    fd=os.open(path.parent,os.O_RDONLY);os.fsync(fd);os.close(fd)

def save(name,obj):
    atomic(O/(name+'.gz'),gzip.compress(_canonical_bytes(obj),compresslevel=5,mtime=0))

def seal(p,name):
    p.input_tape_sha256
    cp=capture_checkpoint(p,run_id=RUN)
    save(name,cp)  # preserve first; then independently validate disk bytes and matrix
    disk=load(O/(name+'.gz'));assert disk==cp
    m,_=capture_node_tables(p,run_id=RUN,tick=p._next_tick,phase='post_tick' if p._next_tick else 'initial')
    u,x=memory_rows_to_matrix(m);assert u==tuple(r[0] for r in rows(p)) and x==tuple(tuple(r[3]) for r in rows(p))
    assert capture_checkpoint(p,run_id=RUN)==cp
    exact230(disk,type(p))
    return cp

def preflight():
    for r in json.loads((T/'source_identities229.json').read_text()):
        b=(ROOT/r['path']).read_bytes();assert H(b)==r['sha256'] and len(b)==r['size']
        assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==r['sha']
    p,cp,hits=oldrun.check_inputs()
    prev=load(T/'run229/start.json.gz');assert cp==prev
    end=load(A/'end.json.gz');exact230(end,CoexistingBranchPool)
    print(json.dumps({'old_start':cp['sha256'],'new_start':capture_checkpoint(p,run_id=RUN)['sha256'],'archived_end_restore':end['sha256'],'opportunities':len(hits)}),flush=True)
    return p

def main230():
    p=preflight()
    if len(sys.argv)>1 and sys.argv[1]=='preflight':return
    proto=json.loads((T/'PREREG230.json').read_text())
    assert proto['runner_sha256']==H(Path(__file__).read_bytes()) and proto['candidate_sha256']==H((ROOT/'engineering/candidates/u1_content_route_coexistence.py').read_bytes())
    assert proto['start_sha256']==capture_checkpoint(p,run_id=RUN)['sha256'] and proto['budget']==p.budget==68488
    O.mkdir(exist_ok=False);seal(p,'start.json');ts=time.monotonic()
    with gzip.open(T/'run229/states.jsonl.gz','rt') as prior,gzip.open(A/'states.jsonl.gz','rt') as ref:
        for lo in range(0,p.budget,8192):
            hi=min(lo+8192,p.budget);d=O/f'seg{lo:05d}_{hi:05d}';d.mkdir()
            with gzip.GzipFile(filename=str(d/'states.jsonl.gz'),mode='wb',mtime=0) as st,gzip.GzipFile(filename=str(d/'attempts.jsonl.gz'),mode='wb',mtime=0) as at:
                for t in range(lo,hi):
                    at.write(enc(['attempt',t])+b'\n');at.flush();p.step(t);now=rows(p);st.write(enc([t,now])+b'\n');at.write(enc(['done',t])+b'\n');assert len(now)<=3
                    bt,_=json.loads(next(ref));assert bt==t
                    if t<8192:assert json.loads(enc([t,now]))==json.loads(next(prior)),t
            cp=seal(p,f'checkpoint{hi}.json')
            atomic(d/'COMMITTED.json',enc({'lo':lo,'hi':hi,'checkpoint':cp['sha256']})+b'\n')
            print(hi,'births',sum(e[0]=='BIRTH' for e in p.events),'routes',len(p.content_route_events),'seconds',round(time.monotonic()-ts,2),flush=True)
    assert p._next_tick==proto['budget']
    # End checkpoint already sealed and validated at final boundary.
    save('events.json',{k:v for k,v in vars(p).items() if isinstance(v,list)})
    atomic(O/'SHA256SUMS', ''.join(H(gzip.decompress(q.read_bytes()) if q.suffix=='.gz' else q.read_bytes())+'  '+str(q.relative_to(O).with_suffix('') if q.suffix=='.gz' else q.relative_to(O))+'\n' for q in sorted(O.rglob('*')) if q.is_file() and q.name!='SHA256SUMS').encode())
if __name__=='__main__':main230()
