"""Measure the observed copy sequence on a fixed, previously unused sentence."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe, HORIZON
from asm_core.experiments.uid5_han_zero_edit_baseline_audit import pure_sentence_tape
from asm_core.tests.reproduce_d12 import coverage

HELDOUT = "春风吹过河岸，燕子飞向田野。"
PREDICTION_LENGTH = 8


def address_runs(writes, moves, returns):
    """Count runs of advancing, same-address transfers linked by an actual return."""
    move_ticks = [e["tick"] for e in moves]
    return_ticks = [e["tick"] for e in returns]
    current = longest = links = 0
    witnesses = []
    previous = None
    for write in writes:
        linked = False
        if previous and previous["actual_read"] and write["actual_read"]:
            read = write["source_tick"]
            at = bisect_right(move_ticks, previous["tick"])
            stop = bisect_left(move_ticks, read)
            last_move = moves[stop - 1] if stop > at else None
            jump_index = bisect_right(return_ticks, previous["tick"])
            jump = returns[jump_index] if jump_index < len(returns) else None
            linked = (write["address"] != previous["address"]
                      and last_move is not None
                      and last_move["next_ptr"] == write["address"]
                      and jump is not None and jump["tick"] < write["tick"])
        if linked:
            current += 1
            links += 1
            witnesses.append((write, last_move, jump, current))
        else:
            current = int(write["actual_read"])
        longest = max(longest, current)
        previous = write
    return longest, links, witnesses


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--heldout", action="store_true")
    group.add_argument("--sentence", help="Repeat this exact sentence from tick zero.")
    args = parser.parse_args()
    sentence = args.sentence if args.sentence is not None else HELDOUT if args.heldout else None
    if sentence == "":
        parser.error("--sentence must be nonempty")
    tape = ((sentence * (HORIZON // len(sentence) + 1))[:HORIZON]
            if sentence is not None else pure_sentence_tape())
    if args.sentence is not None:
        name = f"sentence_{sha256(sentence.encode()).hexdigest()[:12]}"
    else:
        name = "heldout" if args.heldout else "training_pure_sentence"
    pool = DriftProbe(tape)
    for tick in range(len(tape)):
        pool.step(tick)

    allocations = [e for e in pool.events if e[0] == "ALLOC"]
    births = {e[3]: e for e in pool.events if e[0] == "BIRTH"}
    writes = defaultdict(list)
    moves = defaultdict(list)
    returns = defaultdict(list)
    for w in pool.copy_writes:
        writes[w["writer"], w["recipient"]].append(w)
    for flow in pool.flow_events:
        if flow["op"] == 3:
            moves[flow["uid"]].append(flow)
        if flow["op"] in (7, 8) and flow["next_pc"] < flow["pc"]:
            returns[flow["uid"]].append(flow)

    rows, motif_rows, program_rows = [], [], []
    for _, allocated, parent, child in allocations:
        birth = births.get(child)
        seal = birth[1] if birth else None
        written = [w for w in writes[parent, child] if seal is None or w["tick"] < seal]
        fill = len({w["address"] for w in written})
        final_content = {w["address"]: w for w in written if w["address"] < 48}
        fanout = Counter((w["source_tick"], w["source_address"]) for w in final_content.values()
                         if w["source_op"] == 1)
        program_diff = (sum(a != b for a, b in zip(pool.uid_before[seal, parent], birth[-1]))
                        if birth else None)
        longest, links, motifs = address_runs(written, moves[parent], returns[parent])
        first_threshold = next((w["tick"] for w, _, _, length in motifs
                                if length == PREDICTION_LENGTH), None)
        seal_coverage = coverage(pool, child, parent, seal, birth[-1]) if birth else None
        destinations = Counter(w["address"] for w in written)
        sources = Counter(w["source_op"] for w in written)
        verified_destinations = {w["address"] for w in written if w["actual_read"]}
        program_histories = defaultdict(list)
        for w in written:
            if w["address"] >= 48:
                program_histories[w["address"]].append(w)
        ever_program = 0
        retained_program = 0
        for address, history in sorted(program_histories.items()):
            last = history[-1]
            verified = [w for w in history if w["actual_read"]]
            ever_program += bool(verified)
            retained_program += last["actual_read"]
            program_rows.append(dict(run_id=name, tick=last["tick"], uid=child, parent=parent,
                                     address=address, seal=seal,
                                     first_verified=verified[0]["tick"] if verified else None,
                                     last_verified=verified[-1]["tick"] if verified else None,
                                     final_same_address=last["actual_read"],
                                     final_source_op=last["source_op"],
                                     final_source_address=last["source_address"]))
        rows.append(dict(run_id=name, tick=allocated, uid=child, parent=parent, seal=seal,
                         distinct_written=fill, writes=len(written),
                         same_address_writes=sum(w["actual_read"] for w in written),
                         same_address_destinations=len(verified_destinations),
                         program_ever_verified=ever_program,
                         program_verified_at_last_write=retained_program,
                         program_verified_lost=ever_program-retained_program,
                         destination_histogram="|".join(f"{a}:{n}" for a, n in sorted(destinations.items())),
                         source_histogram="|".join(f"{op}:{sources[op]}" for op in (1, 3, 6)
                                                   if sources[op]),
                         longest_linked_copy=longest, linked_transitions=links,
                         program_diff=program_diff, same_read_fanout=max(fanout.values(), default=0),
                         first_prediction_tick=first_threshold, predicted_44=first_threshold is not None,
                         prediction_matches_observation=(first_threshold is not None) == (seal_coverage == 44),
                         coverage=seal_coverage))
        motif_rows.extend(dict(run_id=name, tick=w["tick"], uid=child, parent=parent,
                               address=w["address"], read=w["source_tick"], advance=move["tick"],
                               next_mode=move["arg"],
                               return_tick=jump["tick"], return_pc=jump["pc"],
                               return_destination=jump["next_pc"], run_length=length)
                          for w, move, jump, length in motifs)
    run = dict(run_id=name, tape_sha=pool.input_tape_sha256,
               sentence=sentence if sentence is not None else "纸带连续读入，子代留下什么？",
               observed_through=tick, allocations=len(allocations), births=len(births),
               max_generation=max((e[4] for e in births.values()), default=0),
               max_fill=max((r["distinct_written"] for r in rows), default=0))
    write_bundle(ROOT, dict(runs=[run], tables={
        label: dict(columns=list(data[0]) if data else ["run_id", "tick", "uid"], rows=data)
        for label, data in (("construction", rows), ("motifs", motif_rows), ("program", program_rows))
    }), prefix=f"han_copy_sequence_{name}_")


if __name__ == "__main__":
    main()
