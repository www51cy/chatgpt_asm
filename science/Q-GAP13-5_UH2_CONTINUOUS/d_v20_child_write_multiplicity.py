"""Zero-native exact readback census of A's 163 listed child changes and 8 inactive writes.
The 721 accepted-write aggregate remains reported from A's full scan; the corrected
global same-value count is conditional on that aggregate and exhaustiveness.
"""
import collections,gzip,hashlib,json,pathlib,sys
R=pathlib.Path(sys.argv[1])
S=R/'science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_origin200_v20_40001_cell_causality_result.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(S.read_bytes())=='ad248fbdd62e2c3c82a60e2a2540503da75a4d1c1a01d44a0b9e6e5b29a620ba'
a=json.loads(S.read_bytes()); child=a['child']
changes={t:(x['index'],old,v) for x in child['cells'] for t,old,v in x['changes']}
rejects=collections.defaultdict(list)
for x in child['inactive_child_write_offers']:rejects[x['step']].append(x)
assert len(changes)==163 and sum(map(len,rejects.values()))==8
manifests={}; raw_bytes=0; census=[]; inactive=[]; change_relations=0; values=collections.Counter()
for t in sorted(set(changes)|set(rejects)):
    n=(t-1)//128+1;p=R/'data'/f'segment_{n:05}'
    if n not in manifests:
        m=json.loads((p/'manifest.json').read_bytes())
        assert m['segment']==n and m['run_id']=='uh2-origin200-20261228-03' and m['root']=='e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e'
        manifests[n]=m
    m=manifests[n];f=next(x for x in m['files'] if x['path'].endswith(f'event_{t:05}.json.gz'))
    b=b''
    for h in f['chunks']:
        z=(p/'objects'/h).read_bytes();assert sha(z)==h;b+=z
    assert len(b)==f['size'] and sha(b)==f['sha'];raw_bytes+=len(b)
    e=json.loads(gzip.decompress(b)); assert e['tick']==t-1 and e['status']=='COMMIT'
    pre=e['pre_rel']; post=e['image']['world']['base']['rows']; occ=pre[1][1]
    actual_changes=[(f[1]-9,old,v) for f,old,v in e['relation_changes'] if f[0]==1 and 9<=f[1]<101]
    if t in changes:
        cell,old,v=changes[t];assert actual_changes==[(cell,old,v)]
        assert pre[1][9+cell]==old and post[1][9+cell]==v and pre[0][2]==cell and pre[0][4]==v
        rr=[r for r in e['accepted'] if r['actor']==0 and r['kind']=='WRITE' and [[1,9+cell],v] in r['writes']]
        assert rr and all((3*r['word'][2]+r['word'][3])%2==0 for r in rr)
        co=[r for r in e['raw_write_realization'] if r['actor']==0 and r['address'] in {i['address'] for i in rr}]
        assert len(co)==len(rr) and all(any(z['field']==[1,9+cell] and z['raw']==z['committed']==v and z['realized'] for z in r['writes']) for r in co)
        census.append(dict(step=t,cell=cell,old=old,new=v,realizing_writers=[r['address'] for r in rr]))
        change_relations+=len(rr);values[len(rr)]+=1
    else:assert not actual_changes
    for x in rejects[t]:
        r=next(r for r in e['offered'] if r['actor']==0 and r['address']==x['address'] and r['word']==x['word'] and r['kind']=='WRITE' and [[1,9+x['target']],x['value']] in r['writes'])
        act=next(y for y in e['activation'] if y[:2]==[r['actor'],r['address']])
        assert act[-1] is False and x['decision'] is False and x['rejected'] is False
        assert not any(y['actor']==r['actor'] and y['address']==r['address'] for y in e['accepted']+e['rejected_noncomposable_conflict'])
        inactive.append(x)
assert len(census)==163 and len(inactive)==8
report=dict(status='PASS_ALL_LISTED_CHILD_CHANGES_AND_INACTIVE_WRITES_READBACK',reviewed_main='881bc228c047b1c51d2d73f5cafb51eeb70d5915',production_tip='430d3dad4ca6251c861843ed886789826e62d8ec',unique_events=len(set(changes)|set(rejects)),manifest_count=len(manifests),raw_event_bytes=raw_bytes,verified_changes=len(census),verified_inactive=len(inactive),changed_relation_count=change_relations,multiplicity_distribution=dict(values),co_writer_excess=change_relations-163,reported_accepted_relation_count=child['accepted_child_writes'],corrected_same_value_count_conditional=child['accepted_child_writes']-change_relations,reported_mislabeled_count=child['accepted_child_write_noops'],census=census,inactive=inactive)
print(json.dumps(report,sort_keys=True,indent=2))
