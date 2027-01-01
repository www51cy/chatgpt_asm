"""Independent local reconstruction of archived engineering transitions.
Uses the pinned inherited ROMs as arithmetic primitives; no open_kernel import.
No new machine transition calls.
"""
import gzip,hashlib,json,sys,collections,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r.physics import widened,sha48
R=json.loads((HERE/'open_engineering_result.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in R['sources'].items():assert sha(ROOT/p)==h
p=HERE/'open_engineering_ledger.json.gz';assert sha(p)==R['ledger_sha256']
with gzip.open(p,'rt') as f: L=json.load(f)
HOLE=3
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def checkpoint_sha(c,s):
    x={'config':c,'state':s}
    e={'payload':x,'sha256':hashlib.sha256(canon(x).encode()).hexdigest()}
    return hashlib.sha256(canon(e).encode()).hexdigest()
def val(z):
    if HOLE in z:return None
    return sum(v*3**i for i,v in enumerate(z))
def enc(n,w):return [n//3**i%3 for i in range(w)]
def fs(c,b):return [val(b['trits'][i:i+c['width']]) for i in range(0,len(b['trits']),c['width'])]
def sig(c,b):
    x=fs(c,b);n=c['fields']*c['slots']
    return [None if None in x[i:i+5] else [x[i]%6]+[v%n for v in x[i+1:i+5]] for i in range(0,len(x),5)]
def verify(row):
    c=row['config'];old=row['before'];e=row['event'];t=old['tick'];token=e['token'];w=c['width'];N=c['fields'];n=N*w;total=N*c['slots']
    assert row['before_sha']==checkpoint_sha(c,old) and row['after_sha']==checkpoint_sha(c,row['after'])
    a=copy.deepcopy(old['bodies']);cost=2048+32*c['slots']+512*sum(b['status']!=0 for b in a);ic=[];gc=[];rv=[];release=[]
    ids=[(t+k)%n for k in range(48)]
    for j,b in enumerate(a):
        if b['status'] not in (2,3) or token==0x110000:continue
        z=widened([b['trits'][k] for k in ids],token);cost+=2048
        for k,v in zip(ids,z):
            if b['trits'][k]!=v:ic.append([j,k,b['trits'][k],v]);b['trits'][k]=v
    kill={j for j,b in enumerate(a) if b['status'] and t-b['born']>=c['ttl']}
    kill|={j for j,b in enumerate(a) if b['status']==1 and b['parent'][0] in kill}
    for j in sorted(kill):
        release.append([j,a[j]['epoch']]);a[j]={'status':0,'epoch':a[j]['epoch'],'born':0,'parent':None,'trits':[3]*n}
    for j,b in enumerate(a):
        if b['status'] not in (2,3):continue
        _,(trigger,k,v)=sha48([b['trits'][i] for i in ids]);cost+=6144
        if trigger==0:
            d=(t+k)%n;gc.append([j,d,b['trits'][d],v]);b['trits'][d]=v
        if b['status']==3 and sig(c,b)!=sig(c,old['bodies'][j]):
            b['status']=2;rv.append(j)
    assert (ic,gc,release,rv,a)==(e['input_changes'],e['gate_changes'],e['releases'],e['revivals'],e['pre_rel'])
    X=[v for b in a for v in fs(c,b)]
    def permit(j,k):
        q=a[k//N]
        return q['status'] in (2,3) or q['status']==1 and q['parent']==[j,a[j]['epoch']]
    offers=[];reject=[]
    for j,b in enumerate(a):
        if b['status']!=2:continue
        cost+=n
        for k,word in enumerate(sig(c,b)):
            i=k*5;raw=X[j*N+i:j*N+i+5]
            if word is None:reject.append([j,i,'hole']);continue
            op,u,v,m,d=word;target=d//N;q=a[target]
            rec=dict(actor=j,window=i,raw=raw,word=word)
            if op<=2:
                args=[u,m] if op==0 else [u,v,m];cost+=len(args)*w
                if any(X[p] is None or not permit(j,p) for p in args) or not permit(j,d):
                    reject.append([j,i,'access_or_hole']);continue
                mod=X[m] or 3**w
                x=X[u];vout=x if op==0 else x+X[v] if op==1 else x-X[v]
                cost+=4*w+2
                rec.update(kind='WRITE',target=d,reads=[[p,X[p]] for p in args],value=vout%mod)
            else:
                cost+=16
                if op==3 and q['status']==0 and q['epoch']<2**32-1 and not any(p['status']==1 and p['parent']==[j,b['epoch']] for p in a):
                    rec.update(kind='ALLOC',target=target)
                elif op==4 and q['status']==1 and q['parent']==[j,b['epoch']] and HOLE not in q['trits']:
                    rec.update(kind='SEAL',target=target)
                elif op==5:rec.update(kind='HALT',target=j)
                else:reject.append([j,i,'lifecycle_guard']);continue
            offers.append(rec)
    assert offers==e['offers'] and reject==e['rejected']
    grouped=collections.defaultdict(list);alloc=collections.defaultdict(set)
    for q in offers:
        k=(q['kind']=='WRITE',q['target']);grouped[k].append(q)
        if q['kind']=='ALLOC':alloc[q['actor']].add(k)
    bad={k for k,es in grouped.items() if len({(q['kind'],q.get('value') if k[0] else q['actor']) for q in es})>1}
    for ks in alloc.values():
        if len(ks)>1:bad|=ks
    assert e['conflicts']==[list(k) for k in sorted(bad)]
    post=copy.deepcopy(a);acc=[]
    for k in sorted(grouped,key=lambda k:(not k[0],k[1])):
        if k in bad:continue
        es=grouped[k];acc+=es;q=es[0]
        if q['kind']=='WRITE':
            j,f=divmod(q['target'],N);post[j]['trits'][f*w:(f+1)*w]=enc(q['value'],w)
        elif q['kind']=='ALLOC':
            j=q['target'];p=q['actor'];post[j]={'status':1,'epoch':a[j]['epoch']+1,'born':t,'parent':[p,a[p]['epoch']],'trits':[3]*n}
        elif q['kind']=='SEAL':post[q['target']].update(status=2,born=t)
        else:post[q['target']]['status']=3
    for j,b in enumerate(a):
        if b['status']==post[j]['status']==3 and sig(c,b)!=sig(c,post[j]):post[j]['status']=2
    assert e['accepted']==acc and row['after']==dict(tick=t+1,cursor=old['cursor']+1,bodies=post)
    assert cost+len(grouped)*w==e['cost']<=c['credit']
for row in L['formation']+L['life']+[L['age']]:verify(row)
assert len(L['formation'])+len(L['life'])+1==46
assert all(a['after']==b['before'] for a,b in zip(L['life'],L['life'][1:]))
a,b=L['formation']
assert a['before']==b['before']
assert [q['target'] for q in a['event']['accepted'] if q['kind']=='ALLOC']==[1]
assert not any(q['kind']=='ALLOC' for q in b['event']['accepted'])
alloc=[r['after']['tick'] for r in L['life'] if any(q['kind']=='ALLOC' for q in r['event']['accepted'])]
birth=[r['after']['tick'] for r in L['life'] if any(q['kind']=='SEAL' for q in r['event']['accepted'])]
assert alloc==[1] and birth==[42]
birthrow=L['life'][41]['after']['bodies'][1]
ctr=collections.Counter(fs(L['life'][41]['config'],birthrow))
assert ctr=={0:38,1:2}
last=L['life'][-1]
child=[q for q in last['event']['accepted'] if q['actor']==1]
assert len(child)==8 and all(q['kind']=='WRITE' and q['target']==0 and q['value']==0 for q in child)
assert fs(last['config'],last['event']['pre_rel'][0])[0]==0
assert L['age']['event']['releases']==[[0,1],[1,1]] and L['age']['after']['bodies'][2]['status']==2
print(json.dumps({'verified_full_engineering_ticks':46,'formation_actual_alloc':1,'formation_absent_alloc':0,'alloc_tick':alloc,'birth_tick':birth,'birth_field_values':dict(ctr),'child_same_value_writes':len(child),'independent_child_output_change':False,'age_release':L['age']['event']['releases']},sort_keys=True))
