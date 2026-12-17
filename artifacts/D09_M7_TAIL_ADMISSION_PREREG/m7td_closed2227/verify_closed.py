"""Verify exact zero-advance closure, read-only. Usage: source final evidence_dir."""
import sys,sqlite3,json,hashlib,gzip
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def inventory(p):return {str(x.relative_to(p)):H(x.read_bytes()) for x in p.rglob('*') if x.is_file()}
def dirs(p):return sorted(str(x.relative_to(p)) for x in p.rglob('*') if x.is_dir())
def main(source,final,evidence):
    old=json.loads((evidence/'inventory.json').read_bytes());a=inventory(source);b=inventory(final)
    assert a==old['files'] and dirs(source)==old['dirs'] and len(a)==2325
    assert not (final/'RECOVERY_IN_PROGRESS.json').exists()
    assert b['IN_PROGRESS.json']==a['IN_PROGRESS.json']
    assert b['inherited_FAILURE.json']==a['inherited_FAILURE.json']
    changes=sorted(k for k in b if a.get(k)!=b[k]);removed=sorted(a.keys()-b.keys())
    seg='integrated/writer/segments/000000002211-000000002227'
    assert changes==sorted(['integrated/authority/ledger.db',seg+'.json',seg+'.jsonl.gz','recovery_operations.jsonl','recovery_result.json'])
    assert removed==[f'integrated/writer/units/{i:012d}.unit' for i in range(2211,2228)]
    assert set(dirs(final))-set(dirs(source))=={'integrated/writer/preserved-m3-active-3hvxow9k'}
    assert set(dirs(source))-set(dirs(final))=={'integrated/writer/m3-active-3hvxow9k'}
    assert not list((final/'integrated/writer/preserved-m3-active-3hvxow9k').iterdir())
    packs=[k for k in a if k.startswith('integrated/packs/') and k.endswith('.pack')];assert len(packs)==8 and all(a[k]==b[k] for k in packs)
    plain=[(final/f'plain/{i:012d}.unit').read_bytes() for i in range(1,2228)]
    assert all(a[f'plain/{i:012d}.unit']==H(plain[i-1]) for i in range(1,2228))
    assert gzip.decompress((final/(seg+'.jsonl.gz')).read_bytes()).splitlines()==plain[2210:2227] or gzip.decompress((final/(seg+'.jsonl.gz')).read_bytes())==b''.join(plain[2210:2227])
    assert b[seg+'.json']=='8a778448eab125174476a52ff2428fd2490c99ee7c841316d6e190a8e54c9d77'
    def open_db(p):return sqlite3.connect((p/'integrated/authority/ledger.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    with open_db(source) as x,open_db(final) as y:
        assert x.execute('pragma integrity_check').fetchone()==y.execute('pragma integrity_check').fetchone()==('ok',)
        assert x.execute('select u,a,rev from runs').fetchone()==(2227,2210,4583)
        assert y.execute('select u,a,rev from runs').fetchone()==(2227,2227,4585)
        counts={};preserved={};added={}
        for t,n in [('units',0),('issued',0),('publication',0),('conflicts',0),('obs',1),('archives',1),('requests',2)]:
            u=set(x.execute('select * from '+t));v=set(y.execute('select * from '+t));assert u<=v and len(v-u)==n
            counts[t]=len(v);preserved[t]=len(u);added[t]=n
        assert y.execute('select i from obs order by i').fetchall()==[(i,) for i in range(1,2228)]
    ops=[json.loads(l) for l in (final/'recovery_operations.jsonl').read_text().splitlines()]
    assert [(o['op'],o['i']) for o in ops]==[('recover',0),('observe',2227),('packSegment',2227),('confirmArchive',2227),('reclaim',2227)]
    r=json.loads((final/'recovery_result.json').read_bytes());assert r['status']=='CLOSED_2227_ZERO_ADVANCE' and r['final']==ops[-1]['result']['token']
    assert not any(x['kind']=='advance' for x in r['worker_calls']);calls={k:sum(x['kind']==k for x in r['worker_calls']) for k in sorted({x['kind'] for x in r['worker_calls']})}
    assert inventory(source)==a and inventory(final)==b
    print(json.dumps(dict(status=r['status'],final=r['final'],head=r['head'],counts=counts,preserved_rows=preserved,added_rows=added,source_files=len(a),final_files=len(b),changed_files=changes,reclaimed_files=len(removed),old_packs_preserved=len(packs),plain_history_preserved=len(plain),new_advances=0,new_authority_transactions=2,worker_calls=calls,old_marker_preserved=True,source_db_sha256=a['integrated/authority/ledger.db'],final_db_sha256=b['integrated/authority/ledger.db']),indent=2,sort_keys=True))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
