"""WN1 single-entry fixed-count natural-run harness (Codex, decisions §55).

PRE-REGISTRATION DELIVERY (step 1). This file is the pre-registered runner for
the single WN1 natural observation. It is **not executed** in step 1. Importing
this module is pure: it must never import the engine at module top level, so the
pure control layer (start marker / per-step ledger / budget gate / stop &
exception logs) can be exercised by D with fakes and *no* real engine.

The engine, the native checkpoint writer, the pure semantic decoder and the
input-domain statistics are all imported **lazily inside the real path** and only
run by ``real_main()`` during the one authorized natural run, after D issues
READY_TO_RUN on the exact pre-registration. The step-1 tests import only this
module's pure layer; they never call ``real_main`` and never load ``asm_core``.

Frozen scope (§55): one founder, one instance, blank 48/44, capacity 3,
ttl 20000, budget 60000, historical candidate law, reference=False, default
mechanisms unchanged; explicit 64-scalar wide tape repeated to 60000 scalars;
<=60000 step attempts; <=180000 live opportunities; no run(), no recovery, no
fetch beyond native step, no counterfactual, no input search, no gate-preimage
search, no observer hooks / override / MRO change, no generic checker /
budget_gate. One exclusive external start marker (no restart / reset / delete).
Per-step persistent ordinal+tick ledger with flush+fsync.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import sys
import time

# ============================ frozen constants ==============================
TASK_ID = "WN1"
AUTHZ_ID = "WN1-NATURAL-ORG-2026-12"

ROOT = "/root/chatgpt_asm"
WN1_DIR = os.path.join(ROOT, "artifacts/U1_FUTURE_STATE_CLOSURE/wn1")
RUN_DIR = WN1_DIR + "/run"                         # absolute, frozen in PREREG
TAPE_PATH = WN1_DIR + "/input_tape.txt"
PROTOCOL_PATH = WN1_DIR + "/PROTOCOL.md"
RUNNER_PATH = os.path.abspath(__file__)
MANIFEST_PATH = WN1_DIR + "/permission_manifest.json"
PREREG_PATH = WN1_DIR + "/PREREG.json"
MIRROR_PATH = ROOT + "/bases/U1/G14J_mirror.sha256"
BASE_DIR = ROOT + "/bases/U1/G14J"

CAP = 3
TTL = 20000
BUDGET = 60000
MAX_STEP_ATTEMPTS = BUDGET              # one natural run: <= 60000 step attempts
MAX_LIVE_OPPORTUNITIES = CAP * BUDGET  # <= 180000 live opportunities
INPUT_LAW = "historical"
REFERENCE = False
INPUT_SCALARS = 60000
EXPECTED_TAPE_SHA256 = (
    "5878da354a3d0cc1c78ae19c5b3e281b474aff7c63e2eab971746e2f5a082804")

# Declared expectations re-verified (zero step) at real-run startup. These must
# match the frozen Bootstrap source; D preflight checks them statically.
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
EXPECTED_PROFILE = dict(
    profile="historical-bootstrap-path-b",
    source_pin="510d1520f",
    input_law="historical",
    reference=False,
    configuration_matches_defaults=True,
    initial_state="0" * 48,
    initial_program="0" * 44,
    capacity=CAP,
    budget=BUDGET,
    ttl=TTL,
    input_tape_sha256=EXPECTED_TAPE_SHA256,
)

NODE_FIELDS = ("uid", "parent", "gen", "born", "live", "pc", "ptr", "reg",
               "child", "halt", "fault")
# Native per-tick evidence streams whose *new suffix* is saved each tick.
NATIVE_LEDGERS = ("events", "trace", "flow_events", "soft_events",
                  "provenance", "copy_checks", "blocks", "generic_writes",
                  "revivals", "removed", "validated", "leases")


# ============================ pure helpers ==================================
class HarnessError(Exception):
    """Base class for WN1 harness refusals."""


class BlockedError(HarnessError):
    """Pre-registration / identity / mandatory-state problem -> BLOCKED."""


class AlreadyStarted(HarnessError):
    """The one-time start marker already exists; no restart / reset allowed."""


class LedgerError(HarnessError):
    """Illegal ordinal / tick in the per-step ledger."""


class EvidenceBreakage(HarnessError):
    """A key evidence continuity / legal-domain check failed at a tick."""


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _hash_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_json_atomic(path: str, obj) -> None:
    tmp = f"{path}.tmp.{os.getpid()}.{time.time_ns()}"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, sort_keys=True, indent=2)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def effective_input_class(ch: str) -> tuple:
    """sigma(ch) = (int.from_bytes(utf8,"big") % 2187, 8*len(utf8)).

    Pure descriptive statistic only; the engine's input_domain is authoritative.
    """
    b = ch.encode("utf-8")
    return int.from_bytes(b, "big") % 2187, 8 * len(b)


def assert_authorized_paths(run_dir: str = RUN_DIR) -> None:
    """Reject any run directory other than the single frozen absolute path."""
    if not os.path.isabs(run_dir):
        raise BlockedError(f"run dir must be absolute: {run_dir!r}")
    if run_dir != RUN_DIR:
        raise BlockedError(f"run dir is not the frozen absolute dir: {run_dir!r}")
    base = os.path.realpath(WN1_DIR)
    real = os.path.realpath(run_dir)
    if os.path.commonpath([real, base]) != base:
        raise BlockedError(f"run dir escapes WN1 dir: {run_dir!r}")


# ============================ one-time start ================================
class OneTimeStartMarker:
    """External exclusive start marker; cannot be overwritten / restarted.

    Uses O_CREAT|O_EXCL so a second process (or a re-run) is refused. The run
    has no delete / retry / reset path — deleting the marker is an OS action
    outside the harness promise (documented boundary, not a sandbox).
    """

    def __init__(self, run_dir: str = RUN_DIR, authz_id: str = AUTHZ_ID):
        self.run_dir = run_dir
        self.authz_id = authz_id
        self.path = os.path.join(run_dir, authz_id + ".RUN_STARTED")

    def begin(self, info: dict) -> None:
        os.makedirs(self.run_dir, exist_ok=True)
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise AlreadyStarted(
                f"authorization {self.authz_id!r} already started; "
                "no restart / reset / delete allowed")
        try:
            os.write(fd, (json.dumps(info, sort_keys=True) + "\n").encode("utf-8"))
            os.fsync(fd)
        finally:
            os.close(fd)

    def exists(self) -> bool:
        return os.path.exists(self.path)


# ============================ per-step ledger ===============================
class StepLedger:
    """Append-only per-step ledger: integer ordinal + tick, flush + fsync each."""

    def __init__(self, path: str):
        self.path = path
        self._fh = None
        self.count = 0
        self._expected_ordinal = 1

    def open_exclusive(self) -> None:
        # A continuous single run: refuse to append on top of existing records.
        if os.path.exists(self.path) and os.path.getsize(self.path) > 0:
            raise LedgerError(
                "step ledger already has records; no restart / reset allowed")
        self._fh = open(self.path, "a", encoding="utf-8")

    def before_step(self, ordinal: int, tick: int) -> None:
        if self._fh is None:
            raise LedgerError("ledger not open")
        if ordinal != self._expected_ordinal:
            raise LedgerError(
                f"illegal ordinal {ordinal!r}, expected {self._expected_ordinal}")
        if not isinstance(tick, int) or tick != ordinal - 1:
            raise LedgerError(f"illegal tick {tick!r} for ordinal {ordinal}")
        self._fh.write(json.dumps({"ordinal": ordinal, "tick": tick},
                                  sort_keys=True) + "\n")
        self._fh.flush()
        os.fsync(self._fh.fileno())
        self.count += 1
        self._expected_ordinal += 1

    def close(self) -> None:
        if self._fh is not None:
            self._fh.close()
            self._fh = None


# ============================ stop / exception log ==========================
class RunLogger:
    def __init__(self, run_dir: str = RUN_DIR, authz_id: str = AUTHZ_ID):
        self.stop_path = os.path.join(run_dir, authz_id + ".STOP.json")
        self.exc_path = os.path.join(run_dir, authz_id + ".EXCEPTION.json")

    def stop(self, reason: str, info: dict | None = None) -> None:
        _write_json_atomic(self.stop_path,
                           dict(reason=reason, at=time.time(), **(info or {})))

    def exception(self, tick: int, ordinal: int, etype: str, erepr: str) -> None:
        _write_json_atomic(self.exc_path, dict(
            tick=tick, ordinal=ordinal, type=etype, repr=erepr, at=time.time()))


# ============================ fixed-count control ===========================
class FixedRunHarness:
    """Fixed-count single-entry control loop driving any pool-like object.

    ``pool_like`` must expose ``step(t:int) -> None`` and ``nodes`` (mapping
    uid -> node with a ``.live`` bool). The pure harness makes no engine call:
    optional ``evidence`` / ``boundary`` callables are supplied only by the real
    driver, so the tests can drive fakes with no engine.

    Order each iteration: (1) cap check *before* any step, (2) live / opportunity
    check, (3) persist ordinal+tick, (4) step, (5) evidence. An exception is
    logged and re-raised; the loop never continues (the pool also latches
    ``_ran``), preserving native side effects and the last legal boundary.
    """

    def __init__(self, marker: OneTimeStartMarker, ledger: StepLedger,
                 logger: RunLogger, *, max_attempts: int = MAX_STEP_ATTEMPTS,
                 max_live_opportunities: int = MAX_LIVE_OPPORTUNITIES,
                 evidence=None, boundary=None):
        self.marker = marker
        self.ledger = ledger
        self.log = logger
        self.max_attempts = max_attempts
        self.max_live = max_live_opportunities
        self.evidence = evidence
        self.boundary = boundary
        self.attempts = 0
        self.live_opportunities = 0
        self.last_good = None

    @staticmethod
    def _live(pool_like):
        nodes = getattr(pool_like, "nodes", None)
        if nodes is None:
            return None
        return sum(1 for n in nodes.values() if getattr(n, "live", False))

    def run(self, pool_like, start_tick: int = 0):
        t = start_tick
        while True:
            if self.attempts >= self.max_attempts:
                self.log.stop("CAP_REACHED", {"attempts": self.attempts,
                                              "tick": t})
                return "CAP"
            live = self._live(pool_like)
            if live == 0:
                self.log.stop("NO_LIVE", {"attempts": self.attempts, "tick": t})
                return "NO_LIVE"
            if live is not None:
                self.live_opportunities += live
                if self.live_opportunities > self.max_live:
                    self.log.stop("LIVE_OPPORTUNITY_CAP",
                                  {"attempts": self.attempts, "tick": t,
                                   "live_opportunities": self.live_opportunities})
                    return "LIVE_CAP"
            # preserve the last legal boundary (pre-step state) for the exception path
            if self.boundary is not None:
                self.last_good = self.boundary(pool_like, t)
            ordinal = self.attempts + 1
            self.ledger.before_step(ordinal, t)     # persist intent BEFORE step
            self.attempts += 1
            try:
                pool_like.step(t)
            except BaseException as exc:            # noqa: BLE001 - preserve, do not continue
                self.log.exception(t, ordinal, type(exc).__name__, repr(exc))
                if self.last_good is not None:
                    _write_json_atomic(os.path.join(
                        self.marker.run_dir, AUTHZ_ID + ".last_legal_boundary.json"),
                        self.last_good)
                self.log.stop("EXCEPTION", {"attempts": self.attempts, "tick": t})
                raise
            if self.evidence is not None:
                try:
                    self.evidence(pool_like, t)
                except EvidenceBreakage as exc:
                    self.log.stop("EVIDENCE_BREAKAGE",
                                  {"attempts": self.attempts, "tick": t,
                                   "detail": str(exc)})
                    raise
            t += 1


# ============================ prereg binding ===============================
def check_binding(expected_files: dict, paths: dict):
    """Pure content-hash binding check; returns list of (key, problem)."""
    problems = []
    for key, want in expected_files.items():
        p = paths.get(key)
        if p is None or not os.path.exists(p):
            problems.append((key, "absent"))
            continue
        got = _hash_file(p)
        if got != want:
            problems.append((key, f"{got}!={want}"))
    return problems


def verify_prereg_binding(prereg_path: str = PREREG_PATH):
    """Re-hash the immutable prereg files and refuse on any mismatch -> BLOCKED."""
    if not os.path.exists(prereg_path):
        raise BlockedError(f"pre-registration missing: {prereg_path}")
    with open(prereg_path, "r", encoding="utf-8") as fh:
        prereg = json.load(fh)
    if prereg.get("task") != TASK_ID:
        raise BlockedError(f"PREREG task mismatch: {prereg.get('task')!r}")
    if prereg.get("authz_id") != AUTHZ_ID:
        raise BlockedError(f"PREREG authz mismatch: {prereg.get('authz_id')!r}")
    if prereg.get("run_dir") != RUN_DIR:
        raise BlockedError(f"PREREG run_dir mismatch: {prereg.get('run_dir')!r}")
    paths = dict(input_tape=TAPE_PATH, protocol=PROTOCOL_PATH,
                 runner=RUNNER_PATH, manifest=MANIFEST_PATH)
    problems = check_binding(prereg.get("files", {}), paths)
    if problems:
        raise BlockedError(f"pre-registration changed after freeze: {problems}")
    return prereg


# ============================ static source identity (no engine) ============
def mirror_identity() -> dict:
    rows = []
    with open(MIRROR_PATH, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            h, p = line.split(None, 1)
            p = p.strip()
            fp = os.path.join(BASE_DIR, p)
            ex = os.path.exists(fp)
            ok = ex and _hash_file(fp) == h
            rows.append(dict(path=p, present=ex, match=ok))
    return dict(entries=len(rows),
                present=sum(1 for r in rows if r["present"]),
                absent=[r["path"] for r in rows if not r["present"]],
                mismatch=[r["path"] for r in rows if r["present"] and not r["match"]])


def tape_identity() -> dict:
    with open(TAPE_PATH, "r", encoding="utf-8") as fh:
        tape = fh.read()
    scalars = set(tape)
    classes = {effective_input_class(c) for c in tape}
    return dict(path=TAPE_PATH, scalars=len(tape),
                sha256_utf8=_sha_bytes(tape.encode("utf-8")),
                distinct_scalars=len(scalars),
                distinct_effective_classes=len(classes),
                bit_lengths=sorted({b for _, b in classes}),
                has_newline="\n" in tape)


def static_source_identity() -> dict:
    """Pure static identity. MRO/step_fn/profile are *declared* expectations,
    re-verified at real-run startup; NOT observed here (no engine in step 1)."""
    return dict(
        task=TASK_ID,
        authz_id=AUTHZ_ID,
        run_dir=RUN_DIR,
        mirror=mirror_identity(),
        tape=tape_identity(),
        expected_mro=EXPECTED_MRO,
        expected_step_fn=EXPECTED_STEP_FN,
        expected_profile=EXPECTED_PROFILE,
        physics=dict(cap=CAP, ttl=TTL, budget=BUDGET, input_law=INPUT_LAW,
                     reference=REFERENCE, initial_state="0" * 48,
                     initial_program="0" * 44),
        note=("MRO/step_fn/profile are declared expectations checked statically "
              "by D and re-verified zero-step at real-run startup; step 1 does "
              "not import the engine."),
    )


# ============================ real engine path (lazy) =======================
def bind_real_engine():
    """Import the frozen engine ONLY for the real run (lazy; never at import)."""
    for entry in (ROOT, BASE_DIR, BASE_DIR + "/source", ROOT + "/engineering/interfaces"):
        if entry not in sys.path:
            sys.path.insert(0, entry)
    from asm_core.bootstrap import BootstrapPool  # noqa: F401 (lazy)
    return BootstrapPool


def verify_runtime_identity(pool) -> dict:
    """Zero-step verification of mirror / MRO / step_fn / profile / tape."""
    actual_mro = [f"{c.__module__}.{c.__qualname__}" for c in type(pool).mro()]
    step_id = (f"{getattr(pool.step_fn, '__module__', '')}."
               f"{getattr(pool.step_fn, '__qualname__', '')}")
    profile = pool.profile_record()
    prof_ok = all(profile.get(k) == v for k, v in EXPECTED_PROFILE.items())
    tape_sha = _sha_bytes(pool.input_tape.encode("utf-8"))
    rep = dict(
        mro=actual_mro, mro_match=actual_mro == EXPECTED_MRO,
        step_fn=step_id, step_fn_match=step_id == EXPECTED_STEP_FN,
        profile=profile, profile_match=prof_ok,
        tape_sha256=tape_sha, tape_match=tape_sha == EXPECTED_TAPE_SHA256,
        mirror=mirror_identity(),
        zero_step=True,
    )
    rep["all_ok"] = (rep["mro_match"] and rep["step_fn_match"] and rep["profile_match"]
                     and rep["tape_match"] and rep["mirror"]["present"] == rep["mirror"]["entries"]
                     and not rep["mirror"]["absent"] and not rep["mirror"]["mismatch"])
    return rep


def _node_record(n) -> dict:
    d = {f: getattr(n, f) for f in NODE_FIELDS}
    mem = list(n.mem)
    d["mem"] = mem
    d["mem_fp"] = _sha_bytes(bytes(255 if v is None else v for v in mem))
    d["program"] = "".join("N" if v is None else str(v) for v in mem[48:])
    d["holes"] = [i for i, v in enumerate(mem) if v is None]
    return d


class _EvidenceWriter:
    """Append-only per-tick evidence: node table + native-ledger new suffixes.

    Full node memory is stored on the first tick and whenever it changes (delta
    cells only) plus a per-tick mem fingerprint -> lossless and size-bounded.
    Gate fields derived only from the boundary are labelled DERIVED, never DIRECT.
    """

    def __init__(self, run_dir: str):
        self.path = os.path.join(run_dir, AUTHZ_ID + ".evidence.jsonl")
        self._fh = open(self.path, "w", encoding="utf-8")
        self._ledger_pos = {}
        self._prev_mem = {}
        self._bounds = {}

    def _buffer(self, pool, name):
        led = getattr(pool, name, None)
        if isinstance(led, list):
            return led
        return None

    def tick(self, pool, t: int) -> None:
        rec = dict(tick=t, nodes={}, ledger_counts={}, suffixes={})

        # gate fields derived from the post-advance boundary are DERIVED only
        try:
            import effective_execution as ee  # lazy, pure decoder
            derived_ok = True
        except Exception:  # pragma: no cover
            ee, derived_ok = None, False

        for uid in sorted(pool.nodes):
            n = pool.nodes[uid]
            nr = _node_record(n)
            prev = self._prev_mem.get(uid)
            mem = nr.pop("mem")
            if prev is None:
                nr["mem_full"] = mem
                nr["mem_delta"] = None
            else:
                delta = {i: v for i, v in enumerate(mem) if prev[i] != v}
                nr["mem_full"] = None
                nr["mem_delta"] = delta
            self._prev_mem[uid] = mem
            rec["nodes"][uid] = nr

            if derived_ok and n.live:
                gf = ee.gate_fields(mem[:48])
                rec.setdefault("gate_derived", {})[uid] = dict(
                    stage="gate_fields(post-advance boundary)",
                    provenance="DERIVED", **gf,
                    note="boundary-derived; NOT DIRECT")

        for name in NATIVE_LEDGERS:
            led = self._buffer(pool, name)
            if led is None:
                rec["suffixes"][name] = None
                continue
            pos = self._ledger_pos.get(name, 0)
            rec["suffixes"][name] = led[pos:]
            self._ledger_pos[name] = len(led)
            rec["ledger_counts"][name] = len(led)

        # reg_source delta (native dict of uid -> last read/load record)
        reg = getattr(pool, "reg_source", None)
        if isinstance(reg, dict):
            rec["reg_source"] = dict(reg)

        self._fh.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
        self._fh.flush()
        os.fsync(self._fh.fileno())

    def close(self) -> None:
        self._fh.close()


def _snapshot_boundary(pool, t: int) -> dict:
    """Cheap pre-step boundary snapshot kept in memory for the exception path."""
    return dict(tick=t, nodes={uid: _node_record(pool.nodes[uid])
                               for uid in sorted(pool.nodes)})


def real_main(argv=None) -> int:
    """THE single fixed-count natural run. Invoked only after D READY_TO_RUN."""
    if argv is None:
        argv = sys.argv[1:]
    if argv:
        raise BlockedError(f"no arguments authorized for WN1: {argv!r}")

    assert_authorized_paths(RUN_DIR)
    prereg = verify_prereg_binding(PREREG_PATH)

    # zero-step identity is checked BEFORE any start marker / step.
    BootstrapPool = bind_real_engine()
    from checkpoint import capture_checkpoint  # lazy, native checkpoint writer

    with open(TAPE_PATH, "r", encoding="utf-8") as fh:
        tape = fh.read()
    if len(tape) != INPUT_SCALARS or _sha_bytes(tape.encode("utf-8")) != EXPECTED_TAPE_SHA256:
        raise BlockedError("input tape changed after pre-registration")

    pool = BootstrapPool("0" * 48, capacity=CAP, budget=BUDGET, ttl=TTL,
                         input_tape=tape, input_law=INPUT_LAW, reference=REFERENCE)
    ident = verify_runtime_identity(pool)
    _write_json_atomic(os.path.join(RUN_DIR, AUTHZ_ID + ".runtime_identity.json"), ident)
    if not ident["all_ok"]:
        raise BlockedError(f"runtime identity mismatch (BLOCKED): {ident}")

    marker = OneTimeStartMarker(RUN_DIR, AUTHZ_ID)
    marker.begin(dict(authz_id=AUTHZ_ID, prereg=prereg, identity_all_ok=True,
                      started_at=time.time()))
    ledger = StepLedger(os.path.join(RUN_DIR, AUTHZ_ID + ".step_ledger.jsonl"))
    ledger.open_exclusive()
    logger = RunLogger(RUN_DIR, AUTHZ_ID)
    evidence = _EvidenceWriter(RUN_DIR)

    # initial full checkpoint (native writer), zero step consumed
    _write_json_atomic(os.path.join(RUN_DIR, AUTHZ_ID + ".initial.checkpoint.json"),
                       capture_checkpoint(pool, run_id=AUTHZ_ID + "-init"))

    harness = FixedRunHarness(marker, ledger, logger,
                              evidence=evidence.tick,
                              boundary=_snapshot_boundary)
    result = None
    try:
        result = harness.run(pool, start_tick=0)
    finally:
        evidence.close()
        ledger.close()
        # final checkpoint only if the pool is still in a legal (non-_ran) state
        try:
            if not getattr(pool, "_ran", True):
                _write_json_atomic(
                    os.path.join(RUN_DIR, AUTHZ_ID + ".final.checkpoint.json"),
                    capture_checkpoint(pool, run_id=AUTHZ_ID + "-final"))
        except Exception as exc:  # pragma: no cover - report, do not hide
            logger.stop("FINAL_CHECKPOINT_FAILED", {"detail": repr(exc)})

    summary = dict(task=TASK_ID, authz_id=AUTHZ_ID, result=result,
                   attempts=harness.attempts,
                   live_opportunities=harness.live_opportunities,
                   final_next_tick=getattr(pool, "_next_tick", None),
                   ran=getattr(pool, "_ran", None))
    _write_json_atomic(os.path.join(RUN_DIR, AUTHZ_ID + ".summary.json"), summary)
    return 0


if __name__ == "__main__":  # pragma: no cover - only the real authorized run
    sys.exit(real_main())
