"""Reconcile the allocation boundary with the actual lifetime of child WRITE."""

import csv
import json
from pathlib import Path
import sys

from asm_core._bootstrap.constants import K
from asm_core._bootstrap.isa import decode_instruction
from run172 import OUT, load
from verify_run163 import frames


def verify(destination):
    events = load(OUT / "events.json.gz")
    status = json.loads((OUT / "status.json").read_text())
    states = frames(OUT, 0, status["last"])
    result = []
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("tick", "producer", "pending_child", "child_writer_pcs", "producer_pc", "filled"))
        for alloc in (r for r in events["native_handoff_events"] if r["kind"] == "allocation"):
            producer, child, t_alloc = (alloc[k] for k in ("uid", "child", "tick"))
            opening = next(r["tick"] for r in events["native_handoff_events"]
                           if r["kind"] == "eligible" and r["uid"] == producer)
            last_before = None
            post = []
            previous = None
            for tick in range(opening, status["last"] + 1):
                nodes = {row[0]: row for row in states[tick]}
                parent = nodes.get(producer)
                pending = nodes.get(child)
                if parent is None:
                    continue
                available = []
                for pc in range(K):
                    op, arg = decode_instruction(parent[3], pc)
                    if op == 2 and arg % 2 == 0:
                        available.append(pc)
                if tick < t_alloc and available:
                    last_before = tick
                if tick >= t_alloc and pending is not None and not pending[5]:
                    post.append((tick, bool(available)))
                if previous != available or tick == t_alloc:
                    filled = sum(x is not None for x in pending[3]) if pending else ""
                    writer.writerow((tick, producer, child, " ".join(map(str, available)), parent[6], filled))
                previous = available
            actual_writes = [r for r in events["trace"]
                             if (r["uid"], r["child"], r["op"], r["arg"]) == (producer, child, 2, 0)
                             and r["tick"] >= t_alloc]
            result.append(dict(
                producer=producer, child=child, allocation=t_alloc, last_writer_before=last_before,
                gap_after_last_writer=t_alloc - last_before if last_before is not None else None,
                pending_snapshot_count=len(post), writer_pending_overlap=sum(present for _, present in post),
                native_child_write_slots=len(actual_writes),
            ))
    destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
