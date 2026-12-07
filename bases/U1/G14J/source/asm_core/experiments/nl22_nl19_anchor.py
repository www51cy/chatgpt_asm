"""Export the exact 债 checkpoint and material states on the 853-tick anchor."""
import json
from copy import deepcopy
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl15_full_state_panel_audit import restore_state, snapshot_state, state_sha
from asm_core.experiments.nl22_nl19_joint_causality import (
    ADDRESS, BIRTH, FIRST, Natural, PREFIX, READ, ROOT, UID, _init_forks, fork,
)


class Anchor(Natural):
    def __init__(self):
        super().__init__()
        self.material = {}

    def _update_states(self, tick):
        record = None
        if BIRTH < tick <= READ:
            record = tuple(self.nodes[UID].mem[:48])
        super()._update_states(tick)
        if record is not None:
            self.material[tick] = (record, tuple(self.nodes[UID].mem[:48]))


def main():
    pool = Anchor()
    for tick in range(READ + 1):
        pool.step(tick)
        if tick == BIRTH:
            checkpoint = deepcopy(snapshot_state(pool))
    natural = state_sha(snapshot_state(pool))
    read = next(e for e in pool.trace if e["tick"] == READ and e["uid"] == UID)
    assert (read["op"], read["ptr"], pool.reg_source[UID]["value"]) == (1, ADDRESS, 1)
    _init_forks(checkpoint, pool.input_tape, read["pc"])
    identity = fork(("product", FIRST, (2,) * 5))
    assert identity["identity_read_state"] == natural
    assert state_sha(snapshot_state(restore_state(checkpoint, pool.input_tape))) == state_sha(checkpoint)
    raw = pool.input_tape.encode("utf-8")
    assert sha256(raw).hexdigest() == pool.input_tape_sha256
    (ROOT / "nl19_debt_input_utf8.txt").write_bytes(raw)
    (ROOT / f"{PREFIX}checkpoint.json").write_text(json.dumps(checkpoint, ensure_ascii=False,
        sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    rows = []
    for tick, (before, after) in pool.material.items():
        pre_exec = pool.read_states[tick]
        pack = lambda cells: "".join(map(str, cells))
        rows.append(dict(run_id="anchor", tick=tick, uid=UID, input=pool.input_tape[tick],
                         before=pack(before), after_input=pack(after), before_fetch=pack(pre_exec),
                         before_t=pack(before[42:45]), after_t=pack(after[42:45]),
                         before_rule=pack(before[45:48]), after_rule=pack(after[45:48])))
    write_bundle(ROOT, dict(
        runs=[dict(run_id="anchor", tape_sha=pool.input_tape_sha256, checkpoint_sha=state_sha(checkpoint),
                   read_end_state_sha=natural, observed_through=READ, read_pc=read["pc"],
                   read_address=ADDRESS, actual_value=1)],
        tables={"states": dict(columns=list(rows[0]), rows=rows)}), prefix=PREFIX + "anchor_")


if __name__ == "__main__":
    main()
