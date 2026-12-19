"""Recompute the third and fourth seals along the fixed 亲 continuation."""
from collections import defaultdict

from asm_core.csv_export import write_bundle
from asm_core.experiments import nl23_nl19_environment as version_observer
from asm_core.experiments.nl13_content_contribution import DriftProbe, summarize_edge
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl19_product_forward import pulse
from asm_core.experiments.nl19_recursive_witness import LATE, Witness, fanout
from asm_core.experiments.nl24_organization_frontier import tape_for
from asm_core.experiments.nl25_finish_uid14 import ROOT

PREFIX = "nl25_successor_ledger_"
END = 175000


def committed_groups(pool, event, loads):
    _, tick, parent, child, *_ = event
    rows = last_writes(pool, parent, child, tick)
    groups = defaultdict(list)
    for address, write in rows.items():
        origin = write["source_address"]
        if write["source_op"] == 6:
            load = loads.get((parent, write["source_tick"]))
            origin = (load["arg"] if load["arg"] < 8 else load["ptr"]) if load else None
        if write["source_op"] in (1, 6) and origin is not None:
            groups[write["source_tick"], origin, write["source_op"]].append((address, write))
    return rows, groups


def main():
    tape = pulse(tape_for("second", Witness().input_tape), 160392, "亲")
    pool = DriftProbe(tape)
    for tick in range(END):
        pool.step(tick)
    birth12, priors = fanout(pool, LATE)
    assert (birth12[1], len(priors)) == (124262, 33)
    births = [e for e in pool.events if e[0] == "BIRTH" and e[2:4] in ((12, 14), (14, 15))]
    assert [e[1] for e in births] == [162433, 174129]
    loads = {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] == 6}
    allocs = {e[3]: e[1] for e in pool.events if e[0] == "ALLOC"}
    summary = [summarize_edge(pool, "qin", e, allocs, loads)[0] for e in births]
    rows, groups = committed_groups(pool, births[0], loads)
    linked = {address: write for (_, origin, _), items in groups.items()
              for address, write in items if origin in priors and origin != address
              and write["old_value"] != write["write_value"]}
    assert len(rows) == 92 and len(linked) == 20
    final, later = committed_groups(pool, births[1], loads)
    assert len(final) == 92 and len(later) == 1
    ((source_tick, source, op), items), = later.items()
    assert len(items) == 92 and source == 7 and all(w["write_value"] == 2 for _, w in items)
    assert source not in linked
    version_observer.END = END
    expressions = list(version_observer.expressions(pool, "qin", births[0], linked))
    details = [dict(run_id="qin", tick=w["tick"], uid=12, child=14,
                    source_tick=source_tick, source_address=source, op=op, address=a,
                    previous=w["old_value"], value=w["write_value"])
               for (source_tick, source, op), group in groups.items() for a, w in group if a in linked]
    later_rows = [dict(run_id="qin", tick=w["tick"], uid=14, child=15, address=a,
                       previous=w["old_value"], value=w["write_value"], source_tick=source_tick,
                       source_address=source, op=op) for a, w in sorted(items)]
    write_bundle(ROOT, dict(
        runs=[dict(run_id="qin", tape_sha=pool.input_tape_sha256,
                   observed_through=END-1, direct_state_edits=0)],
        tables={name: dict(columns=list(data[0]) if data else ["run_id", "tick", "uid"], rows=data)
                for name, data in (("births", summary), ("linked", details),
                                   ("final", later_rows), ("expressions", expressions))}), prefix=PREFIX)


if __name__ == "__main__":
    main()
