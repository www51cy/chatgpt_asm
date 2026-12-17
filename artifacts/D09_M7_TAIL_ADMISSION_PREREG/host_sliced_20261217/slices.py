"""Synthetic deterministic state-continuation fixture; no ASM imports or state access."""
import hashlib,json,os,sqlite3,sys,time,resource,fcntl
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
N=180; WIDTH=18; ROUNDS=10000; ROOT=b'host-fixture-v1'
def need(x,msg):
    if not x:raise ValueError(msg)
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    fd=os.open(p.parent,os.O_RDONLY);os.fsync(fd);os.close(fd)
def step(h):
    for _ in range(ROUNDS):h=hashlib.sha256(h).digest()
    return h
def run(d,k):
    need(1<=k<=10,'slice range'); start=time.monotonic(); cpu=time.process_time()
    if k==1:d.mkdir(exist_ok=False)
    with (d/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        need(not (d/'IN_PROGRESS').exists(),'interrupted prior slice')
        db=sqlite3.connect(d/'state.db');db.execute('pragma journal_mode=DELETE');db.execute('pragma synchronous=EXTRA')
        if k==1:
            db.executescript('create table units(i integer primary key,digest text not null); create table cuts(k integer primary key,end_i integer not null,digest text not null);');db.commit()
        u=(k-1)*WIDTH; rows=db.execute('select i,digest from units order by i').fetchall(); cuts=db.execute('select k,end_i,digest from cuts order by k').fetchall()
        need([r[0] for r in rows]==list(range(1,u+1)) and [r[0] for r in cuts]==list(range(1,k)),'not the next clean boundary')
        for j,e,v in cuts:need(e==j*WIDTH and rows[e-1][1]==v,'cut binding')
        h=bytes.fromhex(rows[-1][1]) if rows else ROOT; before=h.hex()
        write(d/'IN_PROGRESS',J({'slice':k,'start':u,'before':before})); emitted=[]
        for i in range(u+1,u+WIDTH+1):
            h=step(h);db.execute('insert into units values(?,?)',(i,h.hex()));db.commit();emitted.append({'i':i,'digest':h.hex()})
            time.sleep(max(0,start+i-u-time.monotonic()))
        db.execute('insert into cuts values(?,?,?)',(k,u+WIDTH,h.hex()));db.commit();need(db.execute('pragma integrity_check').fetchone()==('ok',),'integrity');db.close()
        elapsed=time.monotonic()-start
        rec={'slice':k,'pid':os.getpid(),'start':u,'end':u+WIDTH,'before':before,'after':h.hex(),'elapsed_s':round(elapsed,6),'cpu_s':round(time.process_time()-cpu,6),'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'unit_rows':emitted}
        write(d/f'slice-{k:02}.json',J(rec));(d/'IN_PROGRESS').unlink(); fd=os.open(d,os.O_RDONLY);os.fsync(fd);os.close(fd)
        print(json.dumps({a:b for a,b in rec.items() if a!='unit_rows'},sort_keys=True),flush=True)
def verify(d):
    start=time.monotonic();h=ROOT;ref=[]
    for i in range(1,N+1):h=step(h);ref.append((i,h.hex()))
    ref_elapsed=time.monotonic()-start
    db=sqlite3.connect((d/'state.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True);actual=db.execute('select * from units order by i').fetchall();cuts=db.execute('select * from cuts order by k').fetchall();integrity=db.execute('pragma integrity_check').fetchone()[0];db.close()
    need(actual==ref and integrity=='ok','continuous reference mismatch');need(cuts==[(k,k*WIDTH,ref[k*WIDTH-1][1]) for k in range(1,11)],'cut mismatch')
    logs=[json.loads((d/f'slice-{k:02}.json').read_bytes()) for k in range(1,11)];need(not (d/'IN_PROGRESS').exists(),'open slice');need([r['slice'] for r in logs]==list(range(1,11)),'slice sequence');need(len({r['pid'] for r in logs})==10,'separate process identity')
    for k,r in enumerate(logs,1):
        u=(k-1)*WIDTH;need(r['start']==u and r['end']==u+WIDTH and r['before']==(ref[u-1][1] if u else ROOT.hex()) and r['after']==ref[u+WIDTH-1][1],'state chain');need([(v['i'],v['digest']) for v in r['unit_rows']]==ref[u:u+WIDTH],'actual unit chain');need(r['elapsed_s']<20,'slice wall budget')
    total=sum(r['elapsed_s'] for r in logs);need(total>=180,'wall duration');out={'status':'PASS_SYNTHETIC_SLICED','slices':10,'matched_units':180,'matched_cuts':10,'distinct_processes':10,'elapsed_total_s':round(total,6),'elapsed_max_s':max(r['elapsed_s'] for r in logs),'cpu_total_s':round(sum(r['cpu_s'] for r in logs),6),'reference_compute_s':round(ref_elapsed,6),'final_digest':ref[-1][1],'integrity':integrity,'state_db_sha256':H((d/'state.db').read_bytes()),'machine_advances':0,'slice_times':[r['elapsed_s'] for r in logs]};print(json.dumps(out,sort_keys=True,indent=2));return out
if __name__=='__main__':
    cmd=sys.argv[1];d=Path(sys.argv[2]);run(d,int(sys.argv[3])) if cmd=='run' else verify(d)
