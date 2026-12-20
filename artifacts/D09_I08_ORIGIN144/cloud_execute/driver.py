"""I08 single-window GitHub Actions caller. Frozen physics stays in window.py.
A separate committed authorization + exact external branch state are required.
No automatic tail re-run. A failed/staged transaction cannot initiate a window.
"""
import hashlib,json,os,platform,re,shutil,signal,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
DATA='artifacts/D09_I08_ORIGIN144/cloud_natural_data'
DBR='i08-natural-data-20261220'; CBR='i08-natural-control-20261220'
REF='refs/heads/'+DBR
STATE=DATA+'/STATE.json'
N=1164297;W=69632
sys.path.insert(0,str(HERE.parent/'window_publish'))
import publish as p
J=p.J;H=p.H
def require(x,msg):
    if not x:raise RuntimeError(msg)
def cmd(*a,cwd=ROOT,env=None):
    return subprocess.check_output(a,cwd=cwd,env=env,stderr=None).decode().strip()
def git(*a,cwd=ROOT,env=None):return cmd('git',*a,cwd=cwd,env=env)
def status():
    q=git('ls-remote','--exit-code','origin',REF).split()
    require(len(q)==2 and q[1]==REF and re.fullmatch('[0-9a-f]{40}',q[0]),'remote ref')
    return q[0]
def state_at(d):
    raw=(d/STATE).read_bytes();s=json.loads(raw)
    require(raw==J(s) and s['schema']=='I08-ORIGIN-CLOUD-STATE-1' and s['root']==p.n.ROOT_DIGEST,'state identity')
    return s
def put(d,path,raw):
    f=d/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
def cas(d,expected,s,extra,label):
    require(status()==expected and git('rev-parse','HEAD',cwd=d)==expected,'stale external head')
    for path,raw in extra.items():
        require(path.startswith(DATA+'/') and path!=STATE and '..' not in Path(path).parts,'data path')
        old=d/path
        if old.exists():require(old.read_bytes()==raw,'immutable evidence conflict')
        else:put(d,path,raw)
    put(d,STATE,J(s))
    git('add','--',DATA,cwd=d)
    require(git('diff','--cached','--name-only',cwd=d),'empty transaction')
    git('-c','user.name=ASM I08 workflow','-c','user.email=asm-i08@users.noreply.github.com','commit','-m',label,cwd=d)
    target=git('rev-parse','HEAD',cwd=d)
    require(git('rev-parse','HEAD^',cwd=d)==expected,'parent')
    git('push','origin','HEAD:'+REF,cwd=d)
    require(status()==target,'push readback head')
    return target
def fresh(path,expected):
    # New Git object database; checkout only the data subtree from the actual remote.
    require(status()==expected,'fresh stale head')
    url=git('remote','get-url','origin')
    require(url=='https://github.com/www51cy/chatgpt_asm','unexpected repository')
    # Use Actions checkout's repository credential without logging or writing it to the cold clone.
    hdr=git('config','--local','--get','http.https://github.com/.extraheader')
    require(hdr.lower().startswith('authorization:'),'missing repository credential')
    env=dict(os.environ,GIT_CONFIG_COUNT='1',GIT_CONFIG_KEY_0='http.https://github.com/.extraheader',GIT_CONFIG_VALUE_0=hdr)
    path.mkdir()
    git('init','-q',cwd=path,env=env);git('remote','add','origin',url,cwd=path,env=env)
    git('sparse-checkout','init','--cone',cwd=path,env=env);git('sparse-checkout','set',DATA,cwd=path,env=env)
    git('fetch','--depth=1','--filter=blob:none','origin',REF,cwd=path,env=env)
    require(git('rev-parse','FETCH_HEAD',cwd=path,env=env)==expected,'cold remote head')
    git('checkout','--detach','FETCH_HEAD',cwd=path,env=env)
    require(git('rev-parse','HEAD',cwd=path,env=env)==expected and status()==expected,'cold head')
    return state_at(path)
def source(d,msha,mpath,out):
    mraw=(d/mpath).read_bytes();require(H(mraw)==msha,'manifest hash')
    m=json.loads(mraw);require(J(m)==mraw,'canonical manifest')
    out.mkdir();(out/'objects').mkdir();(out/'manifest.json').write_bytes(mraw)
    for h in {h for f in m['files'] for h in f['chunks']}:
        require(re.fullmatch('[0-9a-f]{64}',h),'object key')
        b=(d/DATA/'objects'/h).read_bytes();require(H(b)==h,'remote object')
        (out/'objects'/h).write_bytes(b)
    return m
def bound(u):return min((u//W+1)*W,N)
def req_auth(q,s):
    auth=HERE/'AUTHORIZATION.json';require(auth.is_file(),'missing A authorization')
    a=p.n.validate_authorization(auth);x=a['document']['cloudExecution']
    require(q['authSHA']==a['sha256']==s['authSHA'],'authorization digest')
    require(x['dataBranch']==DBR and x['controlBranch']==CBR and x['driverSHA']==p.w.sha(Path(__file__)),'driver binding')
    require(x['workflowSHA']==p.w.sha(ROOT/'.github/workflows/i08-natural-cloud.yml'),'workflow binding')
    require(x['hostReportSHA']==p.w.sha(HERE.parent/'cloud_preflight/hosted-preflight.json'),'host report')
    require(x['tailAuditSHA']==p.w.sha(ROOT/'science/D09_I08_REMOTE_WINDOW/TAIL_BUDGET_AUDIT.md'),'tail audit')
    require(x['budgetCommit']=='35710580f314c845e2ecfa9ecac84f978fa7c7f7' and x['leaseCommit']=='7fabe7c4cb9865f3639dc47ab40edf673b2e01b5','audit evidence version')
    require(x['N']==N and x['W']==W and x['automaticTailRetry'] is False and x['jobTimeoutMinutes']==90,'budget')
    require(p.authorized('origin',auth)==a['sha256'],'frozen publication gate')
    return auth
def receipt(out,**x):
    out.write_bytes(J(dict(schema='I08-CLOUD-EXECUTION-RECEIPT-1',**x))+b'\n')
def main():
    require(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REF')=='refs/heads/'+CBR,'host/control branch')
    require(os.environ.get('GITHUB_RUN_ATTEMPT')=='1' and 'D09_NATURAL_AUTHORIZATION' not in os.environ,'attempt/env')
    require(git('rev-parse','HEAD')==os.environ['GITHUB_SHA'],'source commit')
    q=json.loads((HERE/'request.json').read_bytes());expected=q['expectedHead']
    require(re.fullmatch('[0-9a-f]{40}',expected) and status()==expected,'stale request')
    require(not (ROOT/'i08-local-authority-v2').exists(),'authority already exists')
    p.n.check()
    out=ROOT/'cloud-execution-receipt.json';run=os.environ['GITHUB_RUN_ID']
    with tempfile.TemporaryDirectory(prefix='i08-cloud-transaction-',dir=ROOT.parent) as tmp:
        tmp=Path(tmp);cold=tmp/'initial';s=fresh(cold,expected)
        git('fetch','--no-tags','--depth=1','origin',REF)
        require(git('rev-parse','FETCH_HEAD')==expected,'fetch race')
        d=tmp/'writer';git('worktree','add','--detach',str(d),expected)
        try:
            require(state_at(d)==s,'initial worktree state')
            if q['mode']=='readiness':
                require(s['phase']=='UNARMED' and s['u']==0 and s['execution']=='NOT_AUTHORIZED','readiness scope')
                # Actual hosted write on the formal registry, but no natural ticket.
                b=os.urandom(65536);h=H(b);path=DATA+'/readiness/'+h
                z=dict(s,phase='READY',readiness=dict(run=run,source=os.environ['GITHUB_SHA'],objectSHA=h,fromHead=expected))
                tip=cas(d,expected,z,{path:b},'I08 cloud zero-step readiness')
                new=tmp/'ready-readback';require(fresh(new,tip)==z and H((new/path).read_bytes())==h,'readiness cold readback')
                try:cas(d,expected,z,{},'stale control')
                except RuntimeError as e:require(str(e)=='stale external head','unexpected stale failure')
                else:raise RuntimeError('stale request accepted')
                require(status()==tip,'stale moved remote')
                receipt(out,mode='readiness',run=run,source=os.environ['GITHUB_SHA'],previous=expected,head=tip,objectSHA=h,objectBytes=len(b),staleRejected=True,naturalUnits=0,execution='NOT_AUTHORIZED')
                return
            require(q['mode']=='origin' and s['phase'] in ('ARMED','PUBLISHED') and s['execution']=='EXECUTION_AUTHORIZED','not an armed natural request')
            u=s['u'];end=bound(u);require(0<=u<N and q['first']==u+1,'prefix/budget')
            auth=req_auth(q,s)
            require(shutil.disk_usage(ROOT).free>=20_000_000_000,'disk admission')
            require(int(next(x.split()[1] for x in open('/proc/meminfo') if x.startswith('MemAvailable:')))*1024>=2_000_000_000,'memory admission')
            authority=ROOT/'i08-local-authority-v2'
            prior='NEW';prevSHA='NEW';anchor='NEW'
            if u:
                prevSHA=s['manifestSHA'];prevpath=s['manifestPath'];anchor=s['anchor']
                src=tmp/'prior-source';m=source(cold,prevSHA,prevpath,src)
                require(m['units']==u and m['anchor']==anchor,'prior identity')
                prior_prev='NEW' if m['previous']=='NEW' else cold/s['previousPath']
                p.restore(src,authority,prevSHA,prevSHA,prior_prev,m['previous'],'origin',auth)
                prior=cold/prevpath
            else:require(s['phase']=='ARMED' and not s.get('manifestSHA'),'first attempt')
            # CAS before the first actual advance. This ticket cannot roll back.
            ticket=dict(run=run,runAttempt=1,source=os.environ['GITHUB_SHA'],previous=expected,first=u+1,last=end,priorManifest=prevSHA,priorAnchor=anchor,authSHA=s['authSHA'])
            live=dict(s,phase='RUNNING',ticket=ticket)
            tip=cas(d,expected,live,{},'I08 natural attempt reserved')
            require(fresh(tmp/'ticket-readback',tip)==live,'ticket cold readback')
            require(status()==tip,'pre-step lease')
            args=[sys.executable,'-B',str(p.w.HERE/'window.py'),'origin',str(auth),anchor]
            proc=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=None)
            try: stdout,_=proc.communicate(timeout=2700)
            except subprocess.TimeoutExpired:
                proc.send_signal(signal.SIGTERM)
                try:stdout,_=proc.communicate(timeout=300)
                except subprocess.TimeoutExpired:proc.kill();proc.communicate();raise RuntimeError('safe pause did not complete')
            require(proc.returncode==0,'window process failure: do not retry')
            actual=json.loads(stdout);seal=actual['seal'];v=seal['state']['token']['u']
            require(u<v<=end and seal['first']==u+1,'window result budget')
            require(seal['status'] in ('PAUSED','COMPLETED_EOF'),'scientific terminal; preserve evidence')
            pack=tmp/'pack';p.pack(authority,pack,actual['anchor'],'origin',prior,prevSHA,auth)
            raw=(pack/'manifest.json').read_bytes();msha=H(raw);mpath=DATA+'/manifests/'+msha+'.json'
            extra={mpath:raw}
            for f in (pack/'objects').iterdir():
                b=f.read_bytes();require(H(b)==f.name,'local object');extra[DATA+'/objects/'+f.name]=b
            staged=dict(live,phase='STAGED',staged=dict(unit=v,manifestSHA=msha,manifestPath=mpath,anchor=actual['anchor']))
            st=cas(d,tip,staged,extra,'I08 immutable window objects staged')
            peer=tmp/'staged-readback';require(fresh(peer,st)==staged,'staged cold readback')
            src=tmp/'cold-source';source(peer,msha,mpath,src)
            backup=ROOT/'i08-unpublished-backup';authority.rename(backup)
            coldprior='NEW' if not u else peer/s['manifestPath']
            proof=p.restore(src,authority,msha,msha,coldprior,prevSHA,'origin',auth)
            require(proof['seal']==seal and proof['units']==v,'cold state proof')
            early=list(s.get('earlyWindows',[]));win=u//W
            if v<end:
                require(win not in early,'second early pause; staged evidence retained')
                early.append(win)
            final=dict(staged,phase='EOF' if v==N else 'PUBLISHED',u=v,manifestSHA=msha,manifestPath=mpath,previousPath='NEW' if not u else s['manifestPath'],anchor=actual['anchor'],earlyWindows=early)
            final.pop('staged')
            fin=cas(d,st,final,{},'I08 confirmed exact cold window publication')
            require(fresh(tmp/'final-readback',fin)==final,'final head readback')
            receipt(out,mode='origin',run=run,source=os.environ['GITHUB_SHA'],ticketHead=tip,stagedHead=st,head=fin,first=u+1,last=v,rawSHA=proof['rawSHA'],manifestSHA=msha,anchor=actual['anchor'],status=seal['status'])
        finally:
            git('worktree','remove','--force',str(d))
if __name__=='__main__':main()
