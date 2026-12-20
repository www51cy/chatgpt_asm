import json,gzip,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda x:hashlib.sha256(x).hexdigest()
read=lambda x:json.loads((P/x).read_bytes())
a=read('w07effects/writes-w04-w07.json');b=read('w07effects/state-effect-w07.json');s=read('W07_VERIFIED.json');v=read('W06_WRITE_EFFECT_VERIFIED.json');artifact=read('W07_effect_artifact.json')
assert H((P/'W07-effects.zip').read_bytes())==artifact['digest'].removeprefix('sha256:')
assert a['manifest']==b['manifest']==s['manifest'] and a['rawSHA']==b['rawSHA']==s['rawSHA'] and a['units']==b['units']==487424
p=json.loads(gzip.decompress((P/'W06_STATE_EFFECT.json.gz').read_bytes()));q=json.loads(gzip.decompress((P/'W04_W06_SELFWRITE.json.gz').read_bytes()))
assert b['records'][:len(p['records'])]==p['records'];assert all(b['groups'][k]==p['groups'][k] for k in ('W02','W03','W04','W05','W06'))
assert a['writes'][:len(q['writes'])]==q['writes']
w=[r for r in b['records'] if r['unit']>=208897];assert len(w)==len(a['writes'])
for x,y in zip(a['writes'],w):
 assert all(x[k]==y[k] for k in ('unit','tick','fetch','write','target')) and x['pre']==y['before'] and x['post']==y['after']
new=[r for r in w if r['unit']>=417793];assert len(new)==s['newPostbirthWrites']
c=[x for x in a['selfProgramCandidates'] if x['writeUnit']>=417793];assert len(c)==sum(x['target']==[1,1] and x['write']['k']>=48 and x['write']['old']!=x['write']['value'] for x in new)
result=dict(data=s['sourceData'],observerCommit=artifact['workflow_run']['head_sha'],run=artifact['workflow_run']['id'],artifactId=artifact['id'],artifactSHA256=H((P/'W07-effects.zip').read_bytes()),manifest=s['manifest'],rawSHA=s['rawSHA'],units=487424,priorW06RecordsExact=len(p['records']),crossMatchedNewWrites=len(new),groups=b['groups'],newSelfWrites=sum(x['target']==[1,1] for x in new),newSameValue=sum(x['write']['value']==x['write']['old'] for x in new),newProgramCandidates=len(c),newContinuousConsumption=sum(x.get('terminal')=='fetched' and x.get('observedWordEqual') and x.get('allFourObservedContinuity') for x in c),programCandidates=[{k:x.get(k) for k in ('writeUnit','tick','cell','pc','before','after','decodedBefore','decodedAfter','terminal','observedWordEqual','allFourObservedContinuity')}|{'fetchUnit':x.get('fetch',{}).get('unit'),'interveningExplicitEvents':len(x['intervening'])} for x in c],boundary='Exact committed-unit effects and observed subsequent fetch continuity only; no matched counterfactual, causal functional identity or proof of production. Previously pending candidates may resolve later.')
(P/'W07_WRITE_EFFECT_VERIFIED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
