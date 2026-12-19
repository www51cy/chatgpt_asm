"""Read-only audit of M7-T first live continuation failure; no worker, no advances."""
import sys,sqlite3,json,gzip,hashlib, pathlib,dis
P=pathlib.Path; root=P(sys.argv[1]).resolve();w=P(sys.argv[2]).resolve();sys.path.insert(0,str(root/'m7tail'));import tail
H=lambda b:hashlib.sha256(b).hexdigest();read=lambda p:p.read_bytes();filehash=lambda p:H(read(p)); J=lambda p:json.loads(read(p))
orig=root/'m5/run/integrated/authority/ledger.db'; db=w/'integrated/authority/ledger.db'; base=w/'integrated/writer'; c=sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True); o=sqlite3.connect(orig.as_uri()+'?mode=ro&immutable=1',uri=True)
assert filehash(orig)==tail.p.DB
counts={}; deltas={}
for t in ('units','archives','obs','requests','issued','conflicts'):
 a=set(o.execute('select * from '+t));b=set(c.execute('select * from '+t));assert a<=b;counts[t]=len(b);deltas[t]=len(b-a)
assert deltas==dict(units=17,archives=1,obs=17,requests=35,issued=17,conflicts=0)
a=o.execute('select * from runs').fetchone(); b=c.execute('select * from runs').fetchone();assert a[0]==b[0] and b[1:]==(2193,2193,4515)
assert c.execute('pragma integrity_check').fetchone()==('ok',)
cat=J(root/'m6a/packs/catalog.json');assert all(filehash(w/'integrated/packs'/tail.p.PN(g))==cat['groups'][g]['sha256'] for g in range(8));assert len(list((w/'integrated/packs').glob('*.pack')))==8
prior=J(root/'m7/result.json');assert c.execute('select g,record,digest from publication').fetchall()==[(7,tail.p.J(prior['record']),prior['commit_sha256'])]
segment=base/'segments/000000002177-000000002193.jsonl.gz'; meta=segment.with_suffix('').with_suffix('.json'); raw=gzip.decompress(read(segment)); rows=raw.splitlines(keepends=True);assert len(rows)==17 and H(raw)==J(meta)['sha256']; assert c.execute('select m,h from archives where i=2193').fetchone()==(read(meta),filehash(meta))
for i,r in zip(range(2177,2194),rows):
 assert r==read(w/'plain'/f'{i:012}.unit'); u=json.loads(r); h,b,z=c.execute('select h,b,z from units where i=?',(i,)).fetchone(); assert h==H(r) and b==u['before'] and z==u['after']; q=base/'obs'/f'{i:012}.unit';s=J(q);oh,uh=c.execute('select h,unit from obs where i=?',(i,)).fetchone();assert oh==filehash(q) and uh==h;assert c.execute('select unit,side from issued where i=?',(i,)).fetchone()==(h,oh)
assert not list((base/'units').iterdir());assert len(list((w/'plain').glob('*.unit')))==2193;assert all(read(w/'plain'/f'{i:012}.unit')==read(root/'m5/run/plain'/f'{i:012}.unit') for i in range(1,2177))
t=J(w/'tick-129.json');r=J(w/'reference-129.json');ops=[json.loads(s) for s in (w/'operations.jsonl').read_text().splitlines()];assert len(ops)==54 and t['head']==r['head']; assert sum(x['kind']=='advance' for x in t['worker_calls'])==17;assert not (w/'tick-130.json').exists() and not (w/'reference-130.json').exists();assert not (w/'IN_PROGRESS.json').exists(); assert 'ValueError: watermarks' in (w/'tick130.stderr').read_text()
m,cls=tail.configure(root/'m5');f=cls._full_auth;g=cls._record_boundary
assert m.BUDGET==m.m1.BUDGET==2448 and f.__globals__['BUDGET']==2176 and f.__globals__ is not m.__dict__;assert g.__globals__['BOUNDARY_POINTS']==(1088,1360,1632,1904,2176); assert 0<=2176<=2176<=f.__globals__['BUDGET'] and not 0<=2193<=2193<=f.__globals__['BUDGET']
assert filehash(orig)==tail.p.DB
out=dict(status='STOPPED_REOPEN_WATERMARKS',completed_ticks=1,observed_advances=17,reference_advances=17,first_failed_tick=130,failed_tick_advances=0,initial=t['initial'],final=t['final'],head=t['head'],leases=t['leases'],operations=len(ops),table_counts=counts,table_deltas=deltas,old_append_only_rows_preserved=True,original_db_sha256=filehash(orig),candidate_db_sha256=filehash(db),old_packs_unchanged=8,publication_rows=1,old_commit=prior['commit_sha256'],segment_sha256=filehash(segment),segment_raw_sha256=H(raw),segment_manifest_sha256=filehash(meta),history_prefix_exact=2176,new_reference_exact=17,observation_hashes_exact=17,spool_files=0,marker_exists=False,diagnosis=dict(module_budget=m.BUDGET,module_m1_budget=m.m1.BUDGET,auth_globals_budget=f.__globals__['BUDGET'],module_boundary_points=m.BOUNDARY_POINTS,auth_globals_boundary_points=f.__globals__['BOUNDARY_POINTS'],record_boundary_globals_points=g.__globals__['BOUNDARY_POINTS'],auth_globals_copied=True,watermark_start_pass=True,watermark_reopen_pass=False),approval_sha256=filehash(w/'approval.json'))
print(json.dumps(out,indent=2))
