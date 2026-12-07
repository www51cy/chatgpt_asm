"""Audit the 33/44 fan-out birth and two later faithful births on the Han suffix."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from asm_core.csv_export import write_bundle
from asm_core.experiments.rc14_natural_replication_screen import replay
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_heldout_suffix_screen import CUT, PANELS

CASES = ((7, 76450, 33), (8, 84046, 44), (9, 87867, 44))


def audit(tape, case):
    uid, seal, expected = case
    name = f"han_uid{uid}"
    run, births, cells = replay(0, 15146, tape_override=tape, run_id=name,
                                program_history_child=uid)
    birth = next(b for b in births if b["uid"] == uid)
    assert (birth["tick"], birth["coverage"]) == (seal, expected)
    history = defaultdict(list)
    current = set()
    first_44 = None
    for w in run["program_history"]:
        a = w["address"]
        history[a].append(w)
        if a >= 48:
            if w["verified"]:
                current.add(a)
            else:
                current.discard(a)
            if len(current) == 44 and first_44 is None:
                first_44 = w["tick"]
    assert len(history) == 92 and len(current) == expected
    final_sources = Counter(w["source_tick"] for w in cells if w["uid"] == uid
                            and w["address"] < 48 and w["source_op"] in (1, 6))
    shared = {t for t, n in final_sources.items() if n >= 2}
    _, parent_birth_program = run["construction_parent_birth"]
    rows = []
    for address in range(48, 92):
        events = history[address]
        final = events[-1]
        origin = final["source"]
        first_verified = next((w["tick"] for w in events if w["verified"]), None)
        rows.append(dict(run_id=name, tick=seal, uid=uid, parent=birth["parent"], address=address,
                         first_verified=first_verified, final_verified=final["verified"],
                         write_tick=final["tick"], write_pc=final["pc"],
                         source_tick=origin[0], source_op=origin[1], source_address=origin[2],
                         source_pc=origin[3], shares_source_with_fanout=origin[0] in shared,
                         same_value_as_parent_birth=final["value"] == parent_birth_program[address - 48]))
    missing = [r for r in rows if not r["final_verified"]]
    products = [dict(c, run_id=name) for c in cells if c["uid"] == uid and c["address"] < 48
                and c["source_tick"] in shared]
    summary = dict(run_id=name, tape_sha=run["tape_sha"], parent=birth["parent"], seal=seal,
                   coverage=expected, first_44=first_44,
                   never_verified=sum(r["first_verified"] is None for r in missing),
                   verified_then_lost=sum(r["first_verified"] is not None for r in missing),
                   missing_sharing_fanout_read=sum(r["shares_source_with_fanout"] for r in missing),
                   retained_fanout_groups=len(shared), retained_fanout_cells=len(products),
                   program_values_different_from_parent_birth=sum(
                       not r["same_value_as_parent_birth"] for r in rows))
    return summary, rows, products


def main():
    original = (ROOT / "uid4_guarded_input_tape_rank1.txt").read_text(encoding="utf-8")
    cycle = dict(PANELS)["han_phrases"]
    length = len(original) - CUT
    tape = original[:CUT] + (cycle * ((length + len(cycle) - 1) // len(cycle)))[:length]
    with ProcessPoolExecutor(max_workers=3) as workers:
        results = list(workers.map(audit, [tape] * len(CASES), CASES))
    runs = [r for r, _, _ in results]
    assert len({r["tape_sha"] for r in runs}) == 1
    programs = [row for _, rows, _ in results for row in rows]
    products = [row for _, _, rows in results for row in rows]
    write_bundle(ROOT, dict(runs=runs, tables={
        "program": dict(columns=list(programs[0]), rows=programs),
        "products": dict(columns=list(products[0]), rows=products)}),
                 prefix="uid5_han_suffix_recovery_audit_")


if __name__ == "__main__":
    main()
