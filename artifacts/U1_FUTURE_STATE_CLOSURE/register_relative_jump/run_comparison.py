#!/usr/bin/env python3
"""§60 REGISTER-RELATIVE-JUMP — Codex ONE scientific comparison (D-admitted).

D admission: science/U1_REGISTER_RELATIVE_JUMP_PREFLIGHT.md (commit e231b60),
"工程限定 PASS / READY_FOR_COMPARISON". Per D §4 this is the single A-approved
one comparison, handed to Codex; NO further A re-approval. It must first pass the
zero-step preflight (D §4.1), else BLOCKED and no machine step is taken.

Two independent fresh instances from the opening state, same seed:
  base      = asm_core.bootstrap.BootstrapPool           (frozen U1 path-b)
  candidate = engineering.candidates.u1_register_jump.RegisterRelativeJumpPool
shared: seed 021200211200222202210201111101000121220222101102, blank44 default,
capacity=3, ttl=40000, input_law="widened", reference=False,
input_tape = frozen 68488-char shuffle51042 prefix.
Each arm <= 68488 actual step attempts; two arms <= 136976; no live -> stop;
no extension / search / extra fetch / intervention / historical restore / rerun.

Seals each arm separately: per-tick full state (states.jsonl.gz), native appended
ledgers (events.json.gz), boundary checkpoints (ckpt/), summary ({label}.json).
Reuses the accepted interfaces (asm_core, checkpoint); introduces no new platform
beyond this one-shot explicit candidate entry. Candidate observation keys
(jump_reg, base_next_pc) stay observations, never dynamics.

Run from the repository root:
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source \
    python3 artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/run_comparison.py
"""
from __future__ import annotations
import gzip
import hashlib
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics", ROOT / "engineering/interfaces"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

# ---- frozen comparison constants ----
SEED = "021200211200222202210201111101000121220222101102"
BUDGET = 68488
CKPT_TICKS = (4096, 16384)  # bounded recoverable boundaries; full per-tick states cover the rest
PREFIX = HERE / "input" / "u1_switch_shuffle51042_prefix68488.txt"
PREREG = HERE / "comparator_prereg.json"
RUNS = HERE / "runs"

# original package (Codex local) — D bound these by §58 SHA
ZIP = Path("/tmp/asm_sync/ASM_RC16_M52B_selector_rule_joint_causality_complete_v1.zip")
FULL = Path("/tmp/asm_sync/x/ASM_RC16_M52B_selector_rule_joint_causality_complete_v1/tapes/u1_switch_shuffle51042.txt")
ZIP_SHA = "c449cd6273f0b3cb1228f4b357ac1b1088ab6934aac2ae5a205c5dee930062cc"
TAPE_SHA = "7dfbd435078cb49d5d9b30a99b7a28f5b0322c2dfa411eb06b12eb135569f021"
TAPE_CHARS = 100000
INPUT_SHA = "12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _load_verify_module():
    spec = importlib.util.spec_from_file_location("verify_g14j_e4i", ROOT / "tools" / "verify_g14j_e4i.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def preflight() -> dict:
    """Zero-step D §4.1 gate. Raises on any mismatch → caller writes BLOCKED."""
    r = {}

    # original package identity + tape member binding
    zip_b = ZIP.read_bytes()
    r["zip_sha256"] = sha_bytes(zip_b)
    if r["zip_sha256"] != ZIP_SHA:
        raise RuntimeError(f"original ZIP SHA mismatch: {r['zip_sha256']}")
    with zipfile.ZipFile(ZIP) as z:
        tb = z.read("tapes/u1_switch_shuffle51042.txt")
    r["zip_tape_member_sha256"] = sha_bytes(tb)
    if r["zip_tape_member_sha256"] != TAPE_SHA:
        raise RuntimeError("ZIP tape member SHA mismatch")

    # full tape (unpacked original)
    full_b = FULL.read_bytes()
    full = full_b.decode("utf-8")
    r["full_tape_sha256"] = sha_bytes(full_b)
    r["full_tape_chars"] = len(full)
    if r["full_tape_sha256"] != TAPE_SHA or len(full) != TAPE_CHARS:
        raise RuntimeError("full tape identity mismatch")

    # frozen comparison prefix: exact head of the full tape + SHA
    pref_b = PREFIX.read_bytes()
    pref = pref_b.decode("utf-8")
    r["prefix_sha256"] = sha_bytes(pref_b)
    r["prefix_chars"] = len(pref)
    if r["prefix_sha256"] != INPUT_SHA or len(pref) != BUDGET:
        raise RuntimeError("comparison prefix SHA/length mismatch")
    if pref != full[:BUDGET]:
        raise RuntimeError("comparison prefix != full tape head (char-for-char)")
    r["prefix_equals_full_head"] = True

    # frozen 119 originals: existing verify_base(), pure SHA, no machine step
    vb = _load_verify_module()
    vb.verify_base()
    r["frozen_base_119"] = "PASS"

    # candidate / interface / matrix_ops SHAs against the frozen prereg
    pre = json.loads(PREREG.read_text(encoding="utf-8"))
    src = pre["source_identity"]
    for f, h in src["candidate_files_sha256"].items():
        if sha_file(ROOT / f) != h:
            raise RuntimeError(f"candidate file SHA drift: {f}")
    for f, h in src["interfaces_sha256"].items():
        if sha_file(ROOT / "engineering/interfaces" / f) != h:
            raise RuntimeError(f"interface SHA drift: {f}")
    if sha_file(ROOT / "mathematics" / "matrix_ops.py") != src["mathematics_matrix_ops_sha256"]:
        raise RuntimeError("matrix_ops SHA drift")
    r["candidate_interfaces_matrix_md5"] = "MATCH prereg"
    return r


def ns(pool) -> list:
    return [[getattr(n, k) for k in n.__slots__] for _uid, n in sorted(pool.nodes.items())]


def run_arm(label: str, pool) -> dict:
    from checkpoint import capture_checkpoint, write_checkpoint  # accepted interface

    enc = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    outdir = RUNS / label
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "ckpt").mkdir(exist_ok=True)

    entry = {
        "label": label,
        "entry_class": f"{type(pool).__module__}:{type(pool).__qualname__}",
        "mro": [f"{c.__module__}:{c.__qualname__}" for c in type(pool).mro()],
        "step_fn": f"{getattr(pool.step_fn, '__module__', '')}:{getattr(pool.step_fn, '__qualname__', '')}",
        "profile": pool.profile_record(),
        "input_law": pool.input_law, "reference": pool.reference,
        "budget": pool.budget, "capacity": pool.capacity, "ttl": pool.ttl,
        "input_cursor_start": pool._next_tick,
        "input_tape_sha256": pool.input_tape_sha256,
        "one_time_invocation": True,
    }

    init_len = {k: len(v) for k, v in vars(pool).items() if isinstance(v, list)}
    ckpt_ticks = set(CKPT_TICKS)

    states_sha = hashlib.sha256()
    attempts = 0
    last_t = None
    live_node_ticks = 0
    with gzip.open(outdir / f"{label}_states.jsonl.gz", "wt", compresslevel=1) as f:
        for t in range(BUDGET):
            if sum(1 for n in pool.nodes.values() if n.live) == 0:
                break  # no live -> stop (do not extend)
            pool.step(t)
            attempts += 1
            last_t = t
            state = [t, ns(pool)]
            line = enc(state) + "\n"
            f.write(line)
            states_sha.update(line.encode("utf-8"))
            live_node_ticks += sum(1 for n in pool.nodes.values() if n.live)
            if t in ckpt_ticks:
                write_checkpoint(outdir / "ckpt" / f"cp_{t}.json", capture_checkpoint(pool, run_id=f"{label}@{t}"))

    logs = {k: v[init_len.get(k, 0):] for k, v in vars(pool).items() if isinstance(v, list)}
    raw = enc(logs)
    with gzip.open(outdir / f"{label}_events.json.gz", "wt", compresslevel=1) as f:
        f.write(raw)

    births = [list(e) for e in logs.get("events", [])
              if isinstance(e, (list, tuple)) and e and e[0] == "BIRTH"]

    summary = {
        "label": label,
        "entry": entry,
        "attempts": attempts,
        "last_completed_tick": last_t,
        "input_cursor_end": pool._next_tick,
        "live_node_ticks": live_node_ticks,
        "states_hash": states_sha.hexdigest(),
        "events_hash": hash_bytes(raw),
        "births": births,
        "n_births": len(births),
        "fetches": len(logs.get("trace", [])),
        "flow_events": len(logs.get("flow_events", [])),
        "ledger_sizes": {k: len(v) for k, v in logs.items()},
        "checkpoint_ticks": [t for t in ckpt_ticks if t <= (last_t if last_t is not None else -1)],
        "terminal": ns(pool),
    }
    (outdir / f"{label}.json").write_text(enc(summary))
    print(f"[{label}] attempts={attempts} last_tick={last_t} births={len(births)} "
          f"fetches={summary['fetches']} states_sha={summary['states_hash'][:16]}", flush=True)
    return summary


def hash_bytes(b) -> str:
    if isinstance(b, str):
        b = b.encode("utf-8")
    return hashlib.sha256(b).hexdigest()


def factual_paths(base: dict, cand: dict) -> dict:
    """Factual state/birth divergence between the two sealed arms (no interpretation)."""
    def load(label):
        with gzip.open(RUNS / label / f"{label}_states.jsonl.gz", "rt") as f:
            for line in f:
                yield json.loads(line)
    first_div = None
    diff_ticks = 0
    common = 0
    for (bt, bs), (ct, cs) in zip(load(base["label"]), load(cand["label"])):
        common += 1
        if bs != cs:
            diff_ticks += 1
            if first_div is None:
                first_div = bt
    return {
        "common_state_ticks": common,
        "first_state_divergence_tick": first_div,
        "state_diff_ticks": diff_ticks,
        "state_equal_ticks": common - diff_ticks,
    }


def main() -> int:
    RUNS.mkdir(parents=True, exist_ok=True)
    pre = {}
    try:
        pre = preflight()
        pre["status"] = "PASS"
    except Exception as exc:  # BLOCKED: no machine step taken
        pre = {"status": "BLOCKED", "error": f"{type(exc).__name__}: {exc}"}
        (RUNS / "preflight.json").write_text(json.dumps(pre, indent=1, ensure_ascii=False))
        print("PREFLIGHT BLOCKED:", pre["error"], flush=True)
        return 2
    (RUNS / "preflight.json").write_text(json.dumps(pre, indent=1, ensure_ascii=False))

    from asm_core.bootstrap import BootstrapPool
    from engineering.candidates.u1_register_jump import RegisterRelativeJumpPool, PROFILE

    tape = PREFIX.read_text(encoding="utf-8")
    assert len(tape) == BUDGET
    kw = dict(capacity=3, ttl=40000, input_tape=tape, budget=BUDGET,
              input_law="widened", reference=False)

    base_pool = BootstrapPool(SEED, **kw)
    cand_pool = RegisterRelativeJumpPool(SEED, **kw)
    assert cand_pool._next_tick == 0 and base_pool._next_tick == 0

    base = run_arm("base_u1", base_pool)
    cand = run_arm("candidate_reljump", cand_pool)

    manifest = {
        "comparison": "§60 REGISTER-RELATIVE-JUMP one comparison (D-admitted)",
        "preflight": pre,
        "constants": {"seed": SEED, "budget": BUDGET, "capacity": 3, "ttl": 40000,
                      "input_law": "widened", "reference": False,
                      "input_tape_sha256": INPUT_SHA, "candidate_profile": PROFILE},
        "base": base,
        "candidate": cand,
        "factual_paths": factual_paths(base, cand),
        "budget_used": {"base": base["attempts"], "candidate": cand["attempts"],
                        "total": base["attempts"] + cand["attempts"], "cap": 2 * BUDGET},
        "note": "Raw sealed evidence + factual counts only. Functional interpretation "
                "(old role retained? new role formed? joint consumption?) is C's step; "
                "provenance/copy_checks cover program region only — state-region child "
                "writes are not logged (do not infer no-write from no-record).",
    }
    (RUNS / "comparison_manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print("\nMANIFEST ->", RUNS / "comparison_manifest.json", flush=True)
    print(json.dumps(manifest["factual_paths"], ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
