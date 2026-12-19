"""Persistent, concurrency-safe pre-call budget ledger — task E6-GATE-FIX (§54).

§53's runner counted steps *after* the pool step and only judged the budget once
at the end, in memory; it could not stop the 164>81 fetch overshoot because a
cross-process, pre-call, conservative reservation was never made. This module is
that missing piece.

Contract (all enforced and tested with pure simulation, never the engine):

* one **fixed authorization id + manifest** owns a ledger directory;
* a call **reserves capacity before it runs** (pre-call, conservative); the
  reservation is persisted; failures / interruptions / repeated calls all stay
  **billed** (there is no refund on ``mark``);
* per-**arm-name** usage is aggregated across distinct **arm instances**, plus a
  global total and a fetch cap;
* projection is checked **before** charging, so an over-cap call is rejected
  *before* it can run and *without* changing the ledger;
* a **corrupt / missing state** file, an **authorization mismatch**, or a state
  file deleted out from under an existing manifest, all raise immediately;
* the ledger persists **across processes** (on disk) and serialises **concurrent**
  reservations with an ``fcntl.flock`` mutex.

Honest boundary: this only governs calls that actually go through this
interface. It is **not** a sandbox for arbitrary external code, and deleting the
whole ledger directory (manifest included) is an OS-level action outside the
ledger's promise — the ledger defends against the usual "delete the state file
to reset the counter" reset, not against full removal of the authorization.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from contextlib import contextmanager

try:  # POSIX file locking; the deployed target is Linux.
    import fcntl
except ImportError:  # pragma: no cover - non-POSIX fallback
    fcntl = None


class BudgetError(Exception):
    """Base class for all budget-gate refusals."""


class BudgetExceeded(BudgetError):
    """Raised when a reservation would exceed the frozen envelope (pre-charge)."""


class BudgetStateError(BudgetError):
    """Raised on corrupt / missing / mismatched ledger state."""


def _fingerprint(manifest: dict) -> str:
    blob = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _read_json(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise BudgetStateError(f"ledger file missing: {path}")
    except (json.JSONDecodeError, OSError) as exc:
        raise BudgetStateError(f"ledger corrupt/unreadable: {path}: {exc}")


def _atomic_write_json(path: str, obj: dict) -> None:
    tmp = f"{path}.tmp.{os.getpid()}.{time.time_ns()}"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, sort_keys=True)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


class BudgetGate:
    """Pre-call reservation ledger for one authorization id + manifest."""

    REQUIRED_MANIFEST = ("total_cap", "per_arm_cap", "fetch_cap")

    def __init__(self, authz_id: str, manifest: dict, state_dir: str):
        if not authz_id or not isinstance(authz_id, str):
            raise BudgetStateError("authz_id required")
        missing = [k for k in self.REQUIRED_MANIFEST if k not in manifest]
        if missing:
            raise BudgetStateError(f"manifest missing {missing}")
        self.authz_id = authz_id
        self.manifest = dict(manifest)
        self._mfp = _fingerprint(self.manifest)
        self.state_dir = state_dir
        os.makedirs(state_dir, exist_ok=True)
        self._lock_path = os.path.join(state_dir, authz_id + ".lock")
        self._man_path = os.path.join(state_dir, authz_id + ".manifest.json")
        self._state_path = os.path.join(state_dir, authz_id + ".state.json")
        self._register_or_verify()

    # -- locking ---------------------------------------------------------------
    @contextmanager
    def _locked(self):
        # open a fresh fd each call so threads *and* processes contend on flock
        fd = os.open(self._lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)

    # -- registration / verification ------------------------------------------
    def _register_or_verify(self):
        with self._locked():
            man_exists = os.path.exists(self._man_path)
            state_exists = os.path.exists(self._state_path)
            if man_exists:
                man = _read_json(self._man_path)  # raises BudgetStateError if corrupt
                if man.get("fingerprint") != self._mfp:
                    raise BudgetStateError(
                        "authorization mismatch: manifest fingerprint differs")
                if not state_exists:
                    # deleting the state file to 'reset' is refused
                    raise BudgetStateError(
                        "state missing under existing manifest (reset-by-deletion refused)")
            else:
                if state_exists:
                    raise BudgetStateError("orphan state without manifest (corruption)")
                _atomic_write_json(self._man_path, {
                    "authz_id": self.authz_id,
                    "fingerprint": self._mfp,
                    "manifest": self.manifest,
                    "created": time.time(),
                })
                _atomic_write_json(self._state_path, {
                    "reservations": [],
                    "used_total": 0,
                    "used_arm": {},
                    "used_fetch": 0,
                    "next_rid": 1,
                })

    # -- reservation -----------------------------------------------------------
    def reserve(self, kind: str, arm: str, instance: str = "", n: int = 1) -> int:
        """Reserve ``n`` units for a call BEFORE it runs; charge immediately.

        ``arm`` is the arm *name* (cap is aggregated across instances); the
        optional ``instance`` distinguishes separate runs of the same arm. On any
        cap breach this raises ``BudgetExceeded`` *without* touching the ledger.
        """
        if n <= 0:
            raise BudgetStateError("reservation size must be positive")
        with self._locked():
            st = _read_json(self._state_path)
            m = self.manifest
            total_proj = st["used_total"] + n
            if total_proj > m["total_cap"]:
                raise BudgetExceeded(
                    f"total projection {total_proj} > cap {m['total_cap']}")
            arm_cap = m["per_arm_cap"].get(arm)
            if arm_cap is None:
                raise BudgetExceeded(f"arm {arm!r} not in manifest per_arm_cap")
            arm_proj = st["used_arm"].get(arm, 0) + n
            if arm_proj > arm_cap:
                raise BudgetExceeded(
                    f"arm {arm!r} projection {arm_proj} > cap {arm_cap}")
            if kind == "fetch":
                fetch_proj = st["used_fetch"] + n
                if fetch_proj > m["fetch_cap"]:
                    raise BudgetExceeded(
                        f"fetch projection {fetch_proj} > cap {m['fetch_cap']}")
            # charge now (conservative: interruption/failure keeps it billed)
            rid = st["next_rid"]
            st["next_rid"] += 1
            st["reservations"].append({
                "rid": rid, "kind": kind, "arm": arm, "instance": instance,
                "n": n, "status": "reserved", "ts": time.time(),
            })
            st["used_total"] = total_proj
            st["used_arm"][arm] = arm_proj
            if kind == "fetch":
                st["used_fetch"] += n
            _atomic_write_json(self._state_path, st)
            return rid

    def mark(self, rid: int, status: str) -> None:
        """Annotate a reservation's outcome. Never refunds (billing is durable)."""
        with self._locked():
            st = _read_json(self._state_path)
            for r in st["reservations"]:
                if r["rid"] == rid:
                    r["status"] = status
                    break
            _atomic_write_json(self._state_path, st)

    # -- inspection ------------------------------------------------------------
    def usage(self) -> dict:
        with self._locked():
            st = _read_json(self._state_path)
            return {
                "total": st["used_total"],
                "arm": dict(st["used_arm"]),
                "fetch": st["used_fetch"],
                "reservations": len(st["reservations"]),
            }

    def remaining(self) -> dict:
        u = self.usage()
        m = self.manifest
        return {
            "total": m["total_cap"] - u["total"],
            "fetch": m["fetch_cap"] - u["fetch"],
            "arm": {a: c - u["arm"].get(a, 0) for a, c in m["per_arm_cap"].items()},
        }
