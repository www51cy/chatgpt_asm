import json,hashlib,collections,gzip
from pathlib import Path
P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads((P/p).read_bytes())
a=read('w05science/science-w05.json');b=read('w04/science-w04.json')
r=read('w05science/role-w05.json');q=read('w04/role-w04.json')
m=read('W05_manifest.json');v=read('W05_ACCEPTANCE.json')
assert H((P/'W05-science.zip').read_bytes())=='9f58fe49c0c986192be66f9c9f531258b84bdfc910780c2cdd94f29229d341df'
assert a['manifest']==r['manifest']==v['manifestSHA256']==H((P/'W05_manifest.json').read_bytes())
assert a['rawSHA']==r['rawSHA']==m['proof']['rawSHA']==v['receipt']['rawSHA']
for k in ['births','firstfills','postbirthFetches','bornVersionFirstfillCandidates']:assert a[k][:len(b[k])]==b[k]
for k in ['fetches','wordChanges']:assert r[k][:len(q[k])]==q[k]
new=[x for x in a['postbirthFetches'] if x['unit']>b['units']]
ops=collections.Counter((f['word'][0]*3+f['word'][1],f['result']) for f in new)
readpc2=[f for f in r['fetches'] if f['unit']>76447 and f['op']==1 and f['result']=='advance']
newpc2=[f for f in r['fetches'] if f['unit']>b['units']]
roleops=collections.Counter((f['op'],f['result']) for f in newpc2)
assert len(readpc2)==419 and readpc2[-1]['unit']==144855
assert all(f['op']!=1 for f in newpc2)
assert len(a['births'])==1 and len(a['firstfills'])==93 and a['lineage'][1]['offspring']==0
assert a['lineage'][1]['writes']-b['lineage'][1]['writes']==ops[2,'advance']==106
res=dict(sourceData=v['receipt']['head'],observerCommit='c22a178e386cbf32e525eaea8e0fa6bf859a783d',run=50616251088,artifactId=17362545073,artifactSHA256=H((P/'W05-science.zip').read_bytes()),manifest=a['manifest'],rawSHA=a['rawSHA'],units=a['units'],segments=a['segments'],materialCellsCompared=a['materialCellsCompared'],materialChanges=a['materialChanges'],priorSciencePrefixesExact=True,priorRolePrefixesExact=True,completeBirths=len(a['births']),firstfills=len(a['firstfills']),postbirthFetches=len(a['postbirthFetches']),newPostbirthFetches=len(new),postbirthWrites=a['lineage'][1]['writes'],newPostbirthWrites=ops[2,'advance'],newOtherPCReads=ops[1,'advance'],pc2ReadTotal=len(readpc2),pc2LastRead=readpc2[-1]['tick'],pc2NoNewReadThrough=20480,pc2NewOperations={f'{o}:{s}':n for (o,s),n in roleops.items()},pc2NewWordChanges=r['wordChanges'][len(q['wordChanges']):],newBirths=0,newFirstfills=0,newOffspring=0,boundary='Exact recorded carrier-specific READ non-recovery, other actual opcodes do not establish equivalent functional replacement. Subsequent WRITE full-state effect and causal contribution remain open; no new physical step in observer.')
(P/'W05_VERIFIED.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in res.items() if k!='pc2NewWordChanges'},ensure_ascii=False))
