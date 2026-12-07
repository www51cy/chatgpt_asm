"""Generate and independently replay input tapes that avoid two product cells."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core._bootstrap.isa import decode_code
from asm_core._bootstrap.state import flat, unpack
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_first_verified_copy_screen import replace
from asm_core.experiments.uid4_postfanout_copy_entry import CUT, PULSE, PULSES, ProductProbe, SOURCE, build_tape
from asm_core.tests.reproduce_d12 import coverage

START, END = 62823, 92530
TARGETS = {14, 36}
STRATEGIES = (0, 1, 2, 3)
ROOT = Path(__file__).resolve().parents[1] / "tests"


def address(state):
    return sum(v * 3**i for i, v in enumerate(state[:5])) % 92


def candidate(pool, node, tick, missing, rank):
    state = unpack(node.mem[:48])
    forecast = flat(pool.step_fn(state, pool.input_tape[tick]))
    original = address(forecast)
    if original not in TARGETS:
        return None
    # Prefer still-missing program sources and spread the deterministic choices.
    fallback = {}
    candidates = {}
    for code in range(0x4e00, 0xa000):
        char = chr(code)
        updated = flat(pool.step_fn(state, char))
        selected = address(updated)
        if selected in TARGETS or selected in candidates:
            continue
        residue = int.from_bytes(sha256(bytes(updated)).digest()[:8], "big") % 27
        if not residue:
            continue
        if selected in missing:
            candidates[selected] = char
            if len(candidates) > rank:
                break
        else:
            fallback.setdefault(selected, char)
            if not missing and len(fallback) > rank:
                break
    options = list((candidates or fallback).items())
    if not options:
        return None
    selected, char = options[min(rank, len(options) - 1)]
    return char, original, selected


def status(pool, birth):
    cutoff = birth[1] if birth else float("inf")
    final = {w["address"]: w for w in pool.writes if w["uid"] == 5 and w["tick"] < cutoff}
    verified = {(c["tick"], c["ptr"]) for c in pool.copy_checks if c["writer"] == 4
                and c["recipient"] == 5 and c["actual_read"] and c["tick"] < cutoff}
    sources = sum((w["tick"], a) in verified for a, w in final.items())
    kept = {a for a in TARGETS if a in final and final[a]["source_tick"] == SOURCE}
    if birth:
        assert sources == coverage(pool, 5, 4, birth[1], birth[-1])
    return sources, kept


def generate(prefix, rank):
    name = f"rank{rank}"
    pool = deepcopy(prefix)
    edits = []
    birth = None
    proven = {w["address"] for w in pool.writes if w["uid"] == 5 and w["address"] >= 48}
    actual = {(c["tick"], c["ptr"]) for c in pool.copy_checks if c["writer"] == 4
              and c["recipient"] == 5 and c["actual_read"]}
    latest = {w["address"]: w for w in pool.writes if w["uid"] == 5 and w["address"] >= 48}
    proven = {a for a in proven if (latest[a]["tick"], a) in actual}
    missing = set(range(48, 92)) - proven
    for tick in range(START, END + 1):
        node = pool.nodes.get(4)
        if not node or not node.live:
            break
        choice = None
        eligible = not node.halt and not node.fault and 0 <= node.pc < 11
        if eligible:
            p = 48 + node.pc * 4
            op, arg = decode_code(node.mem[p:p + 4])
            if op == 3 and arg % 3 == 1:
                choice = candidate(pool, node, tick, missing, rank)
        if choice:
            char, original, selected = choice
            replace(pool, tick, char)
        event_index, prov_start, check_start = len(pool.events), len(pool.provenance), len(pool.copy_checks)
        pool.step(tick)
        if choice:
            event = next(e for e in reversed(pool.flow_events) if e["tick"] == tick and e["uid"] == 4)
            assert event["next_ptr"] == selected
            edits.append(dict(run_id=name, tick=tick, uid=4, avoided=original, chosen=selected,
                              replacement=char, missing_before=len(missing), chosen_was_missing=selected in missing))
        fresh = {(c["tick"], c["ptr"]) for c in pool.copy_checks[check_start:] if c["writer"] == 4
                 and c["recipient"] == 5 and c["actual_read"]}
        for w in pool.provenance[prov_start:]:
            if w["writer"] == 4 and w["recipient"] == 5:
                if (w["tick"], w["ptr"]) in fresh:
                    missing.discard(w["ptr"])
                else:
                    missing.add(w["ptr"])
        birth = next((e for e in pool.events[event_index:] if e[0] == "BIRTH" and e[2:4] == (4, 5)), None)
        if birth:
            break
    sources, kept = status(pool, birth)
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, edits=len(edits), observed_through=tick,
                seal=birth[1] if birth else None, sources=sources,
                retained_products="|".join(map(str, sorted(kept))),
                joint_seal=bool(birth and sources == 44 and kept == TARGETS),
                replay_checked=None, descendant_births=None, descendant_44_births=None), edits, pool.input_tape


def replay(row, tape):
    pool = ProductProbe(tape)
    index = 0
    birth = None
    later = []
    for tick in range(len(tape)):
        pool.step(tick)
        for e in pool.events[index:]:
            if e[0] == "BIRTH":
                if e[2:4] == (4, 5):
                    birth = e
                elif e[2] == 5:
                    later.append(e)
        index = len(pool.events)
        if tick >= row["observed_through"] and (birth is None or 5 not in pool.nodes):
            break
    sources, kept = status(pool, birth)
    assert pool.input_tape_sha256 == row["tape_sha"]
    assert (birth[1] if birth else None, sources, "|".join(map(str, sorted(kept)))) == (
        row["seal"], row["sources"], row["retained_products"])
    row.update(replay_checked=True, descendant_births=len(later),
               descendant_44_births=sum(coverage(pool, e[3], 5, e[1], e[-1]) == 44 for e in later))


def main():
    tape = list(build_tape())
    for t in PULSES:
        tape[t] = "β"
    tape[52005], tape[52065], tape[CUT], tape[PULSE], tape[62189] = "兛", "媟", "Η", "甲", "译"
    prefix = ProductProbe("".join(tape))
    for tick in range(START):
        prefix.step(tick)
    with ProcessPoolExecutor(max_workers=4) as workers:
        outcomes = list(workers.map(generate, [prefix] * len(STRATEGIES), STRATEGIES))
    chosen = [x for x in outcomes if x[0]["joint_seal"]]
    if not chosen:
        chosen = [max(outcomes, key=lambda x: (len(x[0]["retained_products"].split("|")) if
                     x[0]["retained_products"] else 0, x[0]["sources"], x[0]["seal"] is not None))]
    for row, _, input_tape in chosen:
        replay(row, input_tape)
        (ROOT / f"uid4_guarded_input_tape_{row['run_id']}.txt").write_text(input_tape, encoding="utf-8")
    runs = [r for r, _, _ in outcomes]
    edits = [e for _, records, _ in outcomes for e in records]
    write_bundle(ROOT, dict(runs=runs, tables={
        "edits": dict(columns=list(edits[0]), rows=edits)}), prefix="uid4_guarded_input_tape_")


if __name__ == "__main__":
    main()
