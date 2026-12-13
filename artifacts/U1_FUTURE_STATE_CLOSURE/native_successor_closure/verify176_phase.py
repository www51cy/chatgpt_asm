"""One fixed §176 source-phase component trial. No whole-machine steps."""
import ast
import csv
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from collections import Counter

from engineering.candidates.u1_source_phase_transport import phase_destination, refine_scope

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
PARENT = ROOT / "engineering/candidates/u1_witnessed_production_roles.py"
RESOLVER = ROOT / "engineering/candidates/u1_effective_source_inheritance.py"
PIN = {RESOLVER: "127b49edac43b8539f6976b04fb119ad34b1381c",
       PARENT: "4c197fa3f267f05d5a96883384d11fab31bc7e0a",
       TASK / "projection174.csv": "2bd2291edee3d5d21ad064dd880256455ec8f3fc",
       TASK / "fixture175.json": "90df367df3ff973f59de3a82267b239be6ea7426"}
N, BASE, STRIDE = 92, 48, 31


def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def main():
    for path, digest in PIN.items():
        assert blob(path) == digest, path
    fn, = [n for n in ast.parse(PARENT.read_text()).body
           if isinstance(n, ast.FunctionDef) and n.name == "production_destination"]
    ns = {"N": N}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(PARENT), "exec"), ns)
    route = ns["production_destination"]
    resolver, = [n for n in ast.parse(RESOLVER.read_text()).body
                 if isinstance(n, ast.FunctionDef) and n.name == "effective_source_address"]
    exec(compile(ast.Module(body=[resolver], type_ignores=[]), str(RESOLVER), "exec"), ns)
    resolve = ns["effective_source_address"]
    fixture = json.loads((TASK / "fixture175.json").read_text())
    with (TASK / "projection174.csv").open() as f:
        rows = [{k: int(v) for k, v in r.items()} for r in csv.DictReader(f)]
    assert [[r["source_ptr"], r["value"], r["actual_address"]] for r in rows] == fixture["supplies"]
    supply = {r["actual_address"]: r["value"] for r in rows}
    cells = [[a, supply[a]] for a in fixture["contract_addresses"]]
    reserved = set(fixture["contract_addresses"])
    strict_ticks = {r[0] for r in fixture["rows"] if r[11] == 0 and r[3] == r[8] == r[12] and r[9] == r[10] == 0}
    assert len(strict_ticks) == 15
    factual, candidate = [None] * N, [None] * N
    cf = cc = rows[0]["cursor"]
    details = []
    phase_hits = [0, 0]
    eligible = [0, 0]
    pair = (13, 14)
    parent = SimpleNamespace(uid=13, ptr=0)
    # READ identity fields from the actual §174 CSV; not the complete native trace.
    pool = SimpleNamespace(production_contracts={pair: {"cells": cells}},
                           delivery_cursor={}, delivery_stride={13: STRIDE},
                           nodes={14: SimpleNamespace(mem=candidate)}, trace=[])
    for r in rows:
        v, src = r["value"], r["source_ptr"]
        af = route(factual, cf, STRIDE, v, cells)
        ac0 = route(candidate, cc, STRIDE, v, cells)
        assert af == r["actual_address"] and cf == r["cursor"]
        before = candidate.copy()
        receipt = dict(tick=r["source_tick"], pc=r["source_pc"], ptr=src,
                       op=r["source_op"], value=v)
        pool.trace.append(dict(uid=13, **receipt))
        assert resolve(dict(writer=13, source=receipt), pool.trace) == src
        pool.delivery_cursor[pair] = ac0
        assert refine_scope(pool, pair, parent, receipt, resolve) == pair
        ac = pool.delivery_cursor[pair]
        assert ac == phase_destination(candidate, ac0, STRIDE, src, cells)
        assert candidate == before
        assert factual[af] is None and candidate[ac] is None
        if ac0 in reserved or ac0 < BASE or src < BASE:
            assert ac == ac0
        if ac != ac0:
            assert ac0 not in reserved and ac not in reserved and ac >= BASE
            assert ac % 4 == src % 4
        for i, a in enumerate((af, ac)):
            if src >= BASE and a >= BASE and a not in reserved:
                eligible[i] += 1
                phase_hits[i] += a % 4 == src % 4
        factual[af], candidate[ac] = v, v
        details.append(dict(write_tick=r["write_tick"], source=src, value=v,
                            factual=af, candidate_base=ac0, candidate=ac,
                            strict_version=r["write_tick"] in strict_ticks))
        cf, cc = (af + STRIDE) % N, (ac + STRIDE) % N
    assert all(factual[a] == candidate[a] == v for a, v in cells)
    assert [i for i, x in enumerate(factual) if x is None] == [19, 50]
    assert sum(x is not None for x in candidate) == 90
    # Hold value, cursor and memory constant: change only the actual source address.
    # This is an artificial unit fixture, not a lawful machine counterfactual.
    mem = [None] * N
    p = (1, 2)
    node = SimpleNamespace(uid=1, ptr=52)
    pool = SimpleNamespace(production_contracts={p: {"cells": cells}},
                           delivery_cursor={p: 52}, delivery_stride={1: STRIDE},
                           nodes={2: SimpleNamespace(mem=mem)}, trace=[])
    selected = []
    for src in (48, 49, 50, 51):
        pool.delivery_cursor[p] = 52
        receipt = {"ptr": src, "op": 1, "value": 1, "tick": 0, "pc": 0}
        pool.trace = [dict(uid=1, **receipt)]
        assert refine_scope(pool, p, node, receipt, resolve) == p
        selected.append(pool.delivery_cursor[p])
    assert len(set(selected)) == 4 and [a % 4 for a in selected] == [0, 1, 2, 3]
    assert mem == [None] * N
    pool.delivery_cursor[p] = 52
    assert refine_scope(pool, p, node, dict(receipt, tick=1), resolve) == p
    assert pool.delivery_cursor[p] == 52
    for a in (64, 0):
        assert phase_destination(mem, a, STRIDE, 51, cells) == a
    assert phase_destination(mem, 52, STRIDE, None, cells) == 52
    mem[52] = 1
    assert phase_destination(mem, 52, STRIDE, 51, cells) == 52
    def ops(m):
        return [None if None in m[a:a+2] else 3*m[a]+m[a+1] for a in range(BASE, N, 4)]
    result = dict(input_head="08d04f75f554a96b6a41775537985d57b9ca44be",
                  pins={str(p.relative_to(ROOT)): h for p, h in PIN.items()},
                  machine_ticks=0, fixed_supply_transactions=len(details),
                  reserved_matches=[sum(m[a] == v for a,v in cells) for m in (factual,candidate)],
                  filled=[sum(x is not None for x in m) for m in (factual,candidate)],
                  program_filled=[sum(x is not None for x in m[BASE:]) for m in (factual,candidate)],
                  missing=[[i for i,v in enumerate(m) if v is None] for m in (factual,candidate)],
                  actual_refinements=sum(r["candidate_base"] != r["candidate"] for r in details),
                  changed_final_cells=sum(x != y for x,y in zip(factual,candidate)),
                  eligible_program_transfers=eligible, phase_matches=phase_hits,
                  strict_version_program_transfers=[sum(r["strict_version"] and r[k]>=BASE for r in details) for k in ("factual","candidate")],
                  held_state_source_test=selected, opcode_projection=[ops(factual),ops(candidate)],
                  matrix_factual=factual, matrix_candidate=candidate,
                  boundary="Actual pinned source resolver and destination functions on fixed historical supplies (CSV READ identity projection), plus synthetic adapter tests. No full MRO execution, dynamic counterfactual or validated whole-machine state.")
    (TASK / "evidence176_phase.json").write_text(json.dumps(result, indent=2)+"\n")
    with (TASK / "transfers176_phase.csv").open("w", newline="") as f:
        w=csv.DictWriter(f, fieldnames=details[0].keys()); w.writeheader(); w.writerows(details)
    print(json.dumps({k:v for k,v in result.items() if not k.startswith("matrix_")},indent=2))


if __name__ == "__main__":
    main()
