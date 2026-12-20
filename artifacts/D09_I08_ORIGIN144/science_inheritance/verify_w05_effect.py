import json,gzip,hashlib,collections
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda x:hashlib.sha256(x).hexdigest()
read=lambda x:json.loads((P/x).read_bytes())
a=read('w05effects/writes-w04-w05.json');b=read('w05effects/state-effect-w05.json');s=read('W05_VERIFIED.json');v=read('W03_STATE_EFFECT_VERIFIED.json')
assert H((P/'W05-effects.zip').read_bytes())=='f54812b2536415a88a7f3a5878dbf4dd1dee000014ad2798f9e4d193f8ca3639'
assert a['manifest']==b['manifest']==s['manifest'] and a['rawSHA']==b['rawSHA']==s['rawSHA'] and a['units']==b['units']==348160
raw=(P/'W03_STATE_EFFECT.json.gz').read_bytes();assert H(raw)==v['derivedGzipSHA']
p=json.loads(gzip.decompress(raw));assert b['records'][:len(p['records'])]==p['records'];assert all(b['groups'][k]==p['groups'][k] for k in ('W02','W03'))
w=[r for r in b['records'] if r['unit']>=208897];assert len(w)==len(a['writes'])==344
for x,y in zip(a['writes'],w):
 assert all(x[k]==y[k] for k in ('unit','tick','fetch','write','target')) and x['pre']==y['before'] and x['post']==y['after']
assert all(x['target']==[1,1] for x in w)
assert sum(x['write']['old']!=x['write']['value'] for x in w)==22
assert sum(x['write']['old']==x['write']['value'] for x in w)==322
assert len(a['selfProgramCandidates'])==3 and all(not x.get('allFourObservedContinuity',False) for x in a['selfProgramCandidates'])
assert all(not h['bytes'] for x in w for h in x['history'])
assert len(w)==s['postbirthWrites']-len(p['records'])
assert len(a['selfProgramCandidates'])==sum(x['write']['k']>=48 and x['write']['old']!=x['write']['value'] for x in w)
result=dict(data=s['sourceData'],observerCommit='51d7b25211853c3f099db6fe630b435230fa788b',run=50616349351,artifactId=17362306132,artifactSHA256=H((P/'W05-effects.zip').read_bytes()),manifest=s['manifest'],rawSHA=s['rawSHA'],units=348160,priorW03RecordsExact=len(p['records']),crossMatchedNewWrites=len(w),groups=b['groups'],counts=a['counts'],programCandidates=[{k:x.get(k) for k in ('writeUnit','tick','cell','pc','before','after','decodedBefore','decodedAfter','terminal','observedWordEqual','allFourObservedContinuity')}|{'fetchUnit':x.get('fetch',{}).get('unit'),'interveningExplicitEvents':len(x['intervening'])} for x in a['selfProgramCandidates']],boundary='Exact committed-unit effects, all recorded new WRITE target own slot (1,1). No continuity-qualified consumption of three new self-program value changes. A same-valued final word is not a continuous version. No matched counterfactual and no later function-equivalence claim.')
(P/'W05_WRITE_EFFECT_VERIFIED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
