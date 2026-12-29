"""UH2 close-boundary adapter for the existing I08 publication engine.

v19 production candidate: explicit test (test/uh2-i08-*) and production
(run/uh2-origin200-<run_id>) modes; production initializes one UNARMED ref,
verifies STAGED and PUBLISHED cold trees byte-for-byte, enforces pre-push CAS
whitelists, reserves bounded Git scratch, persists bounded per-segment
receipt hash chains, and supports resume attachment with full receipt commit/
manifest history verification before unpublised segments are quarantined.
v19 adds a bounded production tree-object cache (commits/trees; never
current-segment payload chunk blobs) so fresh writer/cold/final repositories
avoid redownloading all historical tree packs on every segment, while STAGED
and PUBLISHED payload blobs are still freshly fetched from the remote branch
for byte verification. During explicit recovery verification only, small
verified STATE metadata blobs read via git show may also be retained in the
cache; payload chunks are never cached. It also supports recovery of a
PUBLISHED remote segment whose receipt was not written after a v18 final-fetch
failure.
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
RECEIPT_FILE_CAP=16384
RECEIPT_SUMMARY_SCHEMA='UH2_SEGMENT_RECEIPT_SUMMARY_V1'
GIT_INIT_RESERVE=16<<20
SEGMENT_UNIT_CAP=90112  # sum of frozen archive caps per transition
CLOSE_CAP=131072
CACHE_DIR='_tree_cache.git'
GIT_NETWORK_RETRIES=3
def git_segment_reserve(size):
    return 8*(size*SEGMENT_UNIT_CAP+CLOSE_CAP+32768)+(16<<20)
def need(v,m):
    if not v:raise RuntimeError(m)
def append_segment_receipt(receipt_dir,receipt,prev_chain,storage):
    rd=Path(receipt_dir)
    if not rd.exists():
        storage.checked(rd,0,lambda:rd.mkdir(),directory=True)
    rec=dict(receipt);rec['previous_receipt_sha256']=prev_chain
    raw=arc.canon(rec)+b'\n'
    need(len(raw)<=RECEIPT_FILE_CAP,'segment receipt exceeds cap')
    target=rd/f'segment_{int(receipt["segment"]):05d}.json'
    storage.claim(target,raw)
    return str(target),arc.sha(raw),rec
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

def verify_receipt_files(receipt_dir,local,expected_segments,size,initial_head,chain_head):
    expected=int(expected_segments);rd=Path(receipt_dir)
    out=dict(schema='UH2_RECEIPT_CHAIN_VERIFY_V1',expected_count=expected,present_count=0,disk_file_count=0,
             missing_count=0,missing_first=[],unexpected_files=[],chain_valid=False,complete=False,
             chain_head=None,last_segment=None,last_published_commit=None,last_head=None,last_manifest_sha256=None,
             last_staged=None,last_count=None,error_count=0,errors_first=[])
    errors=[]
    if expected<0:raise ValueError('expected segments')
    if not rd.is_dir():
        if expected==0:out.update(chain_valid=True,complete=True,chain_head=None);return out
        errors.append('receipt_dir missing');out['error_count']=len(errors);out['errors_first']=[x[:160] for x in errors[:8]];return out
    files={p.name:p for p in rd.iterdir() if p.is_file()}
    out['disk_file_count']=len(files)
    unexpected=sorted(nm for nm in files if not re.fullmatch(r'segment_\d{5}\.json',nm))
    out['unexpected_files']=unexpected[:16]
    missing=[];prev=None;chain_ok=True;last=None;present=0
    for n in range(1,expected+1):
        name=f'segment_{n:05d}.json';p=rd/name
        if not p.is_file():missing.append(n);chain_ok=False;continue
        present+=1;raw=p.read_bytes();digest=arc.sha(raw)
        try:
            obj=json.loads(raw)
            need(raw==arc.canon(obj)+b'\n','noncanonical receipt bytes')
            need(obj.get('segment')==n,'segment ordinal')
            need(obj.get('previous_receipt_sha256')==prev,'previous receipt hash link')
            if n==1:need(obj.get('previous_published_commit')==initial_head,'first previous published commit')
            elif last is not None:need(obj.get('previous_published_commit')==last.get('published'),'published commit link')
            need(re.fullmatch(r'[0-9a-f]{64}',str(obj.get('manifest_sha256'))),'manifest sha')
            need(re.fullmatch(r'[0-9a-f]{40}',str(obj.get('staged'))) and re.fullmatch(r'[0-9a-f]{40}',str(obj.get('published'))),'commit ids')
            if local is not None:
                close=Path(local)/f'segment_{n:05d}'/'CLOSE.json'
                need(close.is_file() and arc.sha(close.read_bytes())==obj.get('head'),'receipt head vs local CLOSE')
                cobj=arc.decode(close.read_bytes())
                need(cobj.get('segment')==n and cobj.get('end')==obj.get('count'),'receipt count/segment vs local CLOSE')
            last=obj
        except Exception as exc:
            chain_ok=False;errors.append(f'segment {n}: {exc}')
        prev=digest
    if missing:errors.append(f'missing segments {missing[:8]}')
    if unexpected:errors.append('unexpected receipt files')
    if expected==0 and files:chain_ok=False;errors.append('unexpected receipts for zero segments')
    head_ok=(prev==chain_head) or (expected==0 and prev is None and chain_head is None)
    if not head_ok:chain_ok=False;errors.append('chain head mismatch')
    out.update(present_count=present,missing_count=len(missing),missing_first=missing[:16],chain_valid=chain_ok,
               complete=chain_ok and not missing and not unexpected and len(files)==expected and prev==chain_head,
               chain_head=prev,last_segment=(last.get('segment') if last else None),
               last_published_commit=(last.get('published') if last else None),
               last_head=(last.get('head') if last else None),
               last_manifest_sha256=(last.get('manifest_sha256') if last else None),
               last_staged=(last.get('staged') if last else None),
               last_count=(last.get('count') if last else None),
               error_count=len(errors),errors_first=[x[:160] for x in errors[:8]])
    return out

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
    def __init__(self,url,branch,expected,work,storage,root_sha,segment_size,run_id,allow_production=False,initial_state_head=None,receipt_dir=None,resume_mode=False):
        if allow_production:
            need(re.fullmatch(r'run/uh2-origin200-[A-Za-z0-9._-]+',branch),'production ref pattern')
            need(expected is None or bool(re.fullmatch(r'[0-9a-f]{40}',str(expected))),'production expected head')
            need(initial_state_head is None or (type(initial_state_head) is str and re.fullmatch(r'[0-9a-f]{64}',initial_state_head)),'initial state head')
            need(url=='https://github.com/www51cy/chatgpt_asm','production endpoint only')
            broot=getattr(storage,'bounded_scratch_root',None)
            wpath=Path(work).resolve()
            need(broot is not None and (wpath==broot or broot in wpath.parents),'production requires bounded git scratch filesystem')
        else:
            need(re.fullmatch(r'test/uh2-i08-[A-Za-z0-9._-]+',branch),'test ref only')
            need(re.fullmatch(r'[0-9a-f]{40}',expected),'expected Git head')
            need(initial_state_head is None,'test publisher has no initialization')
        need(url.startswith('file://') or url in ('https://github.com/www51cy/chatgpt_asm','https://github.com/www51cy/chatgpt_asm.git'),'candidate endpoint only')
        self.url,self.ref,self.expected=url,'refs/heads/'+branch,expected
        self.allow_production=allow_production;self.initial_state_head=initial_state_head
        self.initialized=(expected is not None and not allow_production and not resume_mode);self.init_snapshot=None
        self.work=Path(work);self.storage=storage;self.root_sha=root_sha
        self.size=segment_size;self.run_id=run_id;self.head=None;self.count=0;self.seq=0;self.last_checkpoint=root_sha
        self.receipts=[];self.failed=False;self.peak_logical=0;self.peak_allocated=0
        self.receipt_dir=Path(receipt_dir) if receipt_dir is not None else None
        self.receipt_chain_head=None;self.last_receipt_path=None;self._verify_context=None
        self.initial_head=expected if not allow_production else initial_state_head
        self.cache_enabled=bool(allow_production)
        self.cache_path=self.work/CACHE_DIR
        self.cache_base=None
        self.ns=locked(storage);self.ns.update(REF=self.ref,git=self.git)
        self.storage.checked(self.work,0,lambda:self.work.mkdir(),directory=True)
    def remote_tip(self):
        out=self.git('ls-remote','--heads',self.url,self.ref,cwd=self.work)
        lines=[x for x in out.splitlines() if x.strip()]
        need(len(lines)==1 and lines[0].endswith(self.ref) and re.fullmatch('[0-9a-f]{40}',lines[0].split()[0]),'remote ref status')
        return lines[0].split()[0]
    def verify_receipt_chain(self,local=None,expected_segments=None):
        expected=self.seq if expected_segments is None else int(expected_segments)
        return verify_receipt_files(self.receipt_dir,local,expected,self.size,self.initial_head,self.receipt_chain_head)
    def verify_resume_history(self,local,expected_published,seq):
        # Independent history clone: verify all receipt commits, parent chain,
        # root initial commit, and published manifests in the final tree.
        need(self.allow_production or isinstance(self.expected,str),'history mode')
        need(self.receipt_dir is not None,'receipt dir required for history check')
        d=self.work/'resume_history';d.mkdir()
        self.git('init','-q',cwd=d)
        self.git('remote','add','origin',self.url,cwd=d)
        self.git('sparse-checkout','init','--no-cone',cwd=d)
        self.git('sparse-checkout','set','--no-cone','/'+STATE,'/data/segment_*/manifest.json',cwd=d)
        self.git('fetch','--no-tags','--filter=blob:none','origin',self.ref,cwd=d)
        self.git('checkout','--detach','FETCH_HEAD',cwd=d)
        need(self.git('rev-parse','HEAD',cwd=d)==expected_published,'history HEAD mismatch')
        need(self.status(d)==expected_published,'history remote tip mismatch')
        receipts=[]
        for n in range(1,seq+1):
            p=self.receipt_dir/f'segment_{n:05d}.json'
            need(p.is_file(),'history receipt missing '+str(n))
            receipts.append(json.loads(p.read_bytes()))
        prev_pub=receipts[0].get('previous_published_commit')
        need(re.fullmatch(r'[0-9a-f]{40}',str(prev_pub)),'initial commit format')
        root_line=self.git('rev-list','--parents','-n','1',prev_pub,cwd=d).split()
        need(root_line==[prev_pub],'initial published commit is not root')
        self.git('merge-base','--is-ancestor',prev_pub,expected_published,cwd=d)
        ident_bytes=(Path(local)/'identity.json').read_bytes()
        init_state_raw=self.git_raw('show',f'{prev_pub}:{STATE}',cwd=d)
        init_state=json.loads(init_state_raw)
        need(init_state_raw==arc.canon(init_state),'initial state noncanonical')
        need(init_state==dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='UNARMED',seq=0,count=0,head=arc.sha(ident_bytes)),'initial root state mismatch')
        prev_head=arc.sha(ident_bytes)
        expected_objects={}
        for obj in receipts:
            st=obj.get('staged');pub=obj.get('published');man=obj.get('manifest_sha256')
            head=obj.get('head');count=obj.get('count');n=obj.get('segment')
            need(re.fullmatch(r'[0-9a-f]{40}',str(st)) and re.fullmatch(r'[0-9a-f]{40}',str(pub)),'receipt commit format')
            need(self.git('rev-parse',st+'^',cwd=d)==prev_pub,'staged parent is not previous published')
            need(self.git('rev-parse',pub+'^',cwd=d)==st,'published parent is not staged')
            mpath=d/'data'/f'segment_{n:05d}'/'manifest.json'
            need(mpath.is_file(),'published manifest missing '+str(n))
            mb=mpath.read_bytes()
            need(arc.sha(mb)==man,'published manifest sha256 mismatch '+str(n))
            m=json.loads(mb)
            need(m.get('schema')==SCHEMA and m.get('run_id')==self.run_id and m.get('root')==self.root_sha,'published manifest identity mismatch '+str(n))
            need(m.get('anchor')==head and m.get('segment')==n and m.get('end')==count and m.get('previous')==prev_head,'published manifest anchor/segment/count/previous mismatch '+str(n))
            close_obj=arc.decode((Path(local)/f'segment_{n:05d}'/'CLOSE.json').read_bytes())
            expected_paths={f'segment_{n:05d}/{nm}' for nm in close_obj['files']}|{f'segment_{n:05d}/CLOSE.json'}
            if n==1:expected_paths|={'identity.json','boundary_00000.json.gz'}
            got_files=m.get('files',[])
            need(isinstance(got_files,list) and got_files and all(isinstance(f,dict) for f in got_files),'published manifest files malformed '+str(n))
            got_paths={f.get('path') for f in got_files}
            need(got_paths==expected_paths,'published manifest file list mismatch '+str(n))
            need(m.get('dirs')==[f'segment_{n:05d}'],'published manifest dirs mismatch '+str(n))
            need(m.get('start')==close_obj.get('start') and m.get('end')==close_obj.get('end'),'published manifest start/end mismatch '+str(n))
            got_by_path={f.get('path'):f for f in got_files}
            for fpath in sorted(expected_paths):
                f=got_by_path[fpath]
                local_file=Path(local)/fpath
                need(local_file.is_file(),'local archive file missing '+fpath)
                raw=local_file.read_bytes()
                need(f.get('size')==len(raw) and f.get('sha')==arc.sha(raw),'manifest size/sha vs local mismatch '+fpath)
                z=raw if fpath.endswith('.gz') else gzip.compress(raw,mtime=0)
                expected_chunks=[]
                for off in range(0,len(z),512*1024):
                    b=z[off:off+512*1024]
                    h=arc.sha(b);expected_chunks.append(h)
                    objpath=f'data/segment_{n:05d}/objects/{h}'
                    objsha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
                    if objpath in expected_objects:need(expected_objects[objpath]==objsha1,'duplicate object hash conflict')
                    expected_objects[objpath]=objsha1
                need(f.get('chunks')==expected_chunks,'manifest chunks vs local mismatch '+fpath)
            prev_pub=pub;prev_head=head
        need(prev_pub==expected_published,'history final commit mismatch')
        tree_raw=self.git_raw('ls-tree','-r','-z',expected_published,'--','data',cwd=d)
        tree_objects={}
        for rec in tree_raw.split(b'\0'):
            if not rec: continue
            meta,_,path=rec.partition(b'\t')
            parts=meta.split()
            need(len(parts)>=3,'ls-tree format')
            path=path.decode()
            if path.startswith('data/segment_') and '/objects/' in path:
                tree_objects[path]=parts[2].decode()
        need(tree_objects==expected_objects,'remote published tree objects mismatch expected manifests/local payload')
        self.measure()
        return True
    def attach_resume(self,local,expected_published,seq,count,head,last_checkpoint,initial_head,receipt_chain_head,last_receipt):
        need(not self.failed and not self.initialized,'resume attach state')
        self.failed=True
        need(self.allow_production or isinstance(self.expected,str),'resume mode')
        self.initial_head=initial_head
        self.receipt_chain_head=receipt_chain_head
        self.resumed_last_receipt=last_receipt
        out=verify_receipt_files(self.receipt_dir,local,seq,self.size,initial_head,receipt_chain_head)
        need(out['complete'] and out['last_segment']==seq,'resume receipt chain invalid')
        need(out['last_published_commit']==expected_published,'resume receipt published mismatch')
        need(out['last_head']==head and out['last_count']==count,'resume receipt head/count mismatch')
        need(out['last_manifest_sha256']==last_receipt.get('manifest_sha256') and out['last_staged']==last_receipt.get('staged'),'resume receipt last mismatch')
        self.expected=expected_published;self.seq=seq;self.count=count;self.head=head;self.last_checkpoint=last_checkpoint
        self.verify_resume_history(local,expected_published,seq)
        rb=self.work/f'resume_readback_{seq:05d}';self.fresh(rb,expected_published,f'segment_{seq:05d}')
        need(self.read_state(rb)==dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='PUBLISHED',seq=seq,count=count,head=head,manifest_sha256=last_receipt.get('manifest_sha256'),staged_commit=last_receipt.get('staged')),'resume remote state mismatch')
        need(self.remote_tip()==expected_published,'resume remote tip mismatch')
        self.initialized=True;self.failed=False
        return out
    def recover_published(self,local,cold,n,expected,prev_receipt,old_chain_head,initial_head,audits=None):
        """Recover one remote PUBLISHED segment whose receipt was not written.

        v19 only: production cache mode. Verifies remote ref equals the exact
        expected PUBLISHED commit, parent commit chain (published -> staged ->
        previous published), STAGED/PUBLISHED STATE blobs, tree-only whitelist,
        and performs a fresh independent cold checkout of PUBLISHED payload
        bytes from the remote branch (blobs are absent from the tree cache) that
        must equal local archive, cold archive and the expected state/manifest.
        No native transition is executed here and no receipt is written here.
        """
        need(self.allow_production and self.cache_enabled,'recovery requires production cache mode')
        need(not self.initialized and not self.failed,'recovery publisher state')
        need(self._verify_context is None,'recovery verify context')
        self.failed=True
        st=expected.get('state') if isinstance(expected.get('state'),dict) else expected.get('remote_state')
        pub=expected.get('published_commit') or expected.get('remote_published_commit')
        staged=expected.get('staged_commit') or expected.get('remote_staged_commit')
        prev=expected.get('previous_published_commit') or expected.get('remote_previous_published_commit')
        need(isinstance(st,dict) and st.get('schema')==SCHEMA and st.get('run_id')==self.run_id and st.get('root')==self.root_sha,'recovery state identity')
        need(st.get('phase')=='PUBLISHED' and st.get('seq')==n,'recovery state phase/seq')
        need(st.get('staged_commit')==staged,'recovery state staged commit')
        need(re.fullmatch(r'[0-9a-f]{40}',str(pub)) and re.fullmatch(r'[0-9a-f]{40}',str(staged)) and re.fullmatch(r'[0-9a-f]{40}',str(prev)),'recovery commit format')
        need(re.fullmatch(r'[0-9a-f]{64}',str(st.get('head'))) and re.fullmatch(r'[0-9a-f]{64}',str(st.get('manifest_sha256'))),'recovery state hashes')
        need(type(st.get('count')) is int,'recovery count')
        need(prev_receipt.get('segment')==n-1 and prev_receipt.get('published')==prev,'recovery previous receipt commit')
        need(prev_receipt.get('count',-1)+1<=st['count']<=prev_receipt.get('count',-1)+self.size,'recovery count range')
        need(re.fullmatch(r'[0-9a-f]{64}',str(old_chain_head)) and re.fullmatch(r'[0-9a-f]{40}',str(initial_head)),'recovery chain/initial')
        # Remote tip must be exactly the expected PUBLISHED commit.
        need(self.remote_tip()==pub,'recovery remote tip mismatch')
        self.cache_init(pub,depth=3)
        # Verify parent commit objects and graph from the remote-fetched commit/trees.
        for oid in (pub,staged,prev):
            need(self._cache_git('cat-file','-t',oid)=='commit','recovery commit object missing '+oid)
        need(self._cache_git('rev-parse',pub+'^')==staged,'recovery published parent != staged')
        need(self._cache_git('rev-parse',staged+'^')==prev,'recovery staged parent != previous published')
        need(self._cache_git('rev-parse',pub+':data/'+f'segment_{n:05d}')==self._cache_git('rev-parse',staged+':data/'+f'segment_{n:05d}'),'recovery published segment tree changed')
        diff_pub=self._cache_git('diff','--name-status',staged,pub).splitlines()
        need(diff_pub==['M\t'+STATE],'recovery published diff not STATE-only')
        # Fresh checkout of PUBLISHED STATE + segment tree; cache has no current
        # segment payload blobs, so checkout must fetch them from the remote.
        seg=f'segment_{n:05d}'
        rb=self.work/'recovery_published'
        self.fresh(rb,pub,seg,base=prev)
        state=self.read_state(rb)
        need(state==st,'recovery PUBLISHED state mismatch')
        segdir=rb/'data'/seg
        mb=(segdir/'manifest.json').read_bytes()
        need(arc.sha(mb)==st['manifest_sha256'],'recovery manifest sha mismatch')
        m=self.ns['manifest'](segdir/'manifest.json',st['manifest_sha256'])
        need(m.get('schema')==SCHEMA and m.get('run_id')==self.run_id and m.get('root')==self.root_sha,'recovery manifest identity')
        need(m.get('segment')==n and m.get('start')==prev_receipt['count']+1 and m.get('end')==st['count'],'recovery manifest range')
        need(m.get('previous')==prev_receipt.get('head') and m.get('anchor')==st['head'],'recovery manifest chain/anchor')
        need(m.get('dirs')==[seg],'recovery manifest dirs')
        # Tree whitelist for previous->staged must be exactly the new segment's
        # manifest+chunk objects plus STATE, and nothing else.
        expected_tree={f'data/{seg}/manifest.json'} | {f'data/{seg}/objects/{h}' for f in m['files'] for h in f['chunks']}
        got_tree=set(self._cache_git('ls-tree','-r','--name-only',staged,'--','data/'+seg).splitlines())
        need(got_tree==expected_tree,'recovery staged segment tree whitelist mismatch')
        diff_prev={}
        for line in self._cache_git('diff','--name-status',prev,staged).splitlines():
            parts=line.split('\t')
            need(len(parts)==2,'recovery diff format')
            diff_prev[parts[1]]=parts[0]
        expected_diff={p:'A' for p in expected_tree}; expected_diff[STATE]='M'
        need(diff_prev==expected_diff,'recovery staged diff whitelist mismatch')
        # Verify STAGED and previous PUBLISHED state blobs freshly from remote;
        # these small STATE metadata blobs may enter the cache, while current
        # segment payload chunk blobs were absent and were fetched fresh above.
        staged_state_raw=self.git_raw('show',f'{staged}:{STATE}',cwd=self.cache_path)
        try: staged_state=json.loads(staged_state_raw)
        except Exception as exc: raise RuntimeError('recovery staged state invalid: '+str(exc))
        need(staged_state_raw==self.ns['J'](staged_state),'recovery staged state noncanonical')
        need(staged_state==dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='STAGED',seq=n,count=st['count'],head=m['anchor'],manifest_sha256=st['manifest_sha256']),'recovery staged state mismatch')
        prev_state_raw=self.git_raw('show',f'{prev}:{STATE}',cwd=self.cache_path)
        try: prev_state=json.loads(prev_state_raw)
        except Exception as exc: raise RuntimeError('recovery previous state invalid: '+str(exc))
        need(prev_state_raw==self.ns['J'](prev_state),'recovery previous state noncanonical')
        need(prev_state==dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='PUBLISHED',seq=n-1,count=prev_receipt['count'],head=prev_receipt['head'],manifest_sha256=prev_receipt['manifest_sha256'],staged_commit=prev_receipt['staged']),'recovery previous state mismatch')
        # Local/cold archive prefix audit and exact fresh PUBLISHED payload check.
        if audits is None:
            la=arc.audit(Path(local),self.root_sha,st['count'],st['head'])
            ra=arc.audit(Path(cold),self.root_sha,st['count'],st['head'])
        else:
            la=audits.get('local');ra=audits.get('remote')
        need(isinstance(la,dict) and isinstance(ra,dict) and la==ra,'recovery local/cold audit mismatch')
        need(la.get('verified')==st['count'] and la.get('closed')==st['count'] and la.get('head')==st['head'] and la.get('tail') is None,'recovery audit anchor mismatch')
        cb=arc.read(Path(local)/seg/'CLOSE.json')
        c=arc.decode(cb)
        need(cb==arc.canon(c) and c.get('segment')==n and c.get('start')==prev_receipt['count']+1 and c.get('end')==st['count'],'recovery close identity/range')
        need(c.get('previous')==prev_receipt.get('head') and c.get('root_sha256')==self.root_sha,'recovery close chain/root')
        need(arc.sha(cb)==m['anchor'],'recovery close anchor mismatch')
        need(c.get('after_checkpoint_sha256')==la.get('end_checkpoint_sha256'),'recovery close checkpoint mismatch')
        self._verify_tree(rb,seg,m,mb,st['manifest_sha256'],Path(local),Path(cold),cb,self.ns,state_expected=st,staged_pkt=None)
        restored=sum(len(self.ns['filebytes'](f,segdir/'objects')) for f in m['files'])
        self.recovered_info=dict(segment=n,count=st['count'],head=m['anchor'],manifest_sha256=st['manifest_sha256'],
                                 staged_commit=staged,published_commit=pub,previous_published_commit=prev,
                                 previous_receipt=prev_receipt,initial_head=initial_head,old_chain_head=old_chain_head,
                                 state=state,staged_state=staged_state,previous_state=prev_state,manifest=m,
                                 close_obj=c,restored_bytes=restored,source_files=len(m['files']),
                                 local_audit=la,previous_checkpoint=c.get('before_checkpoint_sha256'),
                                 checkpoint=c.get('after_checkpoint_sha256'))
        self.initialized=True
        self.measure()
        return self.recovered_info
    def finalize_recovered(self,local,rec,path,digest):
        need(self.allow_production and self.recovered_info is not None and self.failed,'finalize recovery state')
        info=self.recovered_info
        need(rec.get('segment')==info['segment'] and rec.get('count')==info['count'] and rec.get('head')==info['head'],'recovery receipt fields')
        need(rec.get('manifest_sha256')==info['manifest_sha256'] and rec.get('staged')==info['staged_commit'] and rec.get('published')==info['published_commit'],'recovery receipt commits/manifest')
        need(rec.get('previous_published_commit')==info['previous_published_commit'],'recovery receipt previous commit')
        vr=verify_receipt_files(self.receipt_dir,Path(local),info['segment'],self.size,info['initial_head'],digest)
        need(vr['complete'] and vr['last_segment']==info['segment'] and vr['last_published_commit']==info['published_commit'],'recovery receipt chain invalid')
        need(vr['last_head']==info['head'] and vr['last_count']==info['count'] and vr['last_manifest_sha256']==info['manifest_sha256'],'recovery receipt summary mismatch')
        self.expected=info['published_commit'];self.seq=info['segment'];self.count=info['count'];self.head=info['head']
        self.last_checkpoint=info['checkpoint'];self.initial_head=info['initial_head'];self.receipt_chain_head=digest
        self.last_receipt_path=path;self.receipts=[rec];self.resumed_last_receipt=rec
        self.initialized=True;self.failed=False;self._verify_context=None
        return True
    def verify_terminal(self,local,expected_segments):
        ch=self.verify_receipt_chain(local,expected_segments)
        ch=dict(ch)
        try:
            tip=self.remote_tip();tip_err=None
        except Exception as exc:
            tip=None;tip_err=str(exc)
        ch.update(remote_ref=self.ref,remote_tip=tip,expected_tip=self.expected,
                  remote_matches_expected=(tip==self.expected and tip is not None),
                  remote_error=tip_err,terminal_complete=bool(ch['complete'] and tip==self.expected and tip is not None))
        return ch
    def summary(self,local=None,expected_segments=None):
        last=self.receipts[-1] if self.receipts else getattr(self,'resumed_last_receipt',None)
        chain=self.verify_receipt_chain(local,expected_segments) if (local is not None or expected_segments is not None) else None
        return dict(schema=RECEIPT_SUMMARY_SCHEMA,segment_count=self.seq,
                    receipt_count=(chain['present_count'] if chain is not None else len(self.receipts)),
                    chain_head=self.receipt_chain_head,last_receipt_path=self.last_receipt_path,
                    last_segment=self.seq,last_published_count=self.count,
                    last_published_commit=(last['published'] if last else None),
                    last_manifest_sha256=(last['manifest_sha256'] if last else None),
                    last_head=(last['head'] if last else None),
                    receipts_dir=(str(self.receipt_dir) if self.receipt_dir is not None else None),
                    receipt_file_cap=RECEIPT_FILE_CAP,publisher_failed=self.failed,
                    receipt_chain=chain)
    @staticmethod
    def _transient_git_error(err):
        e=err.lower()
        if 'filtering not recognized' in e:return False
        return any(x in e for x in ('unable to access','connection','timed out','remote end hung up','gnutls',
                                    'tls','kex_exchange','broken pipe','early eof','temporary failure',
                                    'could not resolve','reset by peer','operation timed out','ssh: connect'))
    def git(self,*args,cwd=None,env=None):
        cwd=Path(cwd) if cwd is not None else self.writer
        # No remote credential printed; cooperative repo configured by caller.
        e=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_CONFIG_NOSYSTEM='1') if env is None else env
        attempts=GIT_NETWORK_RETRIES if (self.allow_production and args and args[0] in ('fetch','ls-remote','checkout')) else 1
        timeout=1800 if (self.allow_production and args and args[0] in ('fetch','checkout')) else 600
        last=None; rc=None
        for k in range(attempts):
            try:
                p=subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=cwd,env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
            except subprocess.TimeoutExpired:
                last='Git operation timed out'; rc='timeout'
                if k+1<attempts:
                    import time as _time
                    _time.sleep(min(2**k,5))
                    continue
                break
            err=p.stderr.decode(errors='replace')
            if p.returncode==0:
                if args and args[0]=='fetch' and 'filtering not recognized' in err:
                    raise RuntimeError('Git server does not support blob filter; refusing degraded full-history fetch')
                return p.stdout.decode().strip()
            last=err; rc=p.returncode
            if k+1<attempts and self._transient_git_error(err):
                import time as _time
                _time.sleep(min(2**k,5))
                continue
            break
        raise RuntimeError('Git operation failed: '+str(args[0])+' exit='+str(rc))
    def git_raw(self,*args,cwd=None,env=None):
        cwd=Path(cwd) if cwd is not None else self.writer
        e=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_CONFIG_NOSYSTEM='1') if env is None else env
        attempts=GIT_NETWORK_RETRIES if (self.allow_production and args and args[0] in ('show',)) else 1
        timeout=1800 if (self.allow_production and args and args[0]=='show') else 600
        rc=None
        for k in range(attempts):
            try:
                p=subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=cwd,env=e,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
            except subprocess.TimeoutExpired:
                rc='timeout'
                if k+1<attempts:
                    import time as _time
                    _time.sleep(min(2**k,5))
                    continue
                break
            if p.returncode==0:return p.stdout
            rc=p.returncode
            err=p.stderr.decode(errors='replace')
            if k+1<attempts and self._transient_git_error(err):
                import time as _time
                _time.sleep(min(2**k,5))
                continue
            break
        raise RuntimeError('Git operation failed: '+str(args[0])+' exit='+str(rc))
    def _status_lines(self):
        out=self.git_raw('status','--porcelain','--untracked-files=all','--','data',cwd=self.writer).decode()
        return out.splitlines()
    def _diff_map(self,old,new):
        lines=self.git('diff','--name-status',old,new,cwd=self.writer).splitlines()
        out={}
        for line in lines:
            parts=line.split('\t')
            need(len(parts)>=2,'diff status format')
            need(parts[1] not in out,'duplicate diff path')
            out[parts[1]]=parts[0]
        return out
    def initialize(self):
        """Create the production run ref once with UNARMED state; verify cold readback.
        A conservative scratch reservation is charged BEFORE any Git write; on any
        failure the scratch tree is rescanned, retained, and accounting marked uncertain.
        """
        need(self.allow_production and not self.initialized and not self.failed,'initialize state')
        self.failed=True
        token=self.begin_git_phase('git_initialize',GIT_INIT_RESERVE)
        try:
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
            if self.cache_enabled:
                self.cache_init(initial,depth=1)
            self.expected=initial;self.initial_head=initial;self.initialized=True;self.failed=False
            self.end_git_phase(token,'git_initialize',ok=True)
            self.init_snapshot=self.measure()
            return initial
        except BaseException:
            try:self.end_git_phase(token,'git_initialize',ok=False)
            except Exception:pass
            raise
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
    def _reconcile_work(self,label,uncertain):
        self.storage.reconcile_tree(self.work,label=label,mark_uncertain=uncertain)
    def _verify_tree(self,root,seg,m,mb,mh,local,cold,cb,ns,state_expected=None,staged_pkt=None):
        base=Path(root);segdir=base/'data'/seg
        raw_m=(segdir/'manifest.json').read_bytes()
        need(raw_m==mb and arc.sha(raw_m)==mh,'tree manifest bytes')
        v=ns['manifest'](segdir/'manifest.json',mh);need(v==m,'tree manifest object')
        keys={h for f in v['files'] for h in f['chunks']}
        need(keys=={p.name for p in (segdir/'objects').iterdir()},'tree object set')
        for h in keys:
            b=(segdir/'objects'/h).read_bytes()
            need(re.fullmatch('[0-9a-f]{64}',h) and arc.sha(b)==h,'tree object hash')
            if staged_pkt is not None:
                need(b==(Path(staged_pkt)/'objects'/h).read_bytes(),'tree object equals staged cold object')
        close_seen=False
        for f in v['files']:
            name=safe(f['path']);b=ns['filebytes'](f,segdir/'objects')
            need(b==arc.read(Path(local)/name),'tree bytes equal local original')
            need(b==arc.read(Path(cold)/name),'tree bytes equal verified cold copy')
            if f['path']==seg+'/CLOSE.json':
                need(b==cb,'tree close bytes');close_seen=True
        need(close_seen,'tree close manifest entry present')
        if state_expected is not None:
            raw_s=(base/STATE).read_bytes()
            need(raw_s==ns['J'](state_expected),'tree state bytes')
            need(json.loads(raw_s)==state_expected,'tree state object')
        return True
    def _pre_published_verify(self,staged_state):
        ctx=self._verify_context
        need(ctx is not None,'missing pre-published verification context')
        self._verify_tree(self.writer,ctx['seg'],ctx['m'],ctx['mb'],ctx['mh'],ctx['local'],ctx['cold'],ctx['cb'],ctx['ns'],state_expected=staged_state,staged_pkt=ctx['pkt'])
    def begin_git_phase(self,label,amount):
        token=self.storage.reserve(self.work,amount,label)
        return token
    def end_git_phase(self,token,label,ok=True):
        try:
            self._reconcile_work(label,not ok)
        finally:
            self.storage.release_reservation(token)
        used=self.storage.max_used()
        cap=self.storage.limit-self.storage.receipt_reserve
        if used>cap:
            self.failed=True
            self.storage.uncertain_operations.append(label+':post_cap')
            raise RuntimeError('publication storage cap after operation')
        return used
    def _cache_git(self,*args):
        need(self.cache_path.is_dir(),'tree cache missing')
        return self.git(*args,cwd=self.cache_path)
    def cache_init(self,tip,depth=1):
        need(self.cache_enabled and not self.cache_path.exists(),'cache init state')
        need(re.fullmatch(r'[0-9a-f]{40}',str(tip)),'cache tip commit')
        self.git('init','--bare','-q',str(self.cache_path),cwd=self.work)
        self.git('remote','add','origin',self.url,cwd=self.cache_path)
        self.git('config','remote.origin.promisor','true',cwd=self.cache_path)
        self.git('config','remote.origin.partialclonefilter','blob:none',cwd=self.cache_path)
        self._cache_git('fetch',f'--depth={int(depth)}','--filter=blob:none','origin',self.ref)
        need(self._cache_git('rev-parse','FETCH_HEAD')==tip,'tree cache fetch head mismatch')
        need(self.status(self.cache_path)==tip,'tree cache remote tip mismatch')
        need(self._cache_git('cat-file','-t',tip)=='commit','tree cache commit missing')
        self._cache_git('update-ref','refs/uh2/base',tip)
        self.cache_base=tip
        return tip
    def cache_update(self,tip):
        need(self.cache_enabled and self.cache_path.is_dir(),'tree cache missing')
        need(self.cache_base is not None,'tree cache base missing')
        need(re.fullmatch(r'[0-9a-f]{40}',str(tip)),'cache update commit')
        self._cache_git('fetch','--depth=1','--filter=blob:none','origin',self.ref)
        need(self._cache_git('rev-parse','FETCH_HEAD')==tip,'tree cache update mismatch')
        need(self.status(self.cache_path)==tip,'tree cache update remote tip mismatch')
        self._cache_git('update-ref','refs/uh2/base',tip)
        self.cache_base=tip
        return tip
    def fresh(self,d,expected,seg,base=None):
        d.mkdir()
        if self.cache_enabled and base is not None:
            need(self.cache_path.is_dir(),'tree cache required for production fresh')
            need(re.fullmatch(r'[0-9a-f]{40}',str(base)),'tree cache base commit')
            self.git('init','-q',cwd=d);self.git('remote','add','origin',self.url,cwd=d)
            need(self.status(d)==expected,'fresh stale remote head')
            info=(d/'.git'/'objects'/'info');info.mkdir(parents=True,exist_ok=True)
            (info/'alternates').write_text(str((self.cache_path/'objects').resolve())+'\n')
            self.git('config','remote.origin.promisor','true',cwd=d)
            self.git('config','remote.origin.partialclonefilter','blob:none',cwd=d)
            self.git('update-ref','refs/remotes/origin/cachebase',base,cwd=d)
            (d/'.git'/'shallow').write_text(base+'\n')
            self.git('sparse-checkout','init','--no-cone',cwd=d)
            self.git('sparse-checkout','set','--no-cone','/'+STATE,'/data/'+seg+'/**',cwd=d)
            if expected!=base:
                self.git('fetch','--filter=blob:none','origin',self.ref,cwd=d)
                need(self.git('rev-parse','FETCH_HEAD',cwd=d)==expected,'fetch head race')
                self.git('checkout','--detach','FETCH_HEAD',cwd=d)
            else:
                self.git('checkout','--detach',expected,cwd=d)
            need(self.git('rev-parse','HEAD',cwd=d)==expected and self.status(d)==expected,'cold head')
            self.measure()
            return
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
        # Safe CAS: verify all tree/diff whitelists and exact committed bytes
        # BEFORE pushing anything. Unexpected untracked/modified paths cause a
        # pre-push failure; the remote branch is not mutated on rejection.
        phase=state.get('phase');old_expected=self.expected
        need(re.fullmatch(r'[0-9a-f]{40}',str(old_expected)),'expected commit')
        need(self.git('rev-parse','HEAD',cwd=self.writer)==old_expected,'writer head != expected')
        need(self.status(self.writer)==old_expected,'stale remote head')
        need(self._status_lines()==[],'writer not clean before transition: '+','.join(self._status_lines()[:4]))
        if phase=='PUBLISHED' and self._verify_context is not None:
            self._pre_published_verify(self._verify_context['staged_state'])
        self.measure()
        if phase=='STAGED':
            need(all(isinstance(p,str) and p.startswith('data/') and p!=STATE and '..' not in Path(p).parts for p in extra),'extra data paths')
            allowed_extra=sorted(extra)
        elif phase=='PUBLISHED':
            need(not extra,'published extra files forbidden');allowed_extra=[]
        else:
            raise RuntimeError('unexpected transition phase')
        expected_paths=set(allowed_extra)|{STATE}
        # Write only expected paths; refuse conflict with existing content.
        state_raw=self.ns['J'](state)
        for path in allowed_extra:
            dest=self.writer/path;raw=extra[path]
            if dest.exists():need(dest.read_bytes()==raw,'immutable evidence conflict')
            else:
                dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
        (self.writer/STATE).write_bytes(state_raw)
        # Working tree may now contain only allowed new paths and STATE.
        now_paths=set()
        for line in self._status_lines():
            need(len(line)>=4,'status format')
            code,path=line[:2],line[3:]
            need(path in expected_paths,'unexpected path before staging: '+path)
            need(code in ('??',' M'),'unexpected status before staging: '+code+' '+path)
            now_paths.add(path)
        need(now_paths==expected_paths,'missing expected working paths')
        self.git('add','--',*sorted(expected_paths),cwd=self.writer)
        # Exact staged diff must match whitelist (checked before commit).
        # git diff --cached --name-status HEAD compares index against HEAD.
        cached_lines=self.git('diff','--cached','--name-status','HEAD',cwd=self.writer).splitlines()
        cached={}
        for line in cached_lines:
            parts=line.split('\t');need(len(parts)>=2,'cached diff format');cached[parts[1]]=parts[0]
        expected_map={p:'A' for p in allowed_extra};expected_map[STATE]='M'
        need(cached==expected_map,'staged diff whitelist mismatch')
        # No untracked/unstaged leftovers; all expected paths staged A/M.
        for line in self._status_lines():
            code,path=line[:2],line[3:]
            need(path in expected_paths,'unexpected path after staging: '+path)
            need((path==STATE and code=='M ') or (path in allowed_extra and code=='A '),'unexpected staged status '+code+' '+path)
        self.git('-c','user.name=ASM I08 workflow','-c','user.email=asm-i08@users.noreply.github.com','commit','-q','-m',label,cwd=self.writer)
        target=self.git('rev-parse','HEAD',cwd=self.writer)
        need(self.git('rev-parse',target+'^',cwd=self.writer)==old_expected,'commit parent mismatch')
        # Verify committed tree diff and exact committed bytes before push.
        committed=self._diff_map(old_expected,target)
        need(committed==expected_map,'committed diff whitelist mismatch')
        for path in allowed_extra:
            need(self.git_raw('cat-file','blob',f'{target}:{path}',cwd=self.writer)==extra[path],'committed extra bytes mismatch: '+path)
        need(self.git_raw('cat-file','blob',f'{target}:{STATE}',cwd=self.writer)==state_raw,'committed STATE bytes mismatch')
        need(self._status_lines()==[],'writer dirty after commit: '+','.join(self._status_lines()[:4]))
        # Recheck remote head immediately before non-force push.
        need(self.status(self.writer)==old_expected,'stale remote head before push')
        self.git('push','origin','HEAD:'+self.ref,cwd=self.writer)
        need(self.status(self.writer)==target,'push readback head')
        self.measure()
        self.expected=target
        return target
    @staticmethod
    def _syncfs(path):
        import ctypes
        fd=os.open(str(path),os.O_RDONLY|os.O_DIRECTORY)
        try:
            libc=ctypes.CDLL(None,use_errno=True)
            if libc.syncfs(fd)!=0: raise OSError(ctypes.get_errno(),'syncfs failed')
        finally:
            os.close(fd)
    def publish(self,local,cold,n,archive_mod,storage):
        need(storage is self.storage and archive_mod is arc and not self.failed,'publisher not reusable after failure')
        self.failed=True  # cleared only after exact verified publication, never on error
        token=self.begin_git_phase(f'git_publish_segment_{n}',git_segment_reserve(self.size))
        try:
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
            previous_published=self.expected
            cache_kw=dict(base=previous_published) if self.cache_enabled else {}
            self.writer=w/'writer';self.fresh(self.writer,self.expected,seg,**cache_kw)
            s=self.read_state(self.writer)
            need(s==dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='UNARMED',seq=0,count=0,head=prior) if n==1 else
                 s.get('phase')=='PUBLISHED' and s.get('seq')==self.seq and s.get('count')==self.count and s.get('head')==prior,'prior state')
            state=dict(schema=SCHEMA,run_id=self.run_id,root=self.root_sha,phase='STAGED',seq=n,count=c['end'],head=m['anchor'],manifest_sha256=mh)
            prefix='data/'+seg+'/';extra={prefix+str(p.relative_to(out)):p.read_bytes() for p in sorted(out.rglob('*')) if p.is_file()}
            staged=self.transition(state,extra,'UH2 fixture STAGED '+seg)
            coldgit=w/'cold';self.fresh(coldgit,staged,seg,**cache_kw)
            need(self.read_state(coldgit)==state,'cold staged state')
            pkt=coldgit/'data'/seg;v=ns['manifest'](pkt/'manifest.json',mh)
            need(v==m and ns['J'](v)==mb and (pkt/'manifest.json').read_bytes()==mb,'cold manifest')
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
            self._syncfs(cold)
            # Pre-PUBLISHED writer working-tree verification (catches corruption
            # before any PUBLISHED commit/push; D v9 P0-3).
            self._verify_context=dict(seg=seg,m=m,mb=mb,mh=mh,local=local,cold=cold,cb=cb,ns=ns,pkt=pkt,staged_state=state)
            self._verify_tree(self.writer,seg,m,mb,mh,local,cold,cb,ns,state_expected=state,staged_pkt=pkt)
            pubstate=dict(state,phase='PUBLISHED',staged_commit=staged)
            pub=self.transition(pubstate,{},'UH2 fixture PUBLISHED '+seg)
            # Verify parent chain and exact STATE-only diff before accepting.
            need(self.git('rev-parse',pub+'^',cwd=self.writer)==staged,'published parent')
            changed=self.git('diff','--name-only',staged,pub,cwd=self.writer).splitlines()
            need(changed==[STATE],'published diff must be STATE only')
            # Final PUBLISHED commit cold readback: exact manifest/objects/bytes
            # must equal the STAGED cold-verified objects and local originals.
            # v18 restores full independent PUBLISHED cold read after D v17
            # showed remote payload corruption after STAGED/PUBLISHED could evade
            # state-only readback; no payload download may be skipped here.
            need(self.git('rev-parse',staged+':data/'+seg)==self.git('rev-parse',pub+':data/'+seg),'published segment tree changed')
            need(self.git('rev-parse',staged+':'+STATE)!=self.git('rev-parse',pub+':'+STATE),'published state unchanged')
            final=w/'final';self.fresh(final,pub,seg,**cache_kw)
            need(self.read_state(final)==pubstate,'published state readback')
            self._verify_tree(final,seg,m,mb,mh,local,cold,cb,ns,state_expected=pubstate,staged_pkt=pkt)
            # Only after full PUBLISHED cold verification: advance the tree cache
            # to include this commit's trees; current-segment payload blobs were
            # never in the cache and are never needed by the cache for future
            # segment payload verification.
            if self.cache_enabled:
                self.cache_update(pub)
            self._verify_context=None
            measured=self.measure()
            # Retire only the disposable transfer workspace AFTER final
            # PUBLISHED cold integrity verification.
            tracked=[p for p in self.storage.records if p==w or w in p.parents]
            shutil.rmtree(w)
            for q in tracked:
                self.storage.observe(q)
                if self.storage.records[q]==(0,0,None):del self.storage.records[q]
            post=self.measure()
            rec=dict(segment=n,count=c['end'],head=m['anchor'],manifest_sha256=mh,staged=staged,published=pub,
                     previous_published_commit=previous_published,
                     source_files=len(m['files']),restored_bytes=restored,git_scratch_storage=measured,
                     measured_peak_logical=self.peak_logical,measured_peak_allocated=self.peak_allocated,
                     post_cleanup_storage=post,scratch_retired=not w.exists(),
                     initial_publication_storage=(self.init_snapshot if n==1 else None))
            if self.receipt_dir is not None:
                path,digest,rec=append_segment_receipt(self.receipt_dir,rec,self.receipt_chain_head,self.storage)
                self.last_receipt_path=path;self.receipt_chain_head=digest
            else:
                rec=dict(rec,previous_receipt_sha256=self.receipt_chain_head)
                self.receipt_chain_head=arc.sha(ns['J'](rec)+b'\n')
            self.receipts.append(rec)
            self.seq=n;self.count=c['end'];self.head=m['anchor'];self.last_checkpoint=c['after_checkpoint_sha256'];self.failed=False
            self.end_git_phase(token,f'git_publish_segment_{n}',ok=True)
            return restored
        except BaseException:
            self._verify_context=None
            try:self.end_git_phase(token,f'git_publish_segment_{n}',ok=False)
            except Exception:pass
            raise
