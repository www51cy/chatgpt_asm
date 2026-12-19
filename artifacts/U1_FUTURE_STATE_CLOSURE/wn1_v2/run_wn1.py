"""WN1 v2 — minimal relation-evidence pre-registration revision (Codex, §56).

This is the *pre-registered runner* for the single WN1 natural observation,
revised only to close D's five preflight blockers against the ORIGINAL §55
pre-registration (`artifacts/U1_FUTURE_STATE_CLOSURE/wn1/`). It is **not
executed** here: step 1 is zero machine step / zero fetch / zero recovery /
zero engine computation / zero input or gate-preimage search.

The revision changes ONLY the observation/evidence layer and the startup
ordering. Frozen physics, the authoritative input tape, the authorization id and
the absolute run dir are inherited unchanged from §55:

  * AUTHZ_ID   = "WN1-NATURAL-ORG-2026-12"       (unchanged; new code dir is
                NOT a new run permission)
  * RUN_DIR    = artifacts/U1_FUTURE_STATE_CLOSURE/wn1/run  (original, unchanged)
  * input tape = artifacts/U1_FUTURE_STATE_CLOSURE/wn1/input_tape.txt
                bound by original path + sha256 (NOT copied, NOT replaced)

D's five blockers and how v2 closes each (see PROTOCOL.md §2 for the mapping):

  (1) relations. v1's ``_EvidenceWriter`` only accepted ``list``; native
      ``validated`` is a ``set`` and ``leases`` a ``dict``, so every new
      relation serialised to ``null``. v2 uses the already-accepted
      ``engineering/interfaces/state_runtime.capture_relation_rows`` which
      reads the real state *types* and emits typed ``ancestry / child_pointer /
      validated_copy / program_lease / register_source`` rows; per-tick
      relation deltas (add/remove) are written so creation and deactivation are
      both visible; full relation state is also carried by the native
      checkpoints. ``blocks`` (actual block) is a native list stream kept
      separate from relation *existence*.

  (2) per-tick guards. v2 refuses to trust self-reported counts: every tick it
      re-checks the 92-cell legal domain, live/pending constraints, UID and
      actual-slot uniqueness (trace / flow / copy suffix uniqueness, ``reuse``
      is a scalar counter and is NOT re-derived from event counting), event
      key/arity/tick, native-suffix monotonicity, cursor and capacity/attempt
      ceilings. A missing required stream is an ``EvidenceBreakage`` (never a
      silent ``None``); ``EvidenceBreakage`` is raised, not merely declared.

  (3) birth checkpoints + bounded segments. v2 uses the accepted
      ``engineering/interfaces/incremental_checkpoint.IncrementalCheckpointWriter``
      (initial full checkpoint + interval full checkpoints + lossless SHA-bound
      delta segments) AND writes an explicit full native checkpoint at every
      birth tick (all births in one tick bound to one boundary + all birth keys),
      plus an explicit terminal full checkpoint. Every produced file is indexed
      with size + sha256 and a hard ``<= 100 MiB`` ceiling is enforced.

  (4) first-exception guard. On any exception the last legal boundary, the
      partial post-failure nodes, the full native relations, the cursor and the
      failing tick/ordinal are preserved and marked ``PARTIAL``; a rejected
      ``_ran`` normal capture is never called; the first failure reason is never
      overwritten; exit is non-zero.

  (5) startup / identity order. v2 verifies the D gate report (READY_TO_RUN on
      the exact audited commit) and the raw+git-blob binding of every fixed file
      BEFORE any engine build or overwritable log; then asserts the legal run
      dir, then takes the O_EXCL one-time marker (refusing a duplicate start
      before any build), then re-checks the 119-entry mirror, then builds the
      engine zero-step and re-verifies MRO / step_fn / profile / tape. Budgets
      and ordinals/ticks are strict ``int`` (``bool`` rejected).

Everything below the pure layer is dependency-injected so D can exercise the
real entry equivalent (``RunDriver.execute``) with a realistic fake pool that
carries the true set/dict/list/int attribute types, multiple births in one tick,
missing streams, illegal trits, duplicate slots, evidence-write failure and
partial step side effects — with NO engine and NO gate-preimage synthesis.

Importing this module is pure: the engine is imported only lazily inside the
real path (``bind_real_engine``). The pure layer imports only the already
accepted read-only ``engineering/interfaces`` exporters, none of which import
``asm_core`` or ``bases``.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time

# ============================ frozen constants ==============================
TASK_ID = "WN1"
AUTHZ_ID = "WN1-NATURAL-ORG-2026-12"          # inherited from §55, unchanged

ROOT = "/root/chatgpt_asm"
WN1_DIR = os.path.join(ROOT, "artifacts/U1_FUTURE_STATE_CLOSURE/wn1")
WN2_DIR = os.path.join(ROOT, "artifacts/U1_FUTURE_STATE_CLOSURE/wn1_v2")
RUN_DIR = WN1_DIR + "/run"                     # original frozen run dir, unchanged

# The authoritative input tape is referenced by its ORIGINAL path/hash and is
# never copied or replaced into wn1_v2/.
TAPE_PATH = WN1_DIR + "/input_tape.txt"
ORIGINAL_TAPE_PATH = WN1_DIR + "/input_tape.txt"

PROTOCOL_PATH = WN2_DIR + "/PROTOCOL.md"
RUNNER_PATH = os.path.abspath(__file__)
MANIFEST_PATH = WN2_DIR + "/permission_manifest.json"
SOURCE_IDENTITY_PATH = WN2_DIR + "/SOURCE_IDENTITY.json"
PREREG_PATH = WN2_DIR + "/PREREG.json"

# D writes the machine-readable gate in a LATER commit (never referenced by the
# pre-registration itself, so there is no self-reference).
GATE_REPORT_PATH = ROOT + "/science/U1_WN1_PREFLIGHT_V2.json"

MIRROR_PATH = ROOT + "/bases/U1/G14J_mirror.sha256"
BASE_DIR = ROOT + "/bases/U1/G14J"
INTERFACES_DIR = ROOT + "/engineering/interfaces"


def _ensure_interfaces_path() -> None:
    """Make the accepted read-only interface exporters importable (no engine)."""
    if INTERFACES_DIR not in sys.path:
        sys.path.insert(0, INTERFACES_DIR)


CAP = 3
TTL = 20000
BUDGET = 60000
MAX_STEP_ATTEMPTS = BUDGET              # one natural run: <= 60000 step attempts
MAX_LIVE_OPPORTUNITIES = CAP * BUDGET   # <= 180000 live opportunities
INPUT_LAW = "historical"
REFERENCE = False
INPUT_SCALARS = 60000
EXPECTED_TAPE_SHA256 = (
    "5878da354a3d0cc1c78ae19c5b3e281b474aff7c63e2eab971746e2f5a082804")

RECORD_EVERY = 1000                     # incremental checkpoint interval (ticks)
ROTATE_TICKS = 20000                    # per-stream CSV segment rotation (ticks)
MAX_FILE_BYTES = 100 * 1024 * 1024      # hard per-file / per-volume ceiling (100 MiB)

EXPECTED_MIRROR_ENTRIES = 119

# The fixed files a D gate report must bind (raw sha256 + git blob sha). PREREG
# itself is bound here but the PREREG file binds the other five (no self-hash).
FIXED_PATHS = {
    "input_tape": ORIGINAL_TAPE_PATH,
    "protocol": PROTOCOL_PATH,
    "runner": RUNNER_PATH,
    "manifest": MANIFEST_PATH,
    "source_identity": SOURCE_IDENTITY_PATH,
    "prereg": PREREG_PATH,
}
PREREG_FILES = ("input_tape", "protocol", "runner", "manifest", "source_identity")

# Declared expectations re-verified (zero step) at real-run startup. They must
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

# Native attribute TYPES (not just names). The guards verify these at runtime;
# D verifies them statically against the frozen source. This is what v1 got
# wrong (it assumed every ledger was a list).
LIST_LEDGERS = (
    "events", "provenance", "branches", "removed", "selfwrites_all",
    "seal_band", "generic_writes", "revivals", "trace", "copy_checks",
    "blocks", "wraps", "full_snapshots", "entries", "exploration_entries",
    "flow_events", "soft_events",
)
DICT_LEDGERS = ("alloc_band", "active_steps")     # active_steps is a Counter (dict)
SET_LEDGERS = ("full_seen",)
RELATION_ATTRS = {
    "parent_map": dict,
    "validated": set,
    "leases": dict,
    "reg_source": dict,
}
SCALAR_ATTRS = (
    "denials", "faults", "allocation_attempts", "max_nodes", "nextid",
    "generic_triggers", "generic_changed", "generic_program_changes",
    "reused", "skipped_isa", "checked", "pair_checked",
)
BOOL_ATTRS = ("_ran", "_stepping")

NODE_FIELDS = ("uid", "parent", "gen", "born", "live", "pc", "ptr", "reg",
               "child", "halt", "fault")
MEM_WIDTH = 92

KNOWN_EVENTS = {
    "ALLOC": 4, "BIRTH": 6, "RECLAIM": 3, "RESEAL_IGNORED": 4,
}


# ============================ pure helpers ==================================
class HarnessError(Exception):
    """Base class for WN1 harness refusals."""


class BlockedError(HarnessError):
    """Pre-registration / identity / gate problem -> BLOCKED."""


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


def _jd(value) -> str:
    """JSON-encode a native ledger item (tuples->lists, sets->sorted)."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"),
                      default=lambda v: sorted(v, key=repr)
                      if isinstance(v, (set, frozenset)) else str(v))


def _write_json_atomic(path: str, obj) -> None:
    tmp = f"{path}.tmp.{os.getpid()}.{time.time_ns()}"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, sort_keys=True, indent=2)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def effective_input_class(ch: str) -> tuple:
    """sigma(ch) = (int.from_bytes(utf8,"big") % 2187, 8*len(utf8))."""
    b = ch.encode("utf-8")
    return int.from_bytes(b, "big") % 2187, 8 * len(b)


def _is_int(value) -> bool:
    return type(value) is int          # rejects bool (subclass) on purpose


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
    """External exclusive start marker; cannot be overwritten / restarted."""

    def __init__(self, run_dir: str = RUN_DIR, authz_id: str = AUTHZ_ID):
        self.run_dir = run_dir
        self.authz_id = authz_id
        self.path = os.path.join(run_dir, authz_id + ".RUN_STARTED")

    def exists(self) -> bool:
        return os.path.exists(self.path)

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


# ============================ per-step ledger ===============================
class StepLedger:
    """Append-only per-step ledger: strict int ordinal + tick, flush + fsync."""

    def __init__(self, path: str):
        self.path = path
        self._fh = None
        self.count = 0
        self._expected_ordinal = 1

    def open_exclusive(self) -> None:
        if os.path.exists(self.path) and os.path.getsize(self.path) > 0:
            raise LedgerError(
                "step ledger already has records; no restart / reset allowed")
        self._fh = open(self.path, "a", encoding="utf-8")

    def before_step(self, ordinal: int, tick: int) -> None:
        if self._fh is None:
            raise LedgerError("ledger not open")
        if not _is_int(ordinal):
            raise LedgerError(f"illegal ordinal type {type(ordinal).__name__}")
        if not _is_int(tick):
            raise LedgerError(f"illegal tick type {type(tick).__name__}")
        if ordinal != self._expected_ordinal:
            raise LedgerError(
                f"illegal ordinal {ordinal!r}, expected {self._expected_ordinal}")
        if tick != ordinal - 1:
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
    """First-reason-wins stop log: a later stop never overwrites the first."""

    def __init__(self, run_dir: str = RUN_DIR, authz_id: str = AUTHZ_ID):
        self.stop_path = os.path.join(run_dir, authz_id + ".STOP.json")
        self.exc_path = os.path.join(run_dir, authz_id + ".EXCEPTION.json")

    def stop(self, reason: str, info: dict | None = None) -> bool:
        """Write the stop reason only if none is present (first failure wins)."""
        if os.path.exists(self.stop_path):
            return False
        _write_json_atomic(self.stop_path,
                           dict(reason=reason, at=time.time(), **(info or {})))
        return True

    def exception(self, tick: int, ordinal: int, etype: str, erepr: str) -> None:
        if os.path.exists(self.exc_path):
            return
        _write_json_atomic(self.exc_path, dict(
            tick=tick, ordinal=ordinal, type=etype, repr=erepr, at=time.time()))


# ============================ rotating CSV =================================
def _node_fields():
    return ("run_id", "tick", "uid", "parent", "gen", "born", "live", "pc",
            "ptr", "reg", "child", "halt", "fault",
            *(f"m{i:02d}" for i in range(MEM_WIDTH)))


class RotatingCsv:
    """A schema-checked CSV stream that rotates to a new file every N ticks."""

    def __init__(self, directory: str, prefix: str, fields, *,
                 rotate_ticks: int = ROTATE_TICKS):
        _ensure_interfaces_path()
        from streaming import CsvStreamWriter
        self._CsvStreamWriter = CsvStreamWriter
        self.directory = directory
        self.prefix = prefix
        self.fields = tuple(fields)
        self.rotate_ticks = rotate_ticks
        self._writer = None
        self._start = None
        self._current = None
        self.files = []                 # list of finished file names
        self._open_files = []

    def _ensure(self, tick: int) -> None:
        if self._writer is not None and (tick - self._start) < self.rotate_ticks:
            return
        self._close_current()
        self._start = tick
        name = f"{self.prefix}_{tick:08d}.csv"
        self._current = name
        path = os.path.join(self.directory, name)
        self._writer = self._CsvStreamWriter(path, self.fields, flush_every=1)
        self._open_files.append(name)

    def _close_current(self) -> None:
        if self._writer is not None:
            self._writer.close()
            self.files.append(self._current)
            self._writer = None

    def write(self, tick: int, row: dict) -> None:
        self._ensure(tick)
        self._writer.write(row)

    def close(self) -> None:
        self._close_current()


# ============================ fixed-count control ===========================
class FixedRunHarness:
    """Fixed-count single-entry control loop; heavy work delegated to callbacks.

    Order each iteration: (1) cap check *before* any step, (2) live / opportunity
    check, (3) persist ordinal+tick, (4) step, (5) ``on_tick`` evidence + guards.
    A step exception is logged + handed to ``on_exception`` then re-raised; an
    ``EvidenceBreakage`` from ``on_tick`` is logged and re-raised, never
    continued. ``on_tick`` / ``on_exception`` are supplied by the driver so the
    pure cap/live/ledger logic is testable on its own.
    """

    def __init__(self, marker: OneTimeStartMarker, ledger: StepLedger,
                 logger: RunLogger, *, max_attempts: int = MAX_STEP_ATTEMPTS,
                 max_live_opportunities: int = MAX_LIVE_OPPORTUNITIES,
                 on_tick=None, on_exception=None, boundary=None):
        if not _is_int(max_attempts) or max_attempts < 0:
            raise LedgerError("max_attempts must be a strict int >= 0")
        if not _is_int(max_live_opportunities) or max_live_opportunities < 0:
            raise LedgerError("max_live_opportunities must be a strict int >= 0")
        self.marker = marker
        self.ledger = ledger
        self.log = logger
        self.max_attempts = max_attempts
        self.max_live = max_live_opportunities
        self.on_tick = on_tick
        self.on_exception = on_exception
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
                self.log.stop("CAP_REACHED", {"attempts": self.attempts, "tick": t})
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
            if self.boundary is not None:
                self.last_good = self.boundary(pool_like, t)
            ordinal = self.attempts + 1
            self.ledger.before_step(ordinal, t)     # persist intent BEFORE step
            self.attempts += 1
            try:
                pool_like.step(t)
            except BaseException as exc:            # noqa: BLE001 - preserve, do not continue
                self.log.exception(t, ordinal, type(exc).__name__, repr(exc))
                if self.on_exception is not None:
                    self.on_exception(pool_like, t, ordinal, exc, self.last_good)
                self.log.stop("EXCEPTION", {"attempts": self.attempts, "tick": t})
                raise
            if self.on_tick is not None:
                try:
                    self.on_tick(pool_like, t, ordinal)
                except EvidenceBreakage as exc:
                    self.log.stop("EVIDENCE_BREAKAGE",
                                  {"attempts": self.attempts, "tick": t,
                                   "detail": str(exc)})
                    if self.on_exception is not None:
                        self.on_exception(pool_like, t, ordinal, exc, self.last_good)
                    raise
            t += 1


# ============================ prereg + gate binding ========================
def check_binding(expected_raw: dict, paths: dict):
    """Content-hash binding check; returns list of (key, problem)."""
    problems = []
    for key, want in expected_raw.items():
        p = paths.get(key)
        if p is None or not os.path.exists(p):
            problems.append((key, "absent"))
            continue
        got = _hash_file(p)
        if got != want:
            problems.append((key, f"{got}!={want}"))
    return problems


def verify_prereg_binding(prereg_path: str = PREREG_PATH):
    """Re-hash the immutable sibling files and refuse on mismatch -> BLOCKED."""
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
    if set(prereg.get("files", {})) != set(PREREG_FILES):
        raise BlockedError(
            f"PREREG files set mismatch: {sorted(prereg.get('files', {}))}")
    paths = {k: FIXED_PATHS[k] for k in PREREG_FILES}
    problems = check_binding(prereg.get("files", {}), paths)
    if problems:
        raise BlockedError(f"pre-registration changed after freeze: {problems}")
    return prereg


def verify_gate_report(gate: dict, *, repo_head: str, is_ancestor,
                       git_blob, raw_sha, worktree_clean) -> dict:
    """Verify D's READY_TO_RUN gate and the exact file/commit binding.

    Pure w.r.t. dependencies (git is injected) so D can exercise every branch
    with fakes. Rejects empty / missing / extra required bindings, a non-ancestor
    audited commit, a dirty fixed-file worktree and any raw/blob mismatch.
    """
    if not isinstance(gate, dict):
        raise BlockedError("gate report is not an object")
    if gate.get("task") != TASK_ID:
        raise BlockedError(f"gate task mismatch: {gate.get('task')!r}")
    if gate.get("authz_id") != AUTHZ_ID:
        raise BlockedError(f"gate authz mismatch: {gate.get('authz_id')!r}")
    if gate.get("run_dir") != RUN_DIR:
        raise BlockedError(f"gate run_dir mismatch: {gate.get('run_dir')!r}")
    if gate.get("verdict") != "READY_TO_RUN":
        raise BlockedError(f"gate verdict is not READY_TO_RUN: {gate.get('verdict')!r}")
    audited = gate.get("audited_commit")
    if not isinstance(audited, str) or not audited:
        raise BlockedError("gate audited_commit is empty/missing")
    files = gate.get("files")
    if not isinstance(files, dict):
        raise BlockedError("gate files is missing")
    required = set(FIXED_PATHS)
    if set(files) != required:
        raise BlockedError(
            f"gate files set mismatch; missing={sorted(required - set(files))} "
            f"extra={sorted(set(files) - required)}")
    if not is_ancestor(audited, repo_head):
        raise BlockedError(
            f"audited commit {audited} is not an ancestor of HEAD {repo_head}")
    if not worktree_clean(list(FIXED_PATHS.values())):
        raise BlockedError("fixed-file worktree is dirty relative to HEAD")
    for key, path in FIXED_PATHS.items():
        ent = files[key]
        if not isinstance(ent, dict):
            raise BlockedError(f"gate binding for {key!r} is not an object")
        want_raw = ent.get("raw_sha256")
        want_blob = ent.get("git_blob_sha")
        if not isinstance(want_raw, str) or not want_raw:
            raise BlockedError(f"gate empty raw_sha256 for {key!r}")
        if not isinstance(want_blob, str) or not want_blob:
            raise BlockedError(f"gate empty git_blob_sha for {key!r}")
        got_raw = raw_sha(path)
        if got_raw != want_raw:
            raise BlockedError(f"raw sha256 mismatch for {key!r}: {got_raw} != {want_raw}")
        got_blob = git_blob(path)
        if got_blob != want_blob:
            raise BlockedError(f"git blob mismatch for {key!r}: {got_blob} != {want_blob}")
    return gate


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
    with open(ORIGINAL_TAPE_PATH, "r", encoding="utf-8") as fh:
        tape = fh.read()
    scalars = set(tape)
    classes = {effective_input_class(c) for c in tape}
    return dict(path=ORIGINAL_TAPE_PATH, scalars=len(tape),
                sha256_utf8=_sha_bytes(tape.encode("utf-8")),
                distinct_scalars=len(scalars),
                distinct_effective_classes=len(classes),
                bit_lengths=sorted({b for _, b in classes}),
                has_newline="\n" in tape)


def static_source_identity() -> dict:
    return dict(
        task=TASK_ID,
        authz_id=AUTHZ_ID,
        run_dir=RUN_DIR,
        input_tape_path=ORIGINAL_TAPE_PATH,
        safe_note="the input tape is referenced by original path/hash, not copied",
        mirror=mirror_identity(),
        tape=tape_identity(),
        expected_mro=EXPECTED_MRO,
        expected_step_fn=EXPECTED_STEP_FN,
        expected_profile=EXPECTED_PROFILE,
        native_types=dict(
            relation_attrs={k: v.__name__ for k, v in RELATION_ATTRS.items()},
            list_ledgers=list(LIST_LEDGERS),
            dict_ledgers=list(DICT_LEDGERS),
            set_ledgers=list(SET_LEDGERS),
            scalar_attrs=list(SCALAR_ATTRS),
            bool_attrs=list(BOOL_ATTRS),
        ),
        physics=dict(cap=CAP, ttl=TTL, budget=BUDGET, input_law=INPUT_LAW,
                     reference=REFERENCE, initial_state="0" * 48,
                     initial_program="0" * 44),
        note=("MRO/step_fn/profile are declared expectations checked statically "
              "by D and re-verified zero-step at real-run startup; this module "
              "does not import the engine at step 1."),
    )


# ============================ lazy interface imports =======================
def _ensure_interfaces():
    _ensure_interfaces_path()


def _capture_relation_rows(pool, run_id, tick):
    _ensure_interfaces()
    from state_runtime import capture_relation_rows
    return capture_relation_rows(pool, run_id=run_id, tick=tick)


def _capture_checkpoint(pool, run_id):
    _ensure_interfaces()
    from checkpoint import capture_checkpoint
    return capture_checkpoint(pool, run_id=run_id)


def _verify_checkpoint(checkpoint):
    _ensure_interfaces()
    from checkpoint import verify_checkpoint
    return verify_checkpoint(checkpoint)


def _write_checkpoint(path, checkpoint):
    _ensure_interfaces()
    from checkpoint import write_checkpoint
    write_checkpoint(path, checkpoint)


def _incremental_writer(directory, *, checkpoint_every):
    _ensure_interfaces()
    from incremental_checkpoint import IncrementalCheckpointWriter
    return IncrementalCheckpointWriter(directory, checkpoint_every=checkpoint_every,
                                       flush_every=1)


# ============================ real engine path (lazy) =======================
def bind_real_engine():
    """Import the frozen engine ONLY for the real run (lazy; never at import)."""
    for entry in (ROOT, BASE_DIR, BASE_DIR + "/source", INTERFACES_DIR):
        if entry not in sys.path:
            sys.path.insert(0, entry)
    from asm_core.bootstrap import BootstrapPool  # noqa: F401 (lazy)
    return BootstrapPool


def verify_runtime_identity(pool, *, mirror: dict | None = None) -> dict:
    """Zero-step verification of mirror / MRO / step_fn / profile / tape."""
    actual_mro = [f"{c.__module__}.{c.__qualname__}" for c in type(pool).mro()]
    step_id = (f"{getattr(pool.step_fn, '__module__', '')}."
               f"{getattr(pool.step_fn, '__qualname__', '')}")
    profile = pool.profile_record()
    prof_ok = all(profile.get(k) == v for k, v in EXPECTED_PROFILE.items())
    tape_sha = _sha_bytes(pool.input_tape.encode("utf-8"))
    m = mirror if mirror is not None else mirror_identity()
    mirror_ok = (m.get("entries") == EXPECTED_MIRROR_ENTRIES
                 and m.get("present") == EXPECTED_MIRROR_ENTRIES
                 and not m.get("absent") and not m.get("mismatch"))
    rep = dict(
        mro=actual_mro, mro_match=actual_mro == EXPECTED_MRO,
        step_fn=step_id, step_fn_match=step_id == EXPECTED_STEP_FN,
        profile=profile, profile_match=prof_ok,
        tape_sha256=tape_sha, tape_match=tape_sha == EXPECTED_TAPE_SHA256,
        mirror=m, mirror_match=mirror_ok,
        zero_step=True,
    )
    rep["all_ok"] = bool(
        rep["mro_match"] and rep["step_fn_match"] and rep["profile_match"]
        and rep["tape_match"] and rep["mirror_match"])
    return rep


def _node_raw(n) -> dict:
    return {f: getattr(n, f) for f in NODE_FIELDS}


# ============================ driver =======================================
class RunDriver:
    """Dependency-injected natural-run driver.

    Holds the pool, evidence writers, incremental checkpoint writer, ledger and
    logger, and supplies the harness callbacks. ``execute()`` is the entry D can
    drive with a fake pool + tmp dir to exercise the real entry equivalent.
    """

    def __init__(self, run_dir: str, authz_id: str, pool, *,
                 max_attempts: int = MAX_STEP_ATTEMPTS,
                 max_live: int = MAX_LIVE_OPPORTUNITIES,
                 record_every: int = RECORD_EVERY,
                 rotate_ticks: int = ROTATE_TICKS,
                 incremental: bool = True):
        self.run_dir = run_dir
        self.authz_id = authz_id
        self.pool = pool
        self.max_attempts = max_attempts
        self.max_live = max_live
        self.record_every = record_every
        self.rotate_ticks = rotate_ticks
        self._use_incremental = incremental
        self.marker = OneTimeStartMarker(run_dir, authz_id)
        self.ledger = StepLedger(os.path.join(run_dir, authz_id + ".step_ledger.jsonl"))
        self.log = RunLogger(run_dir, authz_id)
        self.inc = None
        self._list_len = {}
        self._dict_prev = {}
        self._set_prev = {}
        self._rel_prev = {}
        self._event_len = 0
        self.produced = []          # (role, path) of every file we make
        # writers (opened lazily in _open)
        self.w_nodes = None
        self.w_native = None
        self.w_relation = None
        self.w_scalar = None
        self.harness = None

    # --- path helpers ---
    def _p(self, name: str) -> str:
        return os.path.join(self.run_dir, name)

    # --- setup ---
    def _open(self) -> None:
        os.makedirs(self.run_dir, exist_ok=True)
        if self.marker.exists():
            raise AlreadyStarted(f"authorization {self.authz_id!r} already started")
        self.marker.begin(dict(authz_id=self.authz_id, started_at=time.time(),
                               stage="driver_open"))
        self.ledger.open_exclusive()

        self.w_nodes = RotatingCsv(self.run_dir, self.authz_id + ".nodes",
                                   _node_fields(), rotate_ticks=self.rotate_ticks)
        self.w_native = RotatingCsv(
            self.run_dir, self.authz_id + ".native_ledgers",
            ("run_id", "tick", "ledger_name", "op", "key", "value_json"),
            rotate_ticks=self.rotate_ticks)
        self.w_relation = RotatingCsv(
            self.run_dir, self.authz_id + ".relations",
            ("run_id", "tick", "relation_type", "source_uid", "target_uid",
             "attribute", "op", "value_json"),
            rotate_ticks=self.rotate_ticks)
        self.w_scalar = RotatingCsv(
            self.run_dir, self.authz_id + ".scalars",
            ("run_id", "tick", "live_count", "input_cursor", *SCALAR_ATTRS),
            rotate_ticks=self.rotate_ticks)

        # initialise per-ledger cursors from the (necessarily empty) fresh pool
        for name in LIST_LEDGERS:
            self._list_len[name] = 0
        for name in DICT_LEDGERS:
            self._dict_prev[name] = dict(getattr(self.pool, name, {}))
        for name in SET_LEDGERS:
            self._set_prev[name] = set(getattr(self.pool, name, set()))

        if self._use_incremental:
            self.inc = _incremental_writer(self._p("checkpoints"),
                                           checkpoint_every=self.record_every)
            self.inc.start(self.pool, run_id=self.authz_id)
            self.produced.append(("checkpoints", self._p("checkpoints/manifest.json")))

        # explicit initial full native checkpoint (independent of the writer)
        init = _capture_checkpoint(self.pool, self.authz_id + "-init")
        init_path = self._p(self.authz_id + ".initial.checkpoint.json")
        _write_checkpoint(init_path, init)
        self.produced.append(("initial_checkpoint", init_path))

        self.harness = FixedRunHarness(
            self.marker, self.ledger, self.log,
            max_attempts=self.max_attempts, max_live_opportunities=self.max_live,
            on_tick=self._on_tick, on_exception=self._on_exception,
            boundary=self._boundary)

    # --- pre-step boundary snapshot (cheap; for the exception path) ---
    def _boundary(self, pool, t: int) -> dict:
        return dict(tick=t, cursor=getattr(pool, "_next_tick", None),
                    nodes={uid: list(_node_raw(pool.nodes[uid]).values())
                           for uid in sorted(getattr(pool, "nodes", {}))},
                    raw_nodes={uid: _node_raw(pool.nodes[uid])
                               for uid in sorted(getattr(pool, "nodes", {}))})

    # --- per-tick guards (raise EvidenceBreakage) ---
    def _guard(self, pool, t: int) -> None:
        if not _is_int(t):
            raise EvidenceBreakage(f"non-int tick {t!r}")
        nxt = getattr(pool, "_next_tick", None)
        if not _is_int(nxt) or nxt != t + 1:
            raise EvidenceBreakage(
                f"cursor mismatch: _next_tick={nxt!r} after tick {t}")
        nodes = getattr(pool, "nodes", None)
        if not isinstance(nodes, dict):
            raise EvidenceBreakage("pool.nodes is not a dict")
        cap = getattr(pool, "capacity", None)
        if not _is_int(cap):
            raise EvidenceBreakage("capacity is not a strict int")
        if len(nodes) > cap:
            raise EvidenceBreakage(f"capacity exceeded: {len(nodes)} > {cap}")
        seen_uid = set()
        for uid, node in nodes.items():
            if not _is_int(uid):
                raise EvidenceBreakage(f"non-int uid key {uid!r}")
            if getattr(node, "uid", None) != uid:
                raise EvidenceBreakage(f"node key/uid mismatch {uid} != {node.uid}")
            if uid in seen_uid:
                raise EvidenceBreakage(f"duplicate uid {uid}")
            seen_uid.add(uid)
            mem = getattr(node, "mem", None)
            if not isinstance(mem, list) or len(mem) != MEM_WIDTH:
                raise EvidenceBreakage(f"uid {uid}: memory is not {MEM_WIDTH} cells")
            for i, v in enumerate(mem):
                if v is None:
                    continue
                if type(v) is bool or not _is_int(v) or not 0 <= v <= 2:
                    raise EvidenceBreakage(
                        f"uid {uid} cell {i}: illegal value {v!r}")
            if getattr(node, "live", False) and any(v is None for v in mem):
                raise EvidenceBreakage(
                    f"live uid {uid} has unfilled memory (live/pending violated)")
        # required native streams present and of the right TYPE (never silent None)
        for name in LIST_LEDGERS:
            if not isinstance(getattr(pool, name, None), list):
                raise EvidenceBreakage(f"required list stream missing/mistyped: {name}")
        for name in DICT_LEDGERS:
            if not isinstance(getattr(pool, name, None), dict):
                raise EvidenceBreakage(f"required dict stream missing/mistyped: {name}")
        for name in SET_LEDGERS:
            if not isinstance(getattr(pool, name, None), set):
                raise EvidenceBreakage(f"required set stream missing/mistyped: {name}")
        for name, typ in RELATION_ATTRS.items():
            if not isinstance(getattr(pool, name, None), typ):
                raise EvidenceBreakage(f"required relation {name} missing/mistyped")
        for name in SCALAR_ATTRS:
            if not _is_int(getattr(pool, name, None)):
                raise EvidenceBreakage(f"required scalar {name} missing/non-int")
        for name in BOOL_ATTRS:
            if type(getattr(pool, name, None)) is not bool:
                raise EvidenceBreakage(f"required bool {name} missing/mistyped")
        # event suffix validity (append-only, known keys, arity, tick)
        events = pool.events
        if len(events) < self._event_len:
            raise EvidenceBreakage("events ledger shrank (non append-only)")
        birth_uids, alloc_uids = [], []
        for ev in events[self._event_len:]:
            if not isinstance(ev, tuple) or not ev:
                raise EvidenceBreakage(f"malformed event {ev!r}")
            tag = ev[0]
            if tag not in KNOWN_EVENTS:
                raise EvidenceBreakage(f"unknown event tag {tag!r}")
            if len(ev) != KNOWN_EVENTS[tag]:
                raise EvidenceBreakage(f"event {tag} arity {len(ev)}")
            if ev[1] != t:
                raise EvidenceBreakage(f"event {tag} tick {ev[1]} != {t}")
            if tag == "BIRTH":
                birth_uids.append(ev[3])
            elif tag == "ALLOC":
                alloc_uids.append(ev[3])
        if len(set(birth_uids)) != len(birth_uids):
            raise EvidenceBreakage(f"duplicate BIRTH uid this tick: {birth_uids}")
        if len(set(alloc_uids)) != len(alloc_uids):
            raise EvidenceBreakage(f"duplicate ALLOC uid this tick: {alloc_uids}")
        # actual-slot uniqueness within the new per-tick suffixes
        self._guard_unique(pool, "trace")
        self._guard_unique(pool, "flow_events")
        self._guard_unique(pool, "copy_checks")

    def _guard_unique(self, pool, name: str) -> None:
        led = getattr(pool, name)
        prev = self._list_len.get(name, 0)
        suffix = led[prev:]
        uids = []
        for row in suffix:
            if isinstance(row, dict) and "uid" in row:
                uids.append(row["uid"])
        if len(set(uids)) != len(uids):
            raise EvidenceBreakage(f"duplicate uid in {name} suffix this tick: {uids}")

    # --- callbacks ---
    def _on_tick(self, pool, t: int, ordinal: int) -> None:
        self._guard(pool, t)                       # raise BEFORE writing this tick
        self._write_nodes(pool, t)
        self._write_native(pool, t)
        self._write_relations(pool, t)
        self._write_scalars(pool, t)
        nxt = pool._next_tick
        if self.inc is not None and nxt % self.record_every == 0:
            self.inc.record(pool)
        births = [ev[3] for ev in pool.events[self._event_len:]
                  if ev[0] == "BIRTH"]
        self._event_len = len(pool.events)
        if births:
            self._write_birth_checkpoint(pool, t, births)

    # --- writers ---
    def _write_nodes(self, pool, t: int) -> None:
        for uid in sorted(pool.nodes):
            n = pool.nodes[uid]
            row = dict(run_id=self.authz_id, tick=t, uid=uid,
                       parent=n.parent, gen=n.gen, born=n.born, live=n.live,
                       pc=n.pc, ptr=n.ptr, reg=n.reg, child=n.child,
                       halt=n.halt, fault=n.fault)
            for i, v in enumerate(n.mem):
                row[f"m{i:02d}"] = v
            self.w_nodes.write(t, row)

    def _write_native(self, pool, t: int) -> None:
        for name in LIST_LEDGERS:
            led = getattr(pool, name)
            prev = self._list_len.get(name, 0)
            for i in range(prev, len(led)):
                self.w_native.write(t, dict(
                    run_id=self.authz_id, tick=t, ledger_name=name, op="append",
                    key=str(i), value_json=_jd(led[i])))
            self._list_len[name] = len(led)
        for name in DICT_LEDGERS:
            cur = dict(getattr(pool, name))
            prev = self._dict_prev.get(name, {})
            for k in cur:
                if k not in prev or prev[k] != cur[k]:
                    self.w_native.write(t, dict(
                        run_id=self.authz_id, tick=t, ledger_name=name, op="set",
                        key=repr(k), value_json=_jd(cur[k])))
            for k in prev:
                if k not in cur:
                    self.w_native.write(t, dict(
                        run_id=self.authz_id, tick=t, ledger_name=name,
                        op="remove", key=repr(k), value_json=None))
            self._dict_prev[name] = cur
        for name in SET_LEDGERS:
            cur = set(getattr(pool, name))
            prev = self._set_prev.get(name, set())
            for x in cur - prev:
                self.w_native.write(t, dict(
                    run_id=self.authz_id, tick=t, ledger_name=name, op="add",
                    key=repr(x), value_json=_jd(x)))
            for x in prev - cur:
                self.w_native.write(t, dict(
                    run_id=self.authz_id, tick=t, ledger_name=name,
                    op="remove", key=repr(x), value_json=None))
            self._set_prev[name] = cur

    def _write_relations(self, pool, t: int) -> None:
        rows = _capture_relation_rows(pool, self.authz_id, t)   # typed set/dict
        cur = {}
        for r in rows:
            key = (r["relation_type"], str(r["source_uid"]), str(r["target_uid"]),
                   r["attribute"], r["value_json"])
            cur[key] = r
        for key, r in cur.items():
            if key not in self._rel_prev:
                self.w_relation.write(t, dict(
                    run_id=self.authz_id, tick=t,
                    relation_type=r["relation_type"],
                    source_uid=r["source_uid"], target_uid=r["target_uid"],
                    attribute=r["attribute"], op="add", value_json=r["value_json"]))
        for key, r in self._rel_prev.items():
            if key not in cur:
                self.w_relation.write(t, dict(
                    run_id=self.authz_id, tick=t,
                    relation_type=r["relation_type"],
                    source_uid=r["source_uid"], target_uid=r["target_uid"],
                    attribute=r["attribute"], op="remove", value_json=None))
        self._rel_prev = cur

    def _write_scalars(self, pool, t: int) -> None:
        live = sum(1 for n in pool.nodes.values() if n.live)
        row = dict(run_id=self.authz_id, tick=t, live_count=live,
                   input_cursor=getattr(pool, "_next_tick", None))
        for name in SCALAR_ATTRS:
            row[name] = getattr(pool, name)
        self.w_scalar.write(t, row)

    def _write_birth_checkpoint(self, pool, t: int, births) -> None:
        cap = _capture_checkpoint(pool, f"{self.authz_id}-birth-{t}")
        path = self._p(f"{self.authz_id}.birth_checkpoint_{t:08d}.json")
        _write_checkpoint(path, cap)
        self.produced.append(("birth_checkpoint", path))
        idx = self._p(self.authz_id + ".birth_index.jsonl")
        with open(idx, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(dict(
                tick=t, boundary_next=pool._next_tick,
                birth_uids=sorted(int(x) for x in births),
                file=os.path.basename(path), size=os.path.getsize(path),
                raw_sha256=_hash_file(path), payload_sha256=cap["sha256"]),
                sort_keys=True) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        if ("birth_index", idx) not in self.produced:
            self.produced.append(("birth_index", idx))

    # --- exception / evidence-breakage partial preservation ---
    def _on_exception(self, pool, t: int, ordinal: int, exc, last_good) -> None:
        rel = None
        try:
            rel = _capture_relation_rows(pool, self.authz_id, t)
        except Exception as rel_exc:  # never mask the first failure
            rel = {"error": repr(rel_exc)}
        partial = dict(
            partial=True,
            tick=t, ordinal=ordinal,
            reason=type(exc).__name__, repr=repr(exc),
            cursor=getattr(pool, "_next_tick", None),
            ran=getattr(pool, "_ran", None),
            stepping=getattr(pool, "_stepping", None),
            nodes={uid: _node_raw(pool.nodes[uid])
                   for uid in sorted(getattr(pool, "nodes", {}))},
            relations=rel,
            last_legal_boundary=last_good,
            note=("PARTIAL post-failure snapshot; NOT a legal checkpoint; "
                  "no _ran-rejecting normal capture was called"),
        )
        _write_json_atomic(self._p(self.authz_id + ".PARTIAL.json"), partial)
        self.produced.append(("partial", self._p(self.authz_id + ".PARTIAL.json")))
        # flush whatever suffix rows we already wrote are bounded by the failed tick
        for w in (self.w_nodes, self.w_native, self.w_relation, self.w_scalar):
            try:
                if w is not None:
                    w.close()
            except Exception:
                pass

    # --- close-out ---
    def _close_writers(self) -> None:
        try:
            if self.ledger is not None:
                self.ledger.close()
        except Exception:
            pass
        for w in (self.w_nodes, self.w_native, self.w_relation, self.w_scalar):
            try:
                if w is not None:
                    w.close()
                    for f in w.files:
                        if f and ("csv", os.path.join(self.run_dir, f)) not in self.produced:
                            self.produced.append(("csv", os.path.join(self.run_dir, f)))
            except Exception:
                pass

    def _write_index(self) -> str:
        files = []
        for role, path in self.produced:
            if not os.path.exists(path):
                continue
            size = os.path.getsize(path)
            if size > MAX_FILE_BYTES:
                raise HarnessError(
                    f"evidence file exceeds {MAX_FILE_BYTES} bytes: {path} ({size})")
            files.append(dict(role=role, path=os.path.basename(path),
                              size=size, sha256=_hash_file(path)))
        # include the per-checkpoint directory contents (full checkpoints + segments)
        ckpt_dir = self._p("checkpoints")
        if os.path.isdir(ckpt_dir):
            for name in sorted(os.listdir(ckpt_dir)):
                p = os.path.join(ckpt_dir, name)
                if os.path.isfile(p):
                    size = os.path.getsize(p)
                    if size > MAX_FILE_BYTES:
                        raise HarnessError(
                            f"checkpoint file exceeds {MAX_FILE_BYTES} bytes: {p} ({size})")
                    files.append(dict(role="checkpoint_store",
                                      path=os.path.join("checkpoints", name),
                                      size=size, sha256=_hash_file(p)))
        index = dict(task=TASK_ID, authz_id=self.authz_id, run_dir=self.run_dir,
                     max_file_bytes=MAX_FILE_BYTES, files=files)
        path = self._p(self.authz_id + ".EVIDENCE_INDEX.json")
        _write_json_atomic(path, index)
        return path

    def _endpoint(self, result: str, ok: bool) -> dict:
        events = getattr(self.pool, "events", [])
        return dict(
            task=TASK_ID, authz_id=self.authz_id, result=result, ok=ok,
            attempts=self.harness.attempts,
            live_opportunities=self.harness.live_opportunities,
            final_next_tick=getattr(self.pool, "_next_tick", None),
            event_count=len(events),
            events_end_sha256=_sha_bytes(repr(events).encode("utf-8")),
            ran=getattr(self.pool, "_ran", None),
        )

    def _finalize_normal(self, result: str) -> None:
        # record the final boundary so the incremental store reconstructs it
        if self.inc is not None:
            last = self.inc._previous["next_tick"]
            if getattr(self.pool, "_next_tick", 0) > last:
                self.inc.record(self.pool)
            self.inc.close(require_current_boundary=True)
        # explicit terminal full native checkpoint (legal pool state)
        final = _capture_checkpoint(self.pool, self.authz_id + "-final")
        final_path = self._p(self.authz_id + ".final.checkpoint.json")
        _write_checkpoint(final_path, final)
        self.produced.append(("final_checkpoint", final_path))
        self._close_writers()
        index_path = self._write_index()
        endpoint = self._endpoint(result, ok=True)
        endpoint["evidence_index"] = os.path.basename(index_path)
        endpoint["evidence_index_sha256"] = _hash_file(index_path)
        _write_json_atomic(self._p(self.authz_id + ".endpoint.json"), endpoint)
        self.produced.append(("endpoint", self._p(self.authz_id + ".endpoint.json")))

    def _finalize_failure(self, exc) -> None:
        self._close_writers()
        if self.inc is not None:
            try:
                self.inc.close(require_current_boundary=False)
            except Exception:
                pass
        try:
            index_path = self._write_index()
        except Exception:
            index_path = None
        endpoint = self._endpoint(f"FAILED:{type(exc).__name__}", ok=False)
        endpoint["exception"] = repr(exc)
        if index_path is not None:
            endpoint["evidence_index"] = os.path.basename(index_path)
        _write_json_atomic(self._p(self.authz_id + ".endpoint.json"), endpoint)

    # --- entry ---
    def execute(self) -> int:
        self._open()
        try:
            result = self.harness.run(self.pool, start_tick=0)
        except BaseException as exc:            # noqa: BLE001
            self._finalize_failure(exc)
            raise
        self._finalize_normal(result)
        return 0


# ============================ real entry ===================================
def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True,
                          text=True, check=True).stdout.strip()


def _git_blob(path: str) -> str:
    rel = os.path.relpath(path, ROOT)
    return _git("rev-parse", f"HEAD:{rel}")


def _is_ancestor(a: str, b: str) -> bool:
    rc = subprocess.run(["git", "-C", ROOT, "merge-base", "--is-ancestor", a, b],
                        capture_output=True).returncode
    return rc == 0


def _worktree_clean(paths) -> bool:
    rels = [os.path.relpath(p, ROOT) for p in paths]
    out = _git("status", "--porcelain", "--", *rels)
    return out == ""


def _load_gate(path: str) -> dict:
    if not os.path.exists(path):
        raise BlockedError(f"D gate report missing (no READY_TO_RUN): {path}")
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def real_main(argv=None) -> int:
    """THE single fixed-count natural run. Invoked only after D READY_TO_RUN."""
    if argv is None:
        argv = sys.argv[1:]
    if argv:
        raise BlockedError(f"no arguments authorized for WN1: {argv!r}")

    # (1) paths + pre-registration raw binding + D gate, all BEFORE any mutation.
    assert_authorized_paths(RUN_DIR)
    verify_prereg_binding(PREREG_PATH)
    gate = _load_gate(GATE_REPORT_PATH)
    verify_gate_report(gate, repo_head=_git("rev-parse", "HEAD"),
                       is_ancestor=_is_ancestor, git_blob=_git_blob,
                       raw_sha=_hash_file, worktree_clean=_worktree_clean)

    with open(ORIGINAL_TAPE_PATH, "r", encoding="utf-8") as fh:
        tape = fh.read()
    if len(tape) != INPUT_SCALARS or _sha_bytes(tape.encode("utf-8")) != EXPECTED_TAPE_SHA256:
        raise BlockedError("input tape changed after pre-registration")

    # (2) legal dir, then the O_EXCL one-time marker BEFORE any engine build.
    os.makedirs(RUN_DIR, exist_ok=True)
    marker = OneTimeStartMarker(RUN_DIR, AUTHZ_ID)
    if marker.exists():
        raise AlreadyStarted(f"authorization {AUTHZ_ID!r} already started")
    marker.begin(dict(authz_id=AUTHZ_ID,
                      gate_audited=gate.get("audited_commit"),
                      started_at=time.time()))

    # (3) 119-entry mirror re-check, zero engine.
    m = mirror_identity()
    if not (m["entries"] == EXPECTED_MIRROR_ENTRIES and m["present"] == EXPECTED_MIRROR_ENTRIES
            and not m["absent"] and not m["mismatch"]):
        _write_json_atomic(os.path.join(RUN_DIR, AUTHZ_ID + ".MIRROR_BLOCKED.json"), m)
        raise BlockedError(f"119 mirror check failed (BLOCKED): {m}")

    # (4) engine build + zero-step runtime identity.
    BootstrapPool = bind_real_engine()
    pool = BootstrapPool("0" * 48, capacity=CAP, budget=BUDGET, ttl=TTL,
                         input_tape=tape, input_law=INPUT_LAW, reference=REFERENCE)
    ident = verify_runtime_identity(pool, mirror=m)
    _write_json_atomic(os.path.join(RUN_DIR, AUTHZ_ID + ".runtime_identity.json"), ident)
    if not ident["all_ok"]:
        raise BlockedError(f"runtime identity mismatch (BLOCKED): {ident}")

    # (5) drive.
    driver = RunDriver(RUN_DIR, AUTHZ_ID, pool)
    return driver.execute()


if __name__ == "__main__":  # pragma: no cover - only the real authorized run
    sys.exit(real_main())
