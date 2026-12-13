"""Use native BRANCH in one matched natural transaction."""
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
OUT = TASK / 'run193'
sys.path.insert(0, str(TASK.parent / 'recursive_product_feedback'))
from run181 import exact, row, enc, H, load, gz, write


from asm_core._bootstrap.isa import decode_instruction
from engineering.candidates.u1_relation_branch import RelationBranchPool


class BranchOverride(RelationBranchPool):
    def _instr_loop(self, t, order):
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                c = self.nodes.get(n.child) if n else None
                if (n and n.live and not n.halt and not n.fault and
                    self.relative_flow and self.protection and 0 <= n.pc < 11 and
                    0 <= n.ptr < 92 and n.reg in (0,1,2) and c and c.parent == uid and
                    c.mem[n.ptr] in (0,1,2) and self.active_key(n) is not None and
                    decode_instruction(n.mem,n.pc)[0] == 7):
                    reg, value, pc, ptr = n.reg, c.mem[n.ptr], n.pc, n.ptr
                    arg = decode_instruction(n.mem,n.pc)[1]
                    if (uid, c.uid) == tuple(self.withdrawal.get('pair', ())):
                        self.withdrawal_hits.append(dict(tick=t, uid=uid, child=c.uid, pc=pc, ptr=ptr,
                                                         arg=arg, reg=reg, value=value,
                                                         native_hit=reg==0, relation_hit=reg==value))
                        yield uid
                        continue
                    # LocalFlow consumes reg only as zero predicate on BRANCH.
                    # Restore register and leave reg_source unchanged.
                    n.reg = (reg-value)%3
                    try:
                        yield uid
                    finally:
                        n.reg = reg
                    self.relation_branch_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,ptr=ptr,arg=arg,reg=reg,value=value,native_hit=reg==0,relation_hit=reg==value,next_pc=n.pc))
                else:
                    yield uid
        super(RelationBranchPool, self)._instr_loop(t, slots())


class BranchWithdrawalPool(ProductFeedbackConsumerPool, BranchOverride):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.withdrawal = {}
        self.withdrawal_hits = []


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
    pair = [int(first[k]) for k in ('parent', 'child')]
    assert int(second['parent']) == pair[1] and int(second['child']) == int(third['parent'])
    events = load(RAW / 'events.json.gz')
    advances = [e for e in events['delivery_events'] if e['kind'] == 'advance' and e['pair'] == pair]
    assert len(advances) == int(first['advances'])
    assert {e['stride'] for e in advances} == {int(first['stride'])}
    allocation, = [e for e in events['events'] if e[0] == 'ALLOC' and e[2:4] == pair]
    assert allocation[1] < advances[0]['tick']
    pool.__class__ = BranchWithdrawalPool
    pool.withdrawal = {'pair': pair}
    pool.withdrawal_hits = []
    cp = capture_checkpoint(pool, run_id='193-start')
    expanded = _decode(cp['payload']['pool_state'])
    assert {k:v for k,v in expanded.items() if k not in ('withdrawal','withdrawal_hits')} == state
    assert cp['payload']['nodes'] == start['payload']['nodes']
    assert cp['payload']['rng_state'] == start['payload']['rng_state']
    mro = BranchWithdrawalPool.mro()
    assert mro[mro.index(BranchOverride) + 1] is RelationBranchPool
    branches = [r for r in events['relation_branch_events'] if [r['uid'], r['child']] == pair]
    assert branches and branches[0]['native_hit'] != branches[0]['relation_hit']
    return exact(cp, expanded, BranchWithdrawalPool), cp, events, branches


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
    end = capture_checkpoint(pool,run_id='193-terminal')
    exact(end,_decode(end['payload']['pool_state']),BranchWithdrawalPool)
    gz(OUT/'end.json.gz',_canonical_bytes(end))
    ledgers = {k:v for k,v in vars(pool).items() if isinstance(v,list)}
    gz(OUT/'events.json.gz',_canonical_bytes(ledgers))
    pair = pool.withdrawal['pair']
    baseline = [r for r in reference['events'] if r[0]=='BIRTH']
    actual = [r for r in json.loads(enc(pool.events)) if r[0]=='BIRTH']
    assert all(r in actual for r in baseline if r[1] < advances[0]['tick'])
    assert pool.withdrawal_hits and pool.withdrawal_hits[0]['tick'] == advances[0]['tick']
    assert not any([e['uid'],e['child']]==pair for e in pool.relation_branch_events)
    pending = pool.nodes.get(pair[1])
    summary = dict(steps=pool._next_tick-start, peak=peak, pair=pair, first_difference=first,
        first_withdrawal=pool.withdrawal_hits[0], hits=len(pool.withdrawal_hits),
        baseline_births=[r[:5] for r in baseline], births=[r[:5] for r in actual],
        grants=[e for e in pool.delivery_events if e['kind']=='grant' and e['uid']>=pair[0]],
        retained_native_writes=sum(r['uid']==pair[0] and r['child']==pair[1] and r['op']==2 and r['arg']==0 for r in pool.trace),
        pending_coverage=sum(x is not None for x in pending.mem) if pending else None,
        advances=sum(e['kind']=='advance' and list(e['pair'])==pair for e in pool.delivery_events),
        grants_from_target=[e for e in pool.delivery_events if e['kind']=='grant' and e['producer']==pair[0]],
        grants_after_target=[e for e in pool.delivery_events if e['kind']=='grant' and e['producer']==pair[1]],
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
