"""Withdraw one witnessed READ-to-ALLOC mutation on the sealed §134 path using its actual gate-phase identity."""

import copy
import gzip
import json
from pathlib import Path
import sys

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "organization_factorial"))
import run134 as prior

from incremental_checkpoint import _diff, apply_delta, canonical_json
from state_matrix import capture_node_tables, memory_rows_to_matrix

r = prior.r
CUT, TARGET, END = 22565, 22671, 23055
DIGEST = "7406a165a87c60e005556415afd9799556a0b4d2a4a3fefdef23d83879b544d5"
SOURCE = prior.OUT / "11"
OUT = P / "run136"
GATE = (971, TARGET, 6, 11, 61, 1, 0, DIGEST, True)


class MatchedRoleWithdrawal(prior.FactorialOrganizationPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.withdraw = {"enabled": False}
        self.role_withdrawals = []

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
        if self.withdraw["enabled"] and (tick, uid, pc, address, old, new, state_sha256, would_commit) == GATE[1:] and ordinal == GATE[0]:
            assert not self.role_withdrawals
            self.role_withdrawals.append([ordinal, tick, uid, pc, address, old, new, state_sha256])
            return True
        return super()._veto_gate(ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit)


def load_states(path):
    with gzip.open(path, "rt") as stream:
        return dict(map(json.loads, stream))


def prepare():
    spec = json.loads((P / "protocol136.json").read_text())
    assert (spec["cut"], spec["target"], spec["end"], spec["max_steps"]) == (CUT, TARGET, END, 980)
    for name, digest in spec["source_sha256"].items():
        assert r.H(r.ROOT / name) == digest, name
    for name in ("birth22565.json", "states.jsonl.gz", "events.json.gz"):
        assert r.H(SOURCE / name) == spec["direct_input_sha256"][name], name

    with gzip.open(SOURCE / "events.json.gz", "rt") as stream:
        old_events = json.load(stream)
    factual = load_states(SOURCE / "states.jsonl.gz")
    # Use the same frozen factory and exact pair-mode restore as §134.
    _, _, fresh = r.prepare()
    old = r.read_checkpoint(SOURCE / "birth22565.json")
    pool = prior.f.restore(old, lambda: fresh(prior.FactorialOrganizationPool))
    assert pool._next_tick == CUT + 1 and r.ns(pool) == factual[CUT]
    assert pool.factorial == {"retain": True, "route": True}
    assert pool.nodes[6].mem[60:62] == [0, 1] and pool.nodes[6].child == -1
    assert r.capture_checkpoint(pool, run_id=old["payload"]["run_id"]) == old
    source_cp = r.read_checkpoint(SOURCE / "start.json")
    assert r.H(SOURCE / "start.json") == spec["direct_input_sha256"]["start.json"]
    initial = prior.f.restore(source_cp, lambda: fresh(prior.FactorialOrganizationPool))
    initial_logs = r.logs(initial)
    reference_offsets = {k: len(v) - len(initial_logs[k]) for k, v in r.logs(pool).items()}
    selected = [(i, e) for i, e in enumerate(old_events["generic_writes"])
                if (e["tick"], e["uid"]) == (TARGET, 6)]
    (index, event), = selected
    revival, = [e for e in old_events["revivals"] if (e["tick"], e["uid"]) == (TARGET, 6)]
    assert (len(initial_logs["generic_writes"]) + index, TARGET, 6, revival["old_pc"],
            event["address"], event["old"], event["new"], event["state_sha256"], True) == GATE
    digest = bytes.fromhex(DIGEST)
    assert int.from_bytes(digest[:8], "big") % 27 == 0
    assert int.from_bytes(digest[8:16], "big") % 92 == 61
    assert int.from_bytes(digest[16:24], "big") % 3 == 0

    pool.__class__ = MatchedRoleWithdrawal
    pool.withdraw = {"enabled": False}
    pool.role_withdrawals = []
    run_id = "136-matched-start"
    fact = r.capture_checkpoint(pool, run_id=run_id)
    pool.withdraw = {"enabled": True}
    veto = r.capture_checkpoint(pool, run_id=run_id)
    delta, = list(_diff(fact["payload"], veto["payload"]))
    operation, path, before, after = delta
    assert (operation, before, after) == ("replace", False, True)
    row = dict(op=operation, path=path, before_json=canonical_json(before), after_json=canonical_json(after))
    assert apply_delta(copy.deepcopy(fact["payload"]), row) == veto["payload"]

    arms = []
    for arm, cp in (("fact", fact), ("withdraw", veto)):
        machine = prior.f.restore(cp, lambda: fresh(MatchedRoleWithdrawal))
        assert r.capture_checkpoint(machine, run_id=cp["payload"]["run_id"]) == cp
        table, _ = capture_node_tables(machine, run_id=cp["payload"]["run_id"], tick=CUT)
        ids, matrix = memory_rows_to_matrix(table)
        assert [list(cells) for cells in matrix] == [n[3] for n in r.ns(machine)]
        assert matrix[ids.index(6)][60:62] == (0, 1)
        assert r.capture_checkpoint(machine, run_id=cp["payload"]["run_id"]) == cp
        arms.append((arm, cp, machine))
    return factual, old_events, reference_offsets, row, arms


def main():
    factual, old_events, reference_offsets, row, arms = prepare()
    OUT.mkdir(exist_ok=False)
    (OUT / "start-delta.json").write_text(json.dumps(row) + "\n")
    for arm, cp, machine in arms:
        target = OUT / arm
        target.mkdir()
        r.write_checkpoint(target / "start.json", cp)
        offsets = {key: len(rows) for key, rows in r.logs(machine).items()}
        with (target / "attempts.jsonl").open("x", buffering=1) as ledger, \
                gzip.open(target / "states.jsonl.gz", "wt") as states:
            for tick in range(CUT + 1, END + 1):
                print(r.enc(["attempt", tick]), file=ledger)
                machine.step(tick)
                print(r.enc(["done", tick]), file=ledger)
                rows = r.ns(machine)
                if arm == "fact" or tick < TARGET:
                    assert rows == factual[tick], (arm, tick)
                print(r.enc([tick, rows]), file=states)
                if tick == TARGET:
                    assert len(machine.role_withdrawals) == (1 if arm == "withdraw" else 0), arm
                    next_node, = [node for node in rows if node[0] == 6]
                    assert next_node[3][61] == (1 if arm == "withdraw" else 0), arm
        logs = {k: v[offsets[k]:] for k, v in r.logs(machine).items()}
        if arm == "fact":
            for k, i in reference_offsets.items():
                reference = old_events[k]
                assert json.loads(r.enc(logs[k])) == reference[i:i + len(logs[k])], k
            assert not machine.role_withdrawals
        else:
            assert len(machine.role_withdrawals) == 1
        with gzip.open(target / "events.json.gz", "wt") as stream:
            stream.write(r.enc(logs))
        r.write_checkpoint(target / "end.json", r.capture_checkpoint(machine, run_id=f"136-{arm}-end"))
        print(arm, r.enc([b[:5] for b in logs["events"] if b[0] in ("ALLOC", "BIRTH")]), flush=True)
    (OUT / "SHA256SUMS").write_text("".join(
        f"{r.H(file)}  {file.relative_to(OUT)}\n"
        for file in sorted(OUT.rglob("*")) if file.is_file()
    ))


if __name__ == "__main__":
    assert sys.flags.optimize == 0
    if sys.argv[1:] == ["--preflight"]:
        prepare()
        print("PASS exact start and single delta; zero machine steps")
    else:
        assert not sys.argv[1:]
        main()
