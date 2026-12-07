"""Replay frozen alternate suffixes from tick zero and follow the new child."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core._bootstrap.isa import decode_code
from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import DriftProbe, summarize_edge
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl15_full_state_panel_audit import snapshot_state, state_sha
from asm_core.experiments.nl19_recursive_witness import LATE, Witness, fanout
from asm_core.experiments.nl23_nl19_two_stage import SUFFIX_AT, TEXTS

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl23_nl19_environment_"
END = 160000
CASES = ("original", "continuous", "alternating", "independent_text")


def tape_for(case):
    base = Witness().input_tape
    if case == "original":
        return base
    if case == "alternating":
        period = "".join((line * 64)[:256] for line in TEXTS)
    else:
        period = TEXTS[0] if case == "continuous" else TEXTS[1]
    suffix = (period * ((END - SUFFIX_AT) // len(period) + 1))[:END - SUFFIX_AT]
    return base[:SUFFIX_AT] + suffix + base[END:]


def overwrite(pool, uid, address, birth):
    """Conservatively stop attributing provenance after the first reported overwrite."""
    gates = (w["tick"] for w in pool.generic_writes if w["uid"] == uid
             and w["address"] == address and w["tick"] > birth and w.get("committed", True))
    selfwrites = (w["tick"] for w in pool.selfwrites_all if w["writer"] == uid
                  and w["ptr"] == address and w["tick"] >= birth)
    received = (w["tick"] for w in pool.copy_writes if w["recipient"] == uid
                and w["address"] == address and w["tick"] >= birth)
    return min(*[min(stream, default=END) for stream in (gates, selfwrites, received)])


def effective_decode(trits):
    op, arg = decode_code(trits)
    if op == 2:
        arg %= 2
    if op == 3:
        arg = (0, 2, 3)[arg % 3]
    return op, arg


def expressions(pool, name, birth, products):
    _, at, _, uid, *_ = birth
    trace = sorted((e for e in pool.trace + pool.flow_events if e["uid"] == uid),
                   key=lambda e: e["tick"])
    for address, write in sorted(products.items()):
        old = write["old_value"]
        if address < 48 or old is None or old == write["write_value"]:
            continue
        end = overwrite(pool, uid, address, at)
        pc, offset = divmod(address - 48, 4)
        for event in trace:
            tick = event["tick"]
            if event["pc"] != pc or not at < tick < end:
                continue
            word = list(pool.uid_before[tick, uid][pc * 4:(pc + 1) * 4])
            if word[offset] != write["write_value"]:
                continue
            actual = effective_decode(word)
            assert actual == (event["op"], event["arg"])
            word[offset] = old
            alternative = effective_decode(word)
            if actual == alternative:
                continue
            yield dict(run_id=name, tick=tick, uid=uid, pc=pc, address=address,
                       parent_write_tick=write["tick"], op=actual[0], arg=actual[1],
                       op_with_prior=alternative[0], arg_with_prior=alternative[1])
            break


def run_case(case):
    pool = DriftProbe(tape_for(case))
    for tick in range(END):
        if tick == SUFFIX_AT:
            digest = state_sha(snapshot_state(pool))
        pool.step(tick)
    birth, products = fanout(pool, LATE)
    rows = list(expressions(pool, case, birth, products)) if birth else []
    edges = []
    direct_uses = 0
    if birth:
        child = birth[3]
        loads = {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] == 6}
        alloc = {e[3]: e[1] for e in pool.events if e[0] == "ALLOC"}
        for edge in (birth, *(e for e in pool.events if e[0] == "BIRTH" and e[2] == child)):
            result = summarize_edge(pool, case, edge, alloc, loads)[0]
            edges.append(result)
            if edge is birth:
                continue
            final = last_writes(pool, child, edge[3], edge[1])
            direct_uses += sum(w["source_op"] == 1 and w["source_address"] in products
                               and a != w["source_address"] and w["old_value"] != w["write_value"]
                               for a, w in final.items())
    return dict(run_id=case, tick=SUFFIX_AT, uid=11, checkpoint=digest,
                tape_sha=pool.input_tape_sha256, last_tick=END - 1,
                own_seal=birth[1] if birth else None, retained_fanout=len(products),
                program_products=sum(a >= 48 for a in products),
                expressed_program_versions=len(rows), further_births=max(len(edges) - 1, 0),
                further_retained_nonidentity=direct_uses), edges, rows


def main():
    with ProcessPoolExecutor(max_workers=4) as executor:
        outcomes = list(executor.map(run_case, CASES))
    runs = [item[0] for item in outcomes]
    assert len({row["checkpoint"] for row in runs}) == 1
    assert [(r["own_seal"], r["retained_fanout"]) for r in runs[:3]] == [
        (125246, 17), (124262, 33), (124262, 33)]
    tables = {}
    for index, name in enumerate(("births", "expression"), 1):
        rows = [row for outcome in outcomes for row in outcome[index]]
        tables[name] = dict(columns=list(rows[0]) if rows else ["run_id", "tick", "uid"],
                            rows=rows)
    write_bundle(ROOT, dict(runs=runs, tables=tables), prefix=PREFIX)


if __name__ == "__main__":
    main()
