"""Read-only M5 audit: reuse pinned M4 algorithms, verify unchanged prefix and all new observations."""
import json,sqlite3,sys
from pathlib import Path
from extend import configure,START,END,WIDTH,DB_SHA,inventory,old,HERE
from run_origin64 import H,J,ROOT,RUN,EPOCH,KIND

def bound(name,sha):
    p=HERE.parent/'m4'/name;raw=p.read_bytes();assert H(raw)==sha
    ns={'__name__':'m5_bound_audit','__file__':str(p)}
    exec(compile(raw,str(p),'exec'),ns)
    ns.update(configure=configure,BUDGET=END)
    return ns

def shard(base,lo,hi,out):
    # Original shard routine, with only terminal tuple and upper bound updated.
    p=HERE.parent/'m4/audit_observation_range.py';raw=p.read_bytes();assert H(raw)=='06aee2c25406e041711258a9b67b37509073ae0d03484ca5055d2fc356d98316'
    s=raw.decode();a="assert db.execute('select u,a,rev from runs').fetchone()==(BUDGET,BUDGET,2240)";assert s.count(a)==1
    s=s.replace(a,"u,a,v=db.execute('select u,a,rev from runs').fetchone();assert hi<=u==a<=BUDGET and v==2*u+u//17")
    ns={'__name__':'m5_shard','__file__':str(p)};exec(compile(s,str(p),'exec'),ns);ns.update(configure=configure,BUDGET=END)
    ns['audit'](base,lo,hi,out)

def audit(base,source,out,shards):
    p=HERE.parent/'m4/audit_complete.py';raw=p.read_bytes();assert H(raw)=='349b96150c649c00e3cad41c4aabbc5d60bcedd1b3591b582df09c694ab0e752'
    s=raw.decode()
    for a,b in [("base/'plain.json'","base/'reference128.json'"),("(BUDGET,BUDGET,2240)","(BUDGET,BUDGET,4480)"),("len(mans)==64","len(mans)==128")]:
        assert s.count(a)==1;s=s.replace(a,b)
    ns={'__name__':'m5_audit','__file__':str(p)};exec(compile(s,str(p),'exec'),ns);ns.update(configure=configure,BUDGET=END)
    old_db=source/'integrated/authority/ledger.db';new_db=base/'integrated/authority/ledger.db';assert H(old_db.read_bytes())==DB_SHA
    original=inventory(source);current=inventory(base);mutable='integrated/authority/ledger.db'
    assert all(current.get(k)==h for k,h in original.items() if k!=mutable)
    with sqlite3.connect(old_db.as_uri()+'?mode=ro',uri=True) as a,sqlite3.connect(new_db.as_uri()+'?mode=ro',uri=True) as b:
        assert a.execute('select k from runs').fetchall()==b.execute('select k from runs').fetchall()
        counts={}
        for table in ('issued','units','archives','obs','requests'):
            rows=a.execute(f'select * from {table}').fetchall();new=set(b.execute(f'select * from {table}').fetchall());assert all(r in new for r in rows);counts[table]=len(rows)
    ns['audit'](base,out,shards)
    (out/'prefix.json').write_text(json.dumps(dict(source_files=len(original),unchanged_files=len(original)-1,mutable=mutable,unchanged_authority_rows=counts,authority_key_exact=True),indent=2)+'\n')
if __name__=='__main__':
    if sys.argv[1]=='shard':shard(Path(sys.argv[2]).resolve(),int(sys.argv[3]),int(sys.argv[4]),Path(sys.argv[5]).resolve())
    elif sys.argv[1]=='complete':audit(*map(lambda x:Path(x).resolve(),sys.argv[2:]))
    else:raise ValueError('mode')
