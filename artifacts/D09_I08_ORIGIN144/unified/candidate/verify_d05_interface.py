"""D05 design-only confirmation model; no engine import or machine execution."""
import gzip, hashlib, json, sys
from collections import deque
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def need(x,msg):
    if not x:raise ValueError(msg)
def anchor(root):
    h=H(J(root));return dict(index=0,digest=h,state=h,manifest=h)
def token(identity,root,a,kind):
    return dict(kind=kind,identity=identity,root=root,head={k:v for k,v in a.items() if kind=='archive' or k!='manifest'})
def cas(current,expected,proposal,next_token,eligible):
    # In a real service next_token is derived from authenticated durable bytes,
    # not a prediction; this finite model uses the independently checked fixture.
    if proposal==current:return current
    need(expected==current and eligible and proposal==next_token,'CAS/identity/eligibility')
    return proposal

def check_cache(repo):
    m=json.loads((repo/'.bridge-manifest.json').read_bytes())
    for e in m['entries']:
        b=(repo/e['path']).read_bytes()
        need(len(b)==e['size'] and H(b)==e['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==e['sha'],'cache identity '+e['path'])
    return dict(commit=m['commit'],files=len(m['entries']))

def model(root,ms,heads):
    # D,U,B,M,A,R are counts of complete segments in each prefix. The model
    # intentionally does not model the partial unit or fsync internals.
    n=len(ms);rid=heads[0]['state'];identity=root['identity'];seen={(0,)*6};q=deque(seen);edges=crashes=retries=rejects=0
    unit=[token(identity,rid,h,'unit') for h in heads];arc=[token(identity,rid,h,'archive') for h in heads]
    def reject(fn):
        nonlocal rejects
        try:fn()
        except ValueError:rejects+=1;return
        raise ValueError('invalid CAS accepted')
    while q:
        s=q.popleft();d,u,b,m,a,r=s
        need(0<=r<=a<=m<=b<=u<=d<=n,'invariant')
        # Exact recovered index interval: archive 1..A, retained spool A+1..U.
        # Unit positions are real fixture indexes, not segment ordinals.
        need(heads[a]['index']<=heads[u]['index'] and heads[r]['index']<=heads[a]['index'],'prefix coverage')
        need(sum(ms[i]['last']-ms[i]['first']+1 for i in range(a))+sum(ms[i]['last']-ms[i]['first']+1 for i in range(a,u))==heads[u]['index'],'gap')
        # Crash leaves abstract durable state unchanged. Retrying the last
        # acknowledged token is idempotent (not an authorization to reclaim).
        crashes+=1
        for seq,k,ok in [(unit,u,u<d),(arc,a,a<m)]:
            need(cas(seq[k],seq[k],seq[k],None,False)==seq[k],'retry');retries+=1
            if k>0:reject(lambda:cas(seq[k],seq[k],seq[k-1],None,True))
            if k<n:
                p=seq[k+1];wrong={**p,'root':'0'*64};bad={**p,'head':{**p['head'],'digest':'0'*64}}
                reject(lambda:cas(seq[k],seq[k],wrong,p,True));reject(lambda:cas(seq[k],seq[k],bad,p,True))
                reject(lambda:cas(seq[k],{**seq[k],'root':'0'*64},p,p,True))
                if not ok:reject(lambda:cas(seq[k],seq[k],p,p,False))
        limits=(n,d,u,b,m,a)
        for i,limit in enumerate(limits):
            if s[i]>=limit:continue
            z=list(s);z[i]+=1;z=tuple(z)
            if i==1:need(cas(unit[u],unit[u],unit[u+1],unit[u+1],True)==unit[u+1],'unit CAS')
            if i==4:need(cas(arc[a],arc[a],arc[a+1],arc[a+1],True)==arc[a+1],'archive CAS')
            edges+=1
            if z not in seen:seen.add(z);q.append(z)
    need((n,)*6 in seen,'completion')
    # Counterexamples if safeguards are removed: confirmed unit without retained source,
    # or rollback to a stale archive head after reclaim. These are NOT legal states.
    bad_delete=(1,1,0,0,0,1);bad_rollback=(1,1,1,1,0,1)
    for d,u,b,m,a,r in (bad_delete,bad_rollback):need(r>a and r<=u,'counterexample')
    return dict(run=identity['run'],segments=n,units=heads[-1]['index'],states=len(seen),transitions=edges,crashChecks=crashes,retries=retries,rejectedCAS=rejects,unsafeCounterexamples=2)

def main(repo,segments):
    cache=check_cache(repo);d=repo/'design';prior=json.loads((d/'verified_d04_version_archive.json').read_bytes())['runs'];meta=json.loads((d/'verified_d04_word_journal.json').read_bytes());dense=json.loads((d/'verified_d04_word_capacity.json').read_bytes())
    raw=gzip.decompress((d/'d04_word_arms.jsonl.gz').read_bytes());need(H(raw)==meta['archive']['sha256'],'arms raw');roots=[x['root'] for x in map(json.loads,raw.splitlines())]
    raw=gzip.decompress((d/'d04_word_dense.jsonl.gz').read_bytes());need(H(raw)==dense['archive']['sha256'],'dense raw');roots.append(json.loads(raw.splitlines()[0]));results=[]
    for root,ref in zip(roots,prior,strict=True):
        a=anchor(root);heads=[a];ms=ref['archive']['segments'];directory=segments/root['identity']['run'];ident=root['identity']
        for m in ms:
            stem=directory/f"{m['first']:012d}-{m['last']:012d}"
            need(stem.with_suffix('.json').read_bytes()==J(m),'manifest bytes')
            h=hashlib.sha256();size=0;z=a.copy();need(m['first']==a['index']+1 and m['previous']==a['digest'] and m['firstBefore']==a['state'] and m['previousSegment']==a['manifest'],'segment predecessor')
            with gzip.open(stem.with_suffix('.jsonl.gz'),'rb') as f:
                for line in f:
                    x=json.loads(line);need(line==J(x)+b'\n' and x['index']==z['index']+1 and x['prev']==z['digest'] and x['before']==z['state'],'unit chain')
                    need(x['state']['identity']==ident and (x['engine'],x['format'],x['run'])==(ident['engine'],ident['journal'],ident['run']) and x['after']==H(J(x['state'])),'state/identity')
                    z.update(index=x['index'],digest=H(line),state=x['after']);h.update(line);size+=len(line)
            need((z['index'],z['digest'],z['state'],size,h.hexdigest())==(m['last'],m['lastDigest'],m['lastState'],m['bytes'],m['sha256']),'segment end');z['manifest']=H(J(m));heads.append(z);a=z
        need(a==dict(**ref['archive']['anchor']['head'],manifest=ref['archive']['anchor']['manifest']),'trusted end')
        results.append(model(root,ms,heads))
    totals={k:sum(r[k] for r in results) for k in ('segments','units','states','transitions','crashChecks','retries','rejectedCAS','unsafeCounterexamples')}
    return dict(cache=cache,runs=results,totals=totals,machine_units=0,scope='archived bytes + finite segment-boundary model; not live authority, power loss or machine restore')
if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
