"""W10 actual full-raw observation receipts, exact W09 prefix and lifecycle/material checks."""
import json,gzip,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads((P/p).read_bytes())
a=read('w10science/science-w10.json');b=read('w09science/science-w09.json')
r=read('w10science/role-w10.json');q=read('w09science/role-w09.json')
v=read('W10_ACCEPTANCE.json');m=read('W10_manifest.json');art=read('W10_science_artifact.json')
assert H((P/'W10-science.zip').read_bytes())==art['digest'].removeprefix('sha256:')
assert a['manifest']==r['manifest']==v['manifestSHA256']==H((P/'W10_manifest.json').read_bytes())
assert a['rawSHA']==r['rawSHA']==v['receipt']['rawSHA']==m['proof']['rawSHA']
assert a['units']==r['units']==696320
for k in ['births','firstfills','postbirthFetches','bornVersionFirstfillCandidates']:assert a[k][:len(b[k])]==b[k]
for k in ['fetches','wordChanges']:assert r[k][:len(q[k])]==q[k]
new=a['postbirthFetches'][len(b['postbirthFetches']):];newfills=a['firstfills'][len(b['firstfills']):]
ops=collections.Counter((f['word'][0]*3+f['word'][1],f['result']) for f in new)
life=read('W10_LIFECYCLE_VERIFIED.json'); terminal=read('W10_TERMINAL_VERIFIED.json')
assert a['endpoint']==[dict(handle=[z['slot'],z['current']['epoch']],status=z['current']['status'],nonhole=z['currentNonhole']) for z in terminal['slots']]
for x in life['transitions']:
    y=next(v for v in a['lifecycleW10'] if v['unit']==x['unit'])
    assert y['events']==x['events'] and y['pre']==x['beforeStateSHA'] and y['post']==x['afterStateSHA']
assert len(a['lifecycleW10'])==len(life['transitions'])==2
h={tuple(x['handle']):x for x in a['lineage']}
assert h[0,1]['release']==h[2,1]['release']==680008 and h[1,1]['release'] is None
assert h[0,2]['owner']==[1,1] and h[0,2]['alloc']==695060 and len(h[0,2]['fill'])==0 and h[0,2]['seal'] is None
assert len(h[2,1]['fill'])==life['transitions'][0]['before']['slots'][2]['nonhole']==78
assert all(x['target']==[2,1] and x['actor']==[0,1] for x in newfills)
assert len(newfills)==3
assert len(a['births'])==len(b['births'])==1
assert a['counts']['released']-b['counts'].get('released',0)==2
# Exact cross-check of W10 postbirth fetches with independently retained slot preimages.
ff=a['offspringFetchW10'];assert len(ff)==len(new)
for n,f in zip(new,ff):
    assert n['unit']==f['unit'] and n['tick']==f['tick'] and n['pc']==f['fetch']['pc'] and n['word']==f['fetch']['word'] and n['result']==f['fetch']['result']
before={tuple(x['handle']):x for x in b['lineage']}
nw=h[1,1]['writes']-before[1,1]['writes'];assert nw==ops[2,'advance']
result=dict(manifest=a['manifest'],rawSHA=a['rawSHA'],units=a['units'],segments=a['segments'],materialCellsCompared=a['materialCellsCompared'],materialChanges=a['materialChanges'],sourceData=v['receipt']['head'],observerCommit=art['workflow_run']['head_sha'],run=art['workflow_run']['id'],artifactId=art['id'],artifactSHA256=H((P/'W10-science.zip').read_bytes()),priorSciencePrefixesExact=True,priorRolePrefixesExact=True,newPostbirthFetches=len(new),newFetchOperations={f'{o}:{s}':n for (o,s),n in ops.items()},newPostbirthWrites=nw,newFirstfills=len(newfills),newFirstfillActors=dict(collections.Counter(str(x['actor']) for x in newfills)),newBirths=0,completeBirths=len(a['births']),newPostbirthFirstfillCandidates=len(a['bornVersionFirstfillCandidates'])-len(b['bornVersionFirstfillCandidates']),newReleases=2,firstfills=len(a['firstfills']),postbirthFetches=len(a['postbirthFetches']),postbirthWrites=h[1,1]['writes'],newPending=dict(handle=[0,2],owner=[1,1],allocated=695060,fill=0),endpoint=a['endpoint'],boundary='Exact full raw observer and local prefix/endpoint/lifecycle cross-check. Production allocation is real; no subsequent material fill by offspring and no new birth. No paired causal intervention.')
(P/'W10_VERIFIED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False))
