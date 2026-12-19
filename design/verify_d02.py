"""D02 zero-pool-step source and sealed-state design checks; no restoration or simulation."""
import ast
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
F = ROOT / 'artifacts/U1_FUTURE_STATE_CLOSURE'
U = ROOT / 'bases/U1/G14J/source'
P = F / 'coexisting_branch_condition/run200'
Q = F / 'content_route_coexistence'
sys.path[:0] = [str(ROOT / 'engineering/interfaces'), str(U)]
from checkpoint import verify_checkpoint, _decode
from asm_core._bootstrap import state as historical
from asm_core import state as widened
from asm_core._bootstrap.input_domain import sigma, verify as verify_classes
from asm_core.input_domain import char_params


def H(b):
    return hashlib.sha256(b).hexdigest()


def logical(p):
    return p.read_bytes() if p.exists() else gzip.decompress(Path(str(p) + '.gz').read_bytes())


def manifest(root, only=None):
    rows = [line.split(None, 1) for line in (root / 'SHA256SUMS').read_text().splitlines()]
    selected = [(h, n) for h, n in rows if only is None or n in only]
    if only is not None:
        assert {n for _, n in selected} == set(only)
    for h, n in selected:
        assert H(logical(root / n)) == h, n
    return len(selected)


def cp(root, name):
    raw = logical(root / name)
    c = json.loads(raw)
    p = verify_checkpoint(c)
    s = _decode(p['pool_state'])
    r = _decode(p['profile_record'])
    nodes = p['nodes']
    return p, s, dict(tick=p['next_tick'], payload_sha256=c['sha256'],
        logical_sha256=H(raw), classes_excluding_object=len(p['pool_mro'])-1,
        state_fields=len(s), step_fn=p['step_fn_id'], capacity=r['capacity'],
        ttl=r['ttl'], input_law=r['input_law'], pair_only=r['pair_only'],
        node_records=len(nodes), list_rows=sum(len(v) for v in s.values() if type(v) is list),
        selected_sizes={k:len(s[k]) for k in ('events','trace','copy_checks','delivery_events','relation_builders','parent_map')})


def method_attrs(rel, method):
    tree = ast.parse((ROOT / rel).read_text())
    fn, = [x for x in ast.walk(tree) if isinstance(x, ast.FunctionDef) and x.name == method]
    return sorted({x.attr for x in ast.walk(fn) if isinstance(x, ast.Attribute)
                   and isinstance(x.value, ast.Name) and x.value.id == 'self'})


def main():
    m = manifest(P)
    n_manifest = manifest(Q / 'run230', {'checkpoint49152.json'})
    identities = json.loads((Q / 'source_identities229.json').read_text())
    for r in identities:
        b = (ROOT / r['path']).read_bytes()
        assert H(b) == r['sha256'] and len(b) == r['size']
        assert hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest() == r['sha']
    a, s, start = cp(P, 'start.json')
    b, e, end = cp(P, 'end.json')
    d, q, partial = cp(Q / 'run230', 'checkpoint49152.json')
    assert [a['next_tick'], b['next_tick'], d['next_tick']] == [0, 68488, 49152]
    assert json.loads(logical(P / 'events.json')) == json.loads(json.dumps({k:v for k,v in e.items() if isinstance(v,list)}))
    assert a['pool_mro'] == b['pool_mro'] and d['pool_mro'][1:] == b['pool_mro']
    assert start['input_law'] == end['input_law'] == partial['input_law'] == 'widened'
    assert (start['pair_only'], end['pair_only'], partial['pair_only']) == (False, True, True)
    tape = s['_input_tape']
    assert len(tape) == 68488 and H(tape.encode()) == a['input_tape_sha256']
    # Archived input_domain.py explicitly identifies this historical collision.
    # A pure local formula evaluation on the archived seed is NOT a pool tick.
    chars = ('甲', '例')
    assert sigma(chars[0]) == sigma(chars[1]) and char_params(chars[0]) != char_params(chars[1])
    initial = s['initial_state']
    def outputs(mod):
        result = [mod.flat(mod.candidate_step(mod.unpack(initial), ch)) for ch in chars]
        assert result == [mod.flat(mod.reference_step(mod.unpack(initial), ch)) for ch in chars]
        return [i for i,(x,y) in enumerate(zip(*result)) if x != y]
    history_diff = outputs(historical)
    widened_diff = outputs(widened)
    assert history_diff == [] and widened_diff
    # These are actual named method dependencies, not a complete closure proof.
    seal = method_attrs('engineering/candidates/u1_inherited_seal_continuity.py', '_birth_source')
    feedback = method_attrs('engineering/candidates/u1_product_feedback_consumer.py', '_read_value')
    assert {'events','trace'} <= set(seal) and {'trace','feedback_products'} <= set(feedback)
    classes = verify_classes()
    # Full scalar encoding and three seven-trit windows, no Pool execution.
    seen=set(); maximum=0; base=3**7
    for codepoint in range(0x110000):
        if 0xD800 <= codepoint <= 0xDFFF: continue
        n,bits=char_params(chr(codepoint))
        assert n not in seen and n+2 < base**3
        seen.add(n); maximum=max(maximum,n)
        blocks=tuple(n//(base**k)%base for k in range(3))
        assert sum(x*base**k for k,x in enumerate(blocks))==n
    assert len(seen)==1112064
    # At zero algebraic prestate q=w=0, each section's seven neighbourhood
    # outputs are exactly its input digits; cross-section mixing leaves them unchanged.
    # This proves a common separating prestate, not its natural reachability.
    zero=widened.unpack((0,)*48)
    witness=['\x00','A','甲','例','😀',chr(0x10ffff)]
    for ch in witness:
        out=widened.flat(widened.candidate_step(zero,ch))
        assert out==widened.flat(widened.reference_step(zero,ch))
        n=sum(out[14*k+7+i]*3**(7*k+i) for k in range(3) for i in range(7))
        assert n==char_params(ch)[0]
    unicode_check=dict(scalars=len(seen),unique_utf8_integers=len(seen),max_integer=maximum,ternary_digits=21,zero_state_witnesses=len(witness),scope='encoding enumeration plus zero-prestate algebraic separating proof; no natural reachability claim')
    result = dict(scope='sealed archives and pure local algebra only; no pool steps or restore',
        source_identities=len(identities), logical_manifest_entries=m+n_manifest,
        checkpoints=[start,end,partial],
        historical_input_classes=classes, widened_unicode=unicode_check, archived_tape=dict(length=len(tape), distinct_scalars=len(set(tape)), distinct_historical_classes=len({sigma(x) for x in tape})),
        input_witness=dict(chars=chars, sigma=list(sigma(chars[0])), widened_parameters=[char_params(x) for x in chars], historical_diff=history_diff,widened_diff=widened_diff),
        runtime_read_witnesses={'InheritedSealContinuityPool._birth_source':seal,'ProductFeedbackConsumerPool._read_value':feedback},
        pool_steps=0)
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))


if __name__ == '__main__':
    main()
