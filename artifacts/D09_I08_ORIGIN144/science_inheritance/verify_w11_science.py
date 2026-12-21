"""Validate full W11 sealed raw observation and W10 exact scientific prefixes."""
import json,gzip,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads((P/p).read_bytes())
a=read('w11science/science-w11.json');b=read('w10science/science-w10.json')
r=read('w11science/role-w11.json');q=read('w10science/role-w10.json')
v=read('W11_ACCEPTANCE.json');m=read('W11_manifest.json');art=read('W11_science_artifact.json')
assert H((P/'W11-science.zip').read_bytes())==art['digest'].removeprefix('sha256:')
assert a['manifest']==r['manifest']==v['manifestSHA256']==H((P/'W11_manifest.json').read_bytes())
assert a['rawSHA']==r['rawSHA']==v['receipt']['rawSHA']==m['proof']['rawSHA']
assert a['units']==r['units']==765952
for k in ['births','firstfills','postbirthFetches','bornVersionFirstfillCandidates']:assert a[k][:len(b[k])]==b[k]
for k in ['fetches','wordChanges']:assert r[k][:len(q[k])]==q[k]
new=a['postbirthFetches'][len(b['postbirthFetches']):];newfills=a['firstfills'][len(b['firstfills']):]
ops=collections.Counter((f['word'][0]*3+f['word'][1],f['result']) for f in new)
life=read('W11_EXTINCTION_VERIFIED.json');terminal=read('W11_TERMINAL_VERIFIED.json')
assert a['endpoint']==[dict(handle=[z['slot'],z['current']['epoch']],status=z['current']['status'],nonhole=z['currentNonhole']) for z in terminal['slots']]
x=life['extinction'];y=next(v for v in a['lifecycleW11'] if v['unit']==x['unit'])
assert y['events']==x['events'] and y['pre']==x['beforeStateSHA'] and y['post']==x['afterStateSHA']
assert len(a['lifecycleW11'])==1
h={tuple(x['handle']):x for x in a['lineage']};prior={tuple(x['handle']):x for x in b['lineage']}
assert h[0,1]['release']==h[2,1]['release']==680008
assert h[1,1]['release']==h[0,2]['release']==718123
assert h[0,2]['owner']==[1,1] and h[0,2]['alloc']==695060 and len(h[0,2]['fill'])==0 and h[0,2]['seal'] is None
assert len(a['births'])==len(b['births'])==1
assert a['counts']['released']-b['counts']['released']==2
assert a['emptyStart']==718123 and a['emptyTailUnits']==life['emptyTailUnitsExpected']==47830
assert all(x['status']==0 and x['nonhole']==0 for x in a['endpoint'])
assert not any(a['emptyTailCounts'].get(k,0) for k in ('FETCH','WRITE','READ','LOAD'))
assert len(newfills)==0
ff=a['offspringFetchW11'];assert len(ff)==len(new)
for n,f in zip(new,ff):
 assert n['unit']==f['unit'] and n['tick']==f['tick'] and n['pc']==f['fetch']['pc'] and n['word']==f['fetch']['word'] and n['result']==f['fetch']['result']
 assert n['unit']<718123
nw=h[1,1]['writes']-prior[1,1]['writes'];assert nw==ops[2,'advance']
result=dict(manifest=a['manifest'],rawSHA=a['rawSHA'],units=a['units'],segments=a['segments'],materialCellsCompared=a['materialCellsCompared'],materialChanges=a['materialChanges'],sourceData=v['receipt']['head'],observerCommit=art['workflow_run']['head_sha'],run=art['workflow_run']['id'],artifactId=art['id'],artifactSHA256=H((P/'W11-science.zip').read_bytes()),priorSciencePrefixesExact=True,priorRolePrefixesExact=True,newPostbirthFetches=len(new),newFetchOperations={f'{o}:{s}':n for (o,s),n in ops.items()},newPostbirthWrites=nw,newFirstfills=len(newfills),newBirths=0,completeBirths=len(a['births']),newPostbirthFirstfillCandidates=len(a['bornVersionFirstfillCandidates'])-len(b['bornVersionFirstfillCandidates']),newReleases=2,firstfills=len(a['firstfills']),postbirthFetches=len(a['postbirthFetches']),postbirthWrites=h[1,1]['writes'],pendingFinal=dict(handle=[0,2],owner=[1,1],allocated=695060,released=718123,fill=0),endpoint=a['endpoint'],emptyStart=a['emptyStart'],emptyTailUnits=a['emptyTailUnits'],emptyTailCounts=a['emptyTailCounts'],boundary='Exact full raw observation and independent prefix/endpoint/AGE cross-check. The actual trajectory has become extinct; no general impossibility theorem or matched causal intervention.')
(P/'W11_VERIFIED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False))
