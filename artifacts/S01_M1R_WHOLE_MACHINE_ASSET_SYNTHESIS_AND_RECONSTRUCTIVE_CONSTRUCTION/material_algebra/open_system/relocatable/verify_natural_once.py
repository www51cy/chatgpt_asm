"""Separate implementation audit: reconstruct each natural candidate step from raw ledger. No advance calls. Frozen shared ROMs only."""
import gzip,hashlib,json,sys,collections,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r.physics import widened,sha48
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
import time,csv
OUT=HERE/'natural_once_01'
def sha_bytes(x):return hashlib.sha256(x).hexdigest()
def sha_file(p):return sha_bytes(p.read_bytes())
def handle(j,b):return (j,b['epoch'])
def key(j,b,f):return (j,b['epoch'],f)
def local_alt(e,address,prior):
    if prior is None:return None
    if 'span_index' in e:return prior if e['reads'][0][0]==address else e['value']
    op=e['word'][0]
    vals=[prior if a==address else v for a,v in e['reads']]
    mod=vals[-1] or 243
    return (vals[0] if op==0 else vals[0]+vals[1] if op==1 else vals[0]-vals[1])%mod
def main(src):
    identity=json.loads((OUT/'identity.json').read_text())
    for name,h in identity['pins']['sources'].items():assert sha_file(ROOT/name)==h,name
    assert identity['budget']==68488 and identity['auth']=='M1R-NATURAL-01-68488'
    gz=Path(src).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(gz)).encode()+b'\0'+gz).hexdigest()=='0588713d0a26f32de4313624f95458210c47bc65'
    raw=gzip.decompress(gz);assert sha_bytes(raw)=='2217a3da925423611dc9df9fe2ed669fd6110df98d3159201b038272def3fc80'
    p=json.loads(raw)['payload'];assert sha_bytes(json.dumps(p,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())=='9d5daa3c2f5b7b35d9ecc902752c61c528e8186fd6de045e77dd4e78d70bac59'
    tape=dict(p['pool_state']['items'])['_input_tape'];assert len(tape)==68488 and sha_bytes(tape.encode())=='0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063'
    start=(OUT/'start.json').read_bytes();assert sha_bytes(start)=='247d2a638a011a0d623aa7264a0dfb66d96c3f288e60f16583b43165b83a2e5d'
    init=json.loads(start)['payload'];c=init['config'];s=init['state'];assert s==dict(tick=0,cursor=0,bodies=[dict(status=2,epoch=1,born=0,parent=None,trits=[0]*200)]+[dict(status=0,epoch=0,born=0,parent=None,trits=[3]*200)]*2)
    assert c==dict(width=5,fields=40,slots=3,ttl=40000,credit=53248)
    metrics=collections.Counter();opcounts=collections.Counter();relative=collections.Counter();lifecycle=[];individuals={};versions={};birth_versions={};birth_words={};examples={};costmax=0;seen=[];receipt_expected=[];by_generation=collections.Counter()
    root=(0,1);individuals[root]=dict(slot=0,epoch=1,parent=None,generation=0,allocated_tick=0,birth_tick=0,release_tick=None,first_effective_tick=None,
    effective_fields=0,firstfill_child_fields=0,internal_sensitive=0,inherited_word_effective=0,born_children=0,max_pending_filled=0,relative_effective=0)
    for f in range(40):versions[(0,1,f)]=dict(phase='initial',tick=-1,before=None,value=0,version=(-1,'initial',0,1,f))
    birth_versions[root]=[versions[(0,1,f)]['version'] for f in range(40)];birth_words[root]=fs(c,s['bodies'][0])
    def add_example(name,obj):
        arr=examples.setdefault(name,[])
        if len(arr)<12:arr.append(obj)
    def upd(j,b,field,prev,v,t,phase,producers=None):
        if prev==v:return
        ident=key(j,b,field)
        versions[ident]=dict(phase=phase,tick=t,before=prev,value=v,version=(t,phase,j,b['epoch'],field),producers=producers)
    def audit_row(r):
        nonlocal s,costmax
        t=s['tick'];assert r['tick']==t and s['cursor']==t
        e=r['event'];assert e['status']=='COMMIT' and e['token']==ord(tape[t])
        full=dict(r,config=c,before=s);verify(full)
        receipt_expected.extend([dict(phase='attempt',tick=t,token=e['token'],before_sha=r['before_sha']),dict(phase='return',tick=t,status=e['status'],after_sha=r['after_sha'])])
        metrics['verified_ticks']+=1;costmax=max(costmax,e['cost'])
        pre=e['pre_rel'];post=r['after']['bodies'];vals0=[fs(c,b) for b in s['bodies']];vals1=[fs(c,b) for b in pre];vals2=[fs(c,b) for b in post]
        if e['input_changes']:metrics['input_changed_ticks']+=1
        metrics['input_trit_changes']+=len(e['input_changes'])
        metrics['gate_events']+=len(e['gate_changes']);metrics['gate_effective']+=sum(x[2]!=x[3] for x in e['gate_changes'])
        metrics['revivals']+=len(e['revivals']);metrics['conflict_groups']+=len(e['conflicts'])
        # Distinguish gate versions from input changes within same tick.
        gate_fields={(a,f//5) for a,f,u,v in e['gate_changes'] if u!=v}
        input_fields={(a,f//5) for a,f,u,v in e['input_changes'] if u!=v}
        for j,b in enumerate(pre):
            if b['status'] not in (2,3):continue
            # Reconstruct intermediate input values exactly, then effective gate value.
            z=list(s['bodies'][j]['trits'])
            for a,f,u,v in e['input_changes']:
                if a==j:z[f]=v
            for field in range(40):
                v=val(z[field*5:field*5+5])
                if (j,field) in input_fields:upd(j,b,field,vals0[j][field],v,t,'input')
                if (j,field) in gate_fields:upd(j,b,field,v,vals1[j][field],t,'gate')
        for j,ep in e['releases']:
            h=(j,ep);assert h in individuals
            individuals[h]['release_tick']=t+1;lifecycle.append(dict(tick=t+1,kind='RELEASE',handle=h))
        groups=collections.defaultdict(list)
        for q in e['accepted']:
            metrics['accepted_'+q['kind']]+=1
            groups[(q['kind'],q['target'])].append(q)
            opcounts[str(q['word'][0])]+=1
            if q['raw'][0]>=235:relative[str(q['raw'][0])]+=1
        # Field sources and versions are evaluated against the single pre_rel snapshot.
        updates=[]
        for (kind,target),es in groups.items():
            q=es[0];a=q['actor'];b=pre[a];h=handle(a,b);ind=individuals[h]
            if kind=='WRITE':
                j,f=divmod(target,40);v0=vals1[j][f];v1=vals2[j][f];assert all(x['value']==v1 for x in es)
                metrics['write_target_commits']+=1
                if v0==v1:metrics['same_value_target_commits']+=1;continue
                metrics['effective_write_targets']+=1
                # One target change may have multiple same-value contributors. Count distinct actors per target, not assign unique cause.
                for a,eqs in collections.defaultdict(list, {a:[x for x in es if x['actor']==a] for a in {x['actor'] for x in es}}).items():
                    ab=pre[a];ah=handle(a,ab);ii=individuals[ah];ii['effective_fields']+=1
                    if ii['first_effective_tick'] is None:ii['first_effective_tick']=t+1
                    by_generation[str(ii['generation'])]+=1
                    if pre[j]['status']==1 and pre[j]['parent']==list(ah) and v0 is None:
                        ii['firstfill_child_fields']+=1
                    if any(x['raw'][0]>=235 for x in eqs):ii['relative_effective']+=1
                    # Birth word version continuity: compare actual material version, not just equal value.
                    for x in eqs:
                        win=x['window'];vers=[versions.get(key(a,ab,i),{}).get('version') for i in range(win,win+5)]
                        if ah in birth_versions and all(v is not None for v in vers) and vers==birth_versions[ah][win:win+5]:
                            ii['inherited_word_effective']+=1
                            add_example('inherited_word_effective',dict(tick=t+1,actor=ah,target=(j,pre[j]['epoch'],f),before=v0,after=v1,word=x['raw'],reads=x['reads'],firstfill=v0 is None))
                        for addr,val0 in x['reads']:
                            u,g=divmod(addr,40);vrec=versions.get(key(u,pre[u],g))
                            if vrec and vrec['phase']=='write' and vrec['tick']<t and vrec['before'] is not None and vrec['value']==val0:
                                alt=local_alt(x,addr,vrec['before'])
                                if alt!=x['value']:
                                    ii['internal_sensitive']+=1
                                    add_example('prior_internal_read_local_sensitivity',dict(tick=t+1,actor=ah,target=(j,pre[j]['epoch'],f),before=v0,after=v1,word=x['raw'],read_address=addr,current=val0,counterfactual_prior=vrec['before'],counterfactual_output=alt,producer=vrec))
                                    if pre[j]['status']==1 and pre[j]['parent']==list(ah) and v0 is None:
                                        metrics['productive_firstfill_local_sensitive']+=1
                                        add_example('productive_firstfill_local_sensitive',dict(tick=t+1,actor=ah,child=handle(j,pre[j]),field=f,value=v1,word=x['raw'],read_address=addr,read_version=vrec,local_alternative=alt))
                updates.append((j,pre[j],f,v0,v1,es))
                if pre[j]['status']==1 and v0 is None:metrics['pending_firstfill_fields']+=1
            elif kind=='ALLOC':
                ch=handle(target,post[target]);assert ch not in individuals
                individuals[ch]=dict(slot=ch[0],epoch=ch[1],parent=h,generation=ind['generation']+1,allocated_tick=t+1,birth_tick=None,release_tick=None,
                 first_effective_tick=None,effective_fields=0,firstfill_child_fields=0,internal_sensitive=0,inherited_word_effective=0,born_children=0,max_pending_filled=0,relative_effective=0)
                metrics['unique_allocations']+=1;lifecycle.append(dict(tick=t+1,kind='ALLOC',parent=h,handle=ch,raw=q['raw'],word=q['word']))
            elif kind=='SEAL':
                ch=handle(target,post[target]);ii=individuals[ch];assert ii['birth_tick'] is None
                ii['birth_tick']=t+1;ind['born_children']+=1;metrics['unique_births']+=1
                lifecycle.append(dict(tick=t+1,kind='SEAL',parent=h,handle=ch,raw=q['raw'],word=q['word'],material=vals2[target]))
            else:metrics['unique_halts']+=1
        for j,b,f,v0,v1,es in updates:
            upd(j,b,f,v0,v1,t,'write',producers=[dict(actor=handle(x['actor'],pre[x['actor']]),window=x['window'],raw=x['raw'],reads=x['reads']) for x in es])
        for j,b in enumerate(post):
            if b['status']==1:
                ii=individuals[handle(j,b)];ii['max_pending_filled']=max(ii['max_pending_filled'],sum(v is not None for v in vals2[j]))
            if b['status']==2 and pre[j]['status']==1:
                ch=handle(j,b);birth_versions[ch]=[versions.get(key(j,b,f),{}).get('version') for f in range(40)];birth_words[ch]=vals2[j]
                assert all(v is not None for v in birth_versions[ch])
        s=r['after']
    # Verify complete natural chunks while the run continues; no duplicate advance.
    while True:
        progress=OUT/'progress.json'
        if not progress.exists():time.sleep(1);continue
        pg=json.loads(progress.read_text())
        for seg in pg['segments'][len(seen):]:
            fp=OUT/seg['file'];assert sha_file(fp)==seg['gzip_sha256']
            h=hashlib.sha256();count=0;assert s['tick']==seg['first_tick']
            with gzip.open(fp,'rb') as f:
                for line in f:
                    h.update(line);audit_row(json.loads(line));count+=1
            assert count==seg['count'] and h.hexdigest()==seg['logical_sha256'] and checkpoint_sha(c,s)==seg['end_checkpoint_sha256']
            seen.append(seg);print('audit',s['tick'],'births',metrics['unique_births'],'effective',metrics['effective_write_targets'],flush=True)
        if (OUT/'result.json').exists() and (OUT/'attempts_identity.json').exists():
            result=json.loads((OUT/'result.json').read_text())
            if len(seen)==len(result['segments']):break
        time.sleep(1)
    assert result['segments']==seen and result['committed']==s['tick']==result['attempted']
    end=(OUT/'end.json').read_bytes();assert sha_bytes(end)==checkpoint_sha(c,s)==result['terminal_sha256'] and json.loads(end)['payload']['state']==s
    ai=json.loads((OUT/'attempts_identity.json').read_text());ar=(OUT/'attempts.jsonl.gz').read_bytes()
    assert sha_bytes(ar)==ai['gzip_sha256'] and sha_bytes(gzip.decompress(ar))==ai['logical_sha256']
    with gzip.open(OUT/'attempts.jsonl.gz','rt') as f:
        i=0
        for i,l in enumerate(f,1):assert json.loads(l)==receipt_expected[i-1]
        assert i==len(receipt_expected)
    assert result['reason']=='BUDGET' and s['tick']==68488 or result['reason']=='EXTINCTION' and all(b['status']==0 for b in s['bodies'])
    ordered=sorted(individuals.values(),key=lambda x:(x['allocated_tick'],x['slot'],x['epoch']))
    report=dict(status='FULL_NATURAL_LEDGER_RECONSTRUCTED',result_reason=result['reason'],metrics=dict(metrics),max_abstract_cost=costmax,
                op_proposals=dict(opcounts),relative_accepted_proposals=dict(relative),effective_actor_targets_by_generation=dict(by_generation),
                individuals=ordered,lifecycle=lifecycle,examples=examples,terminal_status=[b['status'] for b in s['bodies']],
                verified_segments=len(seen),new_candidate_advance_calls=0,shared_rom_reconstruction=True)
    (OUT/'audit_result.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    with (OUT/'lineage.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(ordered[0]));w.writeheader();w.writerows(ordered)
    print('AUDIT_DONE',json.dumps({k:report[k] for k in ('status','result_reason','metrics','max_abstract_cost','terminal_status','verified_segments')},sort_keys=True),flush=True)
if __name__=='__main__':main(sys.argv[1])
