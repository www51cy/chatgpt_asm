"""Calculate and test input changes that can carry a retained product further."""
from copy import deepcopy
from itertools import chain
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import DriftProbe, summarize_edge
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl13_product_followthrough import fixed_tape, proposal
from asm_core.experiments.nl15_full_state_panel_audit import (
    NODE_FIELDS, restore_state, snapshot_state, state_sha,
)
from asm_core.state import flat, reference_step, unpack

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl19_product_forward_"
HORIZON = 160000
OWNER, CHILD, BORN = 10, 11, 120351
READS = {122560: 0, 122566: 1, 122572: 2}
TIMES = {tick: read for read in READS for tick in range(read + 1, read + 6)}
ALPHABET = tuple(map(chr, range(0x4E00, 0x5400))) + tuple("雨晴山水清石秋风ABC😀")
FIRST_TEXT = "溪水漫过石桥，远处传来鸟鸣。"
SECOND_TEXT = "秋叶飘过山路，暮色落入林间。"
HOLDOUTS = (("prefix_switch", 120352), ("from_zero", 0))


def pulse(tape, tick, char):
    return tape[:tick] + char + tape[tick + 1:]


def member(state, uid):
    return next(dict(zip(NODE_FIELDS, row)) for row in state["nodes"] if row[0] == uid)


def collect():
    pool = DriftProbe(fixed_tape())
    checkpoints = {}
    for tick in range(HORIZON):
        if tick in TIMES:
            checkpoints[tick] = deepcopy(snapshot_state(pool))
        pool.step(tick)
    assert any(e[:4] == ("BIRTH", BORN, 9, OWNER) for e in pool.events)
    assert all(any(w["source_tick"] == t and w["source_address"] == a
                   for w in pool.copy_writes if w["writer"] == OWNER and w["recipient"] == CHILD)
               for t, a in READS.items())
    return pool, checkpoints


def relevant_writes(pool, read=None):
    return [w for w in pool.copy_writes if w["writer"] == OWNER and w["recipient"] == CHILD
            and w["source_op"] == 1 and w["source_address"] in READS.values()
            and (read is None or w["source_tick"] == read)
            and w["source_address"] != w["address"] and w["old_value"] != w["write_value"]]


def inverse_search(natural, checkpoints):
    """Solve for actual changed program proposals and replay one symbol per effect."""
    base = natural.input_tape
    for tick, read in TIMES.items():
        state = checkpoints[tick]
        node = member(state, OWNER)
        suffix = 36
        initial = unpack(node["mem"][:48])
        baseline = proposal(flat(reference_step(initial, base[tick])))[1:]
        choices = {}
        for char in ALPHABET:
            _, address, value = proposal(flat(reference_step(initial, char)))
            if address is not None and address >= 48 and node["mem"][address] != value:
                if (address, value) != baseline:
                    choices.setdefault((address, value), char)
        for (address, value), char in sorted(choices.items()):
            pool = restore_state(state, pulse(base, tick, char))
            for step in range(tick, tick + suffix):
                pool.step(step)
            committed = any(e["uid"] == OWNER and e["tick"] == tick
                            and e["address"] == address and e["new"] == value and e["changed"]
                            for e in pool.generic_writes)
            writes = relevant_writes(pool, read)
            yield dict(run_id=f"candidate_{tick}_{ord(char):x}", tick=tick, uid=OWNER,
                       tape_sha=pool.input_tape_sha256, char=char, source_tick=read,
                       checkpoint_sha=state_sha(state), gate_address=address,
                       gate_value=value, gate_committed=committed, last_tick=tick + suffix - 1,
                       aimed_writes=len(writes), earliest_write=min((w["tick"] for w in writes),
                                                                    default=None))


def summarize(pool, name, tick, source_tick=None):
    seal = next((e for e in pool.events if e[:1] == ("BIRTH",) and e[2:4] == (OWNER, CHILD)), None)
    terminal = last_writes(pool, OWNER, CHILD, seal[1]) if seal else {}
    surviving = [w for w in relevant_writes(pool, source_tick) if terminal.get(w["address"]) is w]
    rows = [dict(run_id=name, tick=w["tick"], uid=OWNER, address=w["address"],
                 address_read=w["source_address"], read_tick=w["source_tick"],
                 birth=seal[1] if seal else None, retained=terminal.get(w["address"]) is w)
            for w in relevant_writes(pool, source_tick)]
    descendant = next((e for e in pool.events if e[:1] == ("BIRTH",) and e[2] == CHILD), None)
    summary = dict(run_id=name, tick=tick, uid=OWNER, tape_sha=pool.input_tape_sha256,
                   seal=seal[1] if seal else None, further_seal=descendant[1] if descendant else None,
                   source_writes=len(rows), retained_writes=len(surviving),
                   observed_through=HORIZON - 1)
    if seal:
        allocations = {e[3]: e[1] for e in pool.events if e[0] == "ALLOC"}
        loads = {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] == 6}
        edge, _ = summarize_edge(pool, name, seal, allocations, loads)
        summary.update(coverage=edge["coverage"], program_diff=edge["program_diff"])
    return summary, rows


def holdout(tape, cut):
    length = HORIZON - cut
    segments = [text * (512 // len(text) + 1) for text in (FIRST_TEXT, SECOND_TEXT)]
    pair = segments[0][:512] + segments[1][:512]
    return tape[:cut] + (pair * (length // len(pair) + 1))[:length] + tape[HORIZON:]


def run_complete(tape, name, tick, source=None, checkpoint=None):
    pool = DriftProbe(tape)
    for step in range(HORIZON):
        if step == tick and checkpoint:
            assert state_sha(snapshot_state(pool)) == checkpoint
        pool.step(step)
    summary, rows = summarize(pool, name, tick, source)
    births = [dict(run_id=name, tick=e[1], uid=e[3], parent=e[2], depth=e[4])
              for e in pool.events if e[0] == "BIRTH"]
    if name == "from_zero":
        # Numerical UIDs are local to the trajectory; these are independent lineages.
        for field in ("seal", "further_seal", "source_writes", "retained_writes", "coverage", "program_diff"):
            summary.pop(field, None)
        rows = []
    return summary, rows, births


def table(rows, fallback):
    return dict(columns=list(dict.fromkeys(chain.from_iterable(rows))) if rows else fallback,
                rows=rows)


def main():
    natural, checkpoints = collect()
    predictions = list(inverse_search(natural, checkpoints))
    ranked = sorted((r for r in predictions if r["gate_committed"] and r["aimed_writes"]),
                    key=lambda r: (-r["aimed_writes"], r["earliest_write"], r["tick"], r["char"]))
    baseline, baseline_rows = summarize(natural, "quiet", BORN)
    baseline_births = [dict(run_id="quiet", tick=e[1], uid=e[3], parent=e[2], depth=e[4])
                       for e in natural.events if e[0] == "BIRTH"]
    full = [(baseline, baseline_rows, baseline_births)]
    for row in ranked[:4]:
        variant = pulse(natural.input_tape, row["tick"], row["char"])
        summary, events, births = run_complete(variant, row["run_id"], row["tick"],
                                               row["source_tick"], row["checkpoint_sha"])
        assert len([w for w in events if w["tick"] <= row["last_tick"]]) == row["aimed_writes"]
        full.append((summary, events, births))
    for name, tick in HOLDOUTS:
        full.append(run_complete(holdout(natural.input_tape, tick), name, tick))
    results = [r[0] for r in full]
    selected = {r["run_id"] for r in results}
    observed = {r["run_id"]: r for r in predictions}
    runs = [dict(run_id=r["run_id"], tape_sha=r["tape_sha"], last_tick=HORIZON - 1,
                 input_class="independent_plain_alternating" if r["run_id"] == "from_zero"
                 else "designed_continuation" if r["run_id"] == "prefix_switch"
                 else "designed_tape" if r["run_id"] == "quiet" else "designed_pulse",
                 from_zero=True) for r in results]
    runs += [dict(run_id=name, tape_sha=r["tape_sha"], last_tick=r["last_tick"],
                  input_class="designed_pulse", from_zero=False)
             for name, r in observed.items() if name not in selected]
    write_bundle(ROOT, dict(runs=runs, tables={
        "predictions": table(predictions, ["run_id", "tick", "uid"]),
        "results": table(results, ["run_id", "tick", "uid"]),
        "births": table([row for result in full for row in result[2]], ["run_id", "tick", "uid"]),
        "writes": table([row for result in full for row in result[1]], ["run_id", "tick", "uid"]),
    }), prefix=PREFIX)


if __name__ == "__main__":
    main()
