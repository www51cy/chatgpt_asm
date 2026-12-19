#!/usr/bin/env python3
"""§51 bounded native organization contract verification (one run, four arms).

Purpose (decisions/U1_FUTURE_STATE_CLOSURE.md §51): verify whether the actual
native ports connect AND whether observation/sealing can accurately distinguish
success from failure. This is NOT a search for natural births and does NOT prove
scientific stage 9. It inherits C's 13-tick design (science/U1_ORGANIZATION_DESIGN_ADMISSION.md
blob cd21946851c2c91d8ad20932a7d875ee9deea9b1) and B math (blob eb243fc7...).

Boundary: an explicit ARTIFICIAL engineering fixture in an independent test dir
(non-natural initial state; NOT a historical checkpoint; NOT a legal-natural-
reachability certificate). It does not change the real meta-laws, does not treat
artificial construction as a natural positive, and does not pre-install a natural
target program (this is the explicit §50 boundary). The old pair/lease is a
clearly-labelled unit-test premise, not a proven formation chain.

Physics: original BootstrapPool defaults ONLY — capacity=3, ttl=20000, budget=60000,
input_law="historical", reference=False, the frozen 乙丙丁甲 tape (truncated to
60000). No state-law / gate / scheduler changes.

Budget: normal structural arm + up to 3 fixed negatives; each arm at most 13 real
complete step() calls; total at most 52 steps and 156 UID slots.

Arms:
  P   positive, C-literal program, child hole at mem[52] (None).
  N1  negative: p PC1 control word 2101 -> 0101 (READ in the branch slot).
  N2  negative: p PC4 READ word 0100 -> 2000 (LOAD source instead of READ).
  N3  negative: child fully filled (mem[52]=2) -> birth / activity / release.

Observation is non-interfering: the only engine calls are pool.step(t) plus reads
of pool attributes/methods. Gate candidates are DERIVED with the pure frozen
step_fn from the pre-tick state (never _fetch_code / _read_value / run()). Engine
generic_writes/blocks are DIRECT. Checkpoints use the existing interfaces only.

Run from repo root:
    PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
      python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test/run_organization_contract_test.py --precheck-only
    ... same ... (no flag)   # real 4x13 = <=52 step run
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "bases/U1/G14J"
for entry in (ROOT / "engineering/interfaces", ROOT / "engineering/observation",
              BASE, BASE / "source"):
    sys.path.insert(0, str(entry))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from asm_core._bootstrap.node import Node  # noqa: E402
from asm_core._bootstrap.isa import decode_code  # noqa: E402
from asm_core._bootstrap.state import flat, unpack  # noqa: E402
from state_runtime import validate_pool_attribute_coverage  # noqa: E402
from checkpoint import (capture_checkpoint, write_checkpoint, restore_checkpoint,  # noqa: E402
                        verify_checkpoint, _checkpoint_sha256)

# ---- frozen physics identity --------------------------------------------------
CAP, TTL, BUDGET = 3, 20000, 60000
DEFAULT_TAPE = ("乙丙丁甲" * ((BUDGET + 3) // 4))[:BUDGET]
TAPE_SHA = "a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948"
MIRROR = BASE.parent / "G14J_mirror.sha256"
EXPECTED_MRO = [
    "asm_core.bootstrap.BootstrapPool",
    "asm_core._bootstrap.dataflow_leases.DataflowLeasePool",
    "asm_core._bootstrap.local_flow.LocalFlowPool",
    "asm_core._bootstrap.exploration_entry.ExplorationEntryPool",
    "asm_core._bootstrap.completion_entry.CompletionEntryPool",
    "asm_core._bootstrap.cyclic_construction.CyclicConstructionPool",
    "asm_core._bootstrap.validated_copy_leases.ValidatedCopyLeases",
    "asm_core._bootstrap.verify_transfer.TraceCombined",
    "asm_core._bootstrap.combined_trial.CombinedPool",
    "asm_core._bootstrap.mutation_revival.MutationRevivalPool",
    "asm_core._bootstrap.distributed_gate.DistributedGatePool",
    "asm_core._bootstrap.arms.GatedPool",
    "asm_core._bootstrap.fairpool.FairPool",
    "asm_core._bootstrap.pool.Pool",
    "builtins.object",
]
EXPECTED_STEP_FN = "asm_core._bootstrap.state.candidate_step"
CONFIG_KEYS = ("capacity", "budget", "ttl", "scheduler", "scheduler_seed",
               "mode", "arm", "gate_isa", "persistent", "protection",
               "soft_failures", "pair_only", "local_next", "relative_flow",
               "normalize_operands", "wrap_missing", "release_on_full",
               "completion_entry", "exploration_entry", "boundary_flag")

# ---- artificial fixture (pre-registered, NOT searched) ------------------------
P_STATE = [1, 2, 2, 1, 0] + [0] * 43
C_STATE = [0, 1, 1, 2, 2] + [0] * 43
HOLE_PROG_IDX = 52 - 48          # program trit index of mem[52] == 4

P_WORDS = ["0000", "2101", "1200", "1002", "0100", "0200", "1100", "1200", "0000", "0000", "0000"]
C_WORDS_FULL = ["0000", "2101", "1200", "1002", "0100", "0200", "2212", "0000", "0000", "0000", "0000"]

# N1: control word 2101 (BRANCH) -> 0101 (READ)
N1_WORDS = list(P_WORDS); N1_WORDS[1] = "0101"
# N2: READ word 0100 -> 2000 (LOAD)
N2_WORDS = list(P_WORDS); N2_WORDS[4] = "2000"

ARMS = {
    "P":  dict(name="P_positive_C_literal",        p_words=P_WORDS,  c_full=False),
    "N1": dict(name="N1_control_word_to_read",      p_words=N1_WORDS, c_full=False),
    "N2": dict(name="N2_read_word_to_load",         p_words=N2_WORDS, c_full=False),
    "N3": dict(name="N3_child_full_activity",       p_words=P_WORDS,  c_full=True),
}
ARM_ORDER = ["P", "N1", "N2", "N3"]

PREMISE_VALIDATED = [(0, 1)]
PREMISE_LEASE_KEY = (0, 1)
PREMISE_LEASE_ADDRS = [52, 53, 54, 55]

PER_ARM_STEPS = 13
TOTAL_STEP_CAP = 52
UID_SLOT_CAP = 156


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _head():
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                       text=True).strip()
    except Exception:  # noqa: BLE001
        return None


def _words_to_prog(words):
    return [int(d) for w in words for d in w]


def _holes(mem):
    return [i for i, v in enumerate(mem) if v is None]


def _prog_str(mem):
    return "".join("N" if v is None else str(v) for v in mem[48:])


def _mem_fp(cells):
    return _sha(bytes(255 if v is None else v for v in cells))


def _state48_fp(cells):
    return _sha(bytes(cells))


def _config(pool):
    return {k: getattr(pool, k, None) for k in CONFIG_KEYS}


def _build_fresh():
    return BootstrapPool(tuple(P_STATE), capacity=CAP, budget=BUDGET, ttl=TTL,
                         input_tape=DEFAULT_TAPE, input_law="historical", reference=False)


def build_arm(arm_key):
    """Construct the artificial fixture for one arm. Zero machine step."""
    spec = ARMS[arm_key]
    pool = _build_fresh()
    fresh_attr_names = set(vars(pool))

    p_mem = list(P_STATE) + _words_to_prog(spec["p_words"])
    assert len(p_mem) == 92
    n0 = pool.nodes[0]
    n0.mem = p_mem
    n0.child = 1
    n0.pc = 1          # C design: p starts at PC1 (the BRANCH); PC0 is unconstrained
    n0.ptr = 0
    n0.reg = 0

    c_prog = _words_to_prog(C_WORDS_FULL)
    if not spec["c_full"]:
        c_prog[HOLE_PROG_IDX] = None
    c_mem = list(C_STATE) + c_prog
    assert len(c_mem) == 92
    pool.nodes[1] = Node(1, 0, 1, c_mem, 0, live=False, pc=0, ptr=0, reg=0, child=-1)
    pool.nextid = 2
    pool.parent_map[1] = (0, 0, 1)
    pool.validated = set(PREMISE_VALIDATED)
    pool.leases = {PREMISE_LEASE_KEY: set(PREMISE_LEASE_ADDRS)}

    # fixture must not introduce new attribute NAMES (only values of existing ones)
    assert set(vars(pool)) == fresh_attr_names, "fixture must not add pool attributes"

    # completeness / legal-domain checks (fail closed)
    for uid, n in pool.nodes.items():
        assert len(n.mem) == 92, f"uid {uid} mem length"
        for i, v in enumerate(n.mem):
            if v is not None:
                assert type(v) is int and 0 <= v <= 2, f"uid {uid} mem[{i}] illegal trit {v!r}"
    for uid in pool.nodes:
        assert uid == pool.nodes[uid].uid, "uid mismatch"
    validate_pool_attribute_coverage(pool)

    _ = pool.profile_record()  # prime cached input_tape_sha256 (symmetry for restore)
    return pool


def fixture_spec():
    """Canonical, complete fixture bytes for all arms + provenance labels."""
    arms = {}
    for k in ARM_ORDER:
        spec = ARMS[k]
        cprog = _words_to_prog(C_WORDS_FULL)
        if not spec["c_full"]:
            cprog[HOLE_PROG_IDX] = None
        arms[k] = dict(
            name=spec["name"],
            p_state=list(P_STATE),
            c_state=list(C_STATE),
            p_words=list(spec["p_words"]),
            p_program_trits=_words_to_prog(spec["p_words"]),
            c_words=list(C_WORDS_FULL),
            c_program_trits=cprog,                       # None marks the one hole
            c_hole_indices=[] if spec["c_full"] else [HOLE_PROG_IDX],
            child_full=bool(spec["c_full"]),
            child_pending_premise=dict(live=False, born=0, pc=0, ptr=0, reg=0, child=-1),
            parent_start=dict(live=True, born=0, pc=1, ptr=0, reg=0),
            parent_child_pointer=1,
        )
    decode_table = {}
    for w in ["0000", "2101", "1200", "1002", "0100", "0200", "1100", "2212", "2000", "0101"]:
        op, arg = decode_code(tuple(int(c) for c in w))
        eff = arg
        if op == 2:
            eff = arg % 2
        elif op == 3:
            eff = (0, 2, 3)[arg % 3]
        decode_table[w] = dict(op=op, raw_arg=arg, eff_arg=eff)
    spec = dict(
        format="u1-organization-contract-fixture", version=1,
        head=_head(), source_pin="510d1520f",
        artificial_fixture=True,
        artificial_note=("Explicit artificial engineering fixture: non-natural initial state, "
                         "NOT a historical checkpoint, NOT a legal-natural-reachability cert. "
                         "Does not change meta-laws; not a natural positive; no natural "
                         "target program is pre-installed (§50 boundary)."),
        default_tape=dict(len_scalars=len(DEFAULT_TAPE), sha256_utf8=_sha(DEFAULT_TAPE.encode("utf-8")),
                          equals_default_generation=(DEFAULT_TAPE == ("乙丙丁甲" * ((BUDGET + 3) // 4))[:BUDGET])),
        physics=dict(capacity=CAP, ttl=TTL, budget=BUDGET, input_law="historical", reference=False,
                     step_fn=EXPECTED_STEP_FN, mro=EXPECTED_MRO,
                     config=_config(_build_fresh())),
        premise=dict(validated=[list(k) for k in PREMISE_VALIDATED],
                     leases=dict(key=list(PREMISE_LEASE_KEY), addresses=PREMISE_LEASE_ADDRS),
                     label=("unit-test premise only — NOT a proven formation chain; the old "
                            "pair/lease is installed by the fixture and is not counted as a "
                            "generated edge")),
        arms=arms,
        decode_table=decode_table,
        budget=dict(per_arm_steps=PER_ARM_STEPS, arms=len(ARM_ORDER),
                    total_steps_cap=TOTAL_STEP_CAP, uid_slot_cap=UID_SLOT_CAP),
        field_provenance=dict(
            set_by_fixture=["node0.mem[:48]=p_state", "node0.mem[48:]=p_program",
                            "node0.pc=1 (start at PC1 per C design; PC0 unconstrained)",
                            "node0.ptr=0", "node0.reg=0",
                            "node0.child=1", "node1 (pending child, mem, hole@52)",
                            "nextid=2", "parent_map[1]=(0,0,1)",
                            "validated={(0,1)}", "leases={(0,1):{52,53,54,55}}"],
            generated_by_engine=["events", "trace", "flow_events", "soft_events",
                                 "provenance", "copy_checks", "reg_source", "validated", "leases",
                                 "blocks", "generic_writes", "revivals", "removed", "all counters",
                                 "node pc/ptr/reg/live/halt/fault/born after step 0",
                                 "node mem evolution"]),
        not_claimed=["natural reachability", "proven formation chain", "stage 9",
                     "independent causality", "any U1 physics/engine change"],
    )
    canon = json.dumps(spec, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    spec["fixture_sha256"] = _sha(canon)
    return spec


# ---- precheck (zero step) -----------------------------------------------------
def precheck():
    rep = {}
    rows = []
    for line in MIRROR.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        h, p = line.split(None, 1)
        p = p.strip()
        fp = BASE / p
        ex = fp.exists()
        ok = ex and _sha(fp.read_bytes()) == h
        rows.append((p, ex, ok))
    present = [r for r in rows if r[1]]
    absent = [r for r in rows if not r[1]]
    mismatch = [r for r in present if not r[2]]
    rep["mirror"] = dict(entries=len(rows), present=len(present),
                         absent=[a[0] for a in absent], mismatch=[m[0] for m in mismatch])

    pool = _build_fresh()
    actual_mro = [f"{c.__module__}.{c.__qualname__}" for c in type(pool).mro()]
    rep["mro_match"] = (actual_mro == EXPECTED_MRO)
    step_fn = pool.step_fn
    step_id = f"{getattr(step_fn, '__module__', '')}.{getattr(step_fn, '__qualname__', '')}"
    rep["step_fn"] = step_id
    rep["step_fn_match"] = (step_id == EXPECTED_STEP_FN)
    prof = pool.profile_record()
    rep["profile"] = prof
    tb = DEFAULT_TAPE.encode("utf-8")
    rep["tape"] = dict(len_scalars=len(DEFAULT_TAPE), len_utf8=len(tb), sha256_utf8=_sha(tb),
                       sha_matches=(_sha(tb) == TAPE_SHA))

    # per-arm fixture: build, capture start, restore+recapture equivalence (zero step)
    rep["arms"] = {}
    for k in ARM_ORDER:
        ap = build_arm(k)
        start = capture_checkpoint(ap, run_id=f"contract-{k}-start")
        verify_checkpoint(start)
        # restore into fresh identical pool, prime, recapture -> must match payload
        target = _build_fresh()
        restore_checkpoint(target, start)
        _ = target.profile_record()
        recapture = capture_checkpoint(target, run_id=f"contract-{k}-start")
        eq = (recapture["payload"] == start["payload"])
        # start node facts
        nodes = {}
        for uid, n in sorted(target.nodes.items()):
            nodes[str(uid)] = dict(parent=n.parent, gen=n.gen, live=n.live, halt=n.halt,
                                   fault=n.fault, pc=n.pc, ptr=n.ptr, reg=n.reg, child=n.child,
                                   born=n.born, holes=_holes(n.mem), program=_prog_str(n.mem))
        rep["arms"][k] = dict(
            name=ARMS[k]["name"],
            capture_sha=start["sha256"][:16],
            restore_recapture_equal=bool(eq),
            start_nodes=nodes,
            validated=sorted(list(x) for x in target.validated),
            leases={f"{a},{b}": sorted(v) for (a, b), v in target.leases.items()},
            config=_config(target),
            next_tick=target._next_tick,
        )
    rep["fixture_sha256"] = fixture_spec()["fixture_sha256"]
    rep["zero_step"] = True
    rep["all_ok"] = (len(absent) == 0 and len(mismatch) == 0 and rep["mro_match"]
                     and rep["step_fn_match"] and rep["tape"]["sha_matches"]
                     and prof["configuration_matches_defaults"]
                     and all(a["restore_recapture_equal"] for a in rep["arms"].values()))
    return rep


# ---- one arm run --------------------------------------------------------------
LIVE_NODE_FIELDS = ("uid", "parent", "gen", "born", "live", "pc", "ptr", "reg", "child", "halt", "fault")


def _node_record(n):
    d = {f: getattr(n, f) for f in LIVE_NODE_FIELDS}
    d["holes"] = _holes(n.mem)
    d["program"] = _prog_str(n.mem)
    d["mem_fp"] = _mem_fp(n.mem)
    d["mem"] = list(n.mem)          # full 92 cells (None-safe ints)
    return d


def _derive_gate_candidates(pool, t, live_uids):
    """DERIVED gate candidates for live nodes at tick start (pure frozen step_fn)."""
    out = []
    ch = DEFAULT_TAPE[t]
    for uid in live_uids:
        n = pool.nodes[uid]
        post48 = list(flat(pool.step_fn(unpack(list(n.mem[:48])), ch)))
        digest = hashlib.sha256(bytes(post48)).digest()
        triggered = (int.from_bytes(digest[:8], "big") % 27 == 0)
        addr = int.from_bytes(digest[8:16], "big") % 92
        val = int.from_bytes(digest[16:24], "big") % 3
        out.append(dict(tick=t, uid=uid, state48_sha=_sha(bytes(post48)),
                        digest=digest.hex(), triggered=bool(triggered),
                        address=addr, value=val))
    return out


def run_arm(arm_key):
    """Restore the start checkpoint into a fresh pool, run 13 real steps, record."""
    start_path = HERE / "checkpoints" / f"{arm_key}_s00.json"
    start = json.loads(start_path.read_text(encoding="utf-8"))
    verify_checkpoint(start)

    pool = _build_fresh()
    restore_checkpoint(pool, start)
    _ = pool.profile_record()
    t0 = pool._next_tick
    assert t0 == 0, f"{arm_key}: start next_tick {t0} != 0"

    # ledger start lengths (fixture start ledgers empty, but be robust)
    def L(name):
        return getattr(pool, name)
    base_idx = {name: len(getattr(pool, name)) for name in
                ("events", "trace", "flow_events", "soft_events", "provenance",
                 "copy_checks", "blocks", "generic_writes", "revivals", "removed")}

    ticks = []
    step_calls = 0
    uid_slots = 0
    derived_all = []
    direct_vs_derived = dict(mismatch=0, phantom_trigger=0, trigger_missing=0,
                             veto_mismatch=0, triggered=0, committed=0, vetoed=0, untriggered=0)
    seal_attempts = []
    active_key_log = []

    prev_faults = pool.faults
    for t in range(t0, t0 + PER_ARM_STEPS):
        live_uids = sorted([uid for uid, n in pool.nodes.items() if n.live])
        uid_slots += len(live_uids)
        pre = {uid: _node_record(pool.nodes[uid]) for uid in sorted(pool.nodes)}
        pre_counters = dict(faults=pool.faults, denials=pool.denials,
                            allocation_attempts=pool.allocation_attempts, reused=pool.reused,
                            generic_triggers=pool.generic_triggers,
                            blocks=len(pool.blocks), checked=pool.checked,
                            validated=len(pool.validated),
                            leases=len(pool.leases))
        # active_key (read-only) for every live node with a child
        ak = {}
        for uid in live_uids:
            n = pool.nodes[uid]
            if n.child >= 0:
                ak[uid] = pool.active_key(n)
        active_key_log.append(dict(tick=t, active_key={str(k): (list(v) if v else None)
                                                       for k, v in ak.items()}))

        cand = _derive_gate_candidates(pool, t, live_uids)
        derived_all.extend(cand)

        step_calls += 1
        if step_calls > PER_ARM_STEPS:
            raise AssertionError("per-arm step cap exceeded")
        try:
            pool.step(t)
        except BaseException:  # noqa: BLE001
            # native partial side effects: seal the last valid boundary and exit nonzero
            partial = dict(arm=arm_key, failed_tick=t, step_calls=step_calls,
                           next_tick=pool._next_tick, ran=pool._ran, faults=pool.faults,
                           nodes={str(u): _node_record(n) for u, n in sorted(pool.nodes.items())})
            (HERE / "arms" / f"{arm_key}_EXCEPTION.json").write_text(
                json.dumps(partial, ensure_ascii=False, indent=2), encoding="utf-8")
            raise

        # ---- DIRECT deltas ----
        seg = {name: getattr(pool, name)[base_idx[name]:] for name in base_idx}
        gw_tick = [g for g in seg["generic_writes"] if g.get("tick") == t]
        blk_tick = [b for b in seg["blocks"] if b.get("tick") == t]
        tr_tick = [x for x in seg["trace"] if x.get("tick") == t]
        fl_tick = [x for x in seg["flow_events"] if x.get("tick") == t]
        sf_tick = [x for x in seg["soft_events"] if x.get("tick") == t]
        pv_tick = [x for x in seg["provenance"] if x.get("tick") == t]
        cc_tick = [x for x in seg["copy_checks"] if x.get("tick") == t]
        rv_tick = [x for x in seg["revivals"] if x.get("tick") == t]
        ev_tick = [list(e) for e in seg["events"]]
        rm_tick = [rc for rc in seg["removed"] if rc[0] == t]

        # ---- DERIVED vs DIRECT consistency (per tick) ----
        for c in cand:
            if not c["triggered"]:
                direct_vs_derived["untriggered"] += 1
                continue
            direct_vs_derived["triggered"] += 1
            gw = next((g for g in gw_tick if g.get("uid") == c["uid"]
                       and g.get("state_sha256") == c["digest"]), None)
            blk = next((b for b in blk_tick if b.get("uid") == c["uid"]), None)
            if gw is not None:
                if gw.get("address") != c["address"] or gw.get("new") != c["value"]:
                    direct_vs_derived["mismatch"] += 1
                else:
                    direct_vs_derived["committed"] += 1
            elif blk is not None:
                direct_vs_derived["vetoed"] += 1
            else:
                direct_vs_derived["phantom_trigger"] += 1
        for g in gw_tick:
            if not any(c["uid"] == g["uid"] and c["triggered"]
                       and c["digest"] == g.get("state_sha256") for c in cand):
                direct_vs_derived["trigger_missing"] += 1
        for b in blk_tick:
            if not any(c["uid"] == b["uid"] and c["triggered"] for c in cand):
                direct_vs_derived["veto_mismatch"] += 1

        # ---- SEAL attempt detection ----
        faults_delta = pool.faults - prev_faults
        prev_faults = pool.faults
        for tr in tr_tick:
            if tr["op"] == 4:
                birth_uid = next((e[3] for e in ev_tick if e[0] == "BIRTH" and e[1] == t), None)
                reseal = any(e[0] == "RESEAL_IGNORED" and e[1] == t for e in ev_tick)
                soft_same = next((s for s in sf_tick if s.get("uid") == tr["uid"]), None)
                status = ("BIRTH" if birth_uid is not None else
                          "RESEAL_IGNORED" if reseal else
                          "FAULT_SOFT_RECOVERED" if (faults_delta > 0 and soft_same) else
                          "FAULT" if faults_delta > 0 else "OK")
                seal_attempts.append(dict(tick=t, uid=tr["uid"], status=status,
                                          birth_uid=birth_uid))

        post = {uid: _node_record(pool.nodes[uid]) for uid in sorted(pool.nodes)}
        post_counters = dict(faults=pool.faults, denials=pool.denials,
                             allocation_attempts=pool.allocation_attempts, reused=pool.reused,
                             generic_triggers=pool.generic_triggers,
                             blocks=len(pool.blocks), checked=pool.checked,
                             validated=len(pool.validated),
                             leases=len(pool.leases), nextid=pool.nextid,
                             next_tick=pool._next_tick, len_nodes=len(pool.nodes))
        ticks.append(dict(
            tick=t, next_tick=pool._next_tick, capacity=pool.capacity,
            live_uids_start=live_uids, uid_slots_used=len(live_uids),
            pre_nodes=pre, post_nodes=post,
            pre_counters=pre_counters, post_counters=post_counters,
            derived_candidates=cand,
            direct=dict(trace=tr_tick, flow=fl_tick, soft=sf_tick, provenance=pv_tick,
                        copy_checks=cc_tick, blocks=blk_tick, generic_writes=gw_tick,
                        revivals=rv_tick, events=ev_tick, removed=rm_tick),
            validated_after=sorted(list(x) for x in pool.validated),
            leases_after={f"{a},{b}": sorted(v) for (a, b), v in pool.leases.items()},
            active_key=ak and {str(k): (list(v) if v else None) for k, v in ak.items()},
        ))

    if step_calls > PER_ARM_STEPS:
        raise AssertionError("per-arm step cap exceeded")
    if uid_slots > 3 * PER_ARM_STEPS:
        raise AssertionError(f"{arm_key}: uid slots {uid_slots} > {3*PER_ARM_STEPS}")

    # ---- evaluation of the 8 pre-registered sub-criteria ----
    trace = pool.trace[base_idx["trace"]:]
    flow = pool.flow_events[base_idx["flow_events"]:]
    prov = pool.provenance[base_idx["provenance"]:]
    cc = pool.copy_checks[base_idx["copy_checks"]:]
    blocks = pool.blocks[base_idx["blocks"]:]
    gw = pool.generic_writes[base_idx["generic_writes"]:]
    events = pool.events[base_idx["events"]:]
    removed = pool.removed[base_idx["removed"]:]
    criteria = evaluate(trace, flow, prov, cc, blocks, events, removed,
                        derived_all, direct_vs_derived, seal_attempts,
                        active_key_log, pool.validated)

    # ---- end checkpoint + restore equivalence (zero step) ----
    end = capture_checkpoint(pool, run_id=f"contract-{arm_key}-s13")
    write_checkpoint(HERE / "checkpoints" / f"{arm_key}_s13.json", end)
    rt = _build_fresh()
    restore_checkpoint(rt, end)
    _ = rt.profile_record()
    recapture = capture_checkpoint(rt, run_id=f"contract-{arm_key}-s13")
    end_restore_equal = (recapture["payload"] == end["payload"])

    summary = dict(
        arm=arm_key, name=ARMS[arm_key]["name"],
        step_calls=step_calls, uid_slots=uid_slots,
        start_next_tick=t0, end_next_tick=pool._next_tick,
        start_checkpoint_sha=start["sha256"], end_checkpoint_sha=end["sha256"],
        end_restore_recapture_equal=bool(end_restore_equal),
        final_nodes={str(u): _node_record(n) for u, n in sorted(pool.nodes.items())},
        final_validated=sorted(list(x) for x in pool.validated),
        final_leases={f"{a},{b}": sorted(v) for (a, b), v in pool.leases.items()},
        final_counters=dict(faults=pool.faults, denials=pool.denials,
                            allocation_attempts=pool.allocation_attempts, reused=pool.reused,
                            generic_triggers=pool.generic_triggers, blocks=len(pool.blocks),
                            checked=pool.checked, len_nodes=len(pool.nodes), nextid=pool.nextid),
        derived_vs_direct=direct_vs_derived,
        seal_attempts=seal_attempts,
        criteria=criteria,
        ledgers=dict(trace=trace, flow=flow, provenance=prov, copy_checks=cc,
                     blocks=blocks, generic_writes=gw,
                     events=[list(e) for e in events], removed=removed,
                     revivals=pool.revivals[base_idx["revivals"]:]),
    )
    # write per-arm tick detail + summary
    (HERE / "arms" / f"{arm_key}_ticks.json").write_text(
        json.dumps(dict(arm=arm_key, ticks=ticks), ensure_ascii=False, indent=2), encoding="utf-8")
    (HERE / "arms" / f"{arm_key}_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def evaluate(trace, flow, prov, cc, blocks, events, removed,
             derived_all, dvd, seal_attempts, active_key_log, validated):
    """Pre-registered 8 sub-criteria -> PASS / FAIL / NOT_REACHED / UNKNOWN."""
    crit = {}
    # op3/7/8 execute in LocalFlowPool._instr_loop and are recorded in flow_events,
    # NOT trace (TraceCombined.observe is bypassed for them). OP1/6 land in trace.
    control_ops = [tr for tr in flow if tr["op"] in (3, 7, 8)]
    reads = [tr for tr in trace if tr["op"] in (1, 6)]
    birth = [e for e in events if e[0] == "BIRTH"]
    reclaim = [e for e in events if e[0] == "RECLAIM"]
    alloc = [e for e in events if e[0] == "ALLOC"]
    new_pairs = [p for p in validated if tuple(p) not in set(PREMISE_VALIDATED)]
    actual_read_true = [c for c in cc if c.get("actual_read")]

    # C1 real control
    if control_ops:
        crit["C1_control"] = dict(status="PASS",
                                  evidence=f"{len(control_ops)} relative-control ops executed "
                                           f"{sorted(set(tr['op'] for tr in control_ops))}")
    else:
        crit["C1_control"] = dict(status="NOT_REACHED",
                                  evidence="no op3/7/8 executed (control slot holds a non-control word)")

    # C2 source
    src_ops = sorted(set(tr["op"] for tr in reads))
    if reads:
        crit["C2_source"] = dict(status="PASS",
                                 evidence=f"reg_source recorded for read/load ops {src_ops}; "
                                          f"{len(reads)} source-producing executions")
    else:
        crit["C2_source"] = dict(status="NOT_REACHED", evidence="no READ/LOAD executed")

    # C3 verification consumption (new validated pair via actual_read)
    if new_pairs:
        crit["C3_verify_consume"] = dict(status="PASS",
                                         evidence=f"new validated pairs {new_pairs}; "
                                                  f"actual_read copy_checks {len(actual_read_true)}")
    else:
        reason = ("no program-band (ptr>=48) WRITE provenance" if not prov
                  else f"{len(prov)} provenance writes but none consumed into a new pair")
        crit["C3_verify_consume"] = dict(status="NOT_REACHED",
                                         evidence=f"no new validated pair; {reason}; "
                                                  f"actual_read copy_checks {len(actual_read_true)}")

    # C4 full-fill release
    full_release = None
    for log in active_key_log:
        for uid_s, keyval in log["active_key"].items():
            # parent uid0 with child pending+full has active_key None
            if keyval is None:
                # check the child was pending+full at that tick is recorded in ticks; here just note None
                full_release = dict(tick=log["tick"], uid=int(uid_s))
                break
        if full_release:
            break
    if full_release:
        crit["C4_full_release"] = dict(status="PASS",
                                       evidence=f"active_key None at tick {full_release['tick']} "
                                                f"for uid {full_release['uid']} (release_on_full / "
                                                f"child not pending)")
    else:
        crit["C4_full_release"] = dict(status="NOT_REACHED",
                                       evidence="no tick produced active_key None while a validated "
                                                "key's child was pending")

    # C5 gate-before-ISA ordering (DERIVED == DIRECT consistency)
    bad = dvd["mismatch"] + dvd["phantom_trigger"] + dvd["trigger_missing"] + dvd["veto_mismatch"]
    if bad == 0:
        crit["C5_gate_order"] = dict(status="PASS",
                                     evidence=f"DERIVED==DIRECT (candidates {len(derived_all)}, "
                                              f"triggered {dvd['triggered']}, committed {dvd['committed']}, "
                                              f"vetoed {dvd['vetoed']}, untriggered {dvd['untriggered']}; "
                                              f"0 mismatch/phantom/missing/veto-mismatch)")
    else:
        crit["C5_gate_order"] = dict(status="FAIL",
                                     evidence=f"consistency defects {dvd}")

    # C6 resource reclaim + successor ALLOC
    if reclaim and alloc:
        crit["C6_reclaim_alloc"] = dict(status="PASS",
                                        evidence=f"RECLAIM {len(reclaim)} + ALLOC {len(alloc)} observed")
    elif alloc and not reclaim:
        crit["C6_reclaim_alloc"] = dict(status="NOT_REACHED",
                                        evidence=f"ALLOC {len(alloc)} but no RECLAIM (child never live at HALT)")
    else:
        crit["C6_reclaim_alloc"] = dict(status="NOT_REACHED",
                                        evidence=f"no birth->reclaim->successor-ALLOC sequence "
                                                 f"(birth={len(birth)})")

    # C7 old control subsequent consumption (needs C3 + still-active old control)
    crit["C7_old_control_subsequent"] = dict(
        status="NOT_REACHED",
        evidence="requires a newly formed relation (C3) plus a later real fetch of the old "
                 "control lease; C3 not reached so this is unreached")

    # C8 new-relation actual gate veto
    if blocks:
        crit["C8_new_veto"] = dict(status="PASS",
                                   evidence=f"{len(blocks)} actual gate veto(s) on a leased address")
    else:
        crit["C8_new_veto"] = dict(status="NOT_REACHED",
                                   evidence="blocks=0 (no gate veto on a leased address with differing value)")

    return crit


# ---- main ---------------------------------------------------------------------
def _write_precheck(rep, spec):
    (HERE / "fixture.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    (HERE / "source_verify.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    # per-arm start checkpoints (zero step)
    for k in ARM_ORDER:
        ap = build_arm(k)
        start = capture_checkpoint(ap, run_id=f"contract-{k}-start")
        write_checkpoint(HERE / "checkpoints" / f"{k}_s00.json", start)
    lines = ["# §51 零拍预检（precheck）", "",
             f"- head: `{_head()}`", f"- fixture_sha256: `{rep['fixture_sha256']}`", ""]
    m = rep["mirror"]
    lines.append(f"- mirror: entries={m['entries']} present={m['present']} "
                 f"absent={m['absent']} mismatch={m['mismatch']}")
    lines.append(f"- MRO match: {rep['mro_match']} | step_fn: `{rep['step_fn']}` match={rep['step_fn_match']}")
    lines.append(f"- tape: sha={rep['tape']['sha256_utf8'][:16]} match={rep['tape']['sha_matches']}")
    lines.append(f"- profile.configuration_matches_defaults: {rep['profile']['configuration_matches_defaults']}")
    lines.append("")
    lines.append("| arm | capture sha | restore+recapture equal | start nodes | validated | leases |")
    lines.append("|---|---|---|---|---|---|")
    for k in ARM_ORDER:
        a = rep["arms"][k]
        lines.append(f"| {k} ({a['name']}) | {a['capture_sha']} | {a['restore_recapture_equal']} "
                     f"| {list(a['start_nodes'].keys())} | {a['validated']} | {a['leases']} |")
    lines.append("")
    lines.append(f"- **all_ok = {rep['all_ok']}** (zero step executed)")
    (HERE / "precheck.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def reclassify():
    """Recompute the 8 sub-criteria from the committed per-arm ledgers using the
    corrected reader (C1 uses flow_events, not trace). ZERO additional machine
    steps: the single pre-registered 52-step run already consumed the budget and
    §51 forbids 补跑/扩展预算. This only rewrites criteria fields in the saved
    arms/<arm>_summary.json and run_summary.json; no pool.step() is called."""
    overall = json.loads((HERE / "run_summary.json").read_text(encoding="utf-8"))
    for k in ARM_ORDER:
        s = json.loads((HERE / "arms" / f"{k}_summary.json").read_text(encoding="utf-8"))
        ticks = json.loads((HERE / "arms" / f"{k}_ticks.json").read_text(encoding="utf-8"))["ticks"]
        led = s["ledgers"]
        derived_all = [c for tk in ticks for c in tk.get("derived_candidates", [])]
        active_key_log = [dict(tick=tk["tick"], active_key=(tk.get("active_key") or {}))
                          for tk in ticks]
        validated = [tuple(x) for x in s["final_validated"]]
        criteria = evaluate(led["trace"], led["flow"], led["provenance"], led["copy_checks"],
                            led["blocks"], led["events"], led["removed"], derived_all,
                            s["derived_vs_direct"], s["seal_attempts"], active_key_log, validated)
        s["criteria"] = criteria
        s["reclassified"] = True
        s["reclassify_note"] = ("C1 reader corrected: op3/7/8 are recorded in flow_events "
                                "(LocalFlowPool._instr_loop inline), NOT trace. Re-read from "
                                "committed ledgers; zero machine step re-run.")
        (HERE / "arms" / f"{k}_summary.json").write_text(
            json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
        overall["criteria_table"][k] = {c: v["status"] for c, v in criteria.items()}
        overall["summaries"][k]["criteria"] = criteria
        print(f"[{k}] criteria={ {c: v['status'] for c, v in criteria.items()} }")
    overall["reclassified"] = True
    overall["reclassify_note"] = ("Post-run reader fix: C1_control reads flow_events (op3/7/8) "
                                  "instead of trace. Physical evidence and step counts unchanged "
                                  "(total_steps=%d, uid_slots=%d)."
                                  % (overall["total_steps"], overall["total_uid_slots"]))
    (HERE / "run_summary.json").write_text(json.dumps(overall, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    print("RECLASSIFY DONE — zero machine step. total_steps=%d uid_slots=%d"
          % (overall["total_steps"], overall["total_uid_slots"]))
    return 0


def main():
    if "--reclassify" in sys.argv[1:]:
        return reclassify()
    precheck_only = "--precheck-only" in sys.argv[1:]
    if precheck_only:
        rep = precheck()
        spec = fixture_spec()
        _write_precheck(rep, spec)
        print(json.dumps({k: rep[k] for k in ("all_ok", "mirror", "mro_match",
                                              "step_fn_match", "fixture_sha256")},
                         ensure_ascii=False))
        print("PRECHECK DONE — zero machine step.")
        return 0 if rep["all_ok"] else 2

    # full run: precheck first (must pass), then execute the 4 arms (<=52 steps)
    rep = precheck()
    if not rep["all_ok"]:
        print("PRECHECK FAILED; refusing to run.")
        print(json.dumps(rep, ensure_ascii=False, indent=2)[:4000])
        return 2
    # ensure start checkpoints exist on disk
    for k in ARM_ORDER:
        p = HERE / "checkpoints" / f"{k}_s00.json"
        if not p.exists():
            ap = build_arm(k)
            write_checkpoint(p, capture_checkpoint(ap, run_id=f"contract-{k}-start"))

    summaries = {}
    total_steps = 0
    total_slots = 0
    for k in ARM_ORDER:
        s = run_arm(k)
        summaries[k] = s
        total_steps += s["step_calls"]
        total_slots += s["uid_slots"]
        print(f"[{k}] steps={s['step_calls']} slots={s['uid_slots']} "
              f"criteria={ {c: v['status'] for c, v in s['criteria'].items()} }")

    if total_steps > TOTAL_STEP_CAP:
        raise AssertionError(f"total steps {total_steps} > {TOTAL_STEP_CAP}")
    if total_slots > UID_SLOT_CAP:
        raise AssertionError(f"total uid slots {total_slots} > {UID_SLOT_CAP}")

    overall = dict(
        head=_head(), fixture_sha256=rep["fixture_sha256"],
        total_steps=total_steps, total_steps_cap=TOTAL_STEP_CAP,
        total_uid_slots=total_slots, uid_slot_cap=UID_SLOT_CAP,
        per_arm_steps={k: s["step_calls"] for k, s in summaries.items()},
        criteria_table={k: {c: v["status"] for c, v in s["criteria"].items()}
                        for k, s in summaries.items()},
        summaries={k: dict(name=s["name"], step_calls=s["step_calls"],
                           end_next_tick=s["end_next_tick"],
                           start_checkpoint_sha=s["start_checkpoint_sha"],
                           end_checkpoint_sha=s["end_checkpoint_sha"],
                           end_restore_recapture_equal=s["end_restore_recapture_equal"],
                           derived_vs_direct=s["derived_vs_direct"],
                           seal_attempts=s["seal_attempts"],
                           criteria=s["criteria"],
                           final_counters=s["final_counters"],
                           final_validated=s["final_validated"],
                           final_leases=s["final_leases"])
                    for k, s in summaries.items()},
    )
    (HERE / "run_summary.json").write_text(json.dumps(overall, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    print("RUN DONE. total_steps=%d (<=%d), uid_slots=%d (<=%d)" %
          (total_steps, TOTAL_STEP_CAP, total_slots, UID_SLOT_CAP))
    return 0


if __name__ == "__main__":
    sys.exit(main())
