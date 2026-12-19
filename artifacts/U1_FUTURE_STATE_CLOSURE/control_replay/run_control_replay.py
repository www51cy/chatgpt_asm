#!/usr/bin/env python3
"""§42 one minimal legal restore replay (bounded, authenticated control instance).

Goal: authenticate the fixed-input legal cut point s18670 and the 1056-tick
time-varying control instance UID2->3 for the *same natural history* of §37.
NOT a search for birth, NOT open evolution, NOT a new natural history.

Discipline (decisions/U1_FUTURE_STATE_CLOSURE.md §42):
  * ONE restore of the audited original checkpoint_s18000.json (ext SHA
    19a22db..., internal ad4c126...), using the existing audited restore API.
    A separate zero-step precheck invokes the restore+recapture equivalence gate
    (no tick) purely to prove state identity; it advances no history.
  * Ticks 18000..19725 inclusive; strictly at most 1726 step() calls, counted
    BEFORE each call. 670 ticks prefix reconstruction [18000,18670), 1056 ticks
    target verification [18670,19726).
  * No change to input/TTL/budget/nodes/program/scheduler/physics; no extra
    fetch/run/counterfactual/search/window-extension/fallback-to-s0.
  * Per-tick: reproduce the §37 compact ledger row and compare to the original
    native ledger; reproduce and compare all gate/event/revival records; record
    uid2 gate candidate (in)dependence from frozen physics + authenticated
    pre-state; classify uid2 slots; stop on first substantive mismatch.
  * Seal complete checkpoints: s18000 (recapture), s18670, s19000, s19726.

Run from repo root:
    PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
      python3 artifacts/U1_FUTURE_STATE_CLOSURE/control_replay/run_control_replay.py [--precheck-only]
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
from asm_core._bootstrap.state import flat, unpack  # noqa: E402
from checkpoint import (capture_checkpoint, write_checkpoint, read_checkpoint,  # noqa: E402
                        restore_checkpoint, verify_checkpoint, _checkpoint_sha256)

STATE = "0" * 48
CAP, TTL, BUDGET = 3, 20000, 60000
DEFAULT_TAPE = ("乙丙丁甲" * ((BUDGET + 3) // 4))[:BUDGET]
TAPE_SHA = "a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948"
MIRROR = BASE.parent / "G14J_mirror.sha256"
RUN_ID = "control-replay-bounded"

ORIG_DIR = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default"
ORIG_S18000 = ORIG_DIR / "checkpoints/checkpoint_s18000.json"
ORIG_S19000 = ORIG_DIR / "checkpoints/checkpoint_s19000.json"
ORIG_LEDGER_TICKS = ORIG_DIR / "ledger_ticks.json"
ORIG_LEDGER_EVENTS = ORIG_DIR / "ledger_events.json"
ORIG_RUN_ID = "reachability-default-bounded"
ORIG_S18000_EXT_SHA = "19a22dbdb1fc56f76b6bcff3cbebe3cb2d4a2ebdab297779145a146bb5f4118d"
ORIG_S18000_INT_SHA = "ad4c12601ba8315d721ab7b2c3fa77a7bf16720acf2c84bd62e252b7367bb48b"
ORIG_S19000_EXT_SHA = "3d762157f595c6f36775c6862ece9e71eccf45785e86724f551ca48a61c13992"
ORIG_S19000_INT_SHA = "1b409ec2fecc10f5768f1d3231ede4e2a60a99f7dead5330980bba9d65d12b11"

START = 18000                 # first executed tick (boundary s=18000)
END_EXCL = 19726              # last executed tick 19725; stop before 19726
TOTAL_STEPS = END_EXCL - START  # 1726
S_CUT = 18670
S_MID = 19000
S_TERM = 19726
MAX_STEPS_REF = 20001         # §37 coarse-window constant (for uid1 certificate parity)

K_PCS = {0, 7, 8, 9, 10}
K_OPS = {0, 3, 4, 8}
EXPECT_COUNTS = {"ALLOC": 211, "NEXT": 211, "SEAL": 423, "JUMP": 211}
B_P_AT_CUT = "22202111111100011200102111200021111011121000"
B_P_END = "22202011111100011110102112200020111012101000"
EXPECT_UID2_GATE_TOTAL = 32
EXPECT_PROG_REWRITES = 8
EXPECT_VERSIONS = 9
EXPECT_UID3_BORN = 18669
EXPECT_UID3_HOLES = 92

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


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _head():
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                       text=True).strip()
    except Exception:  # noqa: BLE001
        return None


def _canon(obj) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def _holes(node):
    return [i for i, v in enumerate(node.mem) if v is None]


def _prog(node) -> str:
    return "".join(str(v) for v in node.mem[48:])


def _snapshot_nodes(pool):
    out = {}
    for uid, n in sorted(pool.nodes.items()):
        out[str(uid)] = dict(uid=n.uid, parent=n.parent, gen=n.gen, live=bool(n.live),
                             pc=n.pc, ptr=n.ptr, reg=n.reg, child=n.child,
                             halt=bool(n.halt), fault=bool(n.fault), born=n.born,
                             holes=len(_holes(n)), program=_prog(n))
    return out


def build_pool():
    return BootstrapPool(STATE, capacity=CAP, budget=BUDGET, ttl=TTL,
                         input_tape=DEFAULT_TAPE, input_law="historical", reference=False)


# ---------------------------------------------------------------- static precheck
def precheck_static():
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

    pool = build_pool()
    actual_mro = [f"{c.__module__}.{c.__qualname__}" for c in type(pool).mro()]
    rep["mro"] = actual_mro
    step_fn = pool.step_fn
    step_id = f"{getattr(step_fn, '__module__', '')}.{getattr(step_fn, '__qualname__', '')}"
    rep["step_fn"] = step_id
    prof = pool.profile_record()
    rep["profile"] = prof

    tb = DEFAULT_TAPE.encode("utf-8")
    rep["tape"] = dict(len_scalars=len(DEFAULT_TAPE), len_utf8=len(tb), sha256_utf8=_sha(tb),
                       equals_default_generation=(
                           DEFAULT_TAPE == ("乙丙丁甲" * ((BUDGET + 3) // 4))[:BUDGET]))

    # original checkpoint identities (external raw bytes + internal payload sha)
    def ck_identity(path, ext_sha):
        ext = _sha(path.read_bytes())
        cp = read_checkpoint(path)          # verify internal sha, raises on corruption
        pl = cp["payload"]
        return dict(path=str(path.relative_to(ROOT)), file_bytes=path.stat().st_size,
                    external_sha256=ext, external_sha_matches=(ext == ext_sha),
                    internal_sha256=cp["sha256"], run_id=pl["run_id"],
                    next_tick=pl["next_tick"], format_ok=verify_checkpoint(cp) is not None)

    rep["orig_s18000"] = ck_identity(ORIG_S18000, ORIG_S18000_EXT_SHA)
    rep["orig_s19000"] = ck_identity(ORIG_S19000, ORIG_S19000_EXT_SHA)

    checks = {
        "mirror_119_present": len(rows) == 119 and len(present) == 119,
        "mirror_no_absent": len(absent) == 0,
        "mirror_no_mismatch": len(mismatch) == 0,
        "mro_matches_expected": actual_mro == EXPECTED_MRO,
        "step_fn_candidate": step_id == EXPECTED_STEP_FN,
        "profile_historical": prof.get("input_law") == "historical",
        "profile_reference_false": prof.get("reference") is False,
        "profile_defaults": bool(prof.get("configuration_matches_defaults")),
        "capacity_ok": pool.capacity == CAP,
        "budget_ok": pool.budget == BUDGET,
        "ttl_ok": pool.ttl == TTL,
        "tape_len_ok": len(DEFAULT_TAPE) == BUDGET and len(tb) == 3 * BUDGET,
        "tape_sha_ok": _sha(tb) == TAPE_SHA,
        "tape_equals_default": rep["tape"]["equals_default_generation"],
        "input_tape_sha_property": pool.input_tape_sha256 == TAPE_SHA,
        "orig_s18000_ext_sha": rep["orig_s18000"]["external_sha_matches"],
        "orig_s18000_int_sha": rep["orig_s18000"]["internal_sha256"] == ORIG_S18000_INT_SHA,
        "orig_s18000_next_tick": rep["orig_s18000"]["next_tick"] == START,
        "orig_s19000_ext_sha": rep["orig_s19000"]["external_sha_matches"],
        "orig_s19000_int_sha": rep["orig_s19000"]["internal_sha256"] == ORIG_S19000_INT_SHA,
        "orig_s19000_next_tick": rep["orig_s19000"]["next_tick"] == S_MID,
    }
    rep["checks"] = checks
    rep["ok"] = all(checks.values())
    return rep, pool


def _compare_payloads(recapture_payload, original_payload):
    a = json.loads(json.dumps(recapture_payload))
    b = json.loads(json.dumps(original_payload))
    ra = a.pop("run_id", None)
    rb = b.pop("run_id", None)
    equal = _canon(a) == _canon(b)
    diff_keys = [] if equal else [k for k in sorted(set(a) | set(b))
                                  if _canon(a.get(k)) != _canon(b.get(k))]
    forced = json.loads(json.dumps(recapture_payload))
    forced["run_id"] = rb
    forced_sha = _checkpoint_sha256(forced)
    return dict(run_id_replay=ra, run_id_orig=rb, equal_modulo_run_id=equal,
                diff_keys=diff_keys, forced_sha_with_orig_run_id=forced_sha,
                recapture_internal_sha=None)  # filled by caller


def restore_gate(pool):
    """Restore the audited s18000 into a fresh identically-configured pool, then
    recapture and prove payload identity modulo run_id. No step() is called."""
    orig = read_checkpoint(ORIG_S18000)
    restore_checkpoint(pool, orig)
    recapture = capture_checkpoint(pool, run_id=RUN_ID)
    comp = _compare_payloads(recapture["payload"], orig["payload"])
    comp["recapture_internal_sha"] = recapture["sha256"]
    comp["forced_sha_matches_orig_internal"] = (
        comp["forced_sha_with_orig_run_id"] == ORIG_S18000_INT_SHA)
    comp["nodes_at_restore"] = _snapshot_nodes(pool)
    comp["ok"] = bool(comp["equal_modulo_run_id"] and comp["forced_sha_matches_orig_internal"])
    return comp, recapture


# ---------------------------------------------------------------- §37 certificate parity
def certificate(pool, uid, s):
    ttl = pool.ttl
    h = min(MAX_STEPS_REF - s, BUDGET - s, len(pool.input_tape) - s)
    row = {"boundary_s": s, "target_uid": uid, "h": h}
    c = pool.nodes.get(uid)
    if c is None:
        row["present"] = False
        return row
    row["present"] = True
    M = _holes(c)
    m = len(M)
    row.update(m=m, c_born=c.born, c_live=c.live)
    p = pool.nodes.get(c.parent)
    if p is None:
        row.update(orphan=True, theorem_A="parent_absent", permanent_A=True)
        return row
    r = p.ptr
    row.update(parent_uid=p.uid, parent_child=p.child, orphan=bool(p.child != c.uid),
               r=r, d_p=p.born + ttl, d_c=c.born + ttl)
    if p.child != c.uid:
        row.update(theorem_A="child_pointer_mismatch", permanent_A=True)
        return row
    A = max(0, min(s + h, p.born + ttl, c.born + ttl) - s)
    L = 1 if m == 0 else 2 * m + (0 if r in M else 1)
    row.update(A=A, L=L, S=A - L)
    return row


def build_row_orig(pool, t, calls, new_trace, new_ev, new_gw, new_rev,
                   prev_live, prev_pending, target_uid):
    u0 = pool.nodes.get(0)
    u0_ops = [e for e in new_trace if e.get("uid") == 0]
    u0_op = u0_ops[-1]["op"] if u0_ops else -1
    u0_reused = 1 if prev_live["reused_delta"] else 0
    u0_revived = 1 if any(r.get("uid") == 0 for r in new_rev) else 0
    cert = certificate(pool, target_uid, pool._next_tick) if target_uid is not None else {}
    m1 = len(_holes(pool.nodes[target_uid])) if (target_uid is not None
                                                 and target_uid in pool.nodes) else None
    return [t, calls,
            sum(1 for n in pool.nodes.values() if n.live),
            sum(1 for n in pool.nodes.values() if not n.live),
            len(new_ev), len(new_gw), len(new_rev),
            1 if u0 is not None else 0,
            u0.pc if u0 else -1, u0.ptr if u0 else -1,
            1 if (u0 and u0.fault) else 0, u0.child if u0 else -1,
            u0_op, u0_reused, u0_revived,
            1 if (target_uid in pool.nodes) else 0,
            -1 if m1 is None else m1,
            -1 if cert.get("A") is None else cert.get("A"),
            -1 if cert.get("L") is None else cert.get("L"),
            -1 if cert.get("S") is None else cert.get("S")]


# ---------------------------------------------------------------- main replay
def main():
    precheck_only = "--precheck-only" in sys.argv[1:]
    out = {"task": "§42 control_replay", "run_id": RUN_ID,
           "start_tick": START, "end_excl": END_EXCL, "budget_steps": TOTAL_STEPS}

    static, pool = precheck_static()
    out["precheck_anchor_head"] = _head()
    gate, cp18000 = restore_gate(pool)
    static["restore_gate"] = gate
    out["precheck"] = static
    (HERE / "source_verify.json").write_text(
        json.dumps(static, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    if not static["ok"] or not gate["ok"]:
        out["status"] = "STOPPED_PRECHECK_OR_RESTORE_GATE_ZERO_STEPS"
        (HERE / "replay_summary.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
        return 3

    if precheck_only:
        print("PRECHECK-ONLY OK: static+restore-recapture equivalence (zero step).")
        print(json.dumps({"ok": static["ok"], "restore_gate_ok": gate["ok"],
                          "restore_gate": {k: gate[k] for k in
                                           ("equal_modulo_run_id", "forced_sha_matches_orig_internal",
                                            "recapture_internal_sha", "run_id_orig", "run_id_replay")},
                          "nodes_at_restore": gate["nodes_at_restore"]},
                         ensure_ascii=False, indent=2, default=str))
        return 0

    ckpt_dir = HERE / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    # seal the restore-recapture boundary (s18000)
    write_checkpoint(ckpt_dir / "checkpoint_s18000.json", cp18000)
    out["checkpoint_s18000_sha"] = cp18000["sha256"]

    orig_ticks = json.loads(ORIG_LEDGER_TICKS.read_text(encoding="utf-8"))
    orig_header = orig_ticks["header"]
    orig_rows = {r[0]: r for r in orig_ticks["rows"]}
    orig_ev = json.loads(ORIG_LEDGER_EVENTS.read_text(encoding="utf-8"))
    from collections import defaultdict
    orig_gw_t = defaultdict(list)
    orig_rev_t = defaultdict(list)
    orig_events_t = defaultdict(list)
    for g in orig_ev["gate_writes"]:
        if START <= g["tick"] < END_EXCL:
            orig_gw_t[g["tick"]].append(g)
    for r in orig_ev["revivals"]:
        if START <= r["tick"] < END_EXCL:
            orig_rev_t[r["tick"]].append(r)
    for e in orig_ev["events"]:
        if START <= e["tick"] < END_EXCL:
            orig_events_t[e["tick"]].append(e["event"])

    # trackers (global P follows all gate writes; window tallies start at cut)
    P = _prog(pool.nodes[2])
    versions = [P]                       # global chain (prefix + window), provenance only
    version_first = {P: START}
    prog_rewrites = 0                    # global count (provenance only)
    window_versions = []                 # B's 9 versions on [S_CUT, S_TERM)
    window_version_first = {}
    window_prog_rewrites = 0
    P_cut = None
    target_uid = 1        # §37 fixed target (first legal pending, s=1); uid1 m=0 in window
    calls = 0
    stopped = None
    rows = []             # original-style rows (20 cols)
    u2_rows = []          # uid2 slot/control evidence
    u2_gate_audit = []    # fired uid2 gate records with independent recomputation
    detail = {"gate_writes": [], "blocks": [], "revivals": [], "events": [],
              "soft_events": [], "flow_events": []}
    diffs = {"ledger_row_mismatch": [], "ledger_events_mismatch": [],
             "gate_candidate_mismatch": [], "control_mismatch": []}
    ckpt_meta = {"s18000": {"sha256": cp18000["sha256"]}}
    slot_counts = {"ALLOC": 0, "NEXT": 0, "SEAL": 0, "JUMP": 0,
                   "WRITE": 0, "READ": 0, "HALT": 0, "LOAD": 0}
    reuse_count = 0
    real_alloc_count = 0
    m3_values = set()
    pc_seen = set()

    def prev_lens(p):
        return dict(trace=len(p.trace), ev=len(p.events), gw=len(p.generic_writes),
                    rev=len(p.revivals), blocks=len(p.blocks), soft=len(p.soft_events),
                    flow=len(p.flow_events), faults=p.faults, reused=p.reused,
                    removed=len(p.removed), triggers=p.generic_triggers,
                    prog_changes=p.generic_program_changes)

    prev = prev_lens(pool)
    tapetext = pool.input_tape

    for t in range(START, END_EXCL):
        in_window = t >= S_CUT
        if t != pool._next_tick:
            stopped = f"cursor_mismatch_at_tick_{t}_next_{pool._next_tick}"
            break
        if not any(n.live for n in pool.nodes.values()):
            stopped = f"no_live_before_tick_{t}"
            break

        # authenticated pre-state snapshot for nodes live at tick start (gate input
        # = state-law output of these 48 cells; program region unchanged by law)
        exp = {}
        for uid, n in pool.nodes.items():
            if not n.live:
                continue
            m48 = list(n.mem[:48])
            law48 = list(flat(pool.step_fn(unpack(list(m48)), tapetext[t])))
            full_pre = law48 + list(n.mem[48:])
            dig = hashlib.sha256(bytes(law48)).digest()
            trig = (int.from_bytes(dig[:8], "big") % 27) == 0
            exp[uid] = dict(law48=law48, digest=dig, trig=trig,
                            addr=int.from_bytes(dig[8:16], "big") % 92 if trig else None,
                            val=int.from_bytes(dig[16:24], "big") % 3 if trig else None,
                            full=full_pre)

        calls += 1
        try:
            pool.step(t)
        except BaseException as exc:  # noqa: BLE001
            stopped = f"exception_at_tick_{t}:{type(exc).__name__}:{exc}"
            out["exception"] = stopped
            break

        new_trace = pool.trace[prev["trace"]:]
        new_ev = pool.events[prev["ev"]:]
        new_gw = pool.generic_writes[prev["gw"]:]
        new_rev = pool.revivals[prev["rev"]:]
        new_blocks = pool.blocks[prev["blocks"]:]
        new_soft = pool.soft_events[prev["soft"]:]
        new_flow = pool.flow_events[prev["flow"]:]
        d_reused = pool.reused - prev["reused"]
        d_removed = len(pool.removed) - prev["removed"]
        prev["reused_delta"] = d_reused > 0

        # ---- gate candidate completeness: fired iff sha256(gate-input)%27==0
        rec_by_uid = defaultdict(list)
        blk_by_uid = defaultdict(list)
        for g in new_gw:
            rec_by_uid[g["uid"]].append(g)
        for b in new_blocks:
            blk_by_uid[b["uid"]].append(b)
        for uid, e in exp.items():
            recs = rec_by_uid.get(uid, [])
            blks = blk_by_uid.get(uid, [])
            if e["trig"]:
                if not (recs or blks):
                    diffs["gate_candidate_mismatch"].append(
                        dict(tick=t, uid=uid, kind="expected_trigger_absent"))
                    continue
                if recs:
                    g = recs[-1]
                    ok = (g["state_sha256"] == e["digest"].hex()
                          and g["address"] == e["addr"] and g["new"] == e["val"]
                          and g["old"] == e["full"][g["address"]])
                    if not ok:
                        diffs["gate_candidate_mismatch"].append(
                            dict(tick=t, uid=uid, kind="record_preimage_mismatch",
                                 expected=dict(sha=e["digest"].hex(), addr=e["addr"],
                                               val=e["val"], old=e["full"][e["addr"]]),
                                 got=dict(sha=g["state_sha256"], addr=g["address"],
                                          val=g["new"], old=g["old"])))
                elif blks:
                    b = blks[-1]
                    ok = (b["address"] == e["addr"] and b["new"] == e["val"]
                          and b["old"] == e["full"][b["address"]])
                    if not ok:
                        diffs["gate_candidate_mismatch"].append(
                            dict(tick=t, uid=uid, kind="veto_preimage_mismatch"))
            else:
                if recs or blks:
                    diffs["gate_candidate_mismatch"].append(
                        dict(tick=t, uid=uid, kind="phantom_trigger"))
        # records for uids not present at tick start would be anomalous
        for uid in list(rec_by_uid) + list(blk_by_uid):
            if uid not in exp:
                diffs["gate_candidate_mismatch"].append(
                    dict(tick=t, uid=uid, kind="gate_uid_not_live_at_start"))

        # ---- uid2 program version chain (uid2 gate records are content/program writes)
        for g in rec_by_uid.get(2, []):
            before = g.get("program_before", "")
            after = g.get("program_after", "")
            if before != P:
                diffs["control_mismatch"].append(
                    dict(tick=t, kind="uid2_program_before_mismatch", before=before, tracked=P))
            if g["address"] >= 48 and g.get("changed") == 1:
                idx = g["address"] - 48
                q = P[:idx] + str(g["new"]) + P[idx + 1:]
                if q != after:
                    diffs["control_mismatch"].append(
                        dict(tick=t, kind="uid2_program_after_mismatch", after=after, derived=q))
                if q != P:
                    prog_rewrites += 1
                    P = q
                    if P not in version_first:
                        version_first[P] = t
                    versions.append(P)
                    if in_window:
                        window_prog_rewrites += 1
                        if P not in window_version_first:
                            window_version_first[P] = t
                            window_versions.append(P)
            else:
                if before != after:
                    diffs["control_mismatch"].append(
                        dict(tick=t, kind="uid2_content_gate_changed_program"))

        # ---- uid2 slot classification
        u2 = pool.nodes.get(2)
        u2_flow = [e for e in new_flow if e.get("uid") == 2]
        u2_trace = [e for e in new_trace if e.get("uid") == 2]
        u2_soft = [e for e in new_soft if e.get("uid") == 2]
        op = None; op_class = None; pc_before = None; ptr_before = None; next_pc = None
        if u2_flow:
            fl = u2_flow[-1]
            op = fl["op"]; pc_before = fl["pc"]; ptr_before = fl["ptr"]; next_pc = fl["next_pc"]
            op_class = {3: "NEXT", 8: "JUMP", 7: "BRANCH"}.get(op, f"flow_op{op}")
        elif u2_trace:
            tr = u2_trace[-1]
            op = tr["op"]; pc_before = tr["pc"]; ptr_before = tr["ptr"]
            next_pc = u2.pc if u2 is not None else None
            if op == 0:
                op_class = "ALLOC"
            elif op == 4:
                op_class = "SEAL"
            elif op == 2:
                op_class = "WRITE"
            elif op == 1:
                op_class = "READ"
            elif op == 5:
                op_class = "HALT"
            elif op == 6:
                op_class = "LOAD"
            else:
                op_class = f"trace_op{op}"
        reuse = 1 if d_reused > 0 else 0
        soft = 1 if u2_soft else 0
        # slot tallies are window-only ([S_CUT, S_TERM)); prefix is checked by ledger parity
        if in_window:
            if op_class == "ALLOC":
                if reuse:
                    reuse_count += 1
                else:
                    real_alloc_count += 1
            if op_class in slot_counts:
                slot_counts[op_class] += 1
            if pc_before is not None:
                pc_seen.add(pc_before)

        u2_present = 1 if u2 is not None else 0
        pc_now = u2.pc if u2 else -1
        ptr_now = u2.ptr if u2 else -1
        reg_now = u2.reg if u2 else -1
        child_now = u2.child if u2 else -1
        u3 = pool.nodes.get(3)
        m3 = len(_holes(u3)) if u3 is not None else None
        if in_window and m3 is not None:
            m3_values.add(m3)
        fired_uid2 = len(rec_by_uid.get(2, []))
        pre48_ok = None
        if fired_uid2:
            g = rec_by_uid[2][0]
            pre48_ok = 1 if (2 in exp and g["state_sha256"] == exp[2]["digest"].hex()) else 0
            if in_window:
                u2_gate_audit.append(dict(
                    tick=t, state_sha256=g["state_sha256"],
                    trig_block=int.from_bytes(exp[2]["digest"][:8], "big") if 2 in exp else None,
                    addr_block=int.from_bytes(exp[2]["digest"][8:16], "big") if 2 in exp else None,
                    val_block=int.from_bytes(exp[2]["digest"][16:24], "big") if 2 in exp else None,
                    address=g["address"], old=g["old"], new=g["new"],
                    changed=g.get("changed"), commit=g.get("committed"),
                    program_before_eq_tracked=(g.get("program_before") == P),
                    version_index=len(window_versions) - 1))
        ver_idx = (len(window_versions) - 1) if in_window else -1
        u2_rows.append([t, calls, u2_present, pc_now, ptr_now, reg_now, child_now,
                        op if op is not None else -1, op_class, reuse, soft,
                        next_pc if next_pc is not None else -1,
                        -1 if m3 is None else m3, fired_uid2,
                        -1 if pre48_ok is None else pre48_ok, ver_idx,
                        pc_before if pc_before is not None else -1])

        # ---- reproduce §37 original-style row and compare
        row = build_row_orig(pool, t, calls, new_trace, new_ev, new_gw, new_rev,
                             prev, None, target_uid)
        rows.append(row)
        o = orig_rows.get(t)
        if o is not None:
            for ci in range(20):
                if ci == 1:
                    continue  # calls differ (global vs replay-relative)
                if row[ci] != o[ci]:
                    diffs["ledger_row_mismatch"].append(
                        dict(tick=t, col=orig_header[ci], replay=row[ci], orig=o[ci]))
                    break
        # ---- compare raw gate/revival/event records to original evidence
        if json.loads(json.dumps(new_gw)) != json.loads(json.dumps(orig_gw_t.get(t, []))):
            diffs["ledger_events_mismatch"].append(dict(tick=t, kind="gate_writes"))
        if json.loads(json.dumps(new_rev)) != json.loads(json.dumps(orig_rev_t.get(t, []))):
            diffs["ledger_events_mismatch"].append(dict(tick=t, kind="revivals"))
        conv_ev = [list(e) if isinstance(e, tuple) else e for e in new_ev]
        if json.loads(json.dumps(conv_ev)) != json.loads(json.dumps(orig_events_t.get(t, []))):
            diffs["ledger_events_mismatch"].append(dict(tick=t, kind="events"))

        for e in new_ev:
            detail["events"].append({"tick": t, "event": list(e) if isinstance(e, tuple) else e})
        for g in new_gw:
            detail["gate_writes"].append(g)
        for b in new_blocks:
            detail["blocks"].append(b)
        for r in new_rev:
            detail["revivals"].append(r)
        for s_ in new_soft:
            detail["soft_events"].append(s_)
        for f in new_flow:
            detail["flow_events"].append(f)

        if d_removed:
            # TTL removal inside the replayed window is unexpected; §37 window had none
            diffs["control_mismatch"].append(dict(tick=t, kind="ttl_removal_in_window",
                                                  removed=list(pool.removed[-d_removed:])))

        s = pool._next_tick

        # ---- boundary checkpoint seals
        if s == S_CUT:
            P_cut = P
            window_versions = [P]
            window_version_first = {P: S_CUT}
            window_prog_rewrites = 0
            cp = capture_checkpoint(pool, run_id=RUN_ID)
            write_checkpoint(ckpt_dir / "checkpoint_s18670.json", cp)
            ckpt_meta["s18670"] = {"sha256": cp["sha256"], "P_at_cut": P_cut,
                                   "P_matches_B_cut": (P_cut == B_P_AT_CUT),
                                   "nodes": _snapshot_nodes(pool)}
            if P_cut != B_P_AT_CUT:
                diffs["control_mismatch"].append(
                    dict(tick=t, kind="s18670_program_mismatch", P=P_cut, B=B_P_AT_CUT))
        elif s == S_MID:
            cp19000 = capture_checkpoint(pool, run_id=RUN_ID)
            write_checkpoint(ckpt_dir / "checkpoint_s19000.json", cp19000)
            orig19000 = read_checkpoint(ORIG_S19000)
            comp19000 = _compare_payloads(cp19000["payload"], orig19000["payload"])
            comp19000["forced_sha_matches_orig_internal"] = (
                comp19000["forced_sha_with_orig_run_id"] == ORIG_S19000_INT_SHA)
            comp19000["recapture_internal_sha"] = cp19000["sha256"]
            comp19000["ok"] = bool(comp19000["equal_modulo_run_id"]
                                   and comp19000["forced_sha_matches_orig_internal"])
            ckpt_meta["s19000"] = {"sha256": cp19000["sha256"], "compare_to_orig": comp19000}
            if not comp19000["ok"]:
                diffs["control_mismatch"].append(
                    dict(tick=t, kind="s19000_recapture_mismatch",
                         detail={k: comp19000[k] for k in
                                 ("equal_modulo_run_id", "diff_keys",
                                  "forced_sha_matches_orig_internal")}))
                stopped = f"s19000_recapture_mismatch_at_{t}"
        elif s == S_TERM:
            cpterm = capture_checkpoint(pool, run_id=RUN_ID)
            write_checkpoint(ckpt_dir / "checkpoint_s19726.json", cpterm)
            ckpt_meta["s19726"] = {"sha256": cpterm["sha256"], "nodes": _snapshot_nodes(pool)}

        prev = prev_lens(pool)

        if diffs["ledger_row_mismatch"] or diffs["ledger_events_mismatch"] \
                or diffs["gate_candidate_mismatch"] or diffs["control_mismatch"]:
            stopped = stopped or f"mismatch_at_tick_{t}"
        if stopped:
            break

    final_s = pool._next_tick

    # ---- post-run verification of B's control instance
    window_slots = {k: slot_counts[k] for k in ("ALLOC", "NEXT", "SEAL", "JUMP")}
    window_extra = {k: slot_counts[k] for k in ("WRITE", "READ", "HALT", "LOAD")}
    uid3 = pool.nodes.get(3)
    slot_total = sum(window_slots.values())
    post = {
        "status_boundary": final_s,
        "P_at_cut": P_cut,
        "final_program_uid2": P,
        "final_program_matches_B_end": (P == B_P_END),
        "program_versions_seen_window": len(window_versions),
        "program_rewrites_window": window_prog_rewrites,
        "uid2_gate_records_total_window": len(u2_gate_audit),
        "slot_counts_window": window_slots,
        "slot_total_window": slot_total,
        "extra_ops_window": window_extra,
        "reuse_count_window": reuse_count,
        "real_alloc_count_window": real_alloc_count,
        "uid3_holes_values_window": sorted(m3_values),
        "uid3_final": _snapshot_nodes(pool).get("3"),
        "pc_entries_seen": sorted(pc_seen),
        "steps_executed": calls,
    }
    checks = {
        "steps_within_budget": calls <= TOTAL_STEPS,
        "reached_terminal_boundary": final_s == S_TERM,
        "P_at_cut_is_B": P_cut == B_P_AT_CUT,
        "final_program_B_end": post["final_program_matches_B_end"],
        "slot_total_1056": slot_total == 1056,
        "slot_ALLOC_211": window_slots["ALLOC"] == EXPECT_COUNTS["ALLOC"],
        "slot_NEXT_211": window_slots["NEXT"] == EXPECT_COUNTS["NEXT"],
        "slot_SEAL_423": window_slots["SEAL"] == EXPECT_COUNTS["SEAL"],
        "slot_JUMP_211": window_slots["JUMP"] == EXPECT_COUNTS["JUMP"],
        "zero_WRITE": window_extra["WRITE"] == 0,
        "only_K_ops": all(v == 0 for v in window_extra.values()),
        "zero_fill_uid3_92": sorted(m3_values) == [EXPECT_UID3_HOLES],
        "pc_stays_in_K": set(pc_seen).issubset(K_PCS),
        "uid2_gate_records_32": len(u2_gate_audit) == EXPECT_UID2_GATE_TOTAL,
        "prog_rewrites_8": window_prog_rewrites == EXPECT_PROG_REWRITES,
        "versions_9": len(window_versions) == EXPECT_VERSIONS,
        "no_ttl_removal": not any(x["kind"] == "ttl_removal_in_window"
                                  for x in diffs["control_mismatch"]),
        "no_ledger_row_mismatch": not diffs["ledger_row_mismatch"],
        "no_ledger_events_mismatch": not diffs["ledger_events_mismatch"],
        "no_gate_candidate_mismatch": not diffs["gate_candidate_mismatch"],
        "no_control_mismatch": not diffs["control_mismatch"],
        "s19000_recapture_matches": (ckpt_meta.get("s19000", {}).get("compare_to_orig", {})
                                     .get("ok") is True),
    }

    # s18670 identity (from sealed snapshot)
    cut = ckpt_meta.get("s18670", {}).get("nodes", {})
    cut_ok = False
    if cut:
        u2c = cut.get("2", {})
        u3c = cut.get("3", {})
        cut_ok = (u2c.get("pc") == 8 and u2c.get("ptr") == 8 and u2c.get("child") == 3
                  and u2c.get("program") == B_P_AT_CUT
                  and u3c.get("born") == EXPECT_UID3_BORN and u3c.get("holes") == EXPECT_UID3_HOLES
                  and u3c.get("parent") == 2 and "0" not in cut
                  and set(cut) == {"1", "2", "3"})
    checks["s18670_identity"] = cut_ok

    # tick 19725 seal: last uid2 row (cols: t,calls,present,pc,ptr,reg,child,op,class,
    # reuse,soft,next_pc,m3,gate_fired,pre48_ok,P_ver,pc_before)
    last = u2_rows[-1] if u2_rows else None
    tick_ok = False
    gate19725_ok = False
    if last is not None and last[0] == 19725:
        tick_ok = (last[7] == 4 and last[8] == "SEAL" and last[16] == 8   # executed at pc8
                   and last[3] == 9 and last[6] == 3 and last[12] == 92)  # after: pc9, child3, 92 holes
    for a in u2_gate_audit:
        if a["tick"] == 19725:
            gate19725_ok = (a["address"] == 85 and a["old"] == 1 and a["new"] == 2
                            and a["changed"] == 1)
    checks["tick19725_pc8_SEAL_then_pc9"] = bool(tick_ok)
    checks["tick19725_gate_85_1to2"] = bool(gate19725_ok)
    checks["all_verifiable"] = all(v for k, v in checks.items())

    out["status"] = ("COMPLETED_BOUNDED_RESTORE_REPLAY" if checks["all_verifiable"]
                     else ("STOPPED_" + (stopped or "UNVERIFIED")))
    out["stopped_reason"] = stopped or "reached_end"
    out["post"] = post
    out["checks"] = checks
    out["checkpoints"] = ckpt_meta
    out["diffs_counts"] = {k: len(v) for k, v in diffs.items()}
    out["diffs"] = diffs
    out["program_versions"] = versions
    out["version_first_tick"] = version_first
    out["V_note"] = ("这一条实际自然历史的恢复复算；不是任意后缀/永久不育证明。"
                     "有限观察不等于全未来 U。")

    u2_header = ["t", "calls", "present", "pc", "ptr", "reg", "child", "op", "class",
                 "reuse", "soft", "next_pc", "m3", "gate_fired", "pre48_ok", "P_ver",
                 "pc_before"]
    (HERE / "ledger_ticks.json").write_text(
        json.dumps({"header": u2_header, "rows": u2_rows}, ensure_ascii=False), encoding="utf-8")
    (HERE / "ledger_orig_parity.json").write_text(
        json.dumps({"header": orig_header, "rows": rows}, ensure_ascii=False), encoding="utf-8")
    (HERE / "ledger_events.json").write_text(
        json.dumps(detail, ensure_ascii=False, default=str), encoding="utf-8")
    (HERE / "uid2_gate_audit.json").write_text(
        json.dumps(u2_gate_audit, ensure_ascii=False), encoding="utf-8")
    (HERE / "replay_summary.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: out[k] for k in
                      ("task", "status", "stopped_reason", "precheck_anchor_head",
                       "post", "checks", "diffs_counts",
                       "checkpoints") if k in out},
                     ensure_ascii=False, indent=2, default=str))
    return 0 if out["status"] == "COMPLETED_BOUNDED_RESTORE_REPLAY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
