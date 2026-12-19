"""Read-only cross-check of compressed evidence. No JS or machine execution."""
from pathlib import Path
import base64, csv, gzip, hashlib, json

D = Path(__file__).resolve().parent
def sha(data):
    return hashlib.sha256(data).hexdigest()

def wire(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()

def read(name):
    return json.loads((D/name).read_bytes())

def archive(name, meta):
    raw = gzip.decompress((D/name).read_bytes())
    assert sha(raw) == meta['sha256'] and len(raw) == meta['bytes']
    return [json.loads(line) for line in raw.splitlines()]

def check(root, rows, head, checkpoints=()):
    state = prev = sha(wire(root))
    identity = root['identity']
    assert identity['engine'] == info['engine'] and identity['journal'] == info['format']
    ack = {x['index']:x['digest'] for x in checkpoints}
    total = 0
    for i, row in enumerate(rows, 1):
        assert (row['index'],row['prev'],row['before']) == (i,prev,state)
        assert (row['engine'],row['format'],row['run']) == (info['engine'],info['format'],identity['run'])
        assert row['state']['identity'] == identity
        assert all(e['ordinal']==k for k,e in enumerate(row['events']))
        state = sha(wire(row['state']))
        assert row['after']==state
        prev = sha(wire(row)+b'\n')
        if i in ack:
            assert prev==ack[i]
        total += row['receipt']['cost']
    assert head == dict(index=len(rows),digest=prev,state=state)
    return total

def bits(i,tick):
    s = arms[i]['packets'][17*(tick+1)-1]['state']['state']
    return int.from_bytes(base64.b64decode(s,validate=True),'little')

def differences(x):
    return '|'.join(str(i) for i in range(x.bit_length()) if x>>i&1)

def fields(state):
    def get(slot,offset,width):
        return (state>>(2665+slot*387+offset))&((1<<width)-1)
    def cell(slot,k):
        return get(slot,34+2*k,2)
    return [cell(1,63),cell(1,68),get(1,222,7),get(1,229,7),get(1,236,2),cell(0,0),cell(0,1)]

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    info=read('verified_d04_word_journal.json')
    assert info['engine']==read('verified_d04_word.json')['candidate']
    assert info['format']==sha((D/'d04_word_journal.js').read_bytes())
    arms=archive('d04_word_arms.jsonl.gz',info['archive'])
    old=archive('d04_journal_arms.jsonl.gz',read('verified_d04_journal.json')['archive'])
    assert len(old)==len(arms)==5
    for i,a in enumerate(arms):
        assert len(a['packets'])==len(old[i]['packets'])==187
        assert sha(wire(a['root']))==a['digest']
        check(a['root'],a['packets'],info['arms'][i]['head'])
        for x,y in zip(a['packets'],old[i]['packets']):
            assert x['events']==y['events'] and x['state']['state']==y['state']['state']
            assert x['receipt']['cost']==y['receipt']['cost'] and x['after']!=y['after']
    matrix=list(csv.reader((D/'d04_consumption.csv').read_text().splitlines()))[1:]
    assert len(matrix)==15
    for row in matrix:
        i,j,t=map(int,row[:3])
        a,b=bits(i,t),bits(j,t)
        assert row[3]==differences(a^b)
        assert list(map(int,row[4:]))==[v for pair in zip(fields(a),fields(b)) for v in pair]
    dense=read('verified_d04_word_capacity.json')
    root,*rows=archive('d04_word_dense.jsonl.gz',dense['archive'])
    assert sha(wire(root))==dense['root'] and len(rows)==1217
    assert check(root,rows,dense['head'],dense['checkpoints'])==dense['cost']
    print(json.dumps(dict(arms=5,pairedRows=len(matrix),legacyMatches=935,denseUnits=len(rows),
                          checkpoints=len(dense['checkpoints']),verifiedUnits=935+len(rows)),indent=2))
