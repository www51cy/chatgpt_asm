"""Compare archived birth programs on observed fetch support, NOT full-state closure.
Run with PYTHONPATH=mathematics:engineering/interfaces from repository root.
Cross-UID birth comparison is an address-aligned projection, not a UID-aligned
state transition. No unknown content cells are supplied or zero-filled.
"""
import argparse
import json
from pathlib import Path
from matrix_ops import gf3_matvec, gf3_rank
from state_matrix import write_table, event_rows, EVENT_FIELDS


def project(programs, executed_pcs):
    if len(programs) < 2 or any(len(p) != 44 for p in programs):
        raise ValueError("at least two complete 44-trit programs required")
    pcs = tuple(sorted(set(executed_pcs)))
    if any(type(p) is not int or not 0 <= p < 11 for p in pcs):
        raise ValueError("invalid observed PC")
    select = tuple(i for i in range(44) if i // 4 in pcs)
    complement = tuple(i for i in range(44) if i // 4 not in pcs)
    # A shared GF(3) matrix operator applies [ -I | I ], rather than
    # duplicating a hand-coded trit subtraction.
    dmat = [[2 * (j == i) + (j == i + 44) for j in range(88)] for i in range(44)]
    delta = [gf3_matvec(dmat, list(a) + list(b)) for a,b in zip(programs,programs[1:])]
    observed = [[d[i] for i in select] for d in delta]
    outside = [[d[i] for i in complement] for d in delta]
    return dict(observed_pcs=list(pcs), observed_addresses=[48+i for i in select],
                unobserved_addresses=[48+i for i in complement],
                differences=[[48+i for i,v in enumerate(d) if v] for d in delta],
                delta=[list(d) for d in delta], rank_all=gf3_rank(delta),
                rank_observed=gf3_rank(observed), rank_outside=gf3_rank(outside))


def analyze(summary, facts):
    if [(b[1],b[2],b[3]) for b in summary['births']] != [(64702,5,6),(68244,6,7)]:
        raise ValueError('unexpected archived births')
    prefix = next(n for n in summary['prefix_nodes'] if n[0] == 5)
    return project([prefix[3][48:]]+[b[5] for b in summary['births']], facts['executed_pcs_uid6'])


def export(summary, facts, out):
    result = analyze(summary, facts)
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    rows = [dict(comparison=k+1,address=i+48,observed_uid6=int(i+48 in result['observed_addresses']),delta_mod3=v)
            for k,d in enumerate(result['delta']) for i,v in enumerate(d)]
    write_table(out/'program_delta.csv',rows,('comparison','address','observed_uid6','delta_mod3'))
    write_table(out/'birth_extract.csv',event_rows(summary['births'],run_id='M52B-birth-extract'),EVENT_FIELDS)
    (out/'projection.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('summary',type=Path);p.add_argument('facts',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args(); print(json.dumps(export(json.loads(a.summary.read_text()),json.loads(a.facts.read_text()),a.out)))
