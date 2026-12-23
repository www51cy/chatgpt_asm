#!/usr/bin/env python3
"""Finite mathematical base-combination construction (not a U1-R machine).

Uses the already documented BR-W strong-cell algebra as the minimal unit:
H=Z3, two input symbols {0,1}, strong updates are permutations (36 cells).
Constructs a finite two-unit composition for a task not in the BR-W catalogue:
length-4 word exactly 1001 (delayed trigger), with a simultaneous old port
(count of 1-events mod 3, T1@L4) preserved by one component.

The script computes:
  * exhaustive minimal slice-state count C_min for the new task;
  * feasibility of all 36 single units and all 36^2 two-unit compositions;
  * a canonical pair that also preserves the old port;
  * decoder/state tables and support-family counts.

This is a mathematical finite construction only: no U1-R source change,
no machine execution, no natural run.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import csv
import itertools
import json
import pathlib
import sys

H = (0, 1, 2)
PERMS = tuple(itertools.permutations(H))
CELLS = tuple((f0, f1) for f0 in PERMS for f1 in PERMS)
WORDS = tuple("".join(x) for x in itertools.product("01", repeat=4))
NEW = {w: int(w == "1001") for w in WORDS}
OLD = {w: sum(1 for c in w if c == "1") % 3 for w in WORDS}


def apply_rule(rule, word):
    h = 0
    for ch in word:
        h = rule[int(ch)][h]
    return h


def consistent(table):
    """Whether answer is a function of the recorded state key."""
    out = {}
    for key, ans in table:
        if key in out and out[key] != ans:
            return False
        out[key] = ans
    return True


def feasible_single(rule, answers):
    return consistent([(apply_rule(rule, w), answers[w]) for w in WORDS])


def feasible_pair(c1, c2, answers):
    return consistent([((apply_rule(c1, w), apply_rule(c2, w)), answers[w])
                       for w in WORDS])


def decoder_single(rule, answers):
    d = {}
    for w in WORDS:
        d[apply_rule(rule, w)] = answers[w]
    return d


def decoder_pair(c1, c2, answers):
    d = {}
    for w in WORDS:
        d[(apply_rule(c1, w), apply_rule(c2, w))] = answers[w]
    return d


def minimal_slice_states(answers, max_states=4):
    """Exhaust all deterministic state machines up to max_states on length-4 slice."""
    for n in range(1, max_states + 1):
        for t0 in itertools.product(range(n), repeat=n):
            for t1 in itertools.product(range(n), repeat=n):
                table = []
                for w in WORDS:
                    s = 0
                    for ch in w:
                        s = (t0 if ch == "0" else t1)[s]
                    table.append((s, answers[w]))
                if consistent(table):
                    return {
                        "states": n,
                        "transitions": {"0": list(t0), "1": list(t1)},
                        "state_output_decoder": dict(table),
                    }
    return None


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    # Minimal slice machine for the new task.
    min_new = minimal_slice_states(NEW, 4)
    if min_new is None or min_new["states"] != 4:
        raise AssertionError(("unexpected C_min", min_new))

    # Single strong cells.
    old_single = [c for c in CELLS if feasible_single(c, OLD)]
    new_single = [c for c in CELLS if feasible_single(c, NEW)]
    assert len(CELLS) == 36
    assert len(new_single) == 0
    assert len(old_single) > 0

    # All two-unit shared-input pairs.
    new_pairs = []
    old_capable_pairs = []
    for c1 in CELLS:
        for c2 in CELLS:
            if feasible_pair(c1, c2, NEW):
                new_pairs.append((c1, c2))
                if c1 in old_single or c2 in old_single:
                    old_capable_pairs.append((c1, c2))
    assert len(new_pairs) == 96
    # Canonical witness: lexicographically first pair where component 1 is old-capable.
    old_capable_c1 = sorted(old_single)
    canonical = None
    canon_decoder = None
    for c1 in old_capable_c1:
        for c2 in sorted(CELLS):
            if feasible_pair(c1, c2, NEW) and feasible_single(c1, OLD):
                canonical = (c1, c2)
                canon_decoder = decoder_pair(c1, c2, NEW)
                break
        if canonical is not None:
            break
    assert canonical is not None
    c1, c2 = canonical
    assert feasible_single(c1, OLD)
    assert not feasible_single(c1, NEW) and not feasible_single(c2, NEW)
    old_decoder_c1 = decoder_single(c1, OLD)

    # Detailed witness table and reachable joint states.
    rows = []
    for w in WORDS:
        h1, h2 = apply_rule(c1, w), apply_rule(c2, w)
        rows.append({
            "word": w, "h1": h1, "h2": h2,
            "joint_state": f"{h1},{h2}",
            "old_port_mod3": OLD[w],
            "new_trigger_1001": NEW[w],
            "old_decoder_c1": old_decoder_c1[h1],
            "new_decoder_pair": canon_decoder[(h1, h2)],
        })
    reachable = sorted({(r["h1"], r["h2"]) for r in rows})
    assert all(r["old_decoder_c1"] == r["old_port_mod3"] for r in rows)
    assert all(r["new_decoder_pair"] == r["new_trigger_1001"] for r in rows)
    # Function output depends only on joint state (no relation/support identity kept).
    by_joint = {}
    for r in rows:
        key = (r["h1"], r["h2"])
        by_joint.setdefault(key, set()).add(r["new_trigger_1001"])
    assert all(len(v) == 1 for v in by_joint.values())
    # Distinct reachable joint states vs product capacity.
    result = {
        "schema": "brw-minimal-composition-construction-v1",
        "scope": "mathematical finite construction; not U1-R machine, not natural run",
        "minimal_unit": {
            "state_set": "Z3", "input_alphabet": "01",
            "strong_cell_definition": "pairs of permutations S3 x S3",
            "strong_cell_count": len(CELLS),
        },
        "new_task": {
            "name": "T8_delayed_trigger_1001_L4",
            "words": list(WORDS),
            "answer": NEW,
            "minimal_slice_machine": min_new,
            "C_min": min_new["states"],
        },
        "old_capability": {
            "name": "T1_count_ones_mod3_L4",
            "answer": OLD,
            "single_strong_cell_feasible_count": len(old_single),
            "old_capable_single_cells": [list(map(list, c)) for c in old_single],
        },
        "single_unit_feasibility": {
            "new_task_feasible_cells": len(new_single),
            "capacity_bound": "3 states < C_min=4 => no single 3-state unit; exhaustive 0/36 strong cells",
        },
        "pair_feasibility": {
            "total_pairs": len(CELLS) ** 2,
            "feasible_for_new_task": len(new_pairs),
            "pairs_with_old_capable_component": len(old_capable_pairs),
            "feasible_rule_pairs": [[list(map(list, c1)), list(map(list, c2))]
                                     for c1, c2 in new_pairs],
            "old_capable_rule_pairs": [[list(map(list, c1)), list(map(list, c2))]
                                        for c1, c2 in old_capable_pairs],
            "canonical_pair": {
                "c1": list(map(list, c1)),
                "c2": list(map(list, c2)),
                "c1_old_capable": True,
            },
            "reachable_joint_states": [list(x) for x in reachable],
            "product_state_space": 9,
            "reachable_state_count": len(reachable),
            "new_decoder_pair": {f"{a},{b}": v for (a, b), v in sorted(canon_decoder.items())},
            "old_decoder_c1": {str(k): v for k, v in sorted(old_decoder_c1.items())},
        },
        "witness_table": rows,
        "checks": {
            "old_port_preserved_by_c1_projection": True,
            "new_task_realized_by_joint_decoder": True,
            "output_function_of_joint_state_only": True,
            "relation_or_support_identity_stored": False,
            "finite_horizon_only": "L=4 slice; not full-language/streaming/future-closure claim",
        },
        "support_family": {
            "feasible_rule_pair_support_size": len(new_pairs),
            "old_capable_pair_support_size": len(old_capable_pairs),
            "interpretation": "multiple rule-pair realizations; no unique golden pair; analytic support family not machine state",
        },
        "boundary": (
            "Uses existing BR-W strong-cell algebra as minimal units and exhaustive finite "
            "computation over length-4 words. This is a mathematical construction/proof of "
            "a two-unit task composition and old-port projection, not a U1-R machine "
            "candidate, not a new natural run, not a claim of open evolution, recursion, "
            "resource efficiency, or real-time/future closure."
        ),
    }
    (out / "construction_result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    with (out / "witness_table.csv").open("w", newline="") as f:
        cols = ["word", "h1", "h2", "joint_state", "old_port_mod3",
                "new_trigger_1001", "old_decoder_c1", "new_decoder_pair"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({k: result[k] for k in ("minimal_unit", "new_task", "old_capability",
                                             "single_unit_feasibility", "pair_feasibility",
                                             "support_family", "checks")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_minimal_composition.py OUTDIR")
    main(sys.argv[1])
