"""Follow complete lifetimes after the first inherited control expression."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import DriftProbe, summarize_edge
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl15_full_state_panel_audit import snapshot_state, state_sha
from asm_core.experiments.nl19_recursive_witness import LATE, fanout
from asm_core.experiments.nl23_nl19_environment import expressions
from asm_core.experiments.nl23_nl19_two_stage import SUFFIX_AT, TEXTS

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl24_organization_frontier_"
END, CUT = 175000, 124266
THIRD_TEXT = "冬夜风吹过长廊，积雪盖住门前石板。"
CASES = ("original", "first", "second", "first_then_third", "second_then_third")


def repeat(period, length):
    return (period * ((length + len(period) - 1) // len(period)))[:length]


def tape_for(case, original):
    if case == "original":
        return original
    initial = TEXTS[0] if case.startswith("first") else TEXTS[1]
    if case.endswith("third"):
        prefix = repeat(initial, CUT - SUFFIX_AT)
        period = repeat(THIRD_TEXT, 512) + repeat(initial, 512)
        suffix = prefix + repeat(period, END - CUT)
    else:
        suffix = repeat(initial, END - SUFFIX_AT)
    return original[:SUFFIX_AT] + suffix + original[END:]


def committed_descendant_processing(pool, uid, birth, inherited):
    """Find retained transfers and same-read groups from actual execution."""
    final = last_writes(pool, uid, birth[3], birth[1])
    source_groups = defaultdict(list)
    for address, write in final.items():
        if write["source_op"] == 1 and write["source_tick"] is not None:
            source_groups[write["source_tick"], write["source_address"]].append((address, write))
    related = [(source, address) for (_, source), items in source_groups.items()
               if source in inherited for address, w in items
               if source != address and w["old_value"] != w["write_value"]]
    # These are execution candidates. Address overlap still requires a material test.
    fanout_count = max((len(items) for items in source_groups.values()), default=0)
    return fanout_count, related


def run_case(case):
    from asm_core.experiments.nl19_recursive_witness import Witness
    pool = DriftProbe(tape_for(case, Witness().input_tape))
    boundary = {}
    for tick in range(END):
        if tick in (SUFFIX_AT, CUT):
            boundary[tick] = state_sha(snapshot_state(pool))
        pool.step(tick)
    birth, inherited = fanout(pool, LATE)
    if birth is None:
        return dict(run_id=case, tick=SUFFIX_AT, uid=11, tape_sha=pool.input_tape_sha256,
                    common_state=boundary[SUFFIX_AT], control_state=boundary[CUT],
                    producer_seal=None, inherited_fanout=0, expressed_program_trits=0,
                    child_allocations=0, child_alloc_fetches=0, child_copy_writes=0,
                    child_next_seals=0, child_read_from_product=0,
                    child_removed_at=None, observed_through=END - 1), [], []
    uid = birth[3]
    # NL23's original logger has a shorter open-ended overwrite horizon. All
    # reported expression in that helper falls within the earlier agreed window.
    uses = list(expressions(pool, case, birth, inherited))
    later = [e for e in pool.events if e[0] == "BIRTH" and e[2] == uid]
    own_alloc = [e for e in pool.events if e[0] == "ALLOC" and e[2] == uid]
    allocations = {e[3]: e[1] for e in pool.events if e[0] == "ALLOC"}
    loads = {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] == 6}
    roles = Counter(e["op"] for e in pool.trace if e["uid"] == uid)
    rows = []
    for edge in later:
        aggregate, _ = summarize_edge(pool, case, edge, allocations, loads)
        next_fanout, from_old = committed_descendant_processing(pool, uid, edge, inherited)
        rows.append(dict(aggregate, old_same_read_shape=next_fanout >= 2,
                         product_address_nonidentity=len(from_old),
                         transfers="|".join(f"{a}>{b}" for a, b in from_old),
                         next_seal=next((b[1] for b in pool.events
                                         if b[0] == "BIRTH" and b[2] == edge[3]), None)))
    writes = [w for w in pool.copy_writes if w["writer"] == uid]
    removed = next((r[0] for r in pool.removed if r[1] == uid), None)
    return dict(run_id=case, tick=SUFFIX_AT, uid=11, tape_sha=pool.input_tape_sha256,
                common_state=boundary[SUFFIX_AT], control_state=boundary[CUT],
                producer_seal=birth[1], inherited_fanout=len(inherited),
                expressed_program_trits=len(uses), child_allocations=len(own_alloc),
                child_alloc_fetches=roles[0], child_copy_writes=len(writes),
                child_next_seals=len(later),
                child_read_from_product=sum(e["op"] == 1 and e["ptr"] in inherited
                                            for e in pool.trace if e["uid"] == uid),
                child_removed_at=removed, observed_through=END - 1), rows, uses


def main():
    with ProcessPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(run_case, CASES))
    runs = [item[0] for item in results]
    assert len({r["common_state"] for r in runs}) == 1
    assert runs[1]["control_state"] == runs[3]["control_state"]
    assert runs[2]["control_state"] == runs[4]["control_state"]
    tables = {}
    for i, name in enumerate(("births", "expression"), 1):
        rows = [row for result in results for row in result[i]]
        tables[name] = dict(columns=list(rows[0]) if rows else ["run_id", "tick", "uid"], rows=rows)
    write_bundle(ROOT, dict(runs=runs, tables=tables), prefix=PREFIX)


if __name__ == "__main__":
    main()
