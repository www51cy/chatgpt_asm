import json,gzip,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda x:hashlib.sha256(x).hexdigest()
read=lambda x:json.loads((P/x).read_bytes())
a=read('w09effects/writes-w04-w09.json');b=read('w09effects/state-effect-w09.json');s=read('W09_VERIFIED.json');v=read('W08_WRITE_EFFECT_VERIFIED.json');artifact=read('W09_effect_artifact.json')
assert H((P/'W09-effects.zip').read_bytes())==artifact['digest'].removeprefix('sha256:')
assert a['manifest']==b['manifest']==s['manifest'] and a['rawSHA']==b['rawSHA']==s['rawSHA'] and a['units']==b['units']==626688
p=json.loads(gzip.decompress((P/'W08_STATE_EFFECT.json.gz').read_bytes()));q=json.loads(gzip.decompress((P/'W04_W08_SELFWRITE.json.gz').read_bytes()))
assert b['records'][:len(p['records'])]==p['records'];assert all(b['groups'][k]==p['groups'][k] for k in ('W02','W03','W04','W05','W06','W07','W08'))
assert a['writes'][:len(q['writes'])]==q['writes']
w=[r for r in b['records'] if r['unit']>=208897];assert len(w)==len(a['writes'])
for x,y in zip(a['writes'],w):
 assert all(x[k]==y[k] for k in ('unit','tick','fetch','write','target')) and x['pre']==y['before'] and x['post']==y['after']
new=[r for r in w if r['unit']>=557057];assert len(new)==s['newPostbirthWrites']
c=[x for x in a['selfProgramCandidates'] if x['writeUnit']>=557057];assert len(c)==sum(x['target']==[1,1] and x['write']['k']>=48 and x['write']['old']!=x['write']['value'] for x in new)
assert all(x['target']==[1,1] for x in new)
changed=[x for x in new if x['write']['old']!=x['write']['value']]


result=dict(changedContentCells=dict(collections.Counter(str(x['write']['k']) for x in changed if x['write']['k']<48)),newWritePCs=dict(collections.Counter(str(x['fetch']['pc']) for x in new)),successfulOwnContentWrites=sum(x['write']['k']<48 for x in new),changedContentWrites=sum(x['write']['k']<48 for x in changed),data=s['sourceData'],observerCommit=artifact['workflow_run']['head_sha'],run=artifact['workflow_run']['id'],artifactId=artifact['id'],artifactSHA256=H((P/'W09-effects.zip').read_bytes()),manifest=s['manifest'],rawSHA=s['rawSHA'],units=626688,priorW08RecordsExact=len(p['records']),crossMatchedNewWrites=len(new),groups=b['groups'],newSelfWrites=sum(x['target']==[1,1] for x in new),newSameValue=sum(x['write']['value']==x['write']['old'] for x in new),newProgramCandidates=len(c),newContinuousConsumption=sum(x.get('terminal')=='fetched' and x.get('observedWordEqual') and x.get('allFourObservedContinuity') for x in c),programCandidates=[{k:x.get(k) for k in ('writeUnit','tick','cell','pc','before','after','decodedBefore','decodedAfter','terminal','observedWordEqual','allFourObservedContinuity')}|{'fetchUnit':x.get('fetch',{}).get('unit'),'interveningExplicitEvents':len(x['intervening'])} for x in c],boundary='Exact committed-unit effects and observed subsequent fetch continuity only; no matched counterfactual, causal functional identity or proof of production. Previously pending candidates may resolve later.')
(P/'W09_WRITE_EFFECT_VERIFIED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
