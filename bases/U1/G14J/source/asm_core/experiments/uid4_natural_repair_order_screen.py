"""Screen two joint-seal witnesses for fan-out followed by faithful program completion."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid3_joint_seal_formula_check import WITNESSES
from asm_core.experiments.uid3_joint_window_seal_screen import PULSES
from asm_core.experiments.uid4_joint_seal_product_followthrough import EXPECTED, ProductProbe
from asm_core.tests.reproduce_d12 import build_tape, coverage

END = 66000
CHARACTERS = ("甲", "β")
EXTRA = dict(extended_through=None, extended_program_sources=None,
             extended_retained_groups=None, extended_seal=None, extended_coverage=None)


def audit(pool, at):
    allocation = next((e for e in pool.events if e[0] == "ALLOC" and e[2] == 4), None)
    child = allocation[3] if allocation else None
    birth = next((e for e in pool.events if e[0] == "BIRTH" and e[2:4] == (4, child)), None)
    cutoff = birth[1] if birth else at + 1
    verified = {(c["tick"], c["ptr"]) for c in pool.copy_checks
                if c["writer"] == 4 and c["recipient"] == child and c["actual_read"]}
    active, source_at, groups = set(), {}, defaultdict(set)
    first_fanout = first_full = first_ordered_joint = None
    ever = defaultdict(set)
    full_after_fanout = False
    grouped = set()
    for w in pool.writes:
        t, a = w["tick"], w["address"]
        if w["uid"] != child or t >= cutoff:
            continue
        if a >= 48:
            if (t, a) in verified:
                active.add(a)
            else:
                active.discard(a)
            if len(active) == 44:
                if first_full is None:
                    first_full = t
                if first_fanout is not None and first_fanout < t:
                    full_after_fanout = True
        else:
            old = source_at.pop(a, None)
            source = w["source_tick"] if w["source_op"] in (1, 6) else None
            if old is not None and old != source:
                groups[old].discard(a)
                if len(groups[old]) < 2:
                    grouped.discard(old)
            if source is not None:
                groups[source].add(a)
                ever[source].add(a)
                source_at[a] = source
                if len(groups[source]) >= 2:
                    grouped.add(source)
                    if first_fanout is None:
                        first_fanout = t
        if len(active) == 44 and grouped and full_after_fanout and first_ordered_joint is None:
            first_ordered_joint = t
    score = coverage(pool, child, 4, birth[1], birth[-1]) if birth else None
    if birth:
        assert len(active) == score
    return dict(first_allocation=allocation[1] if allocation else None,
                first_simultaneous_fanout=first_fanout,
                multi_address_read_groups_ever=sum(len(a) >= 2 for a in ever.values()),
                first_44=first_full, first_joint_after_fanout_then_44=first_ordered_joint,
                observed_program_sources=len(active), retained_content_groups=len(grouped),
                seal=birth[1] if birth else None, coverage=score,
                joint_seal=bool(score == 44 and grouped),
                downstream_faithful_births=sum(e[0] == "BIRTH" and child is not None and e[2] == child
                    and coverage(pool, e[3], child, e[1], e[-1]) == 44 for e in pool.events))


def witness(case):
    cut, char = case
    tape = list(build_tape())
    for t in PULSES:
        tape[t] = "β"
    tape[52005], tape[52065], tape[cut] = "兛", "媟", char
    tape = "".join(tape)
    prefix = ProductProbe(tape)
    for t in range(cut + 1):
        prefix.step(t)
    assert any(e[0] == "BIRTH" and e[1:4] == (cut, 3, 4) for e in prefix.events)
    original = deepcopy(prefix)
    for t in range(cut + 1, END + 1):
        original.step(t)
    baseline = audit(original, END)
    assert (baseline["seal"], baseline["coverage"], baseline["retained_content_groups"]) == (
        EXPECTED[cut], 44, 0)
    a = baseline["first_allocation"]
    checkpoints = (cut + 1, a + 1, a + 6)
    rows = [dict(run_id=f"{cut}_natural", ancestor_seal=cut, tape_sha=original.input_tape_sha256,
                 pulse=None, replacement=None, observed_through=END, **baseline, **EXTRA)]
    for tick in checkpoints:
        for c in CHARACTERS:
            assert tape[tick] != c
            pool = deepcopy(prefix)
            pool._input_tape = tape[:tick] + c + tape[tick + 1:]
            pool.__dict__.pop("input_tape_sha256", None)
            for t in range(cut + 1, END + 1):
                pool.step(t)
            summary = audit(pool, END)
            extension = EXTRA.copy()
            if summary["first_simultaneous_fanout"] is not None and summary["seal"] is None:
                for t in range(END + 1, cut + 40001):
                    pool.step(t)
                    if 4 not in pool.nodes:
                        break
                later = audit(pool, t)
                extension.update(extended_through=t,
                                 extended_program_sources=later["observed_program_sources"],
                                 extended_retained_groups=later["retained_content_groups"],
                                 extended_seal=later["seal"], extended_coverage=later["coverage"])
            rows.append(dict(run_id=f"{cut}_pulse{tick}_u{ord(c):04x}", ancestor_seal=cut,
                             tape_sha=pool.input_tape_sha256, pulse=tick, replacement=c,
                             observed_through=END, **summary, **extension))
    return rows


def main():
    with ProcessPoolExecutor(max_workers=2) as workers:
        groups = list(workers.map(witness, WITNESSES))
    runs = [r for g in groups for r in g]
    assert len({r["tape_sha"] for r in runs}) == len(runs)
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={}),
                 prefix="uid4_natural_repair_order_screen_")


if __name__ == "__main__":
    main()
