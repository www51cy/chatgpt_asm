#!/usr/bin/env python3
"""§45 native whole-machine organization lifecycle prospective observation (one run).

One native BootstrapPool (U1 G14-J historical/candidate, reference=False, default
mechanisms), restored ONCE from the original reachability_default checkpoint at
next_tick=20001 (external SHA 18c376c0…5635d0, internal SHA ff0a19ab…53bf37),
capacity=3 / ttl=20000 / budget=60000, default 乙丙丁甲 cycle truncated to 60000
scalars, uid scheduler. Strictly at most 39999 step() calls (tick 20001..59999).

Fixed question: after the founder (uid0) has exited, can the whole machine
autonomously maintain / re-form processing organization and actual function?

This is a NEW A-authorized prospective observation, NOT a re-run or extension of
the §37/[18670,19726) window. Stop on: reached the original budget cutoff, a
no-live absorptive state, an exception, or a substantive pre-registered invariant
violation (whichever first). A halt is not a no-live state.

Observation is non-interfering: the only engine calls are pool.step(t) plus reads
of pool attributes/ledgers; the state-law preimage used for gate-candidate audit
is DERIVED with the pure frozen step_fn from the legal tick-start (never _fetch_code,
never _read_value, never run()). Gate candidates are labeled DERIVED; engine
generic_writes/blocks are DIRECT.

Run from repo root:
    PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
      python3 artifacts/U1_FUTURE_STATE_CLOSURE/organization_lifecycle/run_organization_lifecycle.py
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
START, END_EXCL = 20001, 60000
BUDGET_STEPS = END_EXCL - START            # 39999 max step() calls
DEFAULT_TAPE = ("乙丙丁甲" * ((BUDGET + 3) // 4))[:BUDGET]
TAPE_SHA = "a4ee9d159a0cb83ea632980fe36dae1f8d15d38419dc714af6a65881c3c86948"
MIRROR = BASE.parent / "G14J_mirror.sha256"
RUN_ID = "organization-lifecycle-bounded"

ORIG_DIR = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/reachability_default"
ORIG_S20001 = ORIG_DIR / "checkpoints/checkpoint_s20001.json"
ORIG_S20001_EXT_SHA = "18c376c055a6efe3c9b32f1b546da728665b395acc3649880c67176add5635d0"
ORIG_S20001_INT_SHA = "ff0a19abceda23c9f62300ea05bf8e8ab80ea1aecc781a12c6efeabaaf53bf37"
ORIG_RUN_ID = "reachability-default-bounded"

# old lifetime boundaries stated by §45 (must be *measured*, not presumed)
EXPECT_TTL_BOUNDARY = {1: 8132 + TTL, 2: 11586 + TTL, 3: 18669 + TTL}  # 28132 / 31586 / 38669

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


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _head():
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                       text=True).strip()
    except Exception:  # noqa: BLE001
        return None


def _holes(node):
    return [i for i, v in enumerate(node.mem) if v is None]


def _prog(mem):
    return "".join("N" if v is None else str(v) for v in mem[48:])


def _mem_fp(cells):
    # None-safe fingerprint (pending children carry all-None mem); None -> 255.
    return _sha(bytes(255 if v is None else v for v in cells))


def _config(pool):
    return {k: getattr(pool, k, None) for k in CONFIG_KEYS}


def _build_pool():
    return BootstrapPool(STATE, capacity=CAP, budget=BUDGET, ttl=TTL,
                         input_tape=DEFAULT_TAPE, input_law="historical", reference=False)


def precheck():
    """Static checks + one restore+recapture equivalence (zero step). Returns (rep, pool)."""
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

    pool = _build_pool()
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

    # original s20001 identity (external + internal)
    ob = ORIG_S20001.read_bytes()
    orig = json.loads(ob)
    verify_checkpoint(orig)
    rep["orig_s20001"] = dict(path=str(ORIG_S20001.relative_to(ROOT)), file_bytes=len(ob),
                              external_sha256=_sha(ob),
                              external_sha_matches=(_sha(ob) == ORIG_S20001_EXT_SHA),
                              internal_sha256=orig["sha256"],
                              internal_sha_matches=(orig["sha256"] == ORIG_S20001_INT_SHA),
                              next_tick=orig["payload"]["next_tick"],
                              run_id=orig["payload"]["run_id"])

    # ONE restore into the fresh pool; verify payload equivalence (modulo run_id), zero step.
    restore_checkpoint(pool, orig)
    recapture = capture_checkpoint(pool, run_id=RUN_ID)
    rp = json.loads(json.dumps(recapture["payload"]))
    op = json.loads(json.dumps(orig["payload"]))
    rp.pop("run_id", None)
    op_run = op.pop("run_id", None)
    equal_modulo = (rp == op)
    forced = json.loads(json.dumps(recapture["payload"]))
    forced["run_id"] = op_run
    forced_sha = _checkpoint_sha256(forced)
    rep["restore_gate"] = dict(
        run_id_replay=RUN_ID, run_id_orig=op_run,
        equal_modulo_run_id=bool(equal_modulo),
        recapture_internal_sha=recapture["sha256"],
        restored_next_tick=pool._next_tick,
        forced_sha_with_orig_run_id=forced_sha,
        forced_sha_matches_orig_internal=(forced_sha == ORIG_S20001_INT_SHA),
        ok=bool(equal_modulo and forced_sha == ORIG_S20001_INT_SHA
                and pool._next_tick == START))

    # expected start node state (§45: uid1/2 live+halt, uid3 pending 92, uid0 reclaimed)
    start_nodes = {}
    for uid, n in sorted(pool.nodes.items()):
        start_nodes[str(uid)] = dict(parent=n.parent, gen=n.gen, live=n.live, halt=n.halt,
                                     fault=n.fault, pc=n.pc, ptr=n.ptr, reg=n.reg,
                                     child=n.child, born=n.born, holes=len(_holes(n)),
                                     program=_prog(n.mem))
    rep["start_nodes"] = start_nodes
    start_ok = (
        "0" not in start_nodes
        and start_nodes.get("1", {}).get("live") is True and start_nodes.get("1", {}).get("halt") is True
        and start_nodes.get("2", {}).get("live") is True and start_nodes.get("2", {}).get("halt") is True
        and start_nodes.get("3", {}).get("live") is False and start_nodes.get("3", {}).get("holes") == 92
        and start_nodes.get("3", {}).get("parent") == 2 and start_nodes.get("3", {}).get("born") == 18669)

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
        "orig_s20001_ext_sha": rep["orig_s20001"]["external_sha_matches"],
        "orig_s20001_int_sha": rep["orig_s20001"]["internal_sha_matches"],
        "orig_s20001_next_tick": rep["orig_s20001"]["next_tick"] == START,
        "restore_recapture_equiv": rep["restore_gate"]["ok"],
        "start_nodes_match_45": start_ok,
    }
    rep["checks"] = checks
    rep["ok"] = all(checks.values())
    return rep, pool


def _new_suffix(seq, prev_len):
    return seq[prev_len:]


def _lk_snapshot(leases):
    return {str(k): tuple(sorted(v)) for k, v in leases.items()}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    precheck_only = "--precheck-only" in argv

    out = {"task": "§45 organization_lifecycle", "run_id": RUN_ID,
           "start_tick": START, "end_excl": END_EXCL, "budget_steps": BUDGET_STEPS}

    static, pool = precheck()
    out["precheck_anchor_head"] = _head()
    out["precheck"] = static
    (HERE / "source_verify.json").write_text(
        json.dumps(static, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    if not static["ok"]:
        out["status"] = "STOPPED_PRECHECK_FAILED_ZERO_STEPS"
        print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
        return 3

    if precheck_only:
        print(json.dumps({"precheck_ok": True, "restore_gate": static["restore_gate"],
                          "start_nodes": static["start_nodes"]}, ensure_ascii=False, indent=2))
        return 0

    ckpt_dir = HERE / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    (HERE / "input_tape.sha256").write_text(TAPE_SHA + "\n", encoding="utf-8")

    # ---- output containers
    T_HEADER = ["t", "calls", "n_present", "n_live", "n_dormant", "trace_added",
                "flow_added", "soft_added", "gw_added", "blocks_added", "rev_added",
                "removed_added", "events_added", "allocs_cum", "births_cum",
                "reclaims_cum", "validated_cum", "leases_keys_cum", "faults_cum",
                "denials_cum", "reused_cum"]
    N_HEADER = ["t", "uid", "present", "live", "dormant", "halt", "fault", "pc", "ptr",
                "reg", "child", "m_holes", "state48_sha", "prog_sha", "program"]
    tick_rows = []
    node_rows = []
    gate_cands = []          # DERIVED candidates (per live survivor node per tick)
    events = {               # incremental suffix ledgers (DIRECT from engine)
        "trace": [], "flow_events": [], "soft_events": [], "provenance": [],
        "copy_checks": [], "validated_new": [], "blocks": [], "generic_writes": [],
        "revivals": [], "events": [], "removed": [], "selfwrites_all": [],
        "seal_band": [], "reg_source_changes": [], "leases_new": [], "alloc_band_new": [],
    }
    invariant_violations = []

    prev = dict(trace=len(pool.trace), flow=len(pool.flow_events),
                soft=len(pool.soft_events), prov=len(pool.provenance),
                cc=len(pool.copy_checks), blk=len(pool.blocks),
                gw=len(pool.generic_writes), rev=len(pool.revivals),
                ev=len(pool.events), rem=len(pool.removed), sw=len(pool.selfwrites_all),
                seal=len(pool.seal_band), allocband=len(pool.alloc_band))
    prev_validated = set(pool.validated)
    prev_leases = _lk_snapshot(pool.leases)
    prev_regsrc = dict(pool.reg_source)
    prev_faults = pool.faults
    prev_denials = pool.denials
    prev_reused = pool.reused
    prev_n_present = len(pool.nodes)

    base_config = _config(pool)
    calls = 0
    stopped = None
    status = None
    seen_ck = set()
    milestone = {}

    def maybe_ck(s, tag):
        key = ("s", s)
        if key in seen_ck:
            return
        seen_ck.add(key)
        cp = capture_checkpoint(pool, run_id=RUN_ID)
        write_checkpoint(ckpt_dir / f"checkpoint_s{s:05d}.json", cp)
        milestone[tag] = {"s": s, "sha256": cp["sha256"]}

    # start checkpoint (restored s20001 boundary)
    maybe_ck(pool._next_tick, "initial_s20001")

    for t in range(START, END_EXCL):
        try:
            # ---- no-live absorptive stop (halt is not no-live)
            if not any(n.live for n in pool.nodes.values()):
                stopped = f"no_live_before_tick_{t}"
                break

            # ---- pre-step snapshot of live nodes (legal tick start; read-only)
            pre_live = {}
            for uid, n in pool.nodes.items():
                if n.live:
                    pre_live[uid] = dict(mem=list(n.mem), born=n.born, gen=n.gen,
                                         pc=n.pc, ptr=n.ptr, halt=n.halt, fault=n.fault,
                                         child=n.child)
            pre_present = set(pool.nodes)

            # ---- count BEFORE the call
            calls += 1
            pool.step(t)
            s = pool._next_tick

            # ===== invariant I1: cursor advances by exactly one =====
            if s != t + 1:
                invariant_violations.append(dict(tick=t, kind="cursor_not_advanced",
                                                 expected=t + 1, got=s))

            # ===== invariant I2: configuration unchanged =====
            if _config(pool) != base_config:
                invariant_violations.append(dict(tick=t, kind="config_changed"))

            # ---- deltas (DIRECT)
            d_trace = _new_suffix(pool.trace, prev["trace"])
            d_flow = _new_suffix(pool.flow_events, prev["flow"])
            d_soft = _new_suffix(pool.soft_events, prev["soft"])
            d_prov = _new_suffix(pool.provenance, prev["prov"])
            d_cc = _new_suffix(pool.copy_checks, prev["cc"])
            d_blk = _new_suffix(pool.blocks, prev["blk"])
            d_gw = _new_suffix(pool.generic_writes, prev["gw"])
            d_rev = _new_suffix(pool.revivals, prev["rev"])
            d_ev = _new_suffix(pool.events, prev["ev"])
            d_rem = _new_suffix(pool.removed, prev["rem"])
            d_sw = _new_suffix(pool.selfwrites_all, prev["sw"])
            d_seal = _new_suffix(pool.seal_band, prev["seal"])
            d_allocband = _new_suffix(sorted(pool.alloc_band.items()), prev["allocband"])
            d_faults = pool.faults - prev_faults
            d_denials = pool.denials - prev_denials
            d_reused = pool.reused - prev_reused

            # validated/leases/reg_source deltas
            d_validated = [list(p) for p in (pool.validated - prev_validated)]
            cur_leases = _lk_snapshot(pool.leases)
            d_leases = [(k, list(v)) for k, v in cur_leases.items()
                        if prev_leases.get(k) != v]
            d_regsrc = {str(uid): dict(v) for uid, v in pool.reg_source.items()
                        if prev_regsrc.get(uid) != v}

            # ---- record incremental suffix ledgers
            for e in d_trace:
                events["trace"].append(e)
            for e in d_flow:
                events["flow_events"].append(e)
            for e in d_soft:
                events["soft_events"].append(e)
            for e in d_prov:
                events["provenance"].append(e)
            for e in d_cc:
                events["copy_checks"].append(e)
            for p in d_validated:
                events["validated_new"].append({"tick": t, "pair": p})
            for e in d_blk:
                events["blocks"].append(e)
            for e in d_gw:
                events["generic_writes"].append(e)
            for e in d_rev:
                events["revivals"].append(e)
            for e in d_ev:
                events["events"].append(list(e) if isinstance(e, tuple) else e)
            for e in d_rem:
                events["removed"].append(list(e) if isinstance(e, tuple) else e)
            for e in d_sw:
                events["selfwrites_all"].append(e)
            for e in d_seal:
                events["seal_band"].append(list(e) if isinstance(e, tuple) else e)
            for k, v in d_leases:
                events["leases_new"].append({"tick": t, "key": k, "addresses": v})
            for k, v in d_regsrc.items():
                events["reg_source_changes"].append({"tick": t, "uid": k, **v})
            for uid, band in d_allocband:
                events["alloc_band_new"].append({"tick": t, "uid": uid, "program": list(band)})

            # ---- index per-tick records
            by_uid_trace = {}
            for e in d_trace:
                by_uid_trace.setdefault(e.get("uid"), []).append(e)
            by_uid_flow = {}
            for e in d_flow:
                by_uid_flow.setdefault(e.get("uid"), []).append(e)
            gw_by_uid = {}
            for g in d_gw:
                gw_by_uid.setdefault(g.get("uid"), []).append(g)
            blk_by_uid = {}
            for b in d_blk:
                blk_by_uid.setdefault(b.get("uid"), []).append(b)
            rev_uids = {r.get("uid") for r in d_rev}
            soft_uids = {r.get("uid") for r in d_soft}
            alloc_events = [e for e in d_ev if isinstance(e, tuple) and e and e[0] == "ALLOC"]
            birth_events = [e for e in d_ev if isinstance(e, tuple) and e and e[0] == "BIRTH"]
            reclaim_events = [e for e in d_ev if isinstance(e, tuple) and e and e[0] == "RECLAIM"]
            removed_uids = {r[1] for r in d_rem if isinstance(r, (list, tuple)) and len(r) >= 2}

            # ===== invariant I3: gate-candidate exactness (DERIVED vs DIRECT) =====
            tape_ch = pool.input_tape[t]
            for uid, snap in pre_live.items():
                if uid in removed_uids:
                    gate_cands.append({"tick": t, "uid": uid, "outcome": "ttl_removed",
                                       "derived": True})
                    continue
                post48 = list(flat(pool.step_fn(unpack(list(snap["mem"][:48])), tape_ch)))
                digest = _sha(bytes(tuple(post48)))
                trig = (int.from_bytes(bytes.fromhex(digest)[:8], "big") % 27) == 0
                post_full = list(post48) + list(snap["mem"][48:])
                cand = {"tick": t, "uid": uid, "derived": True,
                        "gate_input_sha": digest, "trigger": bool(trig)}
                gws = gw_by_uid.get(uid, [])
                blks = blk_by_uid.get(uid, [])
                if trig:
                    addr = int.from_bytes(bytes.fromhex(digest)[8:16], "big") % 92
                    val = int.from_bytes(bytes.fromhex(digest)[16:24], "big") % 3
                    old = post_full[addr]
                    cand.update(address=addr, value=val, old=old)
                    if blks:
                        b = blks[0]
                        ok = (b.get("address") == addr and b.get("new") == val
                              and b.get("old") == old and not gws)
                        cand["outcome"] = "veto" if ok else "veto_mismatch"
                        if not ok:
                            invariant_violations.append(dict(tick=t, uid=uid, kind="veto_mismatch",
                                                             derived=cand, block=b))
                    elif gws:
                        g = gws[0]
                        ok = (g.get("address") == addr and g.get("new") == val
                              and g.get("old") == old and g.get("state_sha256") == digest
                              and g.get("changed") == int(old != val)
                              and g.get("program_before") == "".join(str(x) for x in snap["mem"][48:]))
                        cand["outcome"] = ("changed" if g.get("changed") else "same") if ok else "gw_mismatch"
                        cand["changed"] = g.get("changed")
                        if not ok:
                            invariant_violations.append(dict(tick=t, uid=uid, kind="gate_write_mismatch",
                                                             derived=cand, gw=g))
                    else:
                        cand["outcome"] = "trigger_missing"
                        invariant_violations.append(dict(tick=t, uid=uid, kind="trigger_missing",
                                                         derived=cand))
                else:
                    if gws or blks:
                        cand["outcome"] = "phantom_trigger"
                        invariant_violations.append(dict(tick=t, uid=uid, kind="phantom_trigger",
                                                         derived=cand))
                    else:
                        cand["outcome"] = "untriggered"
                gate_cands.append(cand)

            # ===== invariant I4: at most one execution slot per (tick,uid) =====
            for uid in set(by_uid_trace) | set(by_uid_flow):
                if uid in by_uid_trace and uid in by_uid_flow:
                    invariant_violations.append(dict(tick=t, uid=uid, kind="double_slot"))
            for uid, recs in by_uid_trace.items():
                if len(recs) > 1:
                    invariant_violations.append(dict(tick=t, uid=uid, kind="multi_trace"))

            # ===== invariant I5: event structural consistency =====
            # ALLOC ('ALLOC',t,parent,child): child pending, 92 holes, born=t,
            # parent.gen+1, and parent.child points at it.
            for e in alloc_events:
                puid, cuid = e[2], e[3]
                c = pool.nodes.get(cuid)
                p = pool.nodes.get(puid)
                ok = (c is not None and p is not None and c.live is False
                      and c.parent == puid and c.gen == p.gen + 1
                      and len(_holes(c)) == 92 and c.born == t and p.child == cuid)
                if not ok:
                    invariant_violations.append(dict(
                        tick=t, kind="alloc_struct", ev=list(e),
                        child=(None if c is None else dict(live=c.live, parent=c.parent,
                                                           gen=c.gen, holes=len(_holes(c)),
                                                           born=c.born)),
                        parent_present=p is not None))
            for e in birth_events:
                _, _, puid, cuid = e[0], e[1], e[2], e[3]
                code = e[5] if len(e) > 5 else None
                c = pool.nodes.get(cuid)
                ok = (c is not None and c.live is True and len(_holes(c)) == 0
                      and c.born == t and (code is None or list(c.mem[48:]) == list(code)))
                if not ok:
                    invariant_violations.append(dict(tick=t, kind="birth_struct", ev=list(e)))
            for e in reclaim_events:
                _, _, puid = e[0], e[1], e[2]
                if puid in pool.nodes:
                    invariant_violations.append(dict(tick=t, kind="reclaim_still_present", uid=puid))

            # ===== invariant I6: TTL removal exactness =====
            for r in d_rem:
                rt, ruid = r[0], r[1]
                snp = pre_live.get(ruid)
                if snp is None or rt - snp["born"] < TTL or ruid in pool.nodes:
                    invariant_violations.append(dict(tick=t, kind="remove_struct", rem=list(r)))
            for uid, snp in pre_live.items():
                if t - snp["born"] >= TTL and uid not in removed_uids:
                    invariant_violations.append(dict(tick=t, kind="missed_ttl_removal", uid=uid))

            # ---- per-node compact rows (whole machine), post-step state
            for uid in sorted(pool.nodes):
                n = pool.nodes[uid]
                dormant = bool(n.fault or n.halt or not (0 <= n.pc < 11))
                mh = len(_holes(n))
                node_rows.append([t, uid, 1, int(n.live), int(dormant), int(n.halt),
                                  int(n.fault), n.pc, n.ptr, (-1 if n.reg is None else n.reg),
                                  n.child, mh, _mem_fp(n.mem[:48]),
                                  _mem_fp(n.mem[48:]), _prog(n.mem)])

            # ---- tick summary row
            n_present = len(pool.nodes)
            n_live = sum(1 for n in pool.nodes.values() if n.live)
            n_dormant = sum(1 for n in pool.nodes.values()
                            if n.live and (n.fault or n.halt or not (0 <= n.pc < 11)))
            allocs_cum = sum(1 for e in pool.events if isinstance(e, tuple) and e and e[0] == "ALLOC")
            births_cum = sum(1 for e in pool.events if isinstance(e, tuple) and e and e[0] == "BIRTH")
            recl_cum = sum(1 for e in pool.events if isinstance(e, tuple) and e and e[0] == "RECLAIM")
            tick_rows.append([t, calls, n_present, n_live, n_dormant,
                              len(d_trace), len(d_flow), len(d_soft), len(d_gw),
                              len(d_blk), len(d_rev), len(d_rem), len(d_ev),
                              allocs_cum, births_cum, recl_cum, len(pool.validated),
                              len(pool.leases), pool.faults, pool.denials, pool.reused])

            # ---- pivotal lifecycle checkpoints only (avoid giant archives; the
            #      per-tick ledgers already carry the complete trajectory).
            if d_rev and "first_revival" not in milestone:
                maybe_ck(s, "first_revival")
            if birth_events and "first_birth" not in milestone:
                maybe_ck(s, "first_birth")
            if d_validated and "first_validated_pair" not in milestone:
                maybe_ck(s, "first_validated_pair")

            # ---- update prev
            prev.update(trace=len(pool.trace), flow=len(pool.flow_events),
                        soft=len(pool.soft_events), prov=len(pool.provenance),
                        cc=len(pool.copy_checks), blk=len(pool.blocks),
                        gw=len(pool.generic_writes), rev=len(pool.revivals),
                        ev=len(pool.events), rem=len(pool.removed),
                        sw=len(pool.selfwrites_all), seal=len(pool.seal_band),
                        allocband=len(pool.alloc_band))
            prev_validated = set(pool.validated)
            prev_leases = cur_leases
            prev_regsrc = dict(pool.reg_source)
            prev_faults = pool.faults
            prev_denials = pool.denials
            prev_reused = pool.reused

            # ===== stop on first substantive invariant violation =====
            if invariant_violations:
                stopped = f"invariant_violation_at_tick_{t}"
                status = "STOPPED_INVARIANT"
                break

        except BaseException as exc:  # noqa: BLE001 - preserve partial evidence + nonzero
            stopped = f"exception_at_tick_{t}:{type(exc).__name__}:{exc}"
            status = "STOPPED_EXCEPTION"
            out["exception"] = stopped
            # best-effort: record same-tick obtainable partial node state
            try:
                partial = {}
                for uid in sorted(pool.nodes):
                    n = pool.nodes[uid]
                    partial[str(uid)] = dict(live=n.live, halt=n.halt, fault=n.fault,
                                             pc=n.pc, ptr=n.ptr, reg=n.reg, child=n.child,
                                             holes=len(_holes(n)), born=n.born,
                                             program=_prog(n.mem))
                out["exception_partial_nodes"] = partial
                out["exception_next_tick"] = getattr(pool, "_next_tick", None)
            except Exception:  # noqa: BLE001
                pass
            break

    if status is None:
        if stopped is None or stopped.startswith("reached") or calls >= BUDGET_STEPS:
            status = "COMPLETED_BOUNDED_WINDOW"
            if stopped is None:
                stopped = "reached_budget_cutoff"
        elif stopped.startswith("no_live"):
            status = "COMPLETED_NO_LIVE"
        else:
            status = f"COMPLETED_{stopped}"

    # terminal checkpoint at the achieved boundary (do NOT execute the cutoff tick)
    term_s = pool._next_tick
    maybe_ck(term_s, "terminal")

    # ---- build summary / derived tallies
    def _tid(e):
        return e.get("tick") if isinstance(e, dict) else None

    gw = events["generic_writes"]
    prog_changes_window = [g for g in gw if g.get("changed") and g.get("address", 0) >= 48]
    content_changes_window = [g for g in gw if g.get("changed") and g.get("address", 0) < 48]
    same_window = [g for g in gw if not g.get("changed")]
    by_uid_gw = {}
    for g in gw:
        by_uid_gw.setdefault(g["uid"], []).append(g)

    births = [e for e in events["events"] if isinstance(e, list) and e and e[0] == "BIRTH"]
    allocs = [e for e in events["events"] if isinstance(e, list) and e and e[0] == "ALLOC"]
    recls = [e for e in events["events"] if isinstance(e, list) and e and e[0] == "RECLAIM"]

    # program versions per uid (gate program-region rewrites)
    versions = {}
    for g in prog_changes_window:
        versions.setdefault(g["uid"], []).append({"tick": g["tick"], "address": g["address"],
                                                  "old": g["old"], "new": g["new"],
                                                  "program_after": g["program_after"]})

    first_new_pair = events["validated_new"][0] if events["validated_new"] else None
    first_veto = events["blocks"][0] if events["blocks"] else None
    first_birth = events["events"][[i for i, e in enumerate(events["events"])
                                    if isinstance(e, list) and e and e[0] == "BIRTH"][0]] \
        if any(isinstance(e, list) and e and e[0] == "BIRTH" for e in events["events"]) else None
    first_revival = events["revivals"][0] if events["revivals"] else None
    first_exec = events["trace"][0] if events["trace"] else None

    def node_view(n):
        return dict(uid=n.uid, parent=n.parent, gen=n.gen, live=n.live, halt=n.halt,
                    fault=n.fault, pc=n.pc, ptr=n.ptr, reg=n.reg, child=n.child,
                    born=n.born, holes=len(_holes(n)), program=_prog(n.mem))

    final_nodes = {str(u): node_view(n) for u, n in sorted(pool.nodes.items())}

    research = {
        "window": [START, term_s],
        "step_calls": calls,
        "stopped_reason": stopped,
        "final_boundary_s": term_s,
        "n_present_final": len(pool.nodes),
        "n_live_final": sum(1 for n in pool.nodes.values() if n.live),
        "final_nodes": final_nodes,
        "removed_measured": [list(r) if isinstance(r, (list, tuple)) else r
                             for r in events["removed"]],
        "ttl_boundaries_expected": EXPECT_TTL_BOUNDARY,
        "ttl_boundaries_measured": {str(r[1]): r[0] for r in events["removed"]
                                    if isinstance(r, (list, tuple)) and len(r) >= 2},
        "counts_window": {
            "trace": len(events["trace"]), "flow": len(events["flow_events"]),
            "soft": len(events["soft_events"]), "provenance": len(events["provenance"]),
            "copy_checks": len(events["copy_checks"]),
            "validated_new_pairs": len(events["validated_new"]),
            "blocks": len(events["blocks"]), "generic_writes": len(gw),
            "program_region_changes": len(prog_changes_window),
            "content_region_changes": len(content_changes_window),
            "same_value_gate": len(same_window),
            "revivals": len(events["revivals"]), "events": len(events["events"]),
            "alloc": len(allocs), "birth": len(births), "reclaim": len(recls),
            "removed": len(events["removed"]), "selfwrites": len(events["selfwrites_all"]),
        },
        "first_new_effective_pair": first_new_pair,
        "first_actual_protection_veto": first_veto,
        "first_birth": first_birth,
        "first_revival": first_revival,
        "first_execution": first_exec,
        "gate_writes_by_uid": {str(u): len(v) for u, v in by_uid_gw.items()},
        "program_versions_by_uid": {str(u): v for u, v in versions.items()},
        "new_legal_transactions": [
            {"alloc_event": a, "birth_event": next(
                (b for b in births if len(b) > 3 and b[3] == a[3]), None)}
            for a in allocs
        ],
        "old_nodes_fate": {},
        "candidates": [],   # filled below from observations
        "UNKNOWN": [],
        "U_note": ("本窗为 A 授权的一次前瞻全机观察；只记录实际发生的组织/生产/终止事实，"
                   "不由共同出现断言因果，旧新不可分离处标 UNKNOWN。"),
    }

    # old nodes fate (uid1/uid2/uid3 from start)
    for uid in sorted(set(list(static["start_nodes"].keys()))):
        fate = "present"
        for r in events["removed"]:
            if isinstance(r, (list, tuple)) and len(r) >= 2 and str(r[1]) == str(uid):
                fate = f"ttl_removed_at_{r[0]}"
        if str(uid) in final_nodes:
            fate = "present_final"
        research["old_nodes_fate"][str(uid)] = fate

    out["status"] = status
    out["stopped_reason"] = stopped
    out["post"] = research
    out["invariant_violations"] = invariant_violations
    out["milestone_checkpoints"] = milestone

    # ---- write outputs
    (HERE / "ledger_ticks.json").write_text(
        json.dumps({"header": T_HEADER, "rows": tick_rows}, ensure_ascii=False), encoding="utf-8")
    (HERE / "ledger_nodes.json").write_text(
        json.dumps({"header": N_HEADER, "rows": node_rows}, ensure_ascii=False), encoding="utf-8")
    (HERE / "ledger_events.json").write_text(
        json.dumps(events, ensure_ascii=False, default=str), encoding="utf-8")
    (HERE / "gate_candidates.json").write_text(
        json.dumps({"note": "DERIVED via frozen pure step_fn from legal tick-start; "
                            "generic_writes/blocks are DIRECT engine records.",
                    "rows": gate_cands}, ensure_ascii=False, default=str), encoding="utf-8")
    (HERE / "replay_summary.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print(json.dumps({k: out[k] for k in out if k not in ("precheck", "post")},
                     ensure_ascii=False, indent=2, default=str))
    print("=== POST (research) ===")
    print(json.dumps(research, ensure_ascii=False, indent=2, default=str))

    if status in ("COMPLETED_BOUNDED_WINDOW", "COMPLETED_NO_LIVE"):
        return 0
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
