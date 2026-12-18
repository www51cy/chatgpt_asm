"""Verify the archived one-shot D09 I08 V2 execution evidence (stdlib only)."""
import json, gzip, hashlib, shutil, sqlite3, sys, tempfile
from pathlib import Path
H=lambda b: hashlib.sha256(b).hexdigest()
def need(x, msg):
    if not x: raise ValueError(msg)
ROOT=Path(sys.argv[1])
APPROVAL_SHA='a3360842c9f1463c6bc07dbdf03fbeb0254fbb154505dae6e8c08851eab5593e'
FINAL={'a':2448,'archive':'395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
       'locked':False,'u':2448,'unit':'9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331','v':5040}
SOURCE={'a':2244,'archive':'6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
        'locked':False,'u':2244,'unit':'6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44','v':4620}
def boundary(u): return {'u':u,'a':u,'v':2*u+u//17,'locked':False}
# logs and outer wrapper
logs=ROOT/'logs'
need((logs/'d09_i08_execute_once.exit').read_text()=='0\n','outer exit')
need((logs/'d09_i08_execute_once.stderr').read_bytes()==b'','outer stderr')
approval=(logs/'approval.json').read_bytes()
a=json.loads(approval)
need(H(approval)==APPROVAL_SHA,'approval pin')
need(a['decision']=='A_MINIMAL_REAL_REGRESSION_204_AFTER_D_READY' and a['range']==[2245,2448] and
     a['authorized_host']=='d282-run','approval identity')
need(a['start_db_sha256']=='81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0' and
     a['inventory_sha256']=='9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2' and
     a['prior']=='0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba' and
     a['reference_package_sha256']=='2771cd312279fabb8b6e108567a105aa9dc9ae8d500f59d9211b548e131f754a' and
     a['candidate_sha256']=='a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78' and
     a['frozen_commit']=='1efd0d2dcf8a0b1e2438dd266a2a99172f282613' and
     a['closure_d_commit']=='dc0c256d464a288d13c3d21c6e87ea943220d79a' and
     a['d_review_commit']=='dc0c256d464a288d13c3d21c6e87ea943220d79a' and
     a['a_authorization_commit']=='aa06b534aa4f916fcd46b19b3d179653884c94d0' and
     a['qualification_commit']=='fbc2bce2fd65cf05e6ab8a41eb48e8813dff73e2' and
     a['source_commit']=='eb8ef9dd2b7301df1a797062457c0a07b113ad1a' and
     a['tape_gz_sha256']=='cdee7601150cea51c5c996023358e69bcc61d29b44c791420303b0a86c24a5cd' and
     a['sha256']=={'regression_v2.py':'cd4cb64c7d3b239741d54b19e2a8036f07d6c81d6f359088ae06209768e1d1b1',
       'live_obs_batch.py':'a5d9f501235d907e57b6f7186ea11232a4be3f172b3a9514d24cf919ec420c78',
       'closure.py':'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
       'resume.py':'340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628'},'approval pins')
comp=json.loads((logs/'completed.json').read_bytes())
need(comp['status']=='WAIT_POSTAUDIT' and comp['approval_sha256']==APPROVAL_SHA and
     comp['final']==FINAL and comp['baseline_seconds']==3394.208079789,'completed')
external=[]
for tick in range(133,145):
    e=json.loads((logs/f'tick-{tick}.external.json').read_bytes())
    need(e['tick']==tick and e['exit_code']==0 and (logs/f'tick-{tick}.stderr').read_bytes()==b'','tick log')
    external.append(e['wall_ns'])
need(comp['wall_ns']==external and abs(comp['external_seconds']-sum(external)/1e9)<1e-12,'wall')
# raw delta and diff
raw_lines=(ROOT/'RAW_SHA256SUMS').read_text().splitlines()
need(len(raw_lines)==16,'raw count')
raw_sums={}; raw={}
for line in raw_lines:
    h,n=line.split('  ',1); need(len(h)==64 and n not in raw_sums,'raw line'); raw_sums[n]=h
    p=ROOT/'delta'/(n+'.gz'); need(p.is_file(),'missing delta '+n)
    b=gzip.decompress(p.read_bytes()); need(H(b)==h,'raw hash '+n)
    raw[n]=b
delta_names={str(p.relative_to(ROOT/'delta'))[:-3] for p in (ROOT/'delta').rglob('*.gz')}
need(delta_names==set(raw_sums),'delta file set')
diff=json.loads((ROOT/'state/work_diff_vs_source.json').read_bytes())
need(diff['source_files']==2360 and diff['work_files']==2299 and
     diff['source_db_sha256']=='81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0' and
     diff['work_db_sha256']=='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69','diff pins')
need(len(diff['added_files'])==15 and len(diff['removed_files'])==76 and diff['changed_files']==['integrated/authority/ledger.db'],'diff counts')
need(set(raw_sums)==set(diff['added_files'])|set(diff['changed_files']) and not diff['added_dirs'] and not diff['removed_dirs'],'diff delta')
winv=json.loads(gzip.decompress((ROOT/'state/work_inventory.json.gz').read_bytes()))
need(len(winv['files'])==2299 and len(winv['dirs'])==11,'work inventory')
for n,h in raw_sums.items(): need(winv['files'][n]==h,'inventory hash '+n)
for n in diff['removed_files']: need(n not in winv['files'],'removed inventory '+n)
# raw payload checks and terminal DB
db=raw['integrated/authority/ledger.db']; g8=raw['integrated/packs/group-08.pack']
need(H(db)=='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69' and
     H(g8)=='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771' and
     len(g8)==28678472,'terminal blobs')
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'ledger.db'; p.write_bytes(db); d=sqlite3.connect(p.as_uri()+'?immutable=1&mode=ro',uri=True)
    need(d.execute('pragma integrity_check').fetchone()[0]=='ok','db integrity')
    counts={t:d.execute('select count(*) from '+t).fetchone()[0] for t in
            ('units','issued','obs','archives','requests','publication','conflicts')}
    need(counts=={'units':2449,'issued':2448,'obs':2448,'archives':145,'requests':5040,'publication':2,'conflicts':0},'db counts')
    need(d.execute('select u,a,rev from runs').fetchone()==(2448,2448,5040),'runs')
    lu=d.execute('select i,h,z,rev from units order by i desc limit 1').fetchone()
    need(lu==(2448,'9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
              '758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2',5038),'last unit')
    need(d.execute('select i,h,rev from archives order by i desc limit 1').fetchone()==
         (2448,'395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',5040),'last archive')
    lr=d.execute('select op,id,result from requests order by rowid desc limit 1').fetchone()
    lrj=json.loads(lr[2]); need(lr[0]=='archive' and lr[1]=='confirmArchive-2448' and lrj['token']==FINAL,'last request')
    pubs=d.execute('select g,record,digest from publication order by g').fetchall()
    need([(p[0],p[2]) for p in pubs]==[
        (7,'0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'),
        (8,'6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa')],'publications')
    r8=json.loads(pubs[1][1]); need(H(pubs[1][1])==pubs[1][2]=='6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa','g8 digest')
    need(r8['prior']==pubs[0][2] and r8['last']['index']==2448 and r8['pack_sha256']==H(g8) and
         r8['bytes']==len(g8) and r8['units']==272 and r8['observations']==272 and r8['segments']==16,'g8 record')
    d.close()
# per-tick records
inner=0.0; adv=0
summary=json.loads((ROOT/'state/tick_summary.json').read_bytes())
for tick in range(133,145):
    z=json.loads(raw[f'rg-tick-{tick}.json']); t=z['final']; token={k:t[k] for k in ('u','a','v','locked')}
    if tick==133:
        need(z['initial']==SOURCE,'initial '+str(tick))
    else:
        prev=json.loads(raw[f'rg-tick-{tick-1}.json'])['final']
        need(z['initial']==prev and {k:prev[k] for k in ('u','a','v','locked')}==boundary((tick-1)*17),'initial '+str(tick))
    need(token==boundary(tick*17) and z['final']['unit'] and z['final']['archive'],'final '+str(tick))
    need(z['approval_sha256']==APPROVAL_SHA,'tick approval')
    n=sum(w.get('kind')=='advance' for w in z['worker_calls']); need(n==17,'tick advances '+str(tick)); adv+=n
    inner+=z['elapsed_s']
need(adv==204 and abs(inner-summary['inner_seconds'])<1e-12,'inner total')
need(summary['external_seconds']==sum(external)/1e9 and summary['baseline_external_seconds']==3394.208079789 and
     summary['baseline_inner_seconds']==3376.161 and summary['advance_calls']==204,'summary totals')
need(summary['max_rss_kib']==176924,'rss summary')
ops=raw['rg-operations.jsonl'].decode().splitlines(); need(len(ops)==650,'operations lines')
need([json.loads(x).get('op') for x in ops][-2:]==['finish','publish'] and
     json.loads(ops[-1])['commit']=='6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa','ops tail')

print(json.dumps(dict(ok=True,approval_sha256=APPROVAL_SHA,delta_files=len(raw_sums),
    added=len(diff['added_files']),removed=len(diff['removed_files']),changed=len(diff['changed_files']),
    final=FINAL,db_sha256=H(db),group8_sha256=H(g8),ticks=12,inner_seconds=inner,
    external_seconds=sum(external)/1e9,baseline_external_seconds=3394.208079789,
    ratio=(sum(external)/1e9)/3394.208079789,max_rss_kib=summary['max_rss_kib'],advance_calls=adv),sort_keys=True,indent=2))
