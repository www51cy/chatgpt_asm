"""Independent D review from repo root. No production database or machine call."""
import csv, json, sqlite3, hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
D=Path('design')
def read(f):return json.loads((D/f).read_bytes())
def table(f):
    with (D/f).open() as stream:return list(csv.DictReader(stream))
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
alloc=table('D08_SYSTEM_ALLOCATION.csv')
choices=table('D08_D05_D09_DECISIONS.csv')
ids={f'{t}{i:02}' for t,n in [('R',17),('P',12),('M',10)] for i in range(1,n+1)}
assert len(alloc)==39 and {r['id'] for r in alloc}==ids
assert len(choices)==11 and len({r['decision_id'] for r in choices})==11
for r in choices:assert set(r['requirements_contracts'].split(';'))<=ids
assert all(r['implementation_owner'] for r in alloc+choices)
changed=sorted({r['source_path'] for r in alloc+choices if blob(Path(r['source_path']).read_bytes())!=r['source_blob']})
# Compare the documented key with a single accepted binding. Not a service implementation.
db=sqlite3.connect(':memory:')
counts=[]
for i,key in enumerate(['run_id,idx,spec,digest','run_id,idx,spec']):
    db.execute(f'CREATE TABLE t{i}(run_id TEXT NOT NULL,idx INTEGER NOT NULL,spec TEXT NOT NULL,digest BLOB NOT NULL,PRIMARY KEY({key}))')
    for b in (b'first',b'other'):
        try:db.execute(f'INSERT INTO t{i} VALUES(?,?,?,?)',('r',1,'required',hashlib.sha256(b).digest()))
        except sqlite3.IntegrityError:assert i==1 and b==b'other'
    counts.append(db.execute(f'SELECT count(*) FROM t{i}').fetchone()[0])
assert counts==[2,1]
# The U/A frontiers alone cannot distinguish these continuations.
def ready(d,u,required,authenticated):
    return d==u and required<=authenticated
continuations=[ready(1,1,{1},seen) for seen in (set(),{1})]
assert continuations==[False,True]
r=read('verified_d04_word.json')
assert hashlib.sha256(json.dumps(r['sources'],separators=(',',':')).encode()).hexdigest()==r['candidate']
assert all(hashlib.sha256((D/f).read_bytes()).hexdigest()==v for f,v in r['sources'].items())
print(json.dumps(dict(allocation=len(ids),choices=len(choices),different_from_historical=changed,
                     sqlite_key_rows=counts,required_next=continuations,source_count=len(r['sources']),
                     reference=r['engine'],candidate=r['candidate']),indent=2))
