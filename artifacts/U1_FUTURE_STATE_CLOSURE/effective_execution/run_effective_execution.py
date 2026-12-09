"""E6-U1-SEMANTICS runner: read-only effective-execution evidence (Codex, §53).

Two modes, both obeying the contract budget (<=81 isolated fixture fetches,
<=128 total step attempts, <=16 per arm, <=8 arms):

  --emit-fixtures   ZERO machine step, ZERO fetch. Emit pre-registration
                    fixtures.json + identity.json + static 81-word table.
                    Must be committed BEFORE --run (protocol-before-execution).

  --run             ONE-SHOT. Verifies 119-byte source identity + real MRO /
                    profile, runs the <=81 isolated native fetch cross-check,
                    replays §51 archive for HISTORICAL_REGRESSION (zero step),
                    runs <=8 dynamic arms within budget, runs EVIDENCE_NEGATIVES,
                    RECOVERY, then hands an evidence bundle to the reusable
                    checker. No retry, no old-example repair, no gate seed
                    search, no natural run.

Frozen physics is NOT modified; nothing here touches bases/U1/L567 dynamics.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "bases/U1/G14J"
ARCHIVE = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/organization_contract_test"
CONTRACT = ROOT / "science/U1_EFFECTIVE_EXECUTION_CONTRACT.json"
for entry in (ROOT / "engineering/interfaces", ROOT / "engineering/observation",
              BASE, BASE / "source"):
    sys.path.insert(0, str(entry))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from asm_core._bootstrap.node import Node  # noqa: E402
from asm_core._bootstrap.isa import decode_code, decode_instruction  # noqa: E402
from asm_core._bootstrap.state import flat, unpack  # noqa: E402
from checkpoint import (capture_checkpoint, restore_checkpoint, verify_checkpoint)  # noqa: E402
import effective_execution as ee  # noqa: E402
import effective_execution_checker as chk  # noqa: E402

# ---- frozen physics identity (mirror of §51) ----------------------------------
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
CONFIG_KEYS = ("capacity", "budget", "ttl", "scheduler", "scheduler_seed", "mode",
               "arm", "gate_isa", "persistent", "protection", "soft_failures",
               "pair_only", "local_next", "relative_flow", "normalize_operands",
               "wrap_missing", "release_on_full", "completion_entry",
               "exploration_entry", "boundary_flag")
LEDGERS = ("events", "trace", "flow_events", "soft_events", "provenance",
           "copy_checks", "blocks", "generic_writes", "revivals", "removed")
NODE_FIELDS = ("uid", "parent", "gen", "born", "live", "pc", "ptr", "reg",
               "child", "halt", "fault")

EXPECTED_IDENTITY = {"schema_version": "1.0", "task_id": "E6-U1-SEMANTICS"}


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


def _pad_words(words, n=11):
    return list(words) + ["0000"] * (n - len(words))


def _holes(mem):
    return [i for i, v in enumerate(mem) if v is None]


def _prog_str(mem):
    return "".join("N" if v is None else str(v) for v in mem[48:])


def _mem_fp(cells):
    return _sha(bytes(255 if v is None else v for v in cells))


def _config(pool):
    return {k: getattr(pool, k, None) for k in CONFIG_KEYS}


def _build_fresh(state=None, program=None):
    pool = BootstrapPool(tuple(state or [0] * 48), capacity=CAP, budget=BUDGET,
                         ttl=TTL, input_tape=DEFAULT_TAPE, input_law="historical",
                         reference=False)
    if program is not None:
        pool.nodes[0].mem = list(pool.nodes[0].mem[:48]) + list(program)
    return pool


def _node_record(n):
    d = {f: getattr(n, f) for f in NODE_FIELDS}
    d["holes"] = _holes(n.mem)
    d["program"] = _prog_str(n.mem)
    d["mem_fp"] = _mem_fp(n.mem)
    d["mem"] = list(n.mem)
    return d


def _gate_candidates(pool, t):
    """DERIVED gate preimage = state law applied to mem[:48] (gate runs post-law)."""
    ch = DEFAULT_TAPE[t]
    out = []
    for uid in sorted(pool.nodes):
        n = pool.nodes[uid]
        if not n.live:
            continue
        post48 = list(flat(pool.step_fn(unpack(list(n.mem[:48])), ch)))
        f = ee.gate_fields(post48)
        out.append(dict(tick=t, uid=uid, state48_before=post48, digest=f["digest"],
                        trigger=f["trigger"], address=f["address"], value=f["value"]))
    return out


# ---- source / physics identity (zero step) -----------------------------------
def identity_block():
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
    rep["mirror"] = dict(entries=len(rows),
                         present=sum(1 for r in rows if r[1]),
                         absent=[r[0] for r in rows if not r[1]],
                         mismatch=[r[0] for r in rows if r[1] and not r[2]])
    pool = _build_fresh()
    actual_mro = [f"{c.__module__}.{c.__qualname__}" for c in type(pool).mro()]
    rep["mro"] = actual_mro
    rep["mro_match"] = actual_mro == EXPECTED_MRO
    step_id = f"{getattr(pool.step_fn, '__module__', '')}.{getattr(pool.step_fn, '__qualname__', '')}"
    rep["step_fn"] = step_id
    rep["step_fn_match"] = step_id == EXPECTED_STEP_FN
    rep["profile"] = pool.profile_record()
    rep["tape"] = dict(len_scalars=len(DEFAULT_TAPE),
                       sha256_utf8=_sha(DEFAULT_TAPE.encode("utf-8")),
                       sha_matches=_sha(DEFAULT_TAPE.encode("utf-8")) == TAPE_SHA)
    rep["config"] = _config(pool)
    rep["zero_step"] = True
    rep["all_ok"] = (rep["mirror"]["present"] == len(rows) and not rep["mirror"]["absent"]
                     and not rep["mirror"]["mismatch"] and rep["mro_match"]
                     and rep["step_fn_match"] and rep["tape"]["sha_matches"]
                     and rep["profile"]["configuration_matches_defaults"])
    return rep


# ---- dynamic arm specs (fixed artificial fixtures; NOT searched) -------------
# Each arm is a fixed engineering fixture. state48 and programs are hand-chosen
# control-flow/memory orderings, NEVER discovered by search. No natural run.
def arm_specs():
    S0 = [0] * 48
    specs = {}

    specs["A_alloc_chain"] = dict(
        intent="ALLOC then persistent reuse (allocate + reused x2)",
        state48=S0, words=_pad_words(["0000", "0000", "0000"]),
        pc=0, ptr=0, reg=0, child=-1, steps=3, extra_nodes=[], premise=None,
    )
    specs["A_alloc_deny"] = dict(
        intent="ALLOC denial when node count >= capacity",
        state48=S0, words=_pad_words(["0000"]),
        pc=0, ptr=0, reg=0, child=-1, steps=1,
        extra_nodes=[dict(uid=1, parent=0, gen=1, mem=[None] * 92),
                     dict(uid=2, parent=0, gen=1, mem=[None] * 92)],
        premise=None,
    )
    specs["A_write"] = dict(
        intent="WRITE to pending (non-live) child then WRITE self",
        state48=S0, words=_pad_words(["0200", "0201"]),
        pc=0, ptr=0, reg=0, child=1, steps=2,
        extra_nodes=[dict(uid=1, parent=0, gen=1, mem=[0] * 92)],
        premise=None,
    )
    specs["A_write_fault_soft"] = dict(
        intent="WRITE to absent child -> fault then soft recovery",
        state48=S0, words=_pad_words(["0200"]),
        pc=0, ptr=0, reg=0, child=-1, steps=1, extra_nodes=[], premise=None,
    )
    specs["A_source"] = dict(
        intent="READ address (=ptr) vs LOAD immediate address (!=ptr); reg_source",
        state48=S0, words=_pad_words(["0100", "2010"]),
        pc=0, ptr=52, reg=0, child=-1, steps=2, extra_nodes=[], premise=None,
        program_overrides={4: 2},  # mem[52] = 2 (a value READ can fetch)
    )
    specs["A_flow"] = dict(
        intent="control-only NEXT / BRANCH(hit) / JUMP over flow_events",
        state48=S0, words=_pad_words(["1000", "2101", "0000", "2212"]),
        pc=0, ptr=0, reg=0, child=-1, steps=3, extra_nodes=[], premise=None,
    )
    specs["A_seal_birth"] = dict(
        intent="SEAL births a full non-live child, then RESEAL_IGNORED",
        state48=S0, words=_pad_words(["1100", "1100"]),
        pc=0, ptr=0, reg=0, child=1, steps=2,
        extra_nodes=[dict(uid=1, parent=0, gen=1, mem=[0] * 92)],
        premise=None,
    )
    # paired non-interference twin of A_write (identical fixture, fresh pool)
    specs["N_a"] = dict(specs["A_write"])
    specs["N_a"]["intent"] = "non-interference twin of A_write (must match A_write)"
    return specs


def build_arm(key, spec):
    """Construct the artificial fixture for one arm. Zero machine step."""
    pool = _build_fresh(spec["state48"], _words_to_prog(spec["words"]))
    fresh_attr_names = set(vars(pool))
    for idx, val in (spec.get("program_overrides") or {}).items():
        pool.nodes[0].mem[48 + 4 * (idx // 4) + (idx % 4)] = val
    n0 = pool.nodes[0]
    n0.pc, n0.ptr, n0.reg, n0.child = spec["pc"], spec["ptr"], spec["reg"], spec["child"]
    for en in spec["extra_nodes"]:
        pool.nodes[en["uid"]] = Node(en["uid"], en["parent"], en["gen"], list(en["mem"]),
                                     en.get("born", 0), live=en.get("live", False),
                                     pc=en.get("pc", 0), ptr=en.get("ptr", 0),
                                     reg=en.get("reg", 0), child=en.get("child", -1))
        pool.parent_map[en["uid"]] = (en["parent"], 0, en["gen"])
    pool.nextid = max(pool.nodes) + 1
    if spec.get("premise"):
        pool.validated = set(map(tuple, spec["premise"]["validated"]))
        pool.leases = {tuple(k): set(v) for k, v in spec["premise"]["leases"].items()}
    assert set(vars(pool)) == fresh_attr_names, "fixture must not add pool attributes"
    for uid, n in pool.nodes.items():
        assert len(n.mem) == 92, f"{key} uid {uid} mem length {len(n.mem)}"
    return pool


# ---- static word table (zero fetch) ------------------------------------------
def static_word_table():
    return ee.all_words()


# ---- S81 isolated native fetch cross-check -----------------------------------
def s81_fetch_crosscheck():
    """<=81 isolated `_fetch_code` calls, one per raw word. Record side effects."""
    rows = []
    fetches = 0
    for w in ee.all_words():
        trits = [int(c) for c in w["raw"]]
        pool = _build_fresh(program=[0] * 44)
        lis0 = {k: set(v) for k, v in pool.leases.items()}
        val0 = set(pool.validated)
        steps0 = sum(pool.active_steps.values())
        pool.nodes[0].mem[48:52] = trits
        code = tuple(pool._fetch_code(pool.nodes[0], 0))
        fetches += 1
        op, arg = decode_code(code)
        native = ee.effective_word(op, arg)
        lease_delta = {k: sorted(v) for k, v in pool.leases.items()
                       if set(v) != lis0.get(k, set())}
        rows.append(dict(
            raw=w["raw"], raw_op=w["op"], raw_arg=w["raw_arg"],
            expected_effective_word=w["effective_word"],
            expected_effective_arg=w["effective_arg"],
            native_fetched_code=list(code), native_op=op, native_arg=arg,
            native_effective_word=native,
            match=(op == w["op"] and native == w["effective_word"]),
            new_lease=lease_delta, new_validated=sorted(map(list, pool.validated - val0)),
            extra_steps=sum(pool.active_steps.values()) - steps0,
        ))
    ok = (fetches == 81 and all(r["match"] for r in rows)
          and all(not r["new_lease"] and not r["new_validated"] and r["extra_steps"] == 0
                  for r in rows))
    n_per_op = {}
    for r in rows:
        n_per_op[r["raw_op"]] = n_per_op.get(r["raw_op"], 0) + 1
    return dict(fetches=fetches, cap=chk.FETCH_CAP, all_match=ok,
                unique_raw=len({r["raw"] for r in rows}), per_op=n_per_op, rows=rows)


# ---- HISTORICAL_REGRESSION over §51 archive (zero step) ----------------------
def historical_regression():
    exp = None
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    for a in contract["acceptance"]:
        if a.get("id") == "HISTORICAL_REGRESSION":
            exp = a["expected"]
    arms = ["P", "N1", "N2", "N3"]
    total_slots = 0
    actual = {}
    triggers = 0
    new_validated = 0
    leases_P = None
    for a in arms:
        summ = json.loads((ARCHIVE / "arms" / f"{a}_summary.json").read_text(encoding="utf-8"))
        ticks = json.loads((ARCHIVE / "arms" / f"{a}_ticks.json").read_text(encoding="utf-8"))["ticks"]
        total_slots += summ["uid_slots"]
        executed = set()
        for t in ticks:
            for stream in ("trace", "flow"):
                for row in t["direct"].get(stream, []):
                    executed.add((t["tick"], row["uid"]))
            for c in t["derived_candidates"]:
                triggers += int(bool(c.get("triggered")))
            for cc in t["direct"].get("copy_checks", []):
                if cc.get("actual_read") and cc.get("writer") != cc.get("recipient"):
                    new_validated += 1
        actual[a] = len(executed)
        if a == "P":
            leases_P = sorted(summ["final_leases"]["0,1"])
    ticks_total = sum(len(json.loads((ARCHIVE / "arms" / f"{a}_ticks.json")
                                     .read_text(encoding="utf-8"))["ticks"]) for a in arms)
    observed = dict(
        ticks=ticks_total,
        gate_opportunities=total_slots,
        actual_slots=sum(actual.values()),
        arm_slots=[actual[a] for a in arms],
        P_lease_addresses=leases_P,
        new_validated=new_validated,
        gate_triggers=triggers,
        actual_dynamic_release=("NOT_REACHED" if triggers == 0 else "REACHED"),
        gate_order_with_trigger=("NOT_REACHED" if triggers == 0 else "REACHED"),
    )
    return dict(expected=exp, observed=observed, matches=(observed == exp))


# ---- dynamic arm execution ---------------------------------------------------
def _direct_suffix(pool, before_idx):
    out = {}
    for name in LEDGERS:
        led = getattr(pool, name, [])
        out[name] = led[before_idx[name]:]
    out["reg_source"] = {str(k): dict(v) for k, v in getattr(pool, "reg_source", {}).items()}
    return out


def enrich_source_address(slot):
    """DERIVED (from already-recorded raw_op/eff_arg/ptr_pre): actual access address.

    READ op1 reads mem[ptr]; LOAD op6 chooses address=eff_arg if <=7 else ptr.
    The recorded native source ptr is ptr_pre, which may differ from the address.
    """
    op = slot.get("raw_op")
    ptr = slot.get("ptr_pre")
    eff = slot.get("effective_arg")
    addr = None
    read_ok = None
    if op == 1 and ptr is not None:
        addr = ptr
        read_ok = slot.get("reg_post") is not None
    elif op == 6 and ptr is not None and eff is not None:
        addr = ee.load_address(eff, ptr)
        read_ok = False  # LOAD is not an actual program READ
    slot["actual_source_address"] = addr
    slot["actual_read_success"] = read_ok
    slot["record_source_ptr"] = ptr
    return slot


def _slot_from_rows(pre_nodes, post_nodes, rows, run_id, arm, tick):
    slots = []
    for i, row in enumerate(rows):
        uid = row["uid"]
        pre = pre_nodes.get(str(uid))
        post = post_nodes.get(str(uid))
        pc_pre = pre["pc"] if pre else None
        raw_word = None
        if pre:
            base = 48 + 4 * pc_pre
            cells = pre["mem"][base:base + 4]
            raw_word = "".join("N" if c is None else str(c) for c in cells)
        try:
            op, rarg = ee.decode_raw(raw_word)
            dec = ee.decode_effective(raw_word)
        except Exception:  # noqa: BLE001
            op = rarg = dec = None
        slots.append(dict(
            run_id=run_id, arm=arm, tick=tick, uid=uid, runnable_index=i,
            eligible_at_turn=True, reason_no_slot=None,
            raw_word=raw_word,
            raw_op=op if dec else None, raw_arg=rarg if dec else None,
            effective_word=dec["effective_word"] if dec else None,
            effective_op=dec["op"] if dec else None,
            effective_arg=dec["effective_arg"] if dec else None,
            native_stream=dec["native_stream"] if dec else (
                "flow_events" if row.get("source") == "flow" else "trace"),
            pc_pre=pc_pre, ptr_pre=pre["ptr"] if pre else None,
            reg_pre=pre["reg"] if pre else None, child_pre=pre["child"] if pre else None,
            pc_post=post["pc"] if post else None, ptr_post=post["ptr"] if post else None,
            reg_post=post["reg"] if post else None,
            child_post=post["child"] if post else None,
            fault_post=post["fault"] if post else None,
            outcome=row.get("outcome", "EXECUTED"),
            provenance="DIRECT",
        ))
        enrich_source_address(slots[-1])
    return slots


def run_dynamic_arm(key, spec):
    """Build fixture, capture start checkpoint, run spec['steps'] real steps."""
    pool = build_arm(key, spec)
    run_id = f"e6-{key}"
    # populate the BootstrapPool cached_property input_tape_sha256 BEFORE capture so
    # the restore/recapture comparison is not polluted by lazy caching.
    _ = pool.profile_record()
    start = capture_checkpoint(pool, run_id=run_id + "-start")
    verify_checkpoint(start)
    # RECOVERY: restore start into a fresh pool, recapture, compare payloads (zero step)
    target = _build_fresh()
    restore_checkpoint(target, start)
    _ = target.profile_record()
    recapture = capture_checkpoint(target, run_id=run_id + "-start")
    recovery_ok = recapture["payload"] == start["payload"]

    ticks = []
    slots = []
    gate_records = []
    step_calls = 0
    for _ in range(spec["steps"]):
        t = pool._next_tick
        pre_nodes = {str(uid): _node_record(n) for uid, n in pool.nodes.items()}
        gate_records += _gate_candidates(pool, t)
        before_idx = {name: len(getattr(pool, name)) for name in LEDGERS}
        pool.step(t)
        step_calls += 1
        post_nodes = {str(uid): _node_record(n) for uid, n in pool.nodes.items()}
        direct = _direct_suffix(pool, before_idx)
        # Under this MRO a uid is dispatched once per tick and executes exactly one
        # instruction: op0/1/2/4/5/6 append to trace; op3/7/8 are handled inline by
        # LocalFlowPool and append ONLY to flow_events (never reach TraceCombined).
        # So trace and flow_events are disjoint per uid; a slot lives in one stream.
        soft_uids = {row["uid"] for row in direct["soft_events"]}
        executed = []
        seen = set()
        for row in direct["trace"]:
            outcome = "SOFT_FAULT_RECOVERED" if row["uid"] in soft_uids else "EXECUTED"
            executed.append(dict(uid=row["uid"], source="trace", op=row["op"],
                                 arg=row["arg"], pc=row["pc"], ptr=row["ptr"],
                                 outcome=outcome))
            seen.add(row["uid"])
        for row in direct["flow_events"]:
            if row["uid"] in seen:
                continue  # defensive: never double-count a uid
            executed.append(dict(uid=row["uid"], source="flow", op=row["op"],
                                 arg=row["arg"], pc=row["pc"], ptr=row["ptr"],
                                 outcome="FLOW"))
        slots += _slot_from_rows(pre_nodes, post_nodes, executed, run_id, key, t)
        ticks.append(dict(tick=t, pre_nodes=pre_nodes, post_nodes=post_nodes,
                          direct=direct, executed=executed))
    end = capture_checkpoint(pool, run_id=run_id + "-end")
    verify_checkpoint(end)

    def _cmp(payload):
        p = dict(payload)
        p.pop("run_id", None)
        return p

    return dict(
        key=key, run_id=run_id, intent=spec["intent"], steps=step_calls,
        start_checkpoint_sha=start["sha256"], end_checkpoint_sha=end["sha256"],
        start_cmp=_cmp(start["payload"]), end_cmp=_cmp(end["payload"]),
        recovery_ok=recovery_ok, ticks=ticks, slots=slots, gate_records=gate_records,
        final_nodes={str(uid): _node_record(n) for uid, n in pool.nodes.items()},
        final_ledgers={name: getattr(pool, name, []) for name in LEDGERS},
        config=_config(pool), profile=pool.profile_record(),
        budget_meta=dict(total_steps=step_calls, per_arm={key: step_calls},
                         arms=1, fetches=0),
    )


def first_divergence(a, b):
    """Earliest DIFFERENT (tick,uid,field) between two paired runs; None if equal."""
    ta = [t for t in a["ticks"]]
    tb = [t for t in b["ticks"]]
    for i, (x, y) in enumerate(zip(ta, tb)):
        for uid in sorted(set(x["post_nodes"]) | set(y["post_nodes"])):
            nx, ny = x["post_nodes"].get(uid), y["post_nodes"].get(uid)
            if nx is None or ny is None or nx["mem_fp"] != ny["mem_fp"] or nx["pc"] != ny["pc"]:
                return dict(tick=x["tick"], uid=uid)
    if len(ta) != len(tb):
        return dict(tick=min(len(ta), len(tb)), uid=None)
    return None


def noninterference(pair_a, pair_b):
    """Compare two identical-fixture runs: future effective state + native outputs."""
    div = first_divergence(pair_a, pair_b)
    ledgers_equal = pair_a["final_ledgers"] == pair_b["final_ledgers"]
    # compare complete checkpoint payload modulo the observer run_id field only
    end_equal = pair_a["end_cmp"] == pair_b["end_cmp"]
    return dict(
        arm_a=pair_a["key"], arm_b=pair_b["key"], first_divergence=div,
        native_ledgers_equal=ledgers_equal, end_checkpoint_equal=end_equal,
        end_checkpoint_sha_a=pair_a["end_checkpoint_sha"],
        end_checkpoint_sha_b=pair_b["end_checkpoint_sha"],
        noninterference_ok=(div is None and ledgers_equal and end_equal),
        note="same fixture + frozen tape + uid scheduler + fixed seed -> must be identical "
             "modulo the observer run_id field",
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit-fixtures", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--resynthesize", action="store_true")
    args = ap.parse_args()
    here = HERE

    if args.resynthesize:
        # ZERO machine step: rebuild the DERIVED actual_source_address fields in an
        # already-produced evidence.json from recorded raw observations only.
        ev = json.loads((here / "evidence.json").read_text(encoding="utf-8"))
        n = 0
        for a in ev.get("arms", {}).values():
            for sl in a.get("slots", []):
                enrich_source_address(sl); n += 1
        ev["summary"]["resynthesis"] = dict(
            zero_machine_step=True,
            note="actual_source_address/read_success recomputed from recorded "
                 "raw_op/effective_arg/ptr_pre; no step and no fetch",
            slots=n)
        (here / "evidence.json").write_text(
            json.dumps(ev, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        (here / "run_summary.json").write_text(
            json.dumps(ev["summary"], ensure_ascii=False, indent=1, default=str),
            encoding="utf-8")
        print(f"RESYNTHESIZE DONE — zero machine step. enriched {n} slots.")
        return

    if args.emit_fixtures:
        ident = identity_block()
        specs = arm_specs()
        # construction self-check (zero machine step): every fixture must build
        arm_fp = {}
        for k, s in specs.items():
            p = build_arm(k, s)
            arm_fp[k] = {str(uid): _node_record(n)["mem_fp"] for uid, n in p.nodes.items()}
        fixtures = dict(
            format="E6-U1-SEMANTICS-fixtures", version=1, head=_head(),
            source_pin="510d1520f",
            artificial_note=("Fixed artificial engineering fixtures; not natural initial "
                             "states, not historical checkpoints, not natural-reachability "
                             "certs, not searched. No natural target program installed."),
            physics=dict(capacity=CAP, ttl=TTL, budget=BUDGET, input_law="historical",
                         reference=False, step_fn=EXPECTED_STEP_FN, mro=EXPECTED_MRO,
                         config=_config(_build_fresh())),
            identity=ident,
            static_words=static_word_table(),
            dynamic_arms={k: dict(v) for k, v in specs.items()},
            arm_start_mem_fp=arm_fp,
            budget=dict(fetches_cap=chk.FETCH_CAP, total_steps_cap=chk.TOTAL_STEP_CAP,
                        per_arm_cap=chk.PER_ARM_STEP_CAP, arms_cap=chk.MAX_ARMS,
                        planned_steps=sum(v["steps"] for v in specs.values()),
                        arms=len(specs)),
        )
        canon = json.dumps(fixtures, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":")).encode("utf-8")
        fixtures["fixture_sha256"] = _sha(canon)
        (here / "fixtures.json").write_text(
            json.dumps(fixtures, ensure_ascii=False, indent=1), encoding="utf-8")
        (here / "identity.json").write_text(
            json.dumps(ident, ensure_ascii=False, indent=1), encoding="utf-8")
        print("EMIT-FIXTURES DONE — zero machine step, zero fetch.")
        print(f"  identity.all_ok={ident['all_ok']}  arms={len(specs)}  "
              f"planned_steps={fixtures['budget']['planned_steps']}")
        return

    if not args.run:
        print("nothing to do; pass --emit-fixtures or --run")
        return

    # ---- ONE-SHOT real computation ------------------------------------------
    ident = identity_block()
    assert ident["all_ok"], f"identity precheck failed: {ident}"
    budget = dict(fetches=0, steps=0)

    s81 = s81_fetch_crosscheck()
    budget["fetches"] += s81["fetches"]

    hist = historical_regression()

    specs = arm_specs()
    order = ["A_alloc_chain", "A_alloc_deny", "A_write", "A_write_fault_soft",
             "A_source", "A_flow", "A_seal_birth", "N_a"]
    results = {}
    for key in order:
        res = run_dynamic_arm(key, specs[key])
        results[key] = res
        budget["steps"] += res["steps"]

    # claims: without any gate trigger, dynamic gate order/release is NOT_REACHED
    any_trigger = any(g["trigger"] for r in results.values() for g in r["gate_records"])
    ni = noninterference(results["A_write"], results["N_a"])

    # ---- checker over each arm's evidence bundle ----------------------------
    # Normalize arm evidence into the checker schema. Gate candidates are unit-
    # tested against recomputation; status_notes only claim what was observed.
    reports = {}
    for key, r in results.items():
        ids = dict(EXPECTED_IDENTITY, run_id=r["run_id"], arm=key)
        bundle = dict(
            identity=ids, slots=r["slots"],
            gate_records=[dict(g) for g in r["gate_records"]],
            streams={},
            budgets=dict(total_steps=r["steps"], per_arm={key: r["steps"]},
                         arms=1, fetches=0),
            status_notes={},
        )
        rep = chk.validate_run(bundle, EXPECTED_IDENTITY)
        reports[key] = rep

    negatives = chk.negative_battery(EXPECTED_IDENTITY)

    # RECOVERY aggregate (all arms restore-recapture equal) + end roundtrip
    recovery = dict(per_arm={k: r["recovery_ok"] for k, r in results.items()},
                    all_ok=all(r["recovery_ok"] for r in results.values()),
                    note="start checkpoint restored into a fresh pool and recaptured; "
                         "payload equality checked. Zero extra machine step.")

    summary = dict(
        head=_head(), identity=ident, contract_static_cap=81,
        budget=dict(fetches=budget["fetches"], fetches_cap=chk.FETCH_CAP,
                    steps=budget["steps"], steps_cap=chk.TOTAL_STEP_CAP,
                    arms=len(results), arms_cap=chk.MAX_ARMS,
                    within_budget=(budget["fetches"] <= chk.FETCH_CAP
                                   and budget["steps"] <= chk.TOTAL_STEP_CAP
                                   and len(results) <= chk.MAX_ARMS
                                   and all(r["steps"] <= chk.PER_ARM_STEP_CAP
                                           for r in results.values()))),
        s81=dict(fetches=s81["fetches"], all_match=s81["all_match"],
                 unique_raw=s81["unique_raw"], per_op=s81["per_op"]),
        historical=hist,
        dynamic={k: dict(intent=r["intent"], steps=r["steps"],
                         start= r["start_checkpoint_sha"][:16],
                         end=r["end_checkpoint_sha"][:16],
                         recovery_ok=r["recovery_ok"],
                         checker_status=reports[k]["status"],
                         slot_count=len(r["slots"]),
                         gate_triggers=sum(1 for g in r["gate_records"] if g["trigger"]))
                 for k, r in results.items()},
        noninterference=ni,
        negatives=negatives,
        recovery=recovery,
        dynamic_gate=dict(any_trigger=any_trigger,
                          actual_dynamic_release=("REACHED" if any_trigger else "NOT_REACHED"),
                          gate_order_with_trigger=("REACHED" if any_trigger else "NOT_REACHED"),
                          note="no gate seed/preimage searched; trigger only if frozen "
                               "physics produced it naturally in the fixed fixtures"),
    )
    summary["overall_ok"] = bool(
        s81["all_match"] and hist["matches"] and ni["noninterference_ok"]
        and recovery["all_ok"] and summary["budget"]["within_budget"]
        and not any(r["status"] == "FAIL" for r in reports.values())
        and not any(negatives[k]["rejected"] is False for k in negatives
                    if k != "baseline_good")
    )
    (here / "evidence.json").write_text(
        json.dumps(dict(summary=summary,
                        s81=s81, historical=hist, noninterference=ni,
                        recovery=recovery, negatives=negatives,
                        arms={k: dict(slots=r["slots"], gate_records=r["gate_records"],
                                      ticks_tail=r["ticks"][-1:] if r["ticks"] else [],
                                      final_ledgers=r["final_ledgers"],
                                      config=r["config"])
                              for k, r in results.items()}),
                   ensure_ascii=False, indent=1, default=str),
        encoding="utf-8")
    (here / "run_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("RUN DONE.")
    print(f"  budget fetches={budget['fetches']}/{chk.FETCH_CAP} "
          f"steps={budget['steps']}/{chk.TOTAL_STEP_CAP} arms={len(results)}")
    print(f"  s81.all_match={s81['all_match']}  historical.matches={hist['matches']}  "
          f"noninterference.ok={ni['noninterference_ok']}")
    print(f"  checker statuses={ {k: reports[k]['status'] for k in reports} }")
    print(f"  overall_ok={summary['overall_ok']}")


if __name__ == "__main__":
    main()
