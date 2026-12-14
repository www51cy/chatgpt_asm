"""Minimal §189/191-style segment boundary adapter. No §204 restart entry.
Caller must pre-authorize immutable bounds, class, input and actual step function.
An existing segment directory is a hard stop, even if incomplete.
"""
import gzip, hashlib, json, os
from pathlib import Path
from checkpoint import capture_checkpoint, verify_checkpoint, _canonical_bytes, _decode


def enc(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_end(directory):
    d=Path(directory); s=json.loads((d/'status.json').read_text())
    if s['state']!='COMMITTED': raise ValueError('uncommitted segment')
    manifest=(d/'SHA256SUMS').read_bytes()
    if sha(manifest)!=s['manifest_sha256']: raise ValueError('manifest mismatch')
    expected={'start.json','end.json','attempts.jsonl','states.jsonl','events.json'}
    for line in manifest.decode().splitlines():
        h,name=line.split(None,1)
        if name not in expected: raise ValueError('unexpected logical file')
        expected.remove(name)
        if sha(gzip.decompress((d/(name+'.gz')).read_bytes()))!=h: raise ValueError('logical hash mismatch')
    if expected: raise ValueError('missing logical file')
    begin=json.loads(gzip.decompress((d/'start.json.gz').read_bytes()))
    cp=json.loads(gzip.decompress((d/'end.json.gz').read_bytes()))
    x,y=verify_checkpoint(begin),verify_checkpoint(cp)
    if (x['next_tick']!=s['start'] or begin['sha256']!=s['start_checkpoint'] or y['next_tick']!=s['end'] or cp['sha256']!=s['end_checkpoint'] or x['run_id']!=y['run_id'] or s['steps']!=s['end']-s['start']): raise ValueError('checkpoint boundary mismatch')
    with gzip.open(d/'attempts.jsonl.gz','rt') as a,gzip.open(d/'states.jsonl.gz','rt') as f:
        for t in range(s['start'],s['end']):
            if json.loads(next(a))!=['attempt',t] or json.loads(next(a))!=['done',t] or json.loads(next(f))[0]!=t: raise ValueError('attempt/state mismatch')
        if a.read() or f.read(): raise ValueError('trailing attempts/states')
    before={k:json.loads(enc(v)) for k,v in _decode(x['pool_state']).items() if isinstance(v,list)}
    after={k:json.loads(enc(v)) for k,v in _decode(y['pool_state']).items() if isinstance(v,list)}
    events=json.loads(gzip.decompress((d/'events.json.gz').read_bytes()))
    if events.keys()!=before.keys() or after.keys()!=before.keys() or any(v!=after[k][:len(v)] or events[k]!=dict(offset=len(v),records=after[k][len(v):]) for k,v in before.items()): raise ValueError('event suffix mismatch')
    return cp


def segment(directory, cp, end, restore, row, step, *, limit, prior=None):
    """One fixed segment only. `restore` constructs a fresh pool from the exact cp."""
    d=Path(directory); payload=verify_checkpoint(cp); start=payload['next_tick']; run_id=payload['run_id']
    if not (type(end) is int and type(limit) is int and 0<end-start<=limit): raise ValueError('unapproved segment length')
    if prior is not None and _canonical_bytes(load_end(prior))!=_canonical_bytes(cp): raise ValueError('predecessor mismatch')
    p=restore(cp)
    if _canonical_bytes(capture_checkpoint(p,run_id=run_id))!=_canonical_bytes(cp): raise ValueError('start restore mismatch')
    d.mkdir(exist_ok=False)
    (d/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(cp),mtime=0))
    previous={k:json.loads(enc(v)) for k,v in vars(p).items() if isinstance(v,list)}
    with gzip.open(d/'attempts.jsonl.gz','wt') as a,gzip.open(d/'states.jsonl.gz','wt') as f:
        for t in range(start,end):
            if p._next_tick!=t: raise ValueError('tick mismatch')
            a.write(enc(['attempt',t])+'\n'); step(p,t)
            if p._next_tick!=t+1: raise ValueError('step did not complete')
            a.write(enc(['done',t])+'\n'); f.write(enc([t,row(p)])+'\n')
    after={k:json.loads(enc(v)) for k,v in vars(p).items() if isinstance(v,list)}
    if after.keys()!=previous.keys() or any(v!=after[k][:len(v)] for k,v in previous.items()): raise ValueError('native event prefix changed')
    events={k:dict(offset=len(v),records=after[k][len(v):]) for k,v in previous.items()}
    end_cp=capture_checkpoint(p,run_id=run_id)
    if _canonical_bytes(capture_checkpoint(restore(end_cp),run_id=run_id))!=_canonical_bytes(end_cp): raise ValueError('end restore mismatch')
    (d/'end.json.gz').write_bytes(gzip.compress(_canonical_bytes(end_cp),mtime=0))
    (d/'events.json.gz').write_bytes(gzip.compress((enc(events)+'\n').encode(),mtime=0))
    manifest=''.join(f'{sha(gzip.decompress(q.read_bytes()))}  {q.name[:-3]}\n' for q in sorted(d.glob('*.gz'))).encode()
    (d/'SHA256SUMS').write_bytes(manifest)
    status=dict(state='COMMITTED',start=start,end=end,start_checkpoint=cp['sha256'],end_checkpoint=end_cp['sha256'],manifest_sha256=sha(manifest),steps=end-start)
    tmp=d/'status.tmp'; tmp.write_text(enc(status)+'\n'); os.replace(tmp,d/'status.json')
    return load_end(d)
