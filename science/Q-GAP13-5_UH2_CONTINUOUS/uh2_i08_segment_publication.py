"""UH2 close-boundary adapter for the existing I08 publication engine.

Zero-native candidate: only a disposable test ref is enabled. No authority,
claim, native entry, physical checkpoint generation, retry or resume here.
The runner keeps its hard blocker. Destination-host storage is NOT certified.
"""
import ast, gzip, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
import uh2_segment_archive as arc

ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT/'artifacts/D09_I08_ORIGIN144'
LOCKS={
 'continuity/window.py':'8885ea4c9a4386c376f4273a2d482d65b6954ea183fcfcb48092de800d179d76',
 'db_increment/publication.py':'6353eb124f14fceadb93e552ea7dfa416c02f40b595cd4e2fbf8d99fb4adaa6c',
 'window_publish/publish.py':'0c8173bd264384716a068bb5c86957a8869dfac2404ccceced67d6846cd3bba6',
 'cloud_execute/driver.py':'fef7e25808558ef5933a29eb5596b1a15991a687e64b36d356e98d0cc60a437d',
}
SCHEMA='UH2_I08_CLOSED_SEGMENT_FIXTURE_V1'
STATE='data/STATE.json'
def need(v,m):
    if not v:raise RuntimeError(m)
def safe(s):
    p=PurePosixPath(s)
    need(str(p)==s and not p.is_absolute() and all(x not in ('','.','..') for x in p.parts),'path')
    need(s in ('identity.json','boundary_00000.json.gz') or re.fullmatch(r'segment_\d{5}(?:/(?:CLOSE\.json|(?:attempt|verified)_\d{5}\.json|(?:event|boundary)_\d{5}\.json\.gz))?',s),'archive path')
    return p
def locked(storage):
    # Reuse actual I08 functions, without importing its physical runner or
    # accepting its authorization. The sole pack-loop change is its iterable:
    # current closed segment only, not all historical files on every close.
    need(__debug__,'assertions required')
    trees={}
    for p,h in LOCKS.items():
        b=(OLD/p).read_bytes();need(arc.sha(b)==h,'I08 lock '+p);trees[p]=ast.parse(b)
    ns=dict(json=json,gzip=gzip,hashlib=hashlib,os=os,re=re,Path=Path,CAP=512*1024,DATA='data',STATE=STATE,require=need)
    def install(nodes):
        exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'<locked I08 publication subset>','exec'),ns)
    def funcs(p,names):return [n for n in trees[p].body if isinstance(n,ast.FunctionDef) and n.name in names]
    install([n for n in trees['continuity/window.py'].body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('J','H')]+funcs('continuity/window.py',{'save'}))
    install(funcs('db_increment/publication.py',{'manifest','filebytes'}))
    install(funcs('cloud_execute/driver.py',{'status','put','cas'}))
    oldsave=ns['save']
    ns['r']=SimpleNamespace(safe=safe)
    ns['w']=SimpleNamespace(save=lambda p,b:storage.checked(p,len(b),lambda:oldsave(p,b)))
    pack=funcs('window_publish/publish.py',{'pack'})[0]
    lp=next(n for n in ast.walk(pack) if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='p')
    lp.iter=ast.Name(id='paths',ctx=ast.Load())
    ns['pack_loop']=compile(ast.fix_missing_locations(ast.Module(body=[lp],type_ignores=[])),'<I08 pack loop: selected delta>','exec')
    return ns

class Publisher:
    """Synchronous closed-segment publication through a cooperative Git ref.

    Two explicit modes share the same I08 locked code:
    - default test mode: ref must be test/uh2-i08-*, expected 40-hex head;
    - production mode (allow_production=True): ref must be
      run/uh2-origin200-<run_id>, expected is None, and initialize() creates
      the initial UNARMED state ref once before the first segment.
    Writer and cold Git databases are separate, shallow and sparse; failure
    artifacts are retained. The caller owns the source/cold archive roots and
    storage ledger.
    """
    def __init__(self,url,branch,expected,work,storage,root_sha,segment_size,run_id,allow_production=False,initial_state_head=None):
        if allow_production:
            need(re.fullmatch(r'run/uh2-origin200-[A-Za-z0-9._-]+',branch),'production ref pattern')
            need(expected is None,'production publisher expects initialization')
            need(type(initial_state_head) is str and re.fullmatch(r'[0-9a-f]{64}',initial_state_head),'initial state head')
            need(url=='https://github.com/www51cy/chatgpt_asm','production endpoint only')
        else:
            need(re.fullmatch(r'test/uh2-i08-[A-Za-z0-9._-]+',branch),'test ref only')
            need(re.fullmatch(r'[0-9a-f]{40}',expected),'expected Git head')
            need(initial_state_head is None,'test publisher has no initialization')
        need(url.startswith('file://') or url in ('https://github.com/www51cy/chatgpt_asm','https://github.com/www51cy/chatgpt_asm.git'),'candidate endpoint only')
        self.url,self.ref,self.expected=url,'refs/heads/'+branch,expected
        self.allow_production=allow_production;self.initial_state_head=initial_state_head
        self.initialized=(expected is not None);self.init_snapshot=None
        self.work=Path(work);self.storage=storage;self.root_sha=root_sha
        self.size=segment_size;self.run_id=run_id;self.head=None;self.count=0;self.seq=0;self.last_checkpoint=root_sha
        self.receipts=[];self.failed=False;self.peak_logical=0;self.peak_allocated=0
        self.ns=locked(storage);self.ns.update(REF=self.ref,git=self.git)
        self.storage.checked(self.work,0,lambda:self.work.mkdir(),directory=True)
    def git(self,*args,cwd=None,env=None):
        cwd=Path(cwd) if cwd is not None else self.writer
        # No remote credential printed; cooperative repo configured by caller.
        e=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_CONFIG_NOSYSTEM='1') if env is None else env
        p=subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=cwd,env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600)
        if p.returncode:raise RuntimeError('Git operation failed: '+str(args[0])+' exit='+str(p.returncode))
        return p.stdout.decode().strip()
    def initialize(self):
        """Create the production run ref once with UNARMED state; verify cold readback."""
        need(self.allow_production and not self.initialized and not self.failed,'initialize state')
        self.failed=True
        d=self.work/'initialize';d.mkdir()
        self.git('init','-q',cwd=d)
        self.git('config','user.name','ASM UH2 runner',cwd=d)
        self.git('config','user.email','asm-uh2@invalid',cwd=d)
        self.git('remote','add','origin',self.url,cwd=d)
        seen=self.git('ls-remote','--heads','origin',self.ref,cwd=d)
        need(seen=='','production ref already exists or unavailable')
        (d/'data').mkdir()
        state=dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='UNARMED',seq=0,count=0,head=self.initial_state_head)
        (d/STATE).write_bytes(self.ns['J'](state))
        self.git('add',STATE,cwd=d)
        self.git('commit','-q','-m','UH2 origin200 UNARMED '+self.run_id,cwd=d)
        initial=self.git('rev-parse','HEAD',cwd=d)
        self.git('push','origin','HEAD:'+self.ref,cwd=d)
        need(self.status(d)==initial,'initial push readback')
        rb=self.work/'initialize_readback';self.fresh(rb,initial,'segment_00001')
        need(self.read_state(rb)==state,'initial UNARMED cold readback')
        self.expected=initial;self.initialized=True;self.failed=False
        self.init_snapshot=self.measure()
        return initial
    def status(self,cwd):
        q=self.git('ls-remote','--exit-code','origin',self.ref,cwd=cwd).split()
        need(len(q)==2 and q[1]==self.ref and re.fullmatch('[0-9a-f]{40}',q[0]),'remote ref')
        return q[0]
    def measure(self):
        # Includes Git scratch/objects and directories, not just raw payload.
        # Git's internal temporary high-water mark not guaranteed by this scan.
        for p in [self.work,*sorted(self.work.rglob('*'))]:
            self.storage.observe(p)
        snap=self.storage.snapshot()
        self.peak_logical=max(self.peak_logical,snap['logical_bytes']);self.peak_allocated=max(self.peak_allocated,snap['allocated_bytes'])
        need(max(snap['logical_bytes'],snap['allocated_bytes'])<=self.storage.limit-self.storage.receipt_reserve,'publication storage cap after operation')
        return snap
    def fresh(self,d,expected,seg):
        d.mkdir()
        self.git('init','-q',cwd=d);self.git('remote','add','origin',self.url,cwd=d)
        need(self.status(d)==expected,'fresh stale remote head')
        self.git('sparse-checkout','init','--no-cone',cwd=d)
        self.git('sparse-checkout','set','--no-cone','/'+STATE,'/data/'+seg+'/**',cwd=d)
        self.git('fetch','--depth=1','--filter=blob:none','origin',self.ref,cwd=d)
        need(self.git('rev-parse','FETCH_HEAD',cwd=d)==expected,'fetch head race')
        self.git('checkout','--detach','FETCH_HEAD',cwd=d)
        need(self.git('rev-parse','HEAD',cwd=d)==expected and self.status(d)==expected,'cold head')
        self.measure()
    def read_state(self,d):
        b=(d/STATE).read_bytes();s=json.loads(b)
        need(self.ns['J'](s)==b and s.get('schema')==SCHEMA and s.get('run_id')==self.run_id and s.get('root')==self.root_sha,'state identity')
        return s
    def transition(self,state,extra,label):
        # Exact I08 cas: external/local expected SHA, immutable object paths,
        # one-parent commit, ordinary non-force push and remote head readback.
        self.measure()
        target=self.ns['cas'](self.writer,self.expected,state,extra,label)
        self.expected=target;self.measure()
        return target
    def publish(self,local,cold,n,archive_mod,storage):
        need(storage is self.storage and archive_mod is arc and not self.failed,'publisher not reusable after failure')
        self.failed=True  # cleared only after exact publication, never on error
        self.peak_logical=self.peak_allocated=0
        local,cold=Path(local),Path(cold)
        need(n==self.seq+1 and self.count==(n-1)*self.size,'segment ordinal or continuation after short close')
        seg=f'segment_{n:05d}';src=local/seg
        cb=arc.read(src/'CLOSE.json');c=arc.decode(cb)
        need(cb==arc.canon(c) and c['segment']==n and c['start']==self.count+1 and self.count<c['end']<=self.count+self.size and c['root_sha256']==self.root_sha,'close identity')
        prior=self.head if n>1 else arc.sha(arc.read(local/'identity.json'))
        need(c['previous']==prior and c['before_checkpoint_sha256']==self.last_checkpoint,'close predecessor')
        need(set(c['files'])=={arc.name(k,i) for i in range(c['start'],c['end']+1) for k in arc.KINDS},'close file order')
        need({p.name for p in src.iterdir()}==set(c['files'])|{'CLOSE.json'},'close file inventory')
        for name,meta in c['files'].items():
            kind=name.split('_',1)[0];need(arc.info(arc.read(src/name),kind)==meta,'close payload')
        # Segment-size bounded original data; no whole-history re-pack.
        paths=[src,*sorted(src.iterdir())]
        if n==1:paths=[local/'identity.json',local/'boundary_00000.json.gz',*paths]
        w=self.work/seg;w.mkdir();out=w/'pack';out.mkdir();(out/'objects').mkdir()
        ns=self.ns;ns.update(d=local,out=out,files=[],dirs=[],paths=paths)
        exec(ns['pack_loop'],ns)
        m=dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,segment=n,start=c['start'],end=c['end'],previous=prior,anchor=arc.sha(cb),dirs=ns['dirs'],files=ns['files'])
        mb=ns['J'](m);mh=arc.sha(mb);ns['w'].save(out/'manifest.json',mb)
        self.writer=w/'writer';self.fresh(self.writer,self.expected,seg)
        s=self.read_state(self.writer)
        need(s==dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='UNARMED',seq=0,count=0,head=prior) if n==1 else
             s.get('phase')=='PUBLISHED' and s.get('seq')==self.seq and s.get('count')==self.count and s.get('head')==prior,'prior state')
        state=dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='STAGED',seq=n,count=c['end'],head=m['anchor'],manifest_sha256=mh)
        prefix='data/'+seg+'/';extra={prefix+str(p.relative_to(out)):p.read_bytes() for p in sorted(out.rglob('*')) if p.is_file()}
        staged=self.transition(state,extra,'UH2 fixture STAGED '+seg)
        coldgit=w/'cold';self.fresh(coldgit,staged,seg)
        need(self.read_state(coldgit)==state,'cold staged state')
        pkt=coldgit/'data'/seg;v=ns['manifest'](pkt/'manifest.json',mh)
        need(v==m and ns['J'](v)==mb,'cold manifest')
        keys={h for f in v['files'] for h in f['chunks']}
        need(keys=={p.name for p in (pkt/'objects').iterdir()},'cold object set')
        for h in keys:need(re.fullmatch('[0-9a-f]{64}',h) and arc.sha((pkt/'objects'/h).read_bytes())==h,'cold object hash')
        for d in v['dirs']:arc.mkdir(cold/safe(d))
        restored=0
        for f in v['files']:
            name=safe(f['path']);b=ns['filebytes'](f,pkt/'objects')
            need(b==arc.read(local/name),'cold original bytes')
            if n==1 and name.parts[0] in ('identity.json','boundary_00000.json.gz'):
                need(arc.read(cold/name)==b,'existing cold root') # runner begin bound root
            else:arc.persist(cold/name,b);restored+=len(b)
        need(arc.read(cold/seg/'CLOSE.json')==cb,'restored close')
        state=dict(state,phase='PUBLISHED',staged_commit=staged)
        pub=self.transition(state,{},'UH2 fixture PUBLISHED '+seg)
        final=w/'final';self.fresh(final,pub,seg)
        need(self.read_state(final)==state,'published state readback')
        measured=self.measure()
        # Retire only the disposable transfer workspace AFTER published-state
        # cold readback. Local native archive, cold archive, remote commits and
        # claims are untouched. On any earlier failure, all scratch is retained.
        tracked=[p for p in self.storage.records if p==w or w in p.parents]
        shutil.rmtree(w)
        for q in tracked:
            self.storage.observe(q)
            if self.storage.records[q]==(0,0,None):del self.storage.records[q]
        post=self.measure()
        self.seq=n;self.count=c['end'];self.head=m['anchor'];self.last_checkpoint=c['after_checkpoint_sha256'];self.failed=False
        self.receipts.append(dict(segment=n,count=self.count,head=self.head,manifest_sha256=mh,staged=staged,published=pub,source_files=len(m['files']),restored_bytes=restored,git_scratch_storage=measured,measured_peak_logical=self.peak_logical,measured_peak_allocated=self.peak_allocated,post_cleanup_storage=post,scratch_retired=not w.exists(),initial_publication_storage=self.init_snapshot if n==1 else None))
        return restored
