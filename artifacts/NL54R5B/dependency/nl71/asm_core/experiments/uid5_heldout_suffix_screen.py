"""Test recurrence and faithful descent on suffixes fixed without state feedback."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.rc14_natural_replication_screen import replay
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.tests.reproduce_d12 import TEXT

CUT = 64288
PANELS = (("control", None), ("phase1", TEXT[1:] + TEXT[:1]), ("reverse", TEXT[::-1]),
          ("han_phrases", "纸带连续读入，子代留下什么？"),
          ("mixed_script", "Qλ山7é！あ水"))


def branch(tape, panel):
    name, cycle = panel
    replacement = None if cycle is None else (cycle * ((len(tape) - CUT + len(cycle) - 1) // len(cycle)))[
        :len(tape) - CUT]
    altered = tape if replacement is None else tape[:CUT] + replacement
    # The first historical edit is the replay's cutoff so all inherited edges are available.
    run, births, cells = replay(0, 15146, tape_override=altered, run_id=name)
    anchor = next(b for b in births if b["uid"] == 5 and b["parent"] == 4)
    assert (anchor["tick"], anchor["coverage"]) == (CUT - 1, 44)
    sources = Counter((c["uid"], c["source_tick"]) for c in cells
                      if c["address"] < 48 and c["source_op"] in (1, 6))
    assert sources[5, 61419] == 2
    groups_by_child = Counter(u for (u, _), n in sources.items() if n >= 2)
    depth, faithful, joint = {5: 0}, {5: 0}, {5: 0}
    rows = []
    for b in births:
        parent, child = b["parent"], b["uid"]
        if parent not in depth or b["tick"] < CUT:
            continue
        depth[child] = depth[parent] + 1
        if parent in faithful and b["coverage"] == 44:
            faithful[child] = faithful[parent] + 1
        if parent in joint and b["coverage"] == 44 and groups_by_child[child]:
            joint[child] = joint[parent] + 1
        rows.append(dict(run_id=name, tick=b["tick"], uid=child, parent=parent,
                         generation_after_uid5=depth[child], coverage=b["coverage"],
                         retained_fanout_groups=groups_by_child[child]))
    summary = dict(run_id=name, tape_sha=run["tape_sha"], split=CUT,
                   cycle=cycle, characters_changed=sum(a != b for a, b in zip(tape, altered)),
                   observed_through=run["last_tick"], descendant_births=len(rows),
                   maximum_descendant_depth=max(depth.values()),
                   faithful_depth_from_uid5=max(faithful.values()),
                   joint_depth_from_uid5=max(joint.values()),
                   faithful_births=sum(r["coverage"] == 44 for r in rows),
                   births_retaining_fanout=sum(r["retained_fanout_groups"] > 0 for r in rows),
                   joint_births=sum(r["coverage"] == 44 and r["retained_fanout_groups"] > 0 for r in rows))
    return summary, rows


def main():
    tape = (ROOT / "uid4_guarded_input_tape_rank1.txt").read_text(encoding="utf-8")
    with ProcessPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(branch, [tape] * len(PANELS), PANELS))
    runs = [r for r, _ in results]
    assert len({r["tape_sha"] for r in runs}) == len(PANELS)
    assert any(r["tick"] == 69200 and r["coverage"] == 44 for r in results[0][1])
    births = [r for _, batch in results for r in batch]
    write_bundle(Path(ROOT), dict(runs=runs, tables={
        "births": dict(columns=list(births[0]), rows=births)}), prefix="uid5_heldout_suffix_screen_")


if __name__ == "__main__":
    main()
