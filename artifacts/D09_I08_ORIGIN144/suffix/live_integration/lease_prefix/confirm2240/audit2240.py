"""Separate SQLite and byte verifier. No resident, controller or candidate imports."""
import json,sqlite3,base64,hashlib,gzip,tempfile,statistics
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
def h(b):return hashlib.sha256(b).hexdigest()
def read(p):return Path(p).read_bytes()
def dbread(p):
    c=sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    assert c.execute('pragma integrity_check').fetchall()==[('ok',)]
    t={n:list(c.execute('select * from '+n+' order by rowid')) for n, in c.execute("select name from sqlite_master where type='table'")}
    c.close()
    return t
b=gzip.decompress(read('evidence.json.gz'))
assert h(b)==read('SHA256SUMS').decode().split()[0]
x=json.loads(b);raw=x['raw']
for p,d in x['meta']['hashes'].items():assert h(read(p))==d
def load(k):return json.loads(raw[k])
db='authority/ledger.db';obs='writer/obs/000000002240.unit'
s=Path('source');g=Path('2244')/db
inv={str(p.relative_to(s)):h(p.read_bytes()) for p in s.rglob('*') if p.is_file()}
assert inv==load('original.json')==load('final.json')
assert inv[db]=='eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53'
assert h(read(g))=='81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
gold=dbread(g);expected=dbread(s/db)
req,=[r for r in gold['requests'] if r[:2]==('obs','observe-2240')]
binding,=[r for r in gold['obs'] if r[0]==2240]
token=json.loads(req[3])['token']
i,u,_,z,rev=expected['units'][-1]
assert (i,rev,token['unit'])==(2240,4610,u) and binding==(2240,inv[obs],u,4611)
assert (2240,u,inv[obs]) in expected['issued']
(k,n,a,v),=expected['runs'];assert (n,a,v)==(2240,2227,4610)
assert token==dict(u=n,a=a,v=v+1,unit=u,archive=expected['archives'][-1][2],locked=False)
expected['runs']=[(k,n,a,v+1)]
expected['requests'].append(req);expected['obs'].append(binding)
(endhash,(size,delta)),=x['pages'].items()
end=bytearray(read(s/db));end.extend(bytes(size-len(end)))
for j,b in delta.items():end[int(j):int(j)+4096]=base64.b64decode(b)
assert h(end)==endhash
journal=base64.b64decode(x['journal'])
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'ledger.db';p.write_bytes(end)
    assert dbread(p)==expected
    p.write_bytes(read(s/db));Path(str(p)+'-journal').write_bytes(journal)
    c=sqlite3.connect(p);assert c.execute('select rev from runs').fetchall()==[(4610,)]
    c.close();assert dbread(p)==dbread(s/db)
stats={};success=0
for arm in ['V2a','Pa','Pb','V2b','before','after','missing','wrong']:
    def get(n):return load(arm+'/'+n)
    crash=arm in ['before','after'];bad=arm in ['missing','wrong']
    start=inv.copy()
    if arm=='missing':del start[obs]
    if arm=='wrong':
        b=bytearray(read(s/obs));b[-1]^=1;start[obs]=h(b)
    assert get('start.json')==start
    final=start if bad else {**start,db:endhash}
    assert get('end.json')==final
    if crash:
        assert get('stage.json')['entries']==[]
        assert get('crash.json')==({**start,db+'-journal':h(journal)} if arm=='before' else final)
    for phase in (['first','reopen'] if crash else ['first']):
        killed=crash and phase=='first'
        committed=arm=='after' and phase=='reopen'
        assert get(phase+'.rc')==(-9 if killed else 0)
        rows=list(map(json.loads,raw[arm+'/'+phase+'.jsonl'].splitlines()))
        assert [r['label'] for r in rows]==(['cold','armed'] if killed else ['cold','observe']+([] if bad else ['retry']))
        for j,r in enumerate(rows):
            ready=committed or (j>0 and not bad and not killed)
            t=token if ready else dict(token,v=v)
            assert r['state']==t and r['head']==dict(index=i,digest=u,state=z)
            assert (r['auths'],r['advances'],r['workers'],r['sealed'],r['changes'])==(1,0,134,2239+ready,3*int(ready and not committed))
            if not j:assert r['result']==dict(token=t,status='READY' if ready else 'OBSERVATION_INCOMPLETE')
            elif killed:assert r['cut']==arm
            elif bad:
                assert 'result' not in r
                assert r['error'][0]=='FileNotFoundError' if arm=='missing' else r['error']==['ValueError','issued identity']
            else:
                assert r['result']==dict(receipt=json.loads(req[3]),token=t,status='READY')
                success+=1
        if not crash and not bad:
            assert rows[1]['reads']==(2176 if arm.startswith('V2') else 0)
            stats[arm]=[r['ns']/1e6 for r in rows]
def ratio(f):
    def avg(k):return statistics.mean(f(a) for name,a in stats.items() if name.startswith(k))
    return round(avg('V2')/avg('P'),4)
print(json.dumps(dict(original_files=len(inv),tables={k:len(v) for k,v in expected.items()},end_sha256=endhash,
    receipt_sha256=h(req[3]),matched_returns=success,changed_pages=len(delta),journal_bytes=len(journal),
    cold_observe_retry_ms=stats,observe_ratio=ratio(lambda a:a[1]),sum_ratio=ratio(sum)),indent=2))
