"""Conservative exact-version local dataflow across continuation births; no machine advance."""
import collections as C,gzip,hashlib,json
from pathlib import Path
import verify_continuation as a
import verify_natural_once as v
HERE=Path(__file__).resolve().parent;OUT=HERE/'natural_continue_02'
r=a.load(OUT/'audit_result.json'); res=a.load(OUT/'result.json')
births={x['birth_tick']:[] for x in r['new_births']}
for x in r['new_births']:births[x['birth_tick']].append(x)
generation={tuple(x['handle']):x['generation'] for x in r['all_individuals']}
active={};roots={};counts=C.defaultdict(C.Counter);firstfill=C.defaultdict(set);born_fields=C.defaultdict(set);own_read=C.defaultdict(set);examples=C.defaultdict(list);last_seen={};producer_counts=C.defaultdict(C.Counter);birth_modes={};pending_fields=C.defaultdict(set)
def example(k,x):
    if len(examples[k])<20:examples[k].append(x)
def key(j,b,f):return j,b['epoch'],f
def fv(b,f):return v.val(b['trits'][f*5:f*5+5])
def mode(qs):
    return 'relative_only' if all(q['raw'][0]>=235 for q in qs) else 'legacy_only' if all(q['raw'][0]<235 for q in qs) else 'mixed'
for seg in res['segments']:
    fp=OUT/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256']
    # first-fill attribution applies to whole new run, tags only start at new birth.
    for l in gzip.open(fp,'rt'):
        row=json.loads(l);t=row['tick']+1;e=row['event'];pre=e['pre_rel'];post=row['after']['bodies']
        for j,f,u,z in e['input_changes']+e['gate_changes']:
            if u!=z:active.pop(key(j,pre[j],f//5),None)
        for j,ep in e['releases']:
            for k in list(active):
                if k[:2]==(j,ep):active.pop(k)
        groups=C.defaultdict(list)
        for q in e['accepted']:
            if q['kind']=='WRITE':groups[q['target']].append(q)
        update={}
        for addr,qs in groups.items():
            j,f=divmod(addr,40);dest=key(j,pre[j],f);old=fv(pre[j],f);val=qs[0]['value']
            if val==old:continue
            pending=pre[j]['status']==1
            if pending:
                producer_counts[dest[:2]]['effective_'+mode(qs)]+=1
                if old is None:
                    producer_counts[dest[:2]]['firstfill_'+mode(qs)]+=1
                    pending_fields[dest[:2]].add(f)
            if not active:continue
            branch=[]
            for q in qs:
                a0=q['actor'];actor=key(a0,pre[a0],0)[:2]
                word_tags={tag for g in range(q['window'],q['window']+5) for tag in active.get(key(a0,pre[a0],g),{})}
                tags={tag for p,z in q['reads'] for tag in active.get(key(p//40,pre[p//40],p%40),{})}-word_tags
                result={}
                for tag in tags:
                    inputs=[];parents=[]
                    for p,z in q['reads']:
                        k=key(p//40,pre[p//40],p%40);node=active.get(k,{}).get(tag)
                        if node:
                            inputs.append([p,node['alt']]);parents.append((k,node))
                        else:inputs.append([p,z])
                    assert a.calc(q,q['reads'])==val
                    alt=a.calc(q,inputs)
                    if alt==val:continue
                    parent=max(parents,key=lambda x:len(x[1]['path']))
                    result[tag]=dict(alt=alt,path=parent[1]['path']+[dict(tick=t,actor=actor,target=dest,actual=val,alt=alt,raw=q['raw'],reads=q['reads'],alternative_reads=inputs)])
                branch.append(result)
            kept={tag:p for tag,p in branch[0].items() if all(tag in b and b[tag]['alt']==p['alt'] for b in branch)}
            update[dest]=kept
            for tag,p in kept.items():
                counts[tag]['effective_targets']+=1;last_seen[tag]=t
                if pending and old is None:
                    firstfill[tag].add(dest);counts[tag]['pending_firstfills']+=1;example('firstfill_paths',dict(root=tag,target=dest,path=p['path']))
                if any(key(q['actor'],pre[q['actor']],0)[:2]==tag[:2] and any(key(ad//40,pre[ad//40],ad%40)==tag for ad,z in q['reads']) for q in qs):
                    own_read[tag].add((t,dest));counts[tag]['root_owner_read_target_changes']+=1
        for k,x in update.items():
            if x:active[k]=x
            else:active.pop(k,None)
        for b in births.get(t,[]):
            h=tuple(b['handle']);birth_modes[str(h)]=dict(producer_counts=producer_counts[h],firstfill_fields=len(pending_fields[h]),generation=b['generation'])
            # Inspect tags propagated *before* the new roots are introduced.
            for k,m in active.items():
                if k[:2]==h:
                    for tag,p in m.items():
                        if generation[h]>generation[tag[:2]] and h!=tag[:2]:
                            born_fields[tag].add(k);example('descendant_birth_paths',dict(root=tag,target=k,path=p['path']))
            for f,p in b['final_birth_versions'].items():
                f=int(f);assert p['phase']=='write' and fv(post[h[0]],f)==p['value']
                if p['before'] is None:continue
                tag=(*h,f);typ=mode(p['producers'])
                root=dict(handle=h,field=f,generation=b['generation'],formation_tick=p['tick']+1,birth_tick=t,actual=p['value'],alternative=p['before'],mode=typ)
                roots[tag]=root;last_seen[tag]=t;active.setdefault(tag,{})[tag]=dict(alt=p['before'],path=[root])
    print('birth transfer scan segment',seg['first_tick'],flush=True)
out=dict(status='ACTUAL_VERSION_DATAFLOW_ANALYZED',native_calls=0,root_count=len(roots),root_modes=dict(C.Counter(x['mode'] for x in roots.values())),roots=[dict(**p,counts=counts[k],last_seen_tick=last_seen[k],pending_firstfills=sorted(firstfill[k]),descendant_birth_fields=sorted(born_fields[k]),root_owner_read_target_changes=len(own_read[k])) for k,p in roots.items()],birth_production=birth_modes,examples=examples,
         tagged_roots_reach_descendant_birth=sum(bool(x) for x in born_fields.values()),distinct_descendant_birth_fields=len(set().union(*born_fields.values())) if born_fields else 0,tagged_roots_reach_pending_firstfill=sum(bool(x) for x in firstfill.values()),
         boundary='Data-only local alternate prior value; actual operation and other reads fixed; skip tagged operation words; all coaccepted producers must support same alternative. Cannot infer whole-trajectory necessity or impossibility of dynamic mechanism retention. Root owner read metric includes propagated tag at root address, not necessarily exact original version.')
a.dump(OUT/'birth_dataflow.json',out)
print('BIRTH_DATAFLOW_DONE',json.dumps({k:x for k,x in out.items() if k not in ('roots','examples')},sort_keys=True))
