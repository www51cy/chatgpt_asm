"""Reconcile the archived contrast without new machine steps."""
from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys
from trial192 import OUT, RAW, prepare, load, exact, DeliveryWithdrawalPool, row, write
from checkpoint import verify_checkpoint, _decode, _canonical_bytes

def verify(destination):
    # The archived class was instantiated by executing trial192.py as a script.
    DeliveryWithdrawalPool.__module__ = '__main__'
    _, cp, control, advances = prepare()
    assert _canonical_bytes(cp) == _canonical_bytes(load(OUT/'start.json.gz'))
    end = load(OUT/'end.json.gz')
    pool = exact(end,_decode(verify_checkpoint(end)['pool_state']),DeliveryWithdrawalPool)
    events = load(OUT/'events.json.gz')
    for key, values in events.items():
        assert json.loads(json.dumps(getattr(pool,key))) == values
    status = load(OUT/'status.json')
    assert status['terminal'] == end['sha256']
    pair = status['pair']
    groups = []
    peak = Counter(r['tick'] for k in ('trace','flow_events') for r in events[k] if r['tick']>=57344)
    assert max(peak.values()) == status['peak'] <= 3
    with gzip.open(OUT/'attempts.jsonl.gz','rt') as attempts, gzip.open(OUT/'states.jsonl.gz','rt') as states:
        for i in range(2):
            with gzip.open(RAW/f'seg{i:02d}/states.jsonl.gz','rt') as ref:
                for line in ref:
                    t, old = json.loads(line)
                    tick, new = json.loads(next(states))
                    assert tick == t and len(new)<=3
                    assert json.loads(next(attempts))==['attempt',t]
                    assert json.loads(next(attempts))==['done',t]
                    if t < advances[0]['tick']:
                        assert new == old
                    groups.append((t,old,new))
        assert not attempts.read() and not states.read()
    assert len(groups) == status['steps'] and groups[-1][2] == row(pool)
    assert next(t for t,a,b in groups if a!=b)==status['first_difference']
    for hit in events['withdrawal_hits']:
        assert any(r['op']==2 and r['arg']==0 and r['tick']==hit['tick'] and r['pc']==hit['pc']
                   and [r['uid'],r['child']]==pair and r['ptr']==hit['native_ptr']
                   for r in events['trace'])
    def measures(ledger, index):
        delivered = [r for r in ledger['delivery_events'] if r['kind']=='advance' and r['pair']==pair]
        writes = [r for r in ledger['trace'] if [r['uid'],r['child']]==pair and (r['op'],r['arg'])==(2,0)]
        return dict(writes=len(writes), addresses=len({r['ptr'] for r in writes}), deliveries=len(delivered),
                    max_coverage=max(sum(x is not None for x in r[3]) for g in groups for r in g[index] if r[0]==pair[1]),
                    production=[r[:5] for r in ledger['events'] if r[0]=='BIRTH' and r[2:4]==pair],
                    next_grant=[r for r in ledger['delivery_events'] if r['kind']=='grant' and r['uid']==pair[1]],
                    next_consumption=sum(r['kind']=='advance' and r['pair'][0]==pair[1] for r in ledger['delivery_events']))
    outputs=[measures(control,1),measures(events,2)]
    write(destination,dict(trial=status,control=outputs[0],withdrawal=outputs[1]))
    with destination.with_suffix('.csv').open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['arm','writes','addresses','deliveries','max_coverage','births','next_consumption'])
        for arm, result in zip(('control','withdrawal'),outputs):
            writer.writerow([arm,*(result[k] for k in ('writes','addresses','deliveries','max_coverage')),
                             len(result['production']),result['next_consumption']])

if __name__=='__main__':
    verify(Path(sys.argv[1]))
