"""Independent local reconstruction of archived engineering transitions.
Uses the pinned inherited ROMs as arithmetic primitives; no open_kernel import.
No new machine transition calls.
"""
import gzip,hashlib,json,sys,collections,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r.physics import widened,sha48
R=json.loads((HERE/'relocatable_result.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in R['sources'].items():assert sha(ROOT/p)==h
p=HERE/'relocatable_ledger.json.gz';assert sha(p)==R['ledger_sha256']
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
def sig(c,b,actor):
    x=fs(c,b);n=c['fields']*c['slots'];out=[]
    for i in range(0,len(x),5):
        q=x[i:i+5]
        if None in q:out.append(None);continue
        u=q[0];start=3**c['width']-8
        if c['width']<3 or u<start:out.append([u%6]+[v%n for v in q[1:]]);continue
        op=u-start;a,z,m,d=q[1:];origin=actor*c['fields']
        if op==7:out.append([7,0,0,0,0])
        elif op==6:out.append([6,(origin+a)%n,z,m%2,(origin+d)%n])
        else:out.append([op]+[(origin+v)%n for v in q[1:]])
    return out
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
        if b['status']==3 and sig(c,b,j)!=sig(c,old['bodies'][j],j):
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
        for k,word in enumerate(sig(c,b,j)):
            i=k*5;raw=X[j*N+i:j*N+i+5]
            if word is None:reject.append([j,i,'hole']);continue
            op,u,v,m,d=word;target=d//N;q=a[target]
            rec=dict(actor=j,window=i,raw=raw,word=word)
            if op==7:
                cost+=1;reject.append([j,i,'identity']);continue
            if op==6:
                cost+=8
                if not 0<v<=N:
                    reject.append([j,i,'span_length']);continue
                for h in range(v):
                    i0=(u+h)%total;i1=(d+h)%total
                    cost+=3*w+4
                    if X[i0] is None or not permit(j,i0) or not permit(j,i1):
                        reject.append([j,i,'span_access',h]);continue
                    if m==1 and X[i1] is not None:
                        reject.append([j,i,'span_filled',h]);continue
                    offers.append(dict(rec,kind='WRITE',reads=[[i0,X[i0]]],target=i1,value=X[i0],span_index=h))
                continue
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
        if b['status']==post[j]['status']==3 and sig(c,b,j)!=sig(c,post[j],j):post[j]['status']=2
    assert e['accepted']==acc and row['after']==dict(tick=t+1,cursor=old['cursor']+1,bodies=post)
    assert cost+len(grouped)*w==e['cost']<=c['credit']
# Archive byte identity, complete deterministic reconstruction, fixed arms.
import csv
assert hashlib.sha256(gzip.decompress(p.read_bytes())).hexdigest()==R['logical_sha256']
for name in ('actual','control','ablation'):
    rows=L[name]
    for row in rows:
        assert row['event']['token']==0x110000
        verify(row)
    assert all(a['after']==b['before'] for a,b in zip(rows,rows[1:]))
assert len(L['actual'])==len(L['control'])==8
assert L['cut']=={'row_index':3,'original':236,'replacement':242}
assert len(L['ablation'])==5
c=L['actual'][0]['config']
assert c=={'width':5,'fields':40,'slots':3,'ttl':6,'credit':53248}
with (ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/evidence195.csv').open() as f:
    src=next(q for q in csv.DictReader(f) if q['kind']=='consume')
assert (int(src['native']),int(src['material']),int(src['result']))==(2,1,1)
before=L['actual'][0]['before'];assert before['tick']==before['cursor']==0
assert fs(c,before['bodies'][0])==[238,0,0,0,40,239,0,0,0,40,241,0,30,1,40,241,31,9,1,71,237,37,38,39,36,237,25,36,39,70,242,7,36,39,7,242,0,2,1,0]
assert [b['status'] for b in before['bodies']]==[2,0,0]
control=copy.deepcopy(before);control['bodies'][0]['trits'][38*5:39*5]=enc(2,5)
assert control==L['control'][0]['before']
cut=copy.deepcopy(L['actual'][2]['after']);cut['bodies'][1]['trits'][30*5:31*5]=enc(242,5)
assert cut==L['ablation'][0]['before']
def selected(rows,actor,window):
    return [(r['after']['tick'],q) for r in rows for q in r['event']['accepted'] if (q['actor'],q['window'])==(actor,window)]
def lifecycle(rows,kind):
    return [(r['after']['tick'],q['actor'],q['target']) for r in rows for q in r['event']['accepted'] if q['kind']==kind]
a=L['actual'];b=L['control'];z=L['ablation']
assert lifecycle(a,'ALLOC')==[(1,0,1),(4,1,2),(7,2,0)]
assert lifecycle(a,'SEAL')==[(3,0,1),(6,1,2)]
for row,child in [(a[1],1),(a[4],2),(a[7],0)]:
    assert all(v!=3 for v in row['after']['bodies'][child]['trits'])
    assert len({q['target'] for q in row['event']['accepted'] if q['kind']=='WRITE' and q['target']//40==child})==40
assert a[6]['event']['releases']==[[0,1]]
assert [r['after']['bodies'][0]['epoch'] for r in a]==[1,1,1,1,1,1,2,2]
# Directed version path: value written at t1 -> real read t2 -> child
# opcode first fill -> execution t4. Second generation uses its own
# resident data and assembled opcode. The compared product is copied too;
# repeated local writes with value1 are not independent fresh production.
assert selected(a,0,20)[0][1]['value']==1
assert selected(a,0,25)[0][0]==2 and selected(a,0,25)[0][1]['reads']==[[25,237],[36,1],[39,0]]
assert selected(a,0,25)[0][1]['target']==70 and selected(a,0,25)[0][1]['value']==236
assert [(t,q['target'],q['value']) for t,q in selected(a,1,30)]==[(4,47,1),(5,47,2),(6,47,3),(7,47,4),(8,47,5)]
assert selected(a,1,25)[0][1]['reads']==[[65,237],[76,1],[79,0]]
assert [(t,q['target'],q['value']) for t,q in selected(a,2,30)]==[(7,87,2),(8,87,3)]
assert [q['value'] for _,q in selected(b,1,30)+selected(b,2,30)]==[0]*7
assert not any(q['actor']==1 and q['window']==30 for q in z[0]['event']['accepted'])
assert fs(c,z[0]['after']['bodies'][1])[30]==236
assert fs(c,z[0]['after']['bodies'][1])[7]==0 and fs(c,a[3]['after']['bodies'][1])[7]==1
assert fs(c,z[-1]['after']['bodies'][1])[7]==4 and fs(c,z[-1]['after']['bodies'][2])[7]==2
assert fs(c,a[-1]['after']['bodies'][1])[7]==5 and fs(c,a[-1]['after']['bodies'][2])[7]==3
assert not any(r['event']['gate_changes'] for rows in (a,b,z) for r in rows)
assert not any(r['event']['conflicts'] for rows in (a,b,z) for r in rows)
print(json.dumps(dict(verified_full_engineering_steps=21,alloc=lifecycle(a,'ALLOC'),seal=lifecycle(a,'SEAL'),
  child_output=5,grandchild_output=3,comparison_control=[0,0],mechanism_ablation=[4,2],
  root_release=a[6]['event']['releases'],max_abstract_cost=max(r['event']['cost'] for rows in (a,b,z) for r in rows),
  third_generation_pending_complete=True,gate_actual_changes=0),sort_keys=True))
