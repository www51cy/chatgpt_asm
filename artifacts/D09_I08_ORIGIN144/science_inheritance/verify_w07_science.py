"""Verify W07 exact scientific prefixes and raw chain identity, zero new physics."""
import json,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads((P/p).read_bytes())
a=read('w07science/science-w07.json');b=read('w06science/science-w06.json')
r=read('w07science/role-w07.json');q=read('w06science/role-w06.json')
m=read('W07_manifest.json');v=read('W07_ACCEPTANCE.json')
artifact=read('W07_science_artifact.json')
assert H((P/'W07-science.zip').read_bytes())==artifact['digest'].removeprefix('sha256:')
assert a['manifest']==r['manifest']==v['manifestSHA256']==H((P/'W07_manifest.json').read_bytes())
assert a['rawSHA']==r['rawSHA']==m['proof']['rawSHA']==v['receipt']['rawSHA']
assert a['units']==r['units']==m['units']==487424
for k in ['births','firstfills','postbirthFetches','bornVersionFirstfillCandidates']:assert a[k][:len(b[k])]==b[k]
for k in ['fetches','wordChanges']:assert r[k][:len(q[k])]==q[k]
new=[x for x in a['postbirthFetches'] if x['unit']>b['units']]
ops=collections.Counter((f['word'][0]*3+f['word'][1],f['result']) for f in new)
readpc2=[f for f in r['fetches'] if f['unit']>76447 and f['op']==1 and f['result']=='advance']
newpc2=[f for f in r['fetches'] if f['unit']>b['units']]
roleops=collections.Counter((f['op'],f['result']) for f in newpc2)
before={tuple(x['handle']):x for x in b['lineage']};after={tuple(x['handle']):x for x in a['lineage']}
birthhandles={tuple(x['handle']) for x in a['births']}
new_writes=sum(after[h]['writes']-before.get(h,{'writes':0})['writes'] for h in birthhandles)
assert new_writes==ops[2,'advance']
terminal=read('W07_TERMINAL_VERIFIED.json')
newfills=a['firstfills'][len(b['firstfills']):]
assert len(newfills)==36 and all(f['actor']==[0,1] and f['target']==[2,1] for f in newfills)
assert sorted(f['cell'] for f in newfills)==terminal['slots'][2]['newlyNonhole']
assert a['endpoint']==[dict(handle=z['handle'],status=z['currentStatus'],nonhole=z['currentNonhole']) for z in terminal['slots']]
res=dict(newFirstfillActors={'0:1->2:1':len(newfills)},newFirstfillCells=sorted(f['cell'] for f in newfills),newFetchOperations={f'{o}:{status}':n for (o,status),n in ops.items()},sourceData=v['receipt']['head'],observerCommit=artifact['workflow_run']['head_sha'],run=artifact['workflow_run']['id'],artifactId=artifact['id'],artifactSHA256=H((P/'W07-science.zip').read_bytes()),manifest=a['manifest'],rawSHA=a['rawSHA'],units=a['units'],segments=a['segments'],materialCellsCompared=a['materialCellsCompared'],materialChanges=a['materialChanges'],priorSciencePrefixesExact=True,priorRolePrefixesExact=True,completeBirths=len(a['births']),firstfills=len(a['firstfills']),postbirthFetches=len(a['postbirthFetches']),newPostbirthFetches=len(new),postbirthWrites=sum(after[h]['writes'] for h in birthhandles),newPostbirthWrites=new_writes,newOtherPCReads=sum(f['word'][:2]==[0,1] and f['result']=='advance' and f['pc']!=2 for f in new),pc2ReadTotal=len(readpc2),pc2LastRead=readpc2[-1]['tick'] if readpc2 else None,pc2NewOperations={f'{o}:{s}':n for (o,s),n in roleops.items()},pc2NewWordChanges=r['wordChanges'][len(q['wordChanges']):],newBirths=len(a['births'])-len(b['births']),newFirstfills=len(a['firstfills'])-len(b['firstfills']),newPostbirthFirstfillCandidates=len(a['bornVersionFirstfillCandidates'])-len(b['bornVersionFirstfillCandidates']),endpoint=a['endpoint'],released=a['counts'].get('released',0),boundary='Hosted full raw read-only observation; local identity/prefix/reception check; not matched causal counterfactual. No new physical advance by observer.')
(P/'W07_VERIFIED.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items() if k!='pc2NewWordChanges'},ensure_ascii=False))
