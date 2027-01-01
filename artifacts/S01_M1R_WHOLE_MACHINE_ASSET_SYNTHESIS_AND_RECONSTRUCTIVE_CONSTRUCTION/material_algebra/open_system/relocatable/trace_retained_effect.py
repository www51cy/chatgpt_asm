"""Fixed-snapshot arithmetic sensitivity and bounded version-linked propagation.
Does not execute any transition or claim full trajectory counterfactual."""
import json,gzip,collections,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;OUT=HERE/'natural_once_01'
r=json.loads((OUT/'birth_transfer_analysis.json').read_text())
a=json.loads((OUT/'audit_result.json').read_text())
life={(x['slot'],x['epoch']):x for x in a['individuals']}
last={(tuple(x['body']),x['field']):x for x in r['last_pending_effective_versions']}
def calc(raw,reads):
    op=raw[0]-235 if raw[0]>=235 else raw[0]%6;v=[x[1] for x in reads]
    if op==6:return v[0]
    return (v[0] if op==0 else v[0]+v[1] if op==1 else v[0]-v[1])%(v[-1] or 243)
sensitive=[]
for x in r['effective_read_examples']:
    p=last[(tuple(x['source']),x['source_field'])];prev=p['before'];address=x['source'][0]*40+x['source_field']
    assert calc(x['raw'],x['reads'])==x['after']
    alt=None if prev is None else calc(x['raw'],[[i,prev if i==address else v] for i,v in x['reads']])
    sensitive.append(dict(**x,prior=p['before'],alternative_output=alt,sensitive=alt is not None and alt!=x['after']))
assert len(sensitive)==r['read_occurrences']['effective_proposal_read_occurrences'] and all(q['sensitive'] for q in sensitive)
# Trace only G3's preserved new-mode birth versions to its G4 child's birth.
# Data-only local arithmetic alternative; require word fields not tagged,
# and a single accepted contributor or all accepted contributors agree for root tag.
# Equal write leaves existing version alone. External changing rewrite kills a tag.
def fval(b,i):
    z=b['trits'][i*5:i*5+5];return None if 3 in z else sum(x*3**i for i,x in enumerate(z))
def ident(j,b,f):return (j,b['epoch'],f)
roots={f:v for (id0,f),v in last.items() if id0==(1,2) and v['relative_only'] and not v['old_word_could_supply'] and v['before'] is not None}
active={(1,2,f):{f:dict(alt=v['before'],path=[dict(tick=43394,source_formation=v['tick'],target=[1,2,f],value=v['value'],alt=v['before'])])} for f,v in roots.items()}
paths=[];birth_paths=[];counts=collections.Counter();max_tick=68488;birth_tag_versions={};postbirth=[];last_tag_tick=None
for seg in json.loads((OUT/'result.json').read_text())['segments']:
    if seg['first_tick']+seg['count']<=43394 or seg['first_tick']>=max_tick:continue
    fp=OUT/seg['file'];assert hashlib.sha256(fp.read_bytes()).hexdigest()==seg['gzip_sha256']
    with gzip.open(fp,'rt') as file:
        for line in file:
            z=json.loads(line);t=z['tick']+1
            if t<=43394 or t>max_tick:continue
            e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
            for j,tr,u,v in e['input_changes']+e['gate_changes']:
                if u!=v:active.pop(ident(j,pre[j],tr//5),None)
            for j,ep in e['releases']:
                for k in list(active):
                    if k[:2]==(j,ep):active.pop(k)
            groups=collections.defaultdict(list)
            for q in e['accepted']:
                if q['kind']=='WRITE':groups[q['target']].append(q)
            update={}
            for address,qs in groups.items():
                j,f=divmod(address,40);tgt=ident(j,pre[j],f);u=fval(pre[j],f);value=qs[0]['value']
                if u==value:continue
                maps=[]
                for q in qs:
                    actor=q['actor'];wordkeys={ident(actor,pre[actor],v) for v in range(q['window'],q['window']+5)}
                    wordtags={tag for k in wordkeys for tag in active.get(k,{})}
                    tags={tag for addr,v in q['reads'] for tag in active.get(ident(addr//40,pre[addr//40],addr%40),{})} - wordtags
                    offers={}
                    for tag in tags:
                        alts=[];parents=[]
                        for addr,v in q['reads']:
                            node=active.get(ident(addr//40,pre[addr//40],addr%40),{}).get(tag)
                            if node:alts.append([addr,node['alt']]);parents.append(node['path'])
                            else:alts.append([addr,v])
                        assert calc(q['raw'],q['reads'])==value
                        alt=calc(q['raw'],alts)
                        if alt!=value:
                            base=max(parents,key=len)
                            offers[tag]=dict(alt=alt,path=base+[dict(tick=t,actor=[actor,pre[actor]['epoch']],target=tgt,value=value,alt=alt,raw=q['raw'],reads=q['reads'],alternative_reads=alts)])
                    maps.append(offers)
                kept={tag:v for tag,v in maps[0].items() if all(tag in m and m[tag]['alt']==v['alt'] for m in maps)}
                if kept:
                    if t<=44151:counts['tagged_effective_target_commits']+=1
                    else:
                        counts['post_G4_birth_tagged_effective_target_commits']+=1
                        for q in qs:
                            if (q['actor'],pre[q['actor']]['epoch'])!=(2,3):continue
                            for addr,v in q['reads']:
                                k0=ident(addr//40,pre[addr//40],addr%40)
                                if k0[:2]!=(2,3):continue
                                for tag,p0 in active.get(k0,{}).items():
                                    if tag in kept and birth_tag_versions.get((k0,tag))==p0['path']:
                                        counts['G4_own_inherited_tag_effective_read_occurrences']+=1
                                        if len(postbirth)<30:
                                            postbirth.append(dict(tick=t,source=k0,root_field=tag,source_value=v,target=tgt,output=value,alternative_output=kept[tag]['alt'],raw=q['raw'],reads=q['reads'],path=kept[tag]['path']))
                    if pre[j]['status']==1 and pre[j]['parent']==[1,2] and tgt[:2]==(2,3):
                        counts['tagged_G4_pending_effective_writes']+=1
                        if u is None:counts['tagged_G4_firstfills']+=1
                        for tag,v in kept.items():
                            if len(paths)<30:paths.append(dict(root_field=tag,child_field=f,firstfill=u is None,alternative_path=v['path']))
                update[tgt]=kept
            for k,v in update.items():
                if v:active[k]=v
                else:active.pop(k,None)
            if t==44151:
                assert post[2]['epoch']==3 and post[2]['status']==2
                for k,v in active.items():
                    if k[:2]==(2,3):
                        for tag,p in v.items():
                            birth_paths.append(dict(field=k[2],root_field=tag,alternative_path=p['path']))
                            birth_tag_versions[(k,tag)]=p['path']
            if active:last_tag_tick=t
            if t>=44151 and not active:break
    if not active and birth_paths:break
out=dict(direct_prior_value_sensitivity=sensitive,direct_sensitive_read_occurrences=len(sensitive),direct_distinct_target_changes=len({(q['tick'],tuple(q['target']),q['target_field']) for q in sensitive}),
         data_only_propagation_counts=dict(counts),G4_pending_paths=paths,G4_birth_paths=birth_paths,G4_postbirth_exact_version_reads=postbirth,last_active_tag_tick=last_tag_tick,root_fields=list(roots),interval=[43395,44151],postbirth_follow_limit=68488,
         boundary='Conditional fixed actual operation/other reads, no complete state intervention. Conservative tag propagation skips changed word fields and requires all same-output accepted proposals agree. Does not prove trajectory-level necessity.',new_transitions=0)
(OUT/'retained_effect.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('direct_prior_value_sensitivity','G4_pending_paths','G4_birth_paths')},sort_keys=True))
print('birth_paths',len(birth_paths),'pending_paths',len(paths))
