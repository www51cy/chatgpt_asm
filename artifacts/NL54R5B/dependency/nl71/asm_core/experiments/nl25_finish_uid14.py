"""Bounded full-horizon input search for UID12's already allocated child."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import DriftProbe, summarize_edge
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl13_product_followthrough import proposal
from asm_core.experiments.nl15_full_state_panel_audit import restore_state, snapshot_state, state_sha
from asm_core.experiments.nl19_product_forward import ALPHABET, member, pulse
from asm_core.experiments.nl19_recursive_witness import LATE, Witness, fanout
from asm_core.experiments.nl24_organization_frontier import tape_for
from asm_core.state import flat, reference_step, unpack

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl25_finish_uid14_"
ANCHOR, OWNER, CHILD, END = 160351, 12, 14, 164263
CUTS = (*range(160380, 160393), *range(160687, 160698))
REPLAY_END = 175000


def set_worker_inputs(base, inherited):
    global BASE, INHERITED
    BASE, INHERITED = base, inherited


def edits_at(state, base):
    tick = state["tick"]
    node = member(state, OWNER)
    content = unpack(node["mem"][:48])
    original = proposal(flat(reference_step(content, base[tick])))[1:]
    seen = {}
    for char in dict.fromkeys(ALPHABET):
        _, address, value = proposal(flat(reference_step(content, char)))
        if (address is not None and address >= 48 and node["mem"][address] != value
                and (address, value) != original):
            seen.setdefault((address, value), char)
    return tuple(sorted((address, value, char) for (address, value), char in seen.items()))


def assess(pool, begin):
    birth = next((e for e in pool.events if e[0] == "BIRTH" and e[2:4] == (OWNER, CHILD)), None)
    writes = [w for w in pool.copy_writes if (w["writer"], w["recipient"]) == (OWNER, CHILD)]
    final = last_writes(pool, OWNER, CHILD, birth[1]) if birth else {}
    loads = {e["tick"]: e for e in pool.trace if e["uid"] == OWNER and e["op"] == 6}
    linked = []
    for address, w in final.items():
        source = w["source_address"]
        if w["source_op"] == 6:
            load = loads.get(w["source_tick"])
            source = (load["arg"] if load["arg"] < 8 else load["ptr"]) if load else None
        if source in INHERITED and source != address and w["write_value"] != w["old_value"]:
            linked.append((source, address))
    edge = {}
    if birth and begin == 0:
        edge, _ = summarize_edge(pool, "replay", birth,
                                  {e[3]: e[1] for e in pool.events if e[0] == "ALLOC"},
                                  {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] == 6})
    return dict(written_addresses=len({w["address"] for w in writes}), writes=len(writes),
                seal=birth[1] if birth else None, linked_content=len(linked),
                source_routes="|".join(f"{s}>{a}" for s, a in linked),
                program_coverage=edge.get("coverage"), program_diff=edge.get("program_diff"),
                successors=sum(e[0] == "BIRTH" and e[2] == CHILD for e in pool.events))


def apply_edits(base, edits):
    for tick, _, _, char in edits:
        base = pulse(base, tick, char)
    return base


def evaluate(job):
    name, state, edits, prefill = job
    at = state["tick"]
    tape = apply_edits(BASE, edits)
    pool = restore_state(state, tape)
    for tick in range(at, END):
        pool.step(tick)
    result = assess(pool, at)
    # Pending cells cannot be emptied by a legal write, so union is exact
    # up to expiry for this already-allocated child.
    written = set(prefill)
    written.update(w["address"] for w in pool.copy_writes
                   if w["writer"] == OWNER and w["recipient"] == CHILD)
    result["written_addresses"] = len(written)
    last = edits[-1] if edits else None
    committed = any(e["uid"] == OWNER and e["tick"] == last[0] and e["address"] == last[1]
                    and e["new"] == last[2] and e["changed"] for e in pool.generic_writes) if last else None
    return dict(run_id=name, tick=at, uid=OWNER, edits=repr(edits), tape_sha=pool.input_tape_sha256,
                program_gate_committed=committed, checkpoint_sha=state_sha(state),
                prefilled=len(prefill), **result)


def get_checkpoints(natural):
    output = {}
    for tick in range(max(CUTS) + 1):
        if tick in CUTS:
            output[tick] = (deepcopy(snapshot_state(natural)),
                            tuple(a for a, v in enumerate(natural.nodes[CHILD].mem) if v is not None))
        natural.step(tick)
    birth, product = fanout(natural, LATE)
    assert birth[1] == 124262 and len(product) == 33
    assert any(e[:4] == ("ALLOC", ANCHOR, OWNER, CHILD) for e in natural.events)
    return output, frozenset(product)


def find_second_times(state, first_tape):
    pool = restore_state(state, first_tape)
    points = {}
    written = {a for a, v in enumerate(pool.nodes[CHILD].mem) if v is not None}
    for tick in range(state["tick"], min(state["tick"] + 512, END)):
        uid = pool.nodes.get(OWNER)
        if uid is None or not uid.live:
            break
        if tick > state["tick"] and uid.pc in (5, 6, 9) and uid.ptr >= 1:
            points.setdefault(uid.pc, (deepcopy(snapshot_state(pool)), tuple(written)))
            if len(points) == 3:
                break
        start = len(pool.copy_writes)
        pool.step(tick)
        written.update(w["address"] for w in pool.copy_writes[start:]
                       if w["writer"] == OWNER and w["recipient"] == CHILD)
    return points.values()


def main():
    base = tape_for("second", Witness().input_tape)
    checkpoints, inherited = get_checkpoints(DriftProbe(base))
    lookup = {}
    first_jobs = []
    for tick, (state, prefill) in checkpoints.items():
        for address, value, char in edits_at(state, base):
            name = f"one_{tick}_{ord(char):x}"
            edits = ((tick, address, value, char),)
            lookup[name] = (state, edits)
            first_jobs.append((name, state, edits, prefill))
    at = CUTS[0]
    control = ("control", checkpoints[at][0], (), checkpoints[at][1])
    set_worker_inputs(base, inherited)
    with ProcessPoolExecutor(max_workers=8, initializer=set_worker_inputs,
                             initargs=(base, inherited)) as executor:
        first = list(executor.map(evaluate, [control, *first_jobs], chunksize=4))
        assert first[0]["written_addresses"] == 2 and first[0]["seal"] is None
        if not any(r["seal"] and r["linked_content"] for r in first):
            ranked = sorted((r for r in first[1:] if r["program_gate_committed"]),
                            key=lambda r: (-r["written_addresses"], -r["writes"],
                                           r["tick"], r["run_id"]))[:3]
            second_jobs = []
            for order, row in enumerate(ranked):
                state, edits = lookup[row["run_id"]]
                current = apply_edits(base, edits)
                for later, prefill in find_second_times(state, current):
                    for address, value, char in edits_at(later, current):
                        name = f"two_{order}_{later['tick']}_{ord(char):x}"
                        new_edits = (*edits, (later["tick"], address, value, char))
                        lookup[name] = (later, new_edits)
                        second_jobs.append((name, later, new_edits, prefill))
            second = list(executor.map(evaluate, second_jobs, chunksize=4))
        else:
            second = []
    rows = first + second
    passes = [r for r in rows if r["seal"] and r["linked_content"]]
    batch = passes or sorted(rows[1:], key=lambda r: (-r["written_addresses"], -r["writes"],
                                                      r["tick"], r["run_id"]))[:1]
    replay = []
    for row in batch:
        state, edits = lookup[row["run_id"]]
        pool = DriftProbe(apply_edits(base, edits))
        for tick in range(REPLAY_END):
            if tick == state["tick"]:
                assert state_sha(snapshot_state(pool)) == row["checkpoint_sha"]
            pool.step(tick)
        actual = assess(pool, 0)
        assert actual["seal"] == row["seal"] and actual["written_addresses"] == row["written_addresses"]
        replay.append(dict(run_id=row["run_id"], tick=row["tick"], uid=OWNER,
                           observed_through=REPLAY_END - 1, **actual))
    write_bundle(ROOT, dict(
        runs=[dict(run_id=r["run_id"], tape_sha=r["tape_sha"], search_through=END-1,
                   direct_state_edits=0) for r in rows],
        tables={"search": dict(columns=list(rows[0]), rows=rows),
                "replay": dict(columns=list(replay[0]), rows=replay)}), prefix=PREFIX)


if __name__ == "__main__":
    main()
