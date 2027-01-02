"""Compare actual completed birth-return path role/operator signatures; independently verify exact postbirth consumption."""
import collections as C,gzip,json
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
HERE=Path(__file__).resolve().parent;OUT=HERE/'natural_continue_03'
def load(p):return json.loads(p.read_text())
a=load(OUT/'audit_result.json');r=load(OUT/'organization_trace.json')
life={tuple(x['handle']):x for x in a['all_individuals']}
def op(q):
    u=q['raw'][0]
    return u-235 if u>=235 else u%6
def signature(loop,child,strict=False):
    aa=tuple(loop['root']['actor']);bb=tuple(loop['middle']['actor'])
    assert aa!=bb and tuple(loop['last']['actor'])==aa
    roles={aa:'A',bb:'B',child:'C'}
    steps=[]
    for k in ('root','middle','last'):
        p=loop[k];tar=tuple(p['target']);step=[p['mode'],sorted({op(q) for q in p['accepted']}),roles.get(tar[:2],'other')]
        if strict:step.append(tar[2])
        steps.append(step)
    assert loop['middle']['read_address']==loop['root']['target'][0]*40+loop['root']['target'][2]
    assert loop['last']['read_address']==loop['middle']['target'][0]*40+loop['middle']['target'][2]
    assert tuple(loop['last']['target'][:2])==child
    return json.dumps(steps,separators=(',',':'))
instances=[];by_tick=C.defaultdict(list)
for b in r['births']:
    child=tuple(b['handle'])
    for ff in b['final_fields']:
        field=ff['field'];key=child+(field,)
        for loop in ff['loops']:
            assert loop['last']['tick']<=b['tick'] and tuple(loop['last']['target'])==key
            instances.append(dict(child=child,generation=b['generation'],birth_tick=b['tick'],cycle=b['cycle'],field=field,
                actors=(tuple(loop['root']['actor']),tuple(loop['middle']['actor'])),signature=signature(loop,child),strict_signature=signature(loop,child,True),loop=loop))
        by_tick[b['tick']].append((key,ff['loops']))
def eligible(old,new,sig):
    if old[sig]!=new[sig] or old['birth_tick']>=new['birth_tick']:return False
    if set(old['actors'])&set(new['actors']):return False
    releases=[life[h]['release_tick'] for h in old['actors']]
    return all(t is not None and t<new['loop']['root']['tick'] for t in releases)
matches=[]
for new in instances:
    for old in instances:
        if eligible(old,new,'signature'):
            matches.append(dict(earlier=old,later=new,same_field_signature=old['strict_signature']==new['strict_signature']))
# Independent exact-version own consumption of a final birth loop field.
active={};counts=C.defaultdict(C.Counter);examples=C.defaultdict(list);seen_births=set()
def read_segments():
    for folder in (HERE/'natural_once_01',HERE/'natural_continue_02',OUT):
        result=load(folder/'result.json')
        for seg in result['segments']:
            lo=seg['first_tick']+1;hi=seg['first_tick']+seg['count']
            if not active and not any(lo<=t<=hi for t in by_tick):continue
            fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256']
            for l in gzip.open(fp,'rt'):
                if not active and not by_tick:break
                z=json.loads(l);t=z['tick']+1;e=z['event'];pre=e['pre_rel']
                for j,f,u,n in e['input_changes']+e['gate_changes']:
                    if u!=n:active.pop((j,pre[j]['epoch'],f//5),None)
                for j,ep in e['releases']:
                    for k in list(active):
                        if k[:2]==(j,ep):active.pop(k)
                if active:
                    groups=C.defaultdict(list)
                    for q in e['accepted']:
                        if q['kind']=='WRITE':groups[q['target']].append(q)
                    kills=[]
                    for addr,qs in groups.items():
                        j,f=divmod(addr,40);k=(j,pre[j]['epoch'],f);prev=v.val(pre[j]['trits'][f*5:f*5+5]);val=qs[0]['value']
                        if prev==val:continue
                        kills.append(k)
                        actors={o.hid(q['actor'],pre[q['actor']]) for q in qs}
                        if len(actors)!=1:continue
                        actor=next(iter(actors))
                        for src,loops in active.items():
                            if src[:2]!=actor:continue
                            address=src[0]*40+src[2]
                            for loop in loops:
                                alt=o.common_alt(qs,address,loop['alternative'],val)
                                if alt is not None:
                                    cycle=(t-1)//68488+1;counts[str(cycle)]['occurrences']+=1
                                    ex=dict(tick=t,source=src,target=k,actual=val,alternative=alt,loop=loop,consumer=o.rec(t-1,actor,k,val,qs,alt,address))
                                    if len(examples[str(cycle)])<20:examples[str(cycle)].append(ex)
                    for k in kills:active.pop(k,None)
                if t in by_tick:
                    for k,loops in by_tick.pop(t):
                        active[k]=loops;seen_births.add(k)
read_segments()
assert not by_tick
for cycle,metric in r['cycles'].items():
    assert counts[cycle]['occurrences']==metric.get('birth_loop_own_sensitive_consumptions',0),(cycle,counts[cycle],metric)
out=dict(status='ACTUAL_BIRTH_ORGANIZATION_RECURRENCE',instances=len(instances),birth_final_fields=len(seen_births),
         broad_signature_count=len({x['signature'] for x in instances}),strict_signature_count=len({x['strict_signature'] for x in instances}),
         disjoint_released_group_signature_matches=len(matches),disjoint_released_group_strict_matches=sum(x['same_field_signature'] for x in matches),
         matches=matches,own_consumption_counts={k:dict(x) for k,x in counts.items()},own_examples=dict(examples),
         instances_by_cycle=dict(C.Counter(str(x['cycle']) for x in instances)),
         birth_fields_by_cycle=dict(C.Counter(str(b['cycle']) for b in r['births'] for _ in b['final_fields'])),native_calls=0,
         boundary='Matching role/operator route signatures after earlier actors released demonstrates structural recurrence in actual history, not causal identity or necessary preservation. Exact post-birth own consumption is independent conditional arithmetic replay, not a complete trajectory counterfactual.')
(OUT/'organization_recurrence.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:x for k,x in out.items() if k not in ('matches','own_examples')},sort_keys=True))
