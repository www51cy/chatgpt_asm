"""Independent zero-native read-only verifier for downloaded production branch objects.
Input layout: data/segment_NNNNN/{manifest.json,objects/<sha256>} and exact reviewed code under repo paths.
Consumes archived events only, no step/fetch/claim.
"""
import ast, gzip, hashlib, json, pathlib, sys
from collections import Counter
R=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else pathlib.Path.cwd()
S=R/'science/Q-GAP13-5_UH2_CONTINUOUS'
sha=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(x,why):
    if not x: raise AssertionError(why)
r=json.loads((S/'UH2_ORIGIN200_V20_FINAL_RESULT.json').read_bytes())
d=json.loads((S/'UH2_ORIGIN200_V20_D_ADMISSION.json').read_bytes())
u=json.loads((S/'UH2_ORIGIN200_V20_USER_AUTHORIZATION.json').read_bytes())
for p in (S/'UH2_ORIGIN200_V20_FINAL_EVIDENCE_SHA256SUMS').read_text().splitlines():
    h,path=p.split();req(sha((R/path).read_bytes())==h,path)
req(r['d_admission_sha256']==sha((S/'UH2_ORIGIN200_V20_D_ADMISSION.json').read_bytes()),'D binding')
req(r['user_authorization_sha256']==sha((S/'UH2_ORIGIN200_V20_USER_AUTHORIZATION.json').read_bytes()),'U binding')
req(u['d_admission_sha256']==r['d_admission_sha256'],'U->D binding')
for k in set(d)&set(u)-{'schema'}:req(d[k]==u[k],k)
req(d['budget_transitions']==r['completed']==r['attempt_count']==68488,'budget')
req(sha((R/d['d_audit_report_path']).read_bytes())==d['d_audit_report_sha256'],'D report')
runner=S/'uh2_origin200_long_runner.py'
req(sha(runner.read_bytes())==r['runner_sha256']==d['runner_sha256']==u['runner_sha256'],'runner')
env={'ROOT_GZ_SHA':'fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f'}
locks={}
for n in ast.parse(runner.read_text()).body:
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('FROZEN','ENGINEERING_LOCKS') for t in n.targets):
        for k,v in zip(n.value.keys,n.value.values):locks[k.value]=env[v.id] if isinstance(v,ast.Name) else v.value
for p,h in locks.items():req(sha((R/p).read_bytes())==h,p)
state=json.loads((R/'data/STATE.json').read_bytes())
req(state['phase']=='PUBLISHED' and state['count']==68488 and state['seq']==536 and state['head']==r['close_head'] and state['root']==d['root_sha256'] and state['run_id']==r['run_id'],'state')
manifest={}; files={}; counts={}; closes={}
for p in sorted((R/'data').glob('segment_*/manifest.json')):
    m=json.loads(p.read_bytes());n=m['segment'];manifest[n]=m
    req(m['root']==d['root_sha256'] and m['run_id']==r['run_id'] and m['start']==(n-1)*128+1 and m['end']==min(n*128,68488),'manifest identity')
    expected={f'segment_{n:05}/CLOSE.json'}|{f'segment_{n:05}/'+k+'_'+f'{i:05}'+ext for i in range(m['start'],m['end']+1) for k,ext in [('attempt','.json'),('verified','.json'),('boundary','.json.gz'),('event','.json.gz')]}
    if n==1:expected|={'identity.json','boundary_00000.json.gz'}
    req(set(f['path'] for f in m['files'])==expected and len(m['files'])==len(expected),'manifest file list')
    known=set()
    for f in m['files']:
        pp=[p.parent/'objects'/h for h in f['chunks']]
        if not all(q.exists() for q in pp):continue
        z=b''
        for q,h in zip(pp,f['chunks']):
            b=q.read_bytes();req(sha(b)==h,'chunk hash');z+=b;known.add(h)
        b=z if f['path'].endswith('.gz') else gzip.decompress(z)
        req(len(b)==f['size'] and sha(b)==f['sha'],'payload hash '+f['path'])
        files[f['path']]=b
    req(known=={q.name for q in (p.parent/'objects').iterdir()},'extra chunks')
    close=files[f'segment_{n:05}/CLOSE.json'];c=json.loads(close);closes[n]=c
    req(sha(close)==m['anchor'] and c['segment']==n and c['start']==m['start'] and c['end']==m['end'] and c['root_sha256']==m['root'] and c['previous']==m['previous'],'close identity')
    for path,b in files.items():
        if not path.startswith(f'segment_{n:05}/') or path.endswith('CLOSE.json'):continue
        f=c['files'][path.split('/')[-1]]
        raw=gzip.decompress(b) if path.endswith('.gz') else b
        req(f==dict(bytes=len(b),sha256=sha(b),raw_sha256=sha(raw)),'CLOSE file '+path)
    counts[n]=dict(manifest_files=len(m['files']),downloaded=len(known))
    if n==536:req(sha(p.read_bytes())==state['manifest_sha256'],'terminal manifest')
for a,b in [(250,251),(251,252),(535,536)]:
    req(manifest[a]['anchor']==manifest[b]['previous'],'CLOSE chain')
    req(closes[a]['after_checkpoint_sha256']==closes[b]['before_checkpoint_sha256'],'checkpoint chain')
req(closes[1]['previous']==sha(files['identity.json']), 'first CLOSE')
req(closes[1]['before_checkpoint_sha256']==d['root_sha256']==sha(gzip.decompress(files['boundary_00000.json.gz'])),'root raw')
req(closes[536]['after_checkpoint_sha256']==r['end_checkpoint_sha256'],'final CLOSE')
sys.path.insert(0,str(S))
from uh2_lifecycle_observer import verify_event,uh,st
from uh2_segment_archive import decode
native=[]
def guard(frame,event,arg):
    if event=='call' and frame.f_code.co_name in ('step','step_uh2','advance','advance_uh2','_evolve_uh2','_evolve') and '/u1r/' in frame.f_code.co_filename:
        native.append(frame.f_code.co_name);raise RuntimeError('native entry forbidden')
def path(t,k):
    if t==0:return 'boundary_00000.json.gz'
    return f'segment_{(t-1)//128+1:05}/{k}_{t:05}.json'+('.gz' if k in ('event','boundary') else '')
def restore(t):
    cp=gzip.decompress(files[path(t,'boundary')]);w=uh.restore_uh2(cp)
    req(w.checkpoint()==cp and w.base.tick==w.base.cursor==t and len(w.base.tape)==68488,'checkpoint')
    return w,cp
def snapshot(t):
    w,_=restore(t)
    return dict(tick=t,slots=[dict(epoch=row[st.E],state=row[st.S],born=row[st.BORN],filled=sum(x!=st.HOLE for x in row[st.M:st.BORN])) for row in w.base.rows])
verified=[]
sys.setprofile(guard)
try:
    for t in [1,32129,40000,40001,40002,*range(68481,68489)]:
        w,cp=restore(t-1);a=decode(files[path(t,'attempt')]);v=decode(files[path(t,'verified')]);eb=gzip.decompress(files[path(t,'event')]);e=decode(eb)
        req(a==dict(before=w.digest(),before_checkpoint_sha256=sha(cp),state='ABOUT_TO_CALL_NO_RETRY',step=t),'attempt')
        after,frame,n=verify_event(w,e);end,endcp=restore(t)
        req(after.checkpoint()==endcp and v==dict(checkpoint_sha256=sha(endcp),event_sha256=sha(eb),step=t,world_digest=end.digest()),'verified')
        verified.append(dict(step=t,fields=n,status=frame['status'],alloc=frame['alloc'],fill=frame['fill'],birth=frame['birth'],release=frame['release'],halt=frame['halt'],revive=frame['revive'],offered=len(e['offered']),accepted=len(e['accepted']),input_changes=len(e['input_changes']),gate=len(e['gate'])))
    before_expiry,_=restore(40000)
    child=before_expiry.base.rows[1][st.M:st.BORN]
    holes=[i for i,v in enumerate(child) if v==st.HOLE]
    snapshots=[snapshot(t) for t in [0,1,32000,32128,32129,39999,40000,40001,40002,68480,68488]]
finally:sys.setprofile(None)
req(not native,'native entry')
print(json.dumps(dict(status='PASS_READBACK_AND_BOUNDED_SEMANTIC_RECOMPUTE',locks=len(locks),manifest_samples=counts,raw_files=len(files),raw_bytes=sum(map(len,files.values())),semantic_steps=len(verified),fields=sum(s['fields'] for s in verified),native_calls=native,snapshots=snapshots,verified=verified,child_at_40000=dict(filled_content=sum(x!=st.HOLE for x in child[:48]),filled_program=sum(x!=st.HOLE for x in child[48:]),holes=holes),reviewed_main='2c1e601a4c9cf53e3d364797776d8edd06dd3c17',production_tip='430d3dad4ca6251c861843ed886789826e62d8ec'),sort_keys=True,indent=2))
