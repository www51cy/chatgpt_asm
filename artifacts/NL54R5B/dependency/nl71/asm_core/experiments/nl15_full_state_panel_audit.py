"""Full-state continuation panel for the locally reproducible U1 history.

The external V4.18-A report is not present as a frozen package in this
workspace.  This audit therefore uses the local ``u1_d`` history, whose
24,270/31,720/64,730 births are reproducible from tick zero, and labels it as
a local substitute.  It tests the prerequisite the report does not establish
locally: a snapshot/restore certificate for the causal state, followed by the
same A/B/C/FACT suffix panel.

The snapshot schema intentionally includes every ``Node`` slot and the
pool-level allocation, provenance, validation and lease state.  Observation
logs are cleared on both branches before continuation, so equality is not
obtained by copying the logs themselves.  No base machine parameter is
changed.
"""
from __future__ import annotations

import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core._bootstrap.node import Node
from asm_core.csv_export import write_bundle
from asm_core.experiments.han_switch_preloop_compare import MIDDLES, tape_for
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import coverage

PREFIX = "nl15_full_state_panel_"
ROOT = Path(__file__).resolve().parents[1] / "tests"
HORIZON = 4_000
HISTORY = "u1_d_local_substitute"
EXTERNAL_S6 = 84_110
SNAPSHOTS = (("S1", 24_271), ("S2", 31_721), ("S5", 64_731))
INPUTS = (
    ("A", "纸带连续读入，子代留下什么？"),
    ("B", "春风吹过田野，种子怎样生长？"),
    ("C", "甲乙丙丁"),
    ("FACT", None),
)
EXPECTED_BIRTHS = ((24_270, 0, 1, 1), (31_720, 1, 2, 2),
                   (38_387, 2, 3, 3), (51_532, 3, 4, 4),
                   (64_730, 4, 5, 5))
NODE_FIELDS = ("uid", "parent", "gen", "mem", "born", "live", "pc", "ptr",
               "reg", "child", "halt", "fault")
CONFIG_FIELDS = ("capacity", "budget", "mode", "ttl", "scheduler",
                 "scheduler_seed")
LIST_LOGS = ("events", "provenance", "branches", "trace", "flow_events",
             "copy_checks", "generic_writes", "selfwrites_all", "removed",
             "seal_band", "copy_writes", "writes", "stops", "held",
             "soft_events")
DICT_LOGS = ("uid_before", "uid_after")


def branch_id(label: str, input_label: str) -> str:
    return f"{HISTORY}:{label}:{input_label}"


def repeat_to(text: str, length: int) -> str:
    return (text * ((length + len(text) - 1) // len(text)))[:length]


def suffix_tape(base: str, tick: int, suffix: str) -> str:
    return base[:tick] + repeat_to(suffix, len(base) - tick)


def clear_observables(pool) -> None:
    for name in LIST_LOGS:
        if hasattr(pool, name):
            setattr(pool, name, [])
    for name in DICT_LOGS:
        if hasattr(pool, name):
            setattr(pool, name, {})
    pool.checked = 0
    if hasattr(pool, "pair_checked"):
        pool.pair_checked = 0
    pool.active_steps.clear()


def snapshot_state(pool) -> dict:
    return {
        "tick": pool._next_tick,
        "capacity": pool.capacity,
        "budget": pool.budget,
        "mode": pool.mode,
        "ttl": pool.ttl,
        "scheduler": pool.scheduler,
        "scheduler_seed": pool.scheduler_seed,
        "rng_state": [list(pool.rng.getstate()[1]), pool.rng.getstate()[2]],
        "nextid": pool.nextid,
        "founders": pool.founders,
        "nodes": [[list(getattr(node, field)) if field == "mem"
                   else getattr(node, field) for field in NODE_FIELDS]
                  for _, node in sorted(pool.nodes.items())],
        "parent_map": [[uid, *value]
                       for uid, value in sorted(pool.parent_map.items())],
        "reg_source": [[uid, dict(record)]
                       for uid, record in sorted(pool.reg_source.items())],
        "validated": [list(item) for item in sorted(pool.validated)],
        "leases": [[list(key), sorted(values)]
                   for key, values in sorted(pool.leases.items())],
        "alloc_band": [[uid, list(program)]
                       for uid, program in sorted(pool.alloc_band.items())],
    }


def state_sha(state: dict) -> str:
    return sha256(json.dumps(state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def restore_state(state: dict, tape: str) -> DriftProbe:
    pool = DriftProbe(tape)
    pool.nodes = {}
    for row in state["nodes"]:
        values = dict(zip(NODE_FIELDS, row))
        pool.nodes[values["uid"]] = Node(
            values["uid"], values["parent"], values["gen"], list(values["mem"]),
            values["born"], values["live"], values["pc"], values["ptr"],
            values["reg"], values["child"], values["halt"], values["fault"])
    pool.nextid = state["nextid"]
    pool.founders = state["founders"]
    pool.parent_map = {int(row[0]): tuple(row[1:]) for row in state["parent_map"]}
    pool.reg_source = {int(row[0]): dict(row[1]) for row in state["reg_source"]}
    pool.validated = {tuple(item) for item in state["validated"]}
    pool.leases = {tuple(key): set(values) for key, values in state["leases"]}
    pool.alloc_band = {int(uid): tuple(program)
                       for uid, program in state["alloc_band"]}
    pool._next_tick = state["tick"]
    pool.rng.setstate((3, tuple(state["rng_state"][0]), state["rng_state"][1]))
    pool._ran = False
    pool._stepping = False
    clear_observables(pool)
    return pool


def causal_digest(pool) -> str:
    payload = {
        **{field: getattr(pool, field) for field in CONFIG_FIELDS},
        "rng_state": [list(pool.rng.getstate()[1]), pool.rng.getstate()[2]],
        "nodes": [[getattr(node, field) for field in NODE_FIELDS]
                  for _, node in sorted(pool.nodes.items())],
        "nextid": pool.nextid,
        "founders": pool.founders,
        "parent_map": [[uid, *value]
                       for uid, value in sorted(pool.parent_map.items())],
        "reg_source": [[uid, dict(record)]
                       for uid, record in sorted(pool.reg_source.items())],
        "validated": [list(item) for item in sorted(pool.validated)],
        "leases": [[list(key), sorted(values)]
                   for key, values in sorted(pool.leases.items())],
        "alloc_band": [[uid, list(program)]
                       for uid, program in sorted(pool.alloc_band.items())],
    }
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def event_digest(pool) -> str:
    payload = {
        name: getattr(pool, name)
        for name in ("events", "provenance", "branches", "trace", "flow_events",
                     "copy_checks", "generic_writes", "selfwrites_all",
                     "removed", "seal_band", "copy_writes")
    }
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                             default=list).encode()).hexdigest()


def run_branch(state: dict, tape: str, tick: int) -> DriftProbe:
    pool = restore_state(state, tape)
    for at in range(tick, tick + HORIZON):
        pool.step(at)
    return pool


def branch_metrics(pool, label: str, input_label: str, tick: int,
                   state: dict) -> tuple[dict, list[dict]]:
    births = [event for event in pool.events if event[0] == "BIRTH"]
    program_copies = [write for write in pool.copy_writes if write["address"] >= 48]
    self_program = [write for write in pool.selfwrites_all if write["ptr"] >= 48]
    gate_program = [write for write in pool.generic_writes
                    if write["address"] >= 48 and write.get("changed")]
    birth_rows = []
    for event in births:
        _, seal, parent, child, generation, program = event
        birth_rows.append(dict(
            run_id=branch_id(label, input_label), snapshot=label,
            input=input_label, tick=seal, uid=child,
            parent=parent, child=child, generation=generation,
            coverage=coverage(pool, child, parent, seal, program),
            program_diff=(sum(left != right for left, right in zip(
                pool.uid_before.get((seal, parent), b""), program))
                if len(pool.uid_before.get((seal, parent), b"")) == 44 else None)))
    row = dict(
        run_id=branch_id(label, input_label), snapshot=label,
        input=input_label, tick=tick,
        external_s6_reproduced=int(tick == EXTERNAL_S6),
        start_nodes=len(state["nodes"]),
        start_live=sum(bool(values[NODE_FIELDS.index("live")])
                       for values in state["nodes"]),
        start_pending=sum(not bool(values[NODE_FIELDS.index("live")])
                          and values[NODE_FIELDS.index("child")] == -1
                          for values in state["nodes"]),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
        active_steps=sum(pool.active_steps.values()),
        child_program_writes=len(program_copies),
        self_program_writes=len(self_program),
        gate_program_changes=len(gate_program),
        distinct_child_program_addresses=len({write["address"] for write in program_copies}),
        births=len(births),
        births_44=sum(row["coverage"] == 44 for row in birth_rows),
        birth_ticks="|".join(str(event[1]) for event in births),
        birth_uids="|".join(str(event[3]) for event in births),
        node_faults=sum(node.fault for node in pool.nodes.values()),
    )
    return row, birth_rows


def capture_base():
    tape = tape_for(MIDDLES["D"])
    pool = DriftProbe(tape)
    captures = {}
    max_tick = max(tick for _, tick in SNAPSHOTS)
    for tick in range(max_tick):
        pool.step(tick)
        if tick + 1 in {value for _, value in SNAPSHOTS}:
            label = next(name for name, value in SNAPSHOTS if value == tick + 1)
            state = json.loads(json.dumps(snapshot_state(pool)))
            captures[label] = dict(state=state, direct=deepcopy(pool))
    births = [event for event in pool.events if event[0] == "BIRTH"]
    actual = [(event[1], event[2], event[3], event[4]) for event in births]
    assert actual == list(EXPECTED_BIRTHS), actual
    return tape, captures, births


def main():
    tape, captures, base_births = capture_base()
    certificates, runs, births = [], [], []
    snapshot_rows = []
    for label, tick in SNAPSHOTS:
        state = captures[label]["state"]
        direct = captures[label]["direct"]
        clear_observables(direct)
        restored = restore_state(state, tape)
        before_state_same = causal_digest(direct) == causal_digest(restored)
        for at in range(tick, tick + HORIZON):
            direct.step(at)
            restored.step(at)
        direct_state = causal_digest(direct)
        restored_state = causal_digest(restored)
        direct_events = event_digest(direct)
        restored_events = event_digest(restored)
        certificate = dict(
            run_id=branch_id(label, "A"), snapshot=label, tick=tick, uid=0,
            snapshot_sha=state_sha(state), state_before_same=int(before_state_same),
            direct_state_sha=direct_state, restored_state_sha=restored_state,
            direct_events_sha=direct_events, restored_events_sha=restored_events,
            state_same=int(direct_state == restored_state),
            events_same=int(direct_events == restored_events),
            certificate_ok=int(before_state_same and direct_state == restored_state
                               and direct_events == restored_events),
            nodes=len(state["nodes"]),
            nextid=state["nextid"],
            reg_source_entries=len(state["reg_source"]),
            validated_entries=len(state["validated"]),
            lease_entries=len(state["leases"]),
            alloc_band_entries=len(state["alloc_band"]),
        )
        certificates.append(certificate)
        snapshot_rows.append(dict(
            run_id=branch_id(label, "A"), snapshot=label, tick=tick, uid=0,
            snapshot_sha=certificate["snapshot_sha"], nodes=certificate["nodes"],
            nextid=certificate["nextid"], reg_source_entries=certificate["reg_source_entries"],
            validated_entries=certificate["validated_entries"],
            lease_entries=certificate["lease_entries"],
            alloc_band_entries=certificate["alloc_band_entries"],
            external_s6_reproduced=int(tick == EXTERNAL_S6)))
        for input_label, suffix in INPUTS:
            branch_tape = tape if suffix is None else suffix_tape(tape, tick, suffix)
            branch = run_branch(state, branch_tape, tick)
            row, branch_births = branch_metrics(branch, label, input_label,
                                                tick, state)
            runs.append(row)
            births.extend(branch_births)
    assert all(row["certificate_ok"] == 1 for row in certificates)
    assert len(runs) == len(SNAPSHOTS) * len(INPUTS)
    assert not any(row["external_s6_reproduced"] for row in runs)
    assert any(row["snapshot"] == "S2" and row["input"] == "B"
               and row["birth_ticks"] == "35462" and row["births_44"] == 1
               for row in runs)
    runs.sort(key=lambda row: (row["snapshot"], row["input"]))
    certificates.sort(key=lambda row: row["snapshot"])
    births.sort(key=lambda row: (row["snapshot"], row["input"], row["tick"]))
    snapshot_rows.sort(key=lambda row: row["snapshot"])
    write_bundle(ROOT, dict(runs=runs, tables={
        "certificates": dict(columns=list(certificates[0]), rows=certificates),
        "snapshots": dict(columns=list(snapshot_rows[0]), rows=snapshot_rows),
        "births": dict(columns=list(births[0]) if births else
                       ["run_id", "snapshot", "input", "tick", "uid"],
                       rows=births),
    }), prefix=PREFIX)
    print(json.dumps(dict(certificates=certificates, runs=runs), ensure_ascii=False,
                     sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
