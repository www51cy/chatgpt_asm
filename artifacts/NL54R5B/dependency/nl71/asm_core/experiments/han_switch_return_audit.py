"""One-start A→B→A input response, compared with a continuous A tape."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from asm_core.csv_export import write_bundle
from asm_core.experiments.han_copy_sequence_transfer import address_runs
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe, HORIZON
from asm_core.experiments.uid5_han_zero_edit_baseline_audit import pure_sentence_tape
from asm_core.tests.reproduce_d12 import SEED, coverage

FIRST, RETURN = 40000, 60000
B_TEXT = "春风吹过田野，种子怎样生长？"
ARMS = ("continuous_a", "switch_return")


def phase(tick):
    if tick < FIRST:
        return "before_switch"
    return "middle" if tick < RETURN else "after_return"


def pack(values):
    return "".join("." if value is None else str(value) for value in values)


def run(arm):
    tape = pure_sentence_tape()
    if arm == "switch_return":
        n = RETURN - FIRST
        tape = tape[:FIRST] + (B_TEXT * (n // len(B_TEXT) + 1))[:n] + tape[RETURN:]
    pool = DriftProbe(tape)
    boundaries, prefix_events = [], None
    for tick in range(len(tape)):
        if tick == FIRST:
            prefix_events = tuple(pool.events)
        if tick in (FIRST, RETURN):
            for uid, node in sorted(pool.nodes.items()):
                boundaries.append(dict(
                    run_id=arm, tick=tick, uid=uid, phase=phase(tick), char=tape[tick],
                    live=node.live, birth_tick=node.born, generation=node.gen, parent=node.parent,
                    state48=pack(node.mem[:48]), t=pack(node.mem[42:45]), rule=pack(node.mem[45:48]),
                    program=pack(node.mem[48:]), pc=node.pc, ptr=node.ptr, reg=node.reg,
                    child=node.child, fault=node.fault, halt=node.halt,
                    protected="|".join(map(str, sorted(pool.leases.get((uid, node.child), set()))))))
        pool.step(tick)

    allocations = {e[3]: (e[1], e[2]) for e in pool.events if e[0] == "ALLOC"}
    born = [e for e in pool.events if e[0] == "BIRTH"]
    seals = {e[3]: e[1] for e in born}
    writes, moves, returns = defaultdict(list), defaultdict(list), defaultdict(list)
    for w in pool.copy_writes:
        writes[w["writer"], w["recipient"]].append(w)
    for e in pool.flow_events:
        if e["op"] == 3:
            moves[e["uid"]].append(e)
        if e["op"] in (7, 8) and e["next_pc"] < e["pc"]:
            returns[e["uid"]].append(e)

    births = []
    for _, seal, parent, child, generation, program in born:
        last = {w["address"]: w for w in writes[parent, child] if w["tick"] < seal}
        content_sources = Counter((w["source_tick"], w["source_address"])
                                  for a, w in last.items() if a < 48 and w["source_op"] == 1)
        program_before = pool.uid_before[seal, parent]
        births.append(dict(run_id=arm, tick=seal, uid=child, parent=parent, generation=generation,
                           phase=phase(seal), coverage=coverage(pool, child, parent, seal, program),
                           program_diff=sum(a != b for a, b in zip(program_before, program)),
                           fanout=max(content_sources.values(), default=0)))

    constructions, signatures = [], []
    for child, (allocated, parent) in allocations.items():
        history = [w for w in writes[parent, child] if w["tick"] < seals.get(child, len(tape))]
        seen = set()
        for start, end in ((0, FIRST), (FIRST, RETURN), (RETURN, len(tape))):
            if allocated >= end or seals.get(child, len(tape)) <= start:
                continue
            events = [w for w in history if start <= w["tick"] < end]
            fresh = {w["address"] for w in events} - seen
            destinations = Counter(w["address"] for w in events)
            source_counts = Counter((w["source_tick"], w["source_op"], w["source_address"])
                                    for w in events)
            most_written, most_writes = next(iter(destinations.most_common(1)), (None, 0))
            top_source, source_uses = next(iter(source_counts.most_common(1)), ((None, None, None), 0))
            seen.update(w["address"] for w in events)
            longest, links, motifs = address_runs(events, moves[parent], returns[parent])
            constructions.append(dict(
                run_id=arm, tick=max(start, allocated), uid=child, parent=parent, phase=phase(start),
                allocated=allocated, seal=seals.get(child), writes=len(events), new_addresses=len(fresh),
                cumulative_addresses=len(seen), same_address=sum(w["actual_read"] for w in events),
                cross_boundary_reads=sum(w["source_tick"] is not None and w["source_tick"] < start
                                         for w in events),
                missing_addresses="|".join(map(str, sorted(set(range(92)) - seen))),
                most_written=most_written, most_writes=most_writes,
                top_source_tick=top_source[0], top_source_op=top_source[1],
                top_source_address=top_source[2], top_source_uses=source_uses,
                linked_transitions=links, longest_linked_copy=longest))
            route_counts = Counter((j["pc"], j["next_pc"], m["pc"], w["pc"])
                                   for w, m, j, _ in motifs)
            for (return_pc, destination, next_pc, write_pc), count in sorted(route_counts.items()):
                signatures.append(dict(run_id=arm, tick=max(start, allocated), uid=child,
                                       parent=parent, phase=phase(start), return_pc=return_pc,
                                       return_destination=destination, advance_pc=next_pc,
                                       write_pc=write_pc, count=count))
    profile = dict(run_id=arm, tape_sha=pool.input_tape_sha256, seed=SEED, input_law=pool.input_law,
                   capacity=pool.capacity, ttl=pool.ttl, budget=len(tape), first_boundary=FIRST,
                   return_boundary=RETURN, births=len(births), max_generation=max(
                       (r["generation"] for r in births), default=0),
                   births_middle=sum(r["phase"] == "middle" for r in births),
                   births_after_return=sum(r["phase"] == "after_return" for r in births),
                   joint_seals=sum(r["coverage"] == 44 and r["program_diff"] == 0 and
                                   r["fanout"] >= 2 for r in births))
    return profile, boundaries, births, constructions, signatures, prefix_events


def main():
    with ProcessPoolExecutor(max_workers=2) as workers:
        outcomes = list(workers.map(run, ARMS))
    assert outcomes[0][-1] == outcomes[1][-1]
    def boundary_state(result):
        return [{k: v for k, v in row.items() if k not in ("run_id", "char")}
                for row in result[1] if row["tick"] == FIRST]
    assert boundary_state(outcomes[0]) == boundary_state(outcomes[1])
    tables = {name: [row for result in outcomes for row in result[index]]
              for index, name in enumerate(("boundaries", "births", "construction", "routes"), 1)}
    write_bundle(ROOT, dict(runs=[r[0] for r in outcomes], tables={
        name: dict(columns=list(rows[0]) if rows else ["run_id", "tick", "uid"], rows=rows)
        for name, rows in tables.items()
    }), prefix="han_switch_return_")


if __name__ == "__main__":
    main()
