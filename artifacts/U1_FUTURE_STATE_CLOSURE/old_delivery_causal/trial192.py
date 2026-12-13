"""One matched withdrawal of scoped delivery on a natural transaction."""
import csv
import gzip
import json
from pathlib import Path
import sys

from checkpoint import _decode, _canonical_bytes, capture_checkpoint, verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool

TASK = Path(__file__).resolve().parent
REFERENCE = TASK.parent / 'environment_certificate_causal'
RAW = REFERENCE / 'run191'
OUT = TASK / 'run192'
sys.path.insert(0, str(TASK.parent / 'recursive_product_feedback'))
from run181 import exact, row, enc, H, load, gz, write


class DeliveryWithdrawalPool(ProductFeedbackConsumerPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.withdrawal = {}
        self.withdrawal_hits = []

    def _scope(self, node, source):
        pair = None if node is None else (node.uid, node.child)
        # Ask the original scope so its normal preparation is preserved if it
        # rejects the slot. On success discard just that slot's delivery cursor.
        if pair != tuple(self.withdrawal.get('pair', ())):
            return super()._scope(node, source)
        cursor = self.delivery_cursor.get(pair)
        if super()._scope(node, source) is None:
            return None
        if cursor is None:
            self.delivery_cursor.pop(pair, None)
        else:
            self.delivery_cursor[pair] = cursor
        self.withdrawal_hits.append(dict(tick=self._next_tick, pair=pair, pc=node.pc,
                                         native_ptr=node.ptr, source=source.copy()))
        return None


def prepare():
    for line in (RAW / 'SHA256SUMS').read_text().splitlines():
        sha, name = line.split()
        path = RAW / name
        if not path.exists():
            content = gzip.decompress((RAW / (name + '.gz')).read_bytes())
        else:
            content = path.read_bytes()
        assert H(content) == sha, name
    start = load(RAW / 'start.json.gz')
    state = _decode(verify_checkpoint(start)['pool_state'])
    pool = exact(start, state, ProductFeedbackConsumerPool)
    with (REFERENCE / 'chain191.csv').open() as stream:
        first, second, third = list(csv.DictReader(stream))
    pair = [int(second[k]) for k in ('parent', 'child')]
    assert int(first['child']) == pair[0] and int(second['child']) == int(third['parent'])
    events = load(RAW / 'events.json.gz')
    advances = [e for e in events['delivery_events'] if e['kind'] == 'advance' and e['pair'] == pair]
    assert len(advances) == int(second['advances'])
    assert {e['stride'] for e in advances} == {int(second['stride'])}
    allocation, = [e for e in events['events'] if e[0] == 'ALLOC' and e[2:4] == pair]
    assert allocation[1] < advances[0]['tick']
    pool.__class__ = DeliveryWithdrawalPool
    pool.withdrawal = {'pair': pair}
    pool.withdrawal_hits = []
    cp = capture_checkpoint(pool, run_id='192-start')
    expanded = _decode(cp['payload']['pool_state'])
    assert {k:v for k,v in expanded.items() if k not in ('withdrawal','withdrawal_hits')} == state
    assert cp['payload']['nodes'] == start['payload']['nodes']
    assert cp['payload']['rng_state'] == start['payload']['rng_state']
    return exact(cp, expanded, DeliveryWithdrawalPool), cp, events, advances


def run():
    pool, cp, reference, advances = prepare()
    OUT.mkdir(exist_ok=False)
    gz(OUT/'start.json.gz', _canonical_bytes(cp))
    start = pool._next_tick
    peak = 0
    first = None
    with gzip.open(OUT/'attempts.jsonl.gz','wt') as log, gzip.open(OUT/'states.jsonl.gz','wt') as states:
        for i, bounds in enumerate(((57344,65536),(65536,68488))):
            a,b = bounds
            assert pool._next_tick == a
            with gzip.open(RAW/f'seg{i:02d}/states.jsonl.gz','rt') as old:
                for t in range(a,b):
                    old_tick, old_rows = json.loads(next(old))
                    assert old_tick == t
                    n = len(pool.trace) + len(pool.flow_events)
                    log.write(enc(['attempt',t])+'\n')
                    pool.step(t)
                    log.write(enc(['done',t])+'\n')
                    current = row(pool)
                    states.write(enc([t,current])+'\n')
                    if not pool.withdrawal_hits:
                        assert current == old_rows, t
                    if first is None and current != old_rows:
                        first = t
                    peak = max(peak,len(pool.trace)+len(pool.flow_events)-n)
                    assert peak <= pool.capacity and len(current) <= pool.capacity
                assert not old.read()
    end = capture_checkpoint(pool,run_id='192-terminal')
    exact(end,_decode(end['payload']['pool_state']),DeliveryWithdrawalPool)
    gz(OUT/'end.json.gz',_canonical_bytes(end))
    ledgers = {k:v for k,v in vars(pool).items() if isinstance(v,list)}
    gz(OUT/'events.json.gz',_canonical_bytes(ledgers))
    pair = pool.withdrawal['pair']
    baseline = [r for r in reference['events'] if r[0]=='BIRTH']
    actual = [r for r in json.loads(enc(pool.events)) if r[0]=='BIRTH']
    assert all(r in actual for r in baseline if r[1] < advances[0]['tick'])
    assert pool.withdrawal_hits and pool.withdrawal_hits[0]['tick'] == advances[0]['tick']
    assert not any(e['kind']=='advance' and list(e['pair'])==pair for e in pool.delivery_events)
    pending = pool.nodes.get(pair[1])
    summary = dict(steps=pool._next_tick-start, peak=peak, pair=pair, first_difference=first,
        first_withdrawal=pool.withdrawal_hits[0], hits=len(pool.withdrawal_hits),
        baseline_births=[r[:5] for r in baseline], births=[r[:5] for r in actual],
        grants=[e for e in pool.delivery_events if e['kind']=='grant' and e['uid']>=pair[0]],
        retained_native_writes=sum(r['uid']==pair[0] and r['child']==pair[1] and r['op']==2 and r['arg']==0 for r in pool.trace),
        pending_coverage=sum(x is not None for x in pending.mem) if pending else None,
        terminal=end['sha256'])
    write(OUT/'status.json',summary)
    (OUT/'SHA256SUMS').write_text(''.join(f'{H(p.read_bytes())}  {p.name}\n' for p in sorted(OUT.iterdir())))
    print(enc(summary),flush=True)


if __name__ == '__main__':
    assert __debug__
    if sys.argv[1:] == ['preflight']:
        p, cp, _, advances=prepare()
        print(enc(dict(hash=cp['sha256'], pair=p.withdrawal['pair'], first=advances[0], limit=68488)))
    else:
        assert sys.argv[1:] == ['run']
        run()
