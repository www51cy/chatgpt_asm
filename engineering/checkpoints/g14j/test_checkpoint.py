import json,time,hashlib
from pathlib import Path
from checkpoint import *
from run import tape

out=Path('results')
out.mkdir(exist_ok=False)
input_path=out/'input.csv'
s=tape('T3')
write_table(input_path,iter_input_rows(s,run_id='T3'),INPUT_FIELDS)
assert read_input(input_path)==s

p=DriftProbe(s)
result=[]
start=time.monotonic()

# Five predeclared completed-tick cuts. Restore from CSV and compare each suffix tick.
for cut,end in [(0,1),(1,101),(24260,24271),(24271,25271),(40001,41001)]:
    while p._next_tick<cut:
        p.step(p._next_tick)
    path=out/f'checkpoint_{cut}'
    save(p,path,input_path)
    q=restore(path,input_path)
    equal(p,q)
    birth0=sum(e[0]=='BIRTH' for e in p.events)
    removed0=len(p.removed)
    for t in range(cut,end):
        p.step(t)
        q.step(t)
        assert node_state(p)==node_state(q),(cut,t)
        for name in ('parent_map','leases','validated','reg_source','nextid','_next_tick'):
            assert getattr(p,name)==getattr(q,name),(cut,t,name)
    equal(p,q)
    row=dict(
        cut=cut,end=end,suffix_ticks=end-cut,fields=len(vars(p)),
        node_slots=len(NODE_FIELDS),
        checkpoint_files=sum(x.stat().st_size for x in path.iterdir()),
        births_before=birth0,births_after=sum(e[0]=='BIRTH' for e in p.events),
        removed_before=removed0,removed_after=len(p.removed),
        full_state_equal=True,elapsed_seconds=round(time.monotonic()-start,2)
    )
    result.append(row)
    print(row,flush=True)
    (out/'summary.json').write_text(json.dumps(result,indent=2))

# Fail closed if a checkpoint CSV is modified after manifest creation.
path=out/'checkpoint_0'
f=path/'memory.csv'
raw=f.read_bytes()
f.write_bytes(raw+b'\n')
try:
    try:
        restore(path,input_path)
        raise AssertionError('tamper accepted')
    except ValueError as exc:
        assert 'hash mismatch' in str(exc)
finally:
    f.write_bytes(raw)

(out/'verification.json').write_text(json.dumps(dict(
    input_sha256=hashlib.sha256(s.encode()).hexdigest(),
    source_sha256=source_id(),tamper_rejected=True,
    baseline_ticks=p._next_tick,
    continuation_ticks=sum(row['suffix_ticks'] for row in result),
    events=p.events,removed=p.removed
),indent=2))
print('PASS',flush=True)
