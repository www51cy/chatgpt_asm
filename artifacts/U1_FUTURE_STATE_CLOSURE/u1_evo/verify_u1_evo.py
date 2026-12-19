#!/usr/bin/env python3
"""§74 U1-EVO collision-v1 — Codex focused ENGINEERING integration harness.

SYNTHETIC ENGINEERING FIXTURES ONLY. Nothing here is natural-history or
stage-9/10 evidence. The fixtures construct a validated-copy boundary (a dead
child carrying a None + a pre-seeded validated lease) and a pure-search founder
state x0 whose *frozen widened law* advance x2 satisfies the frozen native gate
trigger, so that exactly one native block occurs on tick 0. The block and the
redirected content write are produced by the REAL inherited engine code; only
the starting boundary is synthesised. `natural_computation=false`.

Authorization: artifacts/U1_FUTURE_STATE_CLOSURE/u1_evo/MANAGER_74.md
  - inherit frozen U1 + existing checkpoint/serialization interfaces;
  - focused integration tests: no-block native parity; actual native block
    identity + program unchanged + exactly one content change; candidate /
    reference phase parity; no extra fetch/ISA; event stream and checkpoint
    restore of the actual custom class;
  - at most 128 cumulative pool.step attempts, each logged BEFORE invocation;
  - stop on failure, retain evidence, no repeated retries. No natural budget.
"""
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics",
          ROOT / "engineering/interfaces", ROOT / "engineering/candidates", HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from asm_core.bootstrap import BootstrapPool
from asm_core.state import candidate_step as widened_step
from asm_core.state import reference_step as widened_reference_step
from asm_core._bootstrap.state import unpack as unpack_state
from asm_core._bootstrap.state import flat as flat_state
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_evo_collision import EvoCollisionPool, PROFILE
from engineering.candidates.evo_collision import collision_update
from checkpoint import (capture_checkpoint, restore_checkpoint,
                        write_checkpoint, read_checkpoint)

CAP = 128
TAPE_CHAR = "乙"
TAPE_LEN = 40


# --------------------------------------------------------------------------- #
# attempt ledger: charge every pool.step BEFORE invoking it, cumulatively <=128
# --------------------------------------------------------------------------- #
class Budget:
    def __init__(self, path, cap=CAP):
        self.path = Path(path)
        self.cap = cap
        self.n = 0
        self.fh = open(self.path, "w", encoding="utf-8")

    def step(self, pool, label, t):
        self.n += 1
        if self.n > self.cap:
            self.fh.write(json.dumps({"event": "abort_over_budget", "n": self.n}) + "\n")
            self.fh.flush()
            raise RuntimeError("attempt budget exceeded")
        self.fh.write(json.dumps({"event": "attempt", "n": self.n, "pool": label,
                                  "tick": t}) + "\n")
        self.fh.flush()
        pool.step(t)
        self.fh.write(json.dumps({"event": "done", "n": self.n, "pool": label,
                                  "tick": t}) + "\n")
        self.fh.flush()

    def close(self):
        self.fh.close()


def snapshot(pool):
    return [tuple(getattr(n, k) for k in Node.__slots__)
            for _, n in sorted(pool.nodes.items())]


def mk(cls, x0, budget=TAPE_LEN, ttl=40000, cap=3):
    return cls(list(x0), capacity=cap, budget=budget, ttl=ttl,
               input_tape=TAPE_CHAR * budget, input_law="widened", reference=False)


def find_founder(ch0):
    """Pure search (zero pool.step): x0 whose frozen advance x2 fires the gate.

    The gate reads ``n.mem[addr]`` over the full 92-trit memory; the founder's
    program region is all zeros at tick 0, so a block requires a program-region
    address (>=48) whose stored trit (0) differs from the proposed value.
    """
    rng = random.Random(7402)
    for it in range(2_000_000):
        x0 = [rng.randrange(3) for _ in range(48)]
        x2 = flat_state(widened_step(unpack_state(tuple(x0)), ch0))
        d = hashlib.sha256(bytes(x2)).digest()
        if int.from_bytes(d[:8], "big") % 27:
            continue
        addr = int.from_bytes(d[8:16], "big") % 92
        if addr < 48:
            continue
        val = int.from_bytes(d[16:24], "big") % 3
        if val == 0 or addr >= len(x2) + 44:   # program region holds 0; need old != val
            continue
        return x0, list(x2), addr, val, it
    raise RuntimeError("no founder state found in search bound")


def plant_boundary(pool, pc_block):
    """Synthesise the validated-copy boundary that makes one native block fire."""
    child = Node(1, 0, 1, [None] * 92, 0, live=False)
    pool.nodes[1] = child
    pool.nextid = 2
    pool.parent_map[1] = (0, 0, 1)
    pool.validated.add((0, 1))
    pool.leases[(0, 1)] = set(range(48 + 4 * pc_block, 52 + 4 * pc_block))
    pool.nodes[0].child = 1
    pool.nodes[0].pc = pc_block
    return child


# --------------------------------------------------------------------------- #
def main():
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(ROOT)).decode().strip()
    tag = "integration74_run"
    if "--tag" in sys.argv:
        tag = sys.argv[sys.argv.index("--tag") + 1]
    run_dir = HERE / "evidence" / tag
    run_dir.mkdir(parents=True, exist_ok=False)          # exclusive; never overwrite
    budget = Budget(run_dir / "attempts.jsonl")
    evidence = {
        "section": "74",
        "harness": "verify_u1_evo.py",
        "run_tag": tag,
        "input_head": head,
        "authorization": "artifacts/U1_FUTURE_STATE_CLOSURE/u1_evo/MANAGER_74.md",
        "synthetic": True,
        "natural_computation": False,
        "attempt_cap": CAP,
        "frozen_sources": {},
        "candidate_sources": {},
        "tests": {},
    }

    for rel in ("bases/U1/G14J/source/asm_core/bootstrap.py",
                "bases/U1/G14J/source/asm_core/state.py",
                "bases/U1/G14J/source/asm_core/_bootstrap/pool.py",
                "bases/U1/G14J/source/asm_core/_bootstrap/fairpool.py",
                "bases/U1/G14J/source/asm_core/_bootstrap/mutation_revival.py",
                "bases/U1/G14J/source/asm_core/_bootstrap/validated_copy_leases.py"):
        evidence["frozen_sources"][rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
    for rel in ("engineering/candidates/evo_collision.py",
                "engineering/candidates/u1_evo_collision.py",
                "engineering/interfaces/checkpoint.py"):
        evidence["candidate_sources"][rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()

    # identity inheritance ------------------------------------------------- #
    assert EvoCollisionPool.__mro__[1] is BootstrapPool
    assert EvoCollisionPool.profile_record.__qualname__.startswith("EvoCollisionPool")
    p_probe = mk(EvoCollisionPool, tuple(0 for _ in range(48)))
    assert p_probe.step_fn is widened_step
    assert p_probe.profile_record()["profile"] == PROFILE
    assert BootstrapPool.__module__ == "asm_core.bootstrap"
    evidence["tests"]["identity_inheritance"] = {
        "mro_parent": EvoCollisionPool.__mro__[1].__name__,
        "step_fn_id": f"{p_probe.step_fn.__module__}:{p_probe.step_fn.__qualname__}",
        "profile": p_probe.profile_record()["profile"],
        "verdict": "PASS",
    }

    # Test A: no-block native parity ------------------------------------- #
    x0a = tuple((i * 2 + 1) % 3 for i in range(48))
    a_base, a_cand = mk(BootstrapPool, x0a), mk(EvoCollisionPool, x0a)
    for t in range(10):
        budget.step(a_base, "A/base", t)
        budget.step(a_cand, "A/candidate", t)
        assert snapshot(a_base) == snapshot(a_cand), ("A nodes", t)
        va, vc = vars(a_base), vars(a_cand)
        keys = (set(va) | set(vc)) - {"nodes", "rng", "step_fn", "collision_events"}
        assert set(va) - {"collision_events"} == set(vc) - {"collision_events"}
        for k in sorted(keys):
            assert va[k] == vc[k], ("A attr", k, t)
        assert a_base.step_fn is a_cand.step_fn
        assert a_base.rng.getstate() == a_cand.rng.getstate()
    assert a_base.blocks == [] and a_cand.blocks == []
    assert a_cand.collision_events == []
    evidence["tests"]["A_no_block_native_parity"] = {
        "ticks": 10, "blocks_base": len(a_base.blocks),
        "blocks_candidate": len(a_cand.blocks),
        "collision_events": len(a_cand.collision_events),
        "active_steps_base": dict(a_base.active_steps),
        "active_steps_candidate": dict(a_cand.active_steps),
        "verdict": "PASS",
    }

    # pure search for a founding state that fires the gate on tick 0 -------- #
    ch0 = TAPE_CHAR  # tick-0 input character == tape[0]
    fx0, fx2, faddr, fval, fiter = find_founder(ch0)
    pc_block = (faddr - 48) // 4
    assert 48 + 4 * pc_block <= faddr <= 51 + 4 * pc_block
    collide_addr, collide_val = collision_update(tuple(fx2), 0, fval)  # gate old is program 0
    evidence["synthetic_boundary"] = {
        "search_iterations": fiter,
        "founder_state": fx0,
        "post_update_state_x2": fx2,
        "gate_program_address": faddr,
        "gate_value": fval,
        "pc_block": pc_block,
        "collision_content_address": collide_addr,
        "collision_expected_value": collide_val,
        "note": "x2 = frozen widened law applied to (x0, tape[0]); search is pure, 0 pool.step",
    }

    # Test B: actual native block identity, program unchanged, one content change
    b = mk(EvoCollisionPool, fx0)
    plant_boundary(b, pc_block)
    b.nodes[0].halt = True  # isolate: no ISA execution this tick
    budget.step(b, "B/halted", 0)
    assert len(b.blocks) == 1, b.blocks
    blk = b.blocks[0]
    assert len(b.collision_events) == 1
    ev = b.collision_events[0]
    assert (blk["tick"], blk["uid"], blk["address"], blk["old"], blk["new"]) == (
        0, 0, faddr, 0, fval)                       # gate old = zero program trit
    assert (ev["tick"], ev["uid"], ev["block_index"]) == (0, 0, 0)
    assert (ev["rejected_address"], ev["rejected_old"], ev["rejected_new"]) == (faddr, 0, fval)
    assert ev["address"] == collide_addr
    assert ev["address"] == int.from_bytes(
        hashlib.sha256(bytes(fx2)).digest()[24:32], "big") % 48
    assert ev["old"] == fx2[collide_addr]
    assert ev["new"] == (ev["old"] + fval - 0) % 3
    bm = b.nodes[0].mem
    assert bm[:48] != fx2 and bm[48:] == [0] * 44            # program unchanged
    assert bm[collide_addr] == ev["new"]
    diff = [i for i in range(48) if bm[i] != fx2[i]]
    assert diff == [collide_addr], diff                       # exactly one content change
    assert not any(b.active_steps.values())                  # no ISA executed
    evidence["tests"]["B_block_identity_one_content_change"] = {
        "block": blk, "collision_event": ev, "content_diff_addresses": diff,
        "program_unchanged": True, "active_steps": dict(b.active_steps),
        "verdict": "PASS",
    }

    # Test C: real execution slot + no extra fetch/ISA (candidate vs base) --
    c_cand = mk(EvoCollisionPool, fx0); plant_boundary(c_cand, pc_block)
    c_base = mk(BootstrapPool, fx0); plant_boundary(c_base, pc_block)
    budget.step(c_base, "C/base", 0)
    budget.step(c_cand, "C/candidate", 0)
    assert len(c_base.blocks) == 1 and len(c_cand.blocks) == 1
    assert c_base.blocks[0] == c_cand.blocks[0]
    assert not hasattr(c_base, "collision_events")
    assert len(c_cand.collision_events) == 1
    # real execution: the same single ISA slot ran in both. With the frozen
    # persistent reuse, an op0 at a node holding a pending dead child advances
    # via the reuse shortcut (reused+=1, active_steps+=1) with no ALLOC event.
    assert c_base.active_steps == c_cand.active_steps == {0: 1}, (
        c_base.active_steps, c_cand.active_steps)
    assert c_base.reused == c_cand.reused == 1, (c_base.reused, c_cand.reused)
    assert c_base.events == c_cand.events
    assert c_base.nextid == c_cand.nextid
    # program identical; content differs at exactly the collision address
    assert c_cand.nodes[0].mem[48:] == c_base.nodes[0].mem[48:] == [0] * 44
    assert c_base.nodes[0].mem[:48] == fx2            # base: no collision, generic write vetoed
    cdiff = [i for i in range(48) if c_cand.nodes[0].mem[i] != c_base.nodes[0].mem[i]]
    assert cdiff == [collide_addr], cdiff
    # all node fields equal except uid0 content at the collision address
    for uid in sorted(set(c_base.nodes) | set(c_cand.nodes)):
        bn, cn = c_base.nodes.get(uid), c_cand.nodes.get(uid)
        assert (bn is None) == (cn is None), ("node presence", uid)
        if bn is None:
            continue
        for k in Node.__slots__:
            if uid == 0 and k == "mem":
                continue
            assert getattr(bn, k) == getattr(cn, k), ("field", uid, k)
    evidence["tests"]["C_real_execution_slot"] = {
        "block_equal": True,
        "active_steps_equal": dict(c_cand.active_steps),
        "frozen_persistent_reuse": int(c_cand.reused),
        "events_equal": True,
        "content_diff_vs_base": cdiff,
        "base_content_equals_x2": True,
        "verdict": "PASS",
    }

    # Test D: event stream + checkpoint restore of the actual custom class --
    d = mk(EvoCollisionPool, fx0); plant_boundary(d, pc_block); d.nodes[0].halt = True
    budget.step(d, "D/original", 0)
    assert d.collision_events, "expected an event to serialise"
    cp = capture_checkpoint(d, run_id="u1-evo-integration")
    write_checkpoint(run_dir / "checkpoint.json", cp)
    cp2 = read_checkpoint(run_dir / "checkpoint.json")
    d2 = mk(EvoCollisionPool, fx0)          # identical constructor args; restore replaces state
    restore_checkpoint(d2, cp2)
    assert snapshot(d) == snapshot(d2)
    assert d.collision_events == d2.collision_events
    vd = {k: v for k, v in vars(d).items() if k not in {"nodes", "rng", "step_fn"}}
    vd2 = {k: v for k, v in vars(d2).items() if k not in {"nodes", "rng", "step_fn"}}
    assert vd == vd2, set(vd) ^ set(vd2)
    for t in (1, 2, 3):
        budget.step(d, "D/original-cont", t)
        budget.step(d2, "D/restored-cont", t)
        assert snapshot(d) == snapshot(d2), ("D continue nodes", t)
        assert d.collision_events == d2.collision_events, ("D continue events", t)
    # cross-class rejection both directions (fresh pools; 0 steps)
    base_chk = capture_checkpoint(mk(BootstrapPool, fx0), run_id="base-probe")
    evo_chk = capture_checkpoint(mk(EvoCollisionPool, fx0), run_id="evo-probe")
    rej = {}
    try:
        restore_checkpoint(mk(EvoCollisionPool, fx0), base_chk)
    except TypeError:
        rej["base_into_evo"] = "TypeError"
    try:
        restore_checkpoint(mk(BootstrapPool, fx0), evo_chk)
    except TypeError:
        rej["evo_into_base"] = "TypeError"
    assert rej == {"base_into_evo": "TypeError", "evo_into_base": "TypeError"}, rej
    evidence["tests"]["D_checkpoint_event_stream"] = {
        "collision_events_after_tick0": d.collision_events[:1],
        "continued_ticks": [1, 2, 3],
        "restore_equality": True,
        "cross_class_rejection": rej,
        "verdict": "PASS",
    }

    # Test E: candidate / reference phase parity (pure widened law) -------- #
    rng = random.Random(7403)
    n_cases = 0
    for _ in range(2048):
        z = [rng.randrange(3) for _ in range(48)]
        for ch in ("乙", "丙", "丁", "甲", "z", "\u00e9"):
            a_state = flat_state(widened_step(unpack_state(tuple(z)), ch))
            b_state = flat_state(widened_reference_step(unpack_state(tuple(z)), ch))
            assert a_state == b_state, (z, ch)
            n_cases += 1
    evidence["tests"]["E_candidate_reference_phase_parity"] = {
        "cases": n_cases, "machine_ticks": 0, "verdict": "PASS",
    }

    # Note: D cross-class probes used 0 pool.step; capture only.
    evidence["attempts_total"] = budget.n
    evidence["verdict"] = "PASS"
    budget.close()
    (run_dir / "evidence.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    print(json.dumps({k: evidence[k] for k in
                      ("verdict", "attempts_total", "synthetic", "natural_computation")},
                     sort_keys=True))
    print("evidence:", run_dir / "evidence.json")


if __name__ == "__main__":
    main()
