"""Read-only completion-role assessment of a sealed U1 run130 opening.
Node rows are post-tick, not an instruction-stage certificate.
"""
import csv
import gzip
import hashlib
import json
from pathlib import Path
from asm_core._bootstrap.isa import decode_instruction

P = Path(__file__).resolve().parent
OLD = P.parent / 'inherited_seal_continuity/run130/opening'


def main():
    for line in (OLD / 'SHA256SUMS').read_text().splitlines():
        h, name = line.split(maxsplit=1)
        assert hashlib.sha256((OLD / name).read_bytes()).hexdigest() == h, name
    states = {t: {n[0]: n for n in nodes} for t, nodes in map(json.loads, gzip.open(OLD / 'states.jsonl.gz', 'rt'))}
    events = json.load(gzip.open(OLD / 'events.json.gz', 'rt'))
    assert list(states) == list(range(26246))
    trace = events['trace']
    grants = [e for e in events['inherited_seal_events'] if e['kind'] == 'grant']
    full = {e['uid']: e['tick'] for e in events['full_snapshots']}
    births = {e[3]: e for e in events['events'] if e[0] == 'BIRTH'}
    rows = []
    for e in events['events']:
        if e[0] != 'ALLOC':
            continue
        _, start, u, c = e
        end = births[c][1] if c in births else max(states)
        actual = [x for x in trace if x['uid'] == u and x['child'] == c and x['op'] == 4 and start < x['tick'] <= end]
        grant = [g for g in grants if g['key'][:2] == [u, c]]
        release = [g for g in events['inherited_seal_events'] if g['kind'] == 'release' and g['key'][:2] == [u, c]]
        complete = full.get(c)
        observed = [states[t][u] for t in range(complete, end+1) if u in states[t]] if complete is not None else []
        seal_rows = sum(any(decode_instruction(n[3], k)[0] == 4 for k in range(11)) for n in observed)
        for g in grant:
            t, pc = g['tick'], g['key'][2]
            assert any(x['tick'] == t and x['pc'] == pc for x in actual)
            assert any(x['tick'] == t and x['uid'] == u and x['pc'] == pc for x in events['soft_events'])
            assert complete is None or t < complete
        if c in births:
            assert complete is not None and actual[-1]['tick'] == end
        rows.append(dict(parent=u, child=c, allocation=start, first_full=complete, birth=births[c][1] if c in births else None,
                         seals_before_full=sum(complete is None or x['tick'] < complete for x in actual),
                         first_grant=grant[0]['tick'] if grant else None,
                         release=release[0]['tick'] if release else None,
                         full_to_birth=end-complete if complete is not None and c in births else None,
                         full_window_post_rows=len(observed), full_window_with_seal=seal_rows))
    assert len(rows) == 5
    assert [(x['child'], x['first_grant'], x['release']) for x in rows if x['first_grant'] is not None] == [(3,3131,20006),(4,20013,20554),(5,21542,None)]
    with (P/'completion142.csv').open('w', newline='') as stream:
        w=csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print(json.dumps(dict(source='sealed run130 opening', ticks=len(states), transactions=rows, machine_steps=0), sort_keys=True))


if __name__ == '__main__':
    main()
