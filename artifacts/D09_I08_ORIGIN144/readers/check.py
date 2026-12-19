"""Fixture reproduction, negative controls on in-memory copies only."""
from readers import *
if not __debug__:raise RuntimeError
rows=gzip.decompress((L/'verified.jsonl.gz').read_bytes()).splitlines(keepends=True)
head=json.loads((L/'result.json').read_bytes())['fixture']
manifest=json.loads((L/'segments.json').read_bytes())
root=json.loads((L/'fixture.json').read_bytes())
def test(records):return analyze(records,root,head,manifest)
expect=test(rows);q,=expect['bindings']
assert (q['retainedFetch'],q['childlessWrites'],q['childFaults'],q['versionReads'],q['otherPrograms'])==(0,7,7,45,0)
assert q['observedBoundaries']==768 and q['sources']==[287,168,474,661]
def broken(i,k):
 x=json.loads(rows[i-1]);x['events']=[e for e in x['events'] if e['op']!=k]
 assert x!=json.loads(rows[i-1])
 for j,e in enumerate(x['events']):e['ordinal']=j
 return rows[:i-1]+[J(x)+b'\n']+rows[i:]
for name,records in [('missing unit',rows[:50]+rows[51:]),('truncated',rows[:-1]),('missing fetch',broken(3688,'FETCH')),('same value omitted',broken(3534,'WRITE')),('missing material',broken(287,'MATERIAL'))]:
 try:test(records)
 except AssertionError:print('REJECT',name)
 else:raise ValueError(name)
assert expect==test(rows)
print('repeated read identical')
