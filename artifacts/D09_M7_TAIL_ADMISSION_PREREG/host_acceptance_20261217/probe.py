"""Non-ASM host fixture. Writes only into the given new test directory."""
import argparse, hashlib, json, os, pathlib, time, resource, sqlite3, sys

def emit(p, data):
    with p.open('a', encoding='utf-8') as f:
        f.write(json.dumps(data,sort_keys=True)+'\n'); f.flush(); os.fsync(f.fileno())

def run(out, seconds):
    out.mkdir(exist_ok=False); start=time.monotonic(); pid=os.getpid(); boot=pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    emit(out/'heartbeat.jsonl', {'kind':'start','pid':pid,'boot_id':boot,'wall_ns':time.time_ns(),'seconds':seconds})
    db=sqlite3.connect(out/'fixture.db'); db.execute('pragma journal_mode=DELETE'); db.execute('pragma synchronous=EXTRA'); db.execute('create table checks(i integer primary key,digest text not null)'); db.commit(); h=b'host-fixture-v1'
    for i in range(1,seconds+1):
        for _ in range(10000): h=hashlib.sha256(h).digest()
        db.execute('insert into checks values(?,?)',(i,h.hex())); db.commit()
        emit(out/'heartbeat.jsonl', {'kind':'step','i':i,'digest':h.hex(),'elapsed_s':round(time.monotonic()-start,6),'wall_ns':time.time_ns()})
        time.sleep(max(0,start+i-time.monotonic()))
    integrity=db.execute('pragma integrity_check').fetchone()[0]; db.close()
    result={'kind':'complete','seconds':seconds,'elapsed_s':round(time.monotonic()-start,6),'pid':pid,'digest':h.hex(),'integrity':integrity,'rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    emit(out/'heartbeat.jsonl',result); (out/'result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n'); print(json.dumps(result),flush=True)

def verify(out):
    logs=[json.loads(x) for x in (out/'heartbeat.jsonl').read_text().splitlines()]; steps=[x for x in logs if x['kind']=='step']; h=b'host-fixture-v1'; expected=[]
    for i,x in enumerate(steps,1):
        for _ in range(10000): h=hashlib.sha256(h).digest()
        assert x['i']==i and x['digest']==h.hex(); expected.append((i,h.hex()))
    db=sqlite3.connect((out/'fixture.db').resolve().as_uri()+'?mode=ro',uri=True); rows=db.execute('select * from checks order by i').fetchall(); integrity=db.execute('pragma integrity_check').fetchone()[0];db.close(); assert rows[:len(expected)]==expected and len(rows) in (len(expected),len(expected)+1)
    result={'steps':len(steps),'db_rows':len(rows),'integrity':integrity,'complete':logs[-1]['kind']=='complete','last_elapsed_s':logs[-1].get('elapsed_s',0),'pid':logs[0]['pid'],'pid_exists':pathlib.Path('/proc',str(logs[0]['pid'])).exists(),'digest':h.hex()}; print(json.dumps(result,sort_keys=True));return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['run','verify']);p.add_argument('path',type=pathlib.Path);p.add_argument('--seconds',type=int,default=10);a=p.parse_args();run(a.path,a.seconds) if a.mode=='run' else verify(a.path)
