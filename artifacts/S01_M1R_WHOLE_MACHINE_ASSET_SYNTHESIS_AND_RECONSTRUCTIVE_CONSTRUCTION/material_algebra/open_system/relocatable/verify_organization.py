"""Reconstruct continuation independently; seed material versions from prior authenticated ledger without native calls."""
import collections as C,gzip,hashlib,json,sys,time
from pathlib import Path
import verify_natural_once as v
from organization_trace import Observer
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];OLD=HERE/'natural_once_01';MID=HERE/'natural_continue_02';OUT=HERE/'natural_continue_03';START=136976;PERIOD=68488
def load(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def handle(j,b):return (j,b['epoch'])
def ident(j,b,f):return (*handle(j,b),f)
def calc(q,reads):
    a=[x[1] for x in reads];op=q['word'][0]
    return a[0] if 'span_index' in q else (a[0] if op==0 else a[0]+a[1] if op==1 else a[0]-a[1])%(a[-1] or 243)
def main(src):
    i=load(OUT/'identity.json')
    for p,h in i['pins']['sources'].items():assert v.sha_file(ROOT/p)==h,p
    assert i['budget']==68488 and i['auth']=='M1R-NATURAL-ORG-03-68488'
    origin=json.loads(gzip.decompress(Path(src).read_bytes()))['payload'];tape=dict(origin['pool_state']['items'])['_input_tape']
    assert len(tape)==68488 and v.sha_bytes(tape.encode())=='0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063'
    init=load(OLD/'start.json')['payload'];c=init['config'];s=init['state']
    assert c==dict(width=5,fields=40,slots=3,ttl=40000,credit=53248)
    versions={};births={};life={(0,1):dict(handle=[0,1],generation=0,parent=None,allocation_tick=0,birth_tick=0,release_tick=None)}
    for f in range(40):versions[(0,1,f)]=dict(tick=-1,phase='initial',before=None,value=0,id=[-1,'initial',0,1,f],producers=[])
    births[(0,1)]={f:versions[(0,1,f)] for f in range(40)}
    metrics=C.Counter();ops=C.Counter();byactor=C.defaultdict(C.Counter);life_events=[];examples=C.defaultdict(list);receipts=[];boundary_versions={};terminal_seed={};new_births=[];maxcost=0
    transfer=C.defaultdict(list);birth_summaries=[];postbirth_reads=C.Counter();observer=Observer()
    def example(k,x):
        if len(examples[k])<20:examples[k].append(x)
    def update(j,b,f,prev,val,t,phase,ps=()):
        if prev==val:return
        versions[ident(j,b,f)]=dict(tick=t,phase=phase,before=prev,value=val,id=[t,phase,j,b['epoch'],f],producers=list(ps))
    def row(r,verify):
        nonlocal s,maxcost
        t=s['tick'];assert t==r['tick'] and s['cursor']==t
        e=r['event'];assert e['status']=='COMMIT' and e['token']==ord(tape[t%PERIOD])
        if verify:
            v.verify(dict(r,config=c,before=s));metrics['verified_ticks']+=1;maxcost=max(maxcost,e['cost'])
            receipts.extend([dict(phase='attempt',tick=t,token=e['token'],before_sha=r['before_sha']),dict(phase='return',tick=t,status='COMMIT',after_sha=r['after_sha'])])
            metrics.update(input_trit_changes=len(e['input_changes']),gate_events=len(e['gate_changes']),gate_effective=sum(x[2]!=x[3] for x in e['gate_changes']),revivals=len(e['revivals']),conflict_groups=len(e['conflicts']))
        pre=e['pre_rel'];post=r['after']['bodies'];old=s['bodies']
        i0=[v.fs(c,b) for b in old];i1=[v.fs(c,b) for b in pre];i2=[v.fs(c,b) for b in post]
        changes=C.defaultdict(list);gates=C.defaultdict(set)
        for j,f,a,b in e['input_changes']:changes[j].append((f,a,b))
        for j,f,a,b in e['gate_changes']:
            if a!=b:gates[j].add(f//5)
        for j,b in enumerate(pre):
            if b['status'] not in (2,3):continue
            z=old[j]['trits'].copy();fields=set()
            for f,a,u in changes[j]:
                assert z[f]==a;z[f]=u
                if a!=u:fields.add(f//5)
            for f in fields|gates[j]:
                val=v.val(z[f*5:f*5+5]);update(j,b,f,i0[j][f],val,t,'input')
                if f in gates[j]:update(j,b,f,val,i1[j][f],t,'gate')
                else:assert val==i1[j][f]
        for j,ep in e['releases']:
            h=(j,ep);life[h]['release_tick']=t+1
            if verify:life_events.append(dict(tick=t+1,kind='RELEASE',handle=h));metrics['releases']+=1
        groups=C.defaultdict(list)
        for q in e['accepted']:
            groups[(q['kind'],q['target'])].append(q)
            if verify:
                metrics['accepted_'+q['kind']]+=1; ops[str(q['raw'][0]) if q['raw'][0]>=235 else 'old_'+str(q['word'][0])]+=1
        updates=[]
        for (kind,target),qs in groups.items():
            q=qs[0];h=handle(q['actor'],pre[q['actor']]);ii=life[h]
            if kind=='WRITE':
                j,f=divmod(target,40);prev=i1[j][f];val=i2[j][f];assert all(x['value']==val for x in qs)
                if verify:metrics['write_target_commits']+=1
                if prev==val:continue
                dst=ident(j,pre[j],f);first=pre[j]['status']==1 and prev is None;relative_only=all(x['raw'][0]>=235 for x in qs)
                ps=[dict(actor=handle(x['actor'],pre[x['actor']]),window=x['window'],raw=x['raw'],reads=x['reads']) for x in qs]
                updates.append((j,pre[j],f,prev,val,t,'write',ps))
                if not verify:continue
                metrics['effective_write_targets']+=1
                metrics['relative_only_effective_targets']+=relative_only
                if first:
                    metrics['pending_firstfill_fields']+=1;metrics['relative_only_firstfill_fields']+=relative_only
                for ah in set(x['actor'] for x in qs):
                    actor=handle(ah,pre[ah]);ay=byactor[actor];ay['effective_targets']+=1;ay['firstfill']+=first
                # all actual read occurrences; do not attribute single proposal as uniquely necessary
                for x in qs:
                    a=x['actor'];ah=handle(a,pre[a]);assert calc(x,x['reads'])==val
                    wordkeys=[ident(a,pre[a],g) for g in range(x['window'],x['window']+5)]
                    if all(versions.get(k,{}).get('id')==births.get(ah,{}).get(k[2],{}).get('id') and k in versions for k in wordkeys):
                        metrics['unchanged_birth_word_effective_proposals']+=1
                    for addr,rv in x['reads']:
                        u,g=divmod(addr,40);key=ident(u,pre[u],g);p=versions[key];assert p['value']==rv
                        is_seed=boundary_versions.get(key,{}).get('id')==p['id']
                        if is_seed:metrics['boundary_version_effective_read_occurrences']+=1
                        if p['phase']!='write' or p['before'] is None:continue
                        alt=calc(x,[[ad,p['before'] if ad==addr else z] for ad,z in x['reads']])
                        if alt==val:continue
                        metrics['prior_internal_sensitive_read_occurrences']+=1
                        orig=births.get(key[:2],{}).get(g,{})
                        birth_exact=orig.get('id')==p['id']
                        record=dict(tick=t+1,actor=ah,target=dst,source=key,source_version=p,current=rv,alternative=alt,output=val,raw=x['raw'],firstfill=first,absolute_read_address=addr,read_is_exact_birth_version=birth_exact)
                        if is_seed:
                            metrics['boundary_internal_sensitive_read_occurrences']+=1;example('boundary_sensitive',record)
                            if first:metrics['boundary_internal_sensitive_firstfill_occurrences']+=1
                        if first:
                            metrics['firstfill_internal_sensitive_read_occurrences']+=1;example('firstfill_sensitive',record)
                            # store exact version contribution to new pending field, even if changed later (not claim unique cause)
                            transfer[dst[:2]].append(record)
                        if birth_exact and key[:2]==ah:
                            metrics['own_exact_birth_version_sensitive_reads']+=1
                            postbirth_reads[ah]+=1;example('birth_version_sensitive',record)
            elif kind=='ALLOC':
                ch=handle(target,post[target]);assert ch not in life
                life[ch]=dict(handle=ch,generation=ii['generation']+1,parent=h,allocation_tick=t+1,birth_tick=None,release_tick=None)
                if verify:metrics['allocations']+=1;life_events.append(dict(tick=t+1,kind=kind,handle=ch,parent=h,raw=q['raw']))
            elif kind=='SEAL':
                ch=handle(target,post[target]);assert life[ch]['birth_tick'] is None;life[ch]['birth_tick']=t+1
                if verify:metrics['births']+=1;new_births.append(ch);life_events.append(dict(tick=t+1,kind=kind,handle=ch,parent=h,raw=q['raw'],material=i2[target]))
            elif verify:metrics['halts']+=1
        observer.observe(t,pre,post,groups,versions,life,updates)
        for x in updates:update(*x)
        for j,b in enumerate(post):
            if b['status']==2 and pre[j]['status']==1:
                ch=handle(j,b);births[ch]={f:versions[ident(j,b,f)] for f in range(40)};observer.seal(t,j,b,versions,life)
                if verify:
                    final=births[ch];birth_summaries.append(dict(handle=ch,parent=life[ch]['parent'],generation=life[ch]['generation'],birth_tick=t+1,
                       relative_only_effective_birth_fields=[f for f,p in final.items() if p['producers'] and all(q['raw'][0]>=235 for q in p['producers'])],
                       final_birth_versions=final))
        s=r['after']
    def segread(folder,seg,verify):
        assert s['tick']==seg['first_tick'];fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256']
        dh=hashlib.sha256();n=0
        with gzip.open(fp,'rb') as f:
            for line in f:dh.update(line);row(json.loads(line),verify);n+=1
        assert n==seg['count'] and dh.hexdigest()==seg['logical_sha256'] and v.checkpoint_sha(c,s)==seg['end_checkpoint_sha256']
    old_segments=0
    for folder in (OLD,MID):
        old=load(folder/'result.json')
        assert v.checkpoint_sha(c,s)==v.sha_file(folder/'start.json')
        for seg in old['segments']:
            segread(folder,seg,False);old_segments+=1
            if old_segments%4==0:print('seeded old material history and organization',s['tick'],flush=True)
        assert v.checkpoint_sha(c,s)==v.sha_file(folder/'end.json')
    assert s['tick']==START and v.checkpoint_sha(c,s)==v.sha_file(OUT/'start.json')==v.sha_file(MID/'end.json')
    for j,b in enumerate(s['bodies']):
        if b['status']==0:continue
        h=handle(j,b);fields=v.fs(c,b)
        seed={f:versions[ident(j,b,f)] for f,vv in enumerate(fields) if vv is not None}
        assert all(p['value']==fields[f] for f,p in seed.items())
        for f,p in seed.items():boundary_versions[ident(j,b,f)]=p
        born=births.get(h,{})
        terminal_seed[str(h)]=dict(handle=h,generation=life[h]['generation'],birth_tick=life[h]['birth_tick'],last_versions=seed,
             exact_birth_version_fields=[f for f,p in seed.items() if born.get(f,{}).get('id')==p['id']],
             same_birth_value_fields=[f for f,p in seed.items() if born.get(f,{}).get('value')==p['value']],
             phases=dict(C.Counter(p['phase'] for p in seed.values())))
    dump(OUT/'inherited_version_seed.json',dict(tick=START,checkpoint_sha256=v.sha_file(OUT/'start.json'),individuals=terminal_seed,old_ledger_segments=old_segments,candidate_calls=0))
    print('BOUNDARY_VERSION_SEED',json.dumps({k:{a:b for a,b in val.items() if a!='last_versions'} for k,val in terminal_seed.items()}),flush=True)
    seen=[]
    while True:
        pg=OUT/'progress.json'
        if not pg.exists():time.sleep(1);continue
        for seg in load(pg)['segments'][len(seen):]:
            segread(OUT,seg,True);seen.append(seg);print('independent continuation audit',s['tick'],'births',metrics['births'],'releases',metrics['releases'],flush=True)
        if (OUT/'result.json').exists() and (OUT/'attempts_identity.json').exists():
            result=load(OUT/'result.json')
            if len(seen)==len(result['segments']):break
        time.sleep(1)
    assert result['segments']==seen and result['committed']==s['tick']-START==result['attempted']
    assert v.sha_file(OUT/'end.json')==v.checkpoint_sha(c,s)==result['terminal_sha256'] and load(OUT/'end.json')['payload']['state']==s
    ai=load(OUT/'attempts_identity.json');ar=(OUT/'attempts.jsonl.gz').read_bytes()
    assert v.sha_bytes(ar)==ai['gzip_sha256'] and v.sha_bytes(gzip.decompress(ar))==ai['logical_sha256']
    assert [json.loads(x) for x in gzip.decompress(ar).splitlines()]==receipts
    assert (result['reason']=='BUDGET' and s['tick']==START+PERIOD) or (result['reason']=='EXTINCTION' and all(b['status']==0 for b in s['bodies']))
    terminal=[]
    for j,b in enumerate(s['bodies']):
        h=handle(j,b)
        if b['status']==0:continue
        current={f:versions[ident(j,b,f)] for f,x in enumerate(v.fs(c,b)) if x is not None}
        terminal.append(dict(handle=h,status=b['status'],generation=life[h]['generation'],fields=len(current),
                 original_boundary_version_fields=[f for f,p in current.items() if boundary_versions.get(ident(j,b,f),{}).get('id')==p['id']],
                 exact_birth_version_fields=[f for f,p in current.items() if births.get(h,{}).get(f,{}).get('id')==p['id']]))
    report=dict(status='FULL_CONTINUATION_LEDGER_RECONSTRUCTED',result_reason=result['reason'],start_tick=START,end_tick=s['tick'],metrics=dict(metrics),max_abstract_cost=maxcost,
                operations=dict(ops),lifecycle=life_events,all_individuals=list(life.values()),by_actor={str(k):dict(x) for k,x in byactor.items()},new_births=birth_summaries,
                sensitive_firstfill_records={str(k):x for k,x in transfer.items()},own_exact_birth_sensitive_reads_by_actor={str(k):x for k,x in postbirth_reads.items()},
                terminal=terminal,examples=examples,verified_segments=len(seen),new_candidate_advance_calls=0,shared_rom=True,scope='local fixed-snapshot arithmetic alternatives, not trajectory interventions')
    dump(OUT/'audit_result.json',report)
    dump(OUT/'organization_trace.json',observer.result())
    print('AUDIT_DONE',json.dumps({k:report[k] for k in ('status','result_reason','start_tick','end_tick','metrics','lifecycle','terminal','verified_segments')},sort_keys=True),flush=True)
if __name__=='__main__':main(sys.argv[1])
