"""Pure-simulation tests for the WN1 v2 runner (Codex, §56).

These tests exercise the REAL entry-equivalent dependency-injected path
(``run_wn1.RunDriver.execute``), the per-tick guards, the typed relation
capture and the D-gate binding using a realistic fake pool that carries the
true native attribute *types* (set / dict / list / int / bool). They never call
``real_main`` and never load ``asm_core`` / ``bases``. They exist so D can
verify — with no real engine and no gate-preimage synthesis — that each of the
five preflight blockers is closed and that the normal path works:

* (1) relations: ``validated`` set and ``leases`` dict are captured as typed
      non-null ``validated_copy`` / ``program_lease`` rows, plus ancestry /
      child_pointer / register_source — never ``null``.
* (2) guards: illegal trit, 92-cell domain, live/pending, duplicate BIRTH uid,
      duplicate trace uid, cursor mismatch, capacity and a missing/mistyped
      required stream each raise ``EvidenceBreakage`` (no silent ``None``).
* (3) birth checkpoints: a tick with two births writes one full native
      checkpoint + one birth-index line binding both birth keys; the incremental
      store reconstructs the final boundary; every stored file is <= 100 MiB.
* (4) first-exception guard: a step exception preserves the last legal boundary,
      the partial nodes, the full native relations, the cursor and the failing
      tick/ordinal; marked PARTIAL; the first failure reason is not overwritten;
      no final checkpoint; exit non-zero.
* (5) startup / gate: a valid READY_TO_RUN gate passes; wrong verdict, missing /
      extra / empty bindings, a non-ancestor audited commit, a dirty worktree and
      a raw/blob mismatch all BLOCK; ledger rejects bool ordinals/ticks; the
      frozen authz / run dir / original tape path are unchanged.
"""
import ast
import collections
import csv
import json
import os
import random
import sys
import tempfile
import unittest
import weakref

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import run_wn1 as w  # noqa: E402

MEM = w.MEM_WIDTH

# Test-side step hooks, kept OUTSIDE the FakePool instance so that
# ``vars(pool)`` matches the real BootstrapPool attribute set exactly (the real
# pool carries behavior via ``step_fn``, never an instance ``_hook``; both the
# checkpoint encoder and state-runtime coverage checker reject functions there).
_POOL_HOOKS = weakref.WeakKeyDictionary()


# ============================ realistic fake pool ==========================
class FakeNode:
    def __init__(self, uid, parent, gen, mem, born, live=True, pc=0, ptr=0,
                 reg=0, child=-1, halt=False, fault=False):
        self.uid = uid
        self.parent = parent
        self.gen = gen
        self.mem = list(mem)
        self.born = born
        self.live = live
        self.pc = pc
        self.ptr = ptr
        self.reg = reg
        self.child = child
        self.halt = halt
        self.fault = fault


def _fake_step_fn(z, ch):
    return z


class FakePool:
    """Carries the true BootstrapPool attribute set and TYPES (no engine)."""

    def __init__(self, state="0" * 48, *, capacity=3, budget=60000, ttl=20000,
                 input_tape="甲乙丙丁" * 16, hook=None):
        self._input_tape = input_tape
        self.input_tape_sha256 = w._sha_bytes(input_tape.encode("utf-8"))
        self.capacity = capacity
        self.budget = budget
        self.mode = "repair"
        self.step_fn = _fake_step_fn
        self._ran = False
        self._next_tick = 0
        self._stepping = False
        self.nodes = {0: FakeNode(0, -1, 0, [0] * MEM, 0)}
        self.nextid = 1
        self.founders = 1
        self.parent_map = {0: (-1, 0, 0)}
        self.events = []
        self.provenance = []
        self.branches = []
        self.denials = 0
        self.faults = 0
        self.allocation_attempts = 0
        self.active_steps = collections.Counter()
        self.max_nodes = 0
        self.removed = []
        self.selfwrites_all = []
        self.seal_band = []
        self.scheduler = "uid"
        self.ttl = ttl
        self.scheduler_seed = 0
        self.rng = random.Random(0)
        self.alloc_band = {}
        self.arm = "default3"
        self.gate_isa = "simultaneous"
        self.generic_writes = []
        self.generic_triggers = 0
        self.skipped_isa = 0
        self.generic_changed = 0
        self.generic_program_changes = 0
        self.revivals = []
        self.persistent = True
        self.reused = 0
        self.trace = []
        self.reg_source = {}
        self.copy_checks = []
        self.protection = True
        self.validated = set()
        self.leases = {}
        self.blocks = []
        self.checked = 0
        self.wrap_missing = False
        self.release_on_full = True
        self.wraps = []
        self.full_snapshots = []
        self.full_seen = set()
        self.completion_entry = True
        self.entries = []
        self.exploration_entry = False
        self.exploration_entries = []
        self.pair_only = False
        self.soft_failures = True
        self.pair_checked = 0
        self.soft_events = []
        self.local_next = True
        self.relative_flow = True
        self.normalize_operands = True
        self.boundary_flag = False
        self.flow_events = []
        self.initial_state = tuple(int(c) for c in state)
        self.input_law = "historical"
        self.reference = False
        _POOL_HOOKS[self] = hook

    def profile_record(self):
        return dict(profile="fake", capacity=self.capacity, budget=self.budget,
                    ttl=self.ttl, initial_state="".join(map(str, self.initial_state)),
                    initial_program="0" * 44, input_law=self.input_law,
                    reference=self.reference)

    def _step(self, t):
        self.active_steps[0] += 1
        if 0 in self.nodes and self.nodes[0].live:
            self.nodes[0].mem[t % 48] = (self.nodes[0].mem[t % 48] + 1) % 3
        self.trace.append(dict(tick=t, uid=0, pc=0, op=6, arg=0, ptr=0, reg=0,
                               child=self.nodes[0].child if 0 in self.nodes else -1))
        hook = _POOL_HOOKS.get(self)
        if hook is not None:
            hook(self, t)

    def step(self, t):
        if self._ran:
            raise RuntimeError("cannot step a pool after run() or a failed tick")
        if self._stepping:
            raise RuntimeError("cannot step while a tick is in progress")
        if type(t) is not int or t != self._next_tick:
            raise ValueError(f"expected tick {self._next_tick}, got {t!r}")
        self._stepping = True
        try:
            self._step(t)
        except BaseException:
            self._ran = True
            raise
        else:
            self._next_tick += 1
        finally:
            self._stepping = False


def _birth_hook(count=2):
    """At tick 1 add ``count`` live children (multiple births in one tick)."""
    def hook(pool, t):
        if t == 1 and len(pool.nodes) == 1:
            for _ in range(count):
                uid = pool.nextid
                pool.nextid += 1
                pool.nodes[uid] = FakeNode(uid, 0, 1, [0] * MEM, t, live=True)
                pool.parent_map[uid] = (0, 0, 1)
                pool.nodes[0].child = uid
                pool.validated.add((0, uid))
                pool.leases[(0, uid)] = {48, 49}
                pool.reg_source[0] = dict(tick=t, op=1, pc=0, ptr=0, value=0)
                pool.events.append(("BIRTH", t, 0, uid, 1, tuple([0] * 44)))
    return hook


def _raise_hook(at=2):
    def hook(pool, t):
        if t == at:
            pool.nodes[0].mem[0] = 1     # a partial side effect before the raise
            raise RuntimeError("boom")
    return hook


def _illegal_trit_hook(at=2):
    def hook(pool, t):
        if t == at:
            pool.nodes[0].mem[0] = 3     # illegal trit
    return hook


# ============================ helpers ======================================
def _read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _all_csv_rows(directory, prefix):
    rows, files = [], []
    for name in sorted(os.listdir(directory)):
        if name.startswith(prefix) and name.endswith(".csv"):
            files.append(name)
            rows.extend(_read_csv(os.path.join(directory, name)))
    return rows, files


# ============================ no engine ====================================
class NoEngineTests(unittest.TestCase):
    def test_module_top_level_has_no_engine_import(self):
        with open(w.RUNNER_PATH, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=w.RUNNER_PATH)
        bad = ("asm_core", "bases")
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertFalse(alias.name.split(".")[0] in bad,
                                     f"top-level import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[0]
                self.assertFalse(mod in bad, f"top-level from-import {node.module}")

    def test_no_engine_module_loaded(self):
        loaded = [m for m in sys.modules
                  if m == "asm_core" or m.startswith("asm_core.")
                  or m == "bases" or m.startswith("bases.")]
        self.assertEqual(loaded, [], f"engine modules loaded: {loaded}")


# ============================ frozen identity ==============================
class ConstantsTests(unittest.TestCase):
    def test_frozen_constants(self):
        self.assertEqual(w.CAP, 3)
        self.assertEqual(w.TTL, 20000)
        self.assertEqual(w.BUDGET, 60000)
        self.assertEqual(w.MAX_STEP_ATTEMPTS, 60000)
        self.assertEqual(w.MAX_LIVE_OPPORTUNITIES, 180000)
        self.assertEqual(w.INPUT_LAW, "historical")
        self.assertIs(w.REFERENCE, False)
        self.assertEqual(w.AUTHZ_ID, "WN1-NATURAL-ORG-2026-12")
        self.assertEqual(w.RUN_DIR, w.WN1_DIR + "/run")
        self.assertEqual(w.TAPE_PATH, w.ORIGINAL_TAPE_PATH)
        self.assertEqual(set(w.PREREG_FILES),
                         {"input_tape", "protocol", "runner", "manifest",
                          "source_identity"})
        self.assertEqual(w.EXPECTED_MIRROR_ENTRIES, 119)
        self.assertEqual(w.MAX_FILE_BYTES, 100 * 1024 * 1024)

    def test_static_identity_tape_and_mirror(self):
        ident = w.static_source_identity()
        self.assertEqual(ident["tape"]["scalars"], 60000)
        self.assertEqual(ident["tape"]["distinct_scalars"], 64)
        self.assertEqual(ident["tape"]["distinct_effective_classes"], 63)
        self.assertEqual(ident["tape"]["bit_lengths"], [24])
        self.assertFalse(ident["tape"]["has_newline"])
        self.assertEqual(ident["tape"]["sha256_utf8"], w.EXPECTED_TAPE_SHA256)
        self.assertEqual(ident["mirror"]["entries"], 119)
        self.assertEqual(ident["mirror"]["present"], 119)
        self.assertEqual(ident["mirror"]["absent"], [])
        self.assertEqual(ident["mirror"]["mismatch"], [])


# ============================ ledger (blocker 5) ===========================
class LedgerTests(unittest.TestCase):
    def test_rejects_bool_and_gaps(self):
        with tempfile.TemporaryDirectory() as d:
            led = w.StepLedger(os.path.join(d, "led.jsonl"))
            led.open_exclusive()
            with self.assertRaises(w.LedgerError):
                led.before_step(True, 0)            # bool ordinal
            with self.assertRaises(w.LedgerError):
                led.before_step(1, False)           # bool tick
            with self.assertRaises(w.LedgerError):
                led.before_step(2, 0)               # ordinal gap
            led.before_step(1, 0)                   # ok
            with self.assertRaises(w.LedgerError):
                led.before_step(2, 5)               # tick != ordinal-1
            led.close()

    def test_reopen_with_records_refused(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "led.jsonl")
            led = w.StepLedger(path)
            led.open_exclusive()
            led.before_step(1, 0)
            led.close()
            with self.assertRaises(w.LedgerError):
                w.StepLedger(path).open_exclusive()


# ============================ gate (blocker 5) =============================
class GateTests(unittest.TestCase):
    def _gate(self, **over):
        files = {}
        for key in w.FIXED_PATHS:
            files[key] = {"raw_sha256": f"raw-{key}", "git_blob_sha": f"blob-{key}"}
        gate = dict(task=w.TASK_ID, authz_id=w.AUTHZ_ID, run_dir=w.RUN_DIR,
                    verdict="READY_TO_RUN", audited_commit="abc123", files=files)
        gate.update(over)
        return gate

    def _call(self, gate, *, ancestor=True, clean=True, head="def456",
              raw_ok=True, blob_ok=True):
        return w.verify_gate_report(
            gate, repo_head=head, is_ancestor=lambda a, b: ancestor,
            git_blob=lambda p: (self._key_of(p, "blob") if blob_ok else "WRONG"),
            raw_sha=lambda p: (self._key_of(p, "raw") if raw_ok else "WRONG"),
            worktree_clean=lambda paths: clean)

    @staticmethod
    def _key_of(path, kind):
        for key, p in w.FIXED_PATHS.items():
            if p == path:
                return f"{kind}-{key}"
        raise KeyError(path)

    def test_valid_gate_passes(self):
        self.assertEqual(self._call(self._gate())["verdict"], "READY_TO_RUN")

    def test_wrong_verdict_blocks(self):
        with self.assertRaises(w.BlockedError):
            self._call(self._gate(verdict="BLOCKED"))

    def test_missing_file_blocks(self):
        g = self._gate()
        del g["files"]["manifest"]
        with self.assertRaises(w.BlockedError):
            self._call(g)

    def test_extra_file_blocks(self):
        g = self._gate()
        g["files"]["extra"] = {"raw_sha256": "x", "git_blob_sha": "y"}
        with self.assertRaises(w.BlockedError):
            self._call(g)

    def test_empty_binding_blocks(self):
        g = self._gate()
        g["files"]["runner"]["raw_sha256"] = ""
        with self.assertRaises(w.BlockedError):
            self._call(g)

    def test_non_ancestor_blocks(self):
        with self.assertRaises(w.BlockedError):
            self._call(self._gate(), ancestor=False)

    def test_dirty_worktree_blocks(self):
        with self.assertRaises(w.BlockedError):
            self._call(self._gate(), clean=False)

    def test_raw_mismatch_blocks(self):
        with self.assertRaises(w.BlockedError):
            self._call(self._gate(), raw_ok=False)

    def test_blob_mismatch_blocks(self):
        with self.assertRaises(w.BlockedError):
            self._call(self._gate(), blob_ok=False)

    def test_missing_gate_blocks(self):
        with self.assertRaises(w.BlockedError):
            w._load_gate("/no/such/gate.json")


class BindingTests(unittest.TestCase):
    def test_check_binding_matching_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            a = os.path.join(d, "a.txt")
            with open(a, "w", encoding="utf-8") as fh:
                fh.write("hello")
            good = w._hash_file(a)
            self.assertEqual(w.check_binding({"a": good}, {"a": a}), [])
            self.assertTrue(w.check_binding({"a": "00" * 32}, {"a": a}))
            self.assertEqual(
                w.check_binding({"missing": good},
                                {"missing": os.path.join(d, "nope")}),
                [("missing", "absent")])

    def test_missing_prereg_blocks(self):
        with self.assertRaises(w.BlockedError):
            w.verify_prereg_binding("/no/such/PREREG.json")


# ============================ relation capture (blocker 1) =================
class RelationTypedCaptureTests(unittest.TestCase):
    def _pool(self):
        pool = FakePool()
        pool.nodes[0].child = 1
        pool.nodes[1] = FakeNode(1, 0, 1, [0] * MEM, 1, live=True)
        pool.parent_map[1] = (0, 0, 1)
        pool.validated.add((0, 1))
        pool.leases[(0, 1)] = {48, 49, 50}
        pool.reg_source[0] = dict(tick=1, op=1, pc=0, ptr=0, value=0)
        return pool

    def test_typed_relations_are_not_null(self):
        rows = w._capture_relation_rows(self._pool(), "test", 1)
        by_type = collections.defaultdict(list)
        for r in rows:
            by_type[r["relation_type"]].append(r)
        # the v1 bug: set/dict -> null. v2 must emit typed, non-null rows.
        self.assertTrue(by_type["validated_copy"], "validated_copy missing")
        self.assertTrue(by_type["program_lease"], "program_lease missing")
        self.assertTrue(by_type["ancestry"], "ancestry missing")
        self.assertTrue(by_type["child_pointer"], "child_pointer missing")
        self.assertTrue(by_type["register_source"], "register_source missing")
        for rtype in ("validated_copy", "program_lease", "ancestry",
                      "child_pointer", "register_source"):
            for r in by_type[rtype]:
                self.assertNotIn(r["value_json"], (None, "", "null"),
                                 f"{rtype} emitted a null value")
        # the leases dict contributes one row per address
        self.assertEqual(sorted(int(r["value_json"]) for r in by_type["program_lease"]),
                         [48, 49, 50])

    def test_driver_writes_relation_add_rows(self):
        pool = self._pool()
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, incremental=False, record_every=4,
                              rotate_ticks=100)
            drv._open()
            try:
                drv._write_relations(pool, 1)
            finally:
                drv._close_writers()
            rows, _ = _all_csv_rows(d, "t.relations")
            types = {r["relation_type"] for r in rows}
            self.assertIn("validated_copy", types)
            self.assertIn("program_lease", types)
            for r in rows:
                self.assertEqual(r["op"], "add")
                self.assertNotIn(r["value_json"], ("", "null"))


# ============================ guards (blocker 2) ===========================
class GuardTests(unittest.TestCase):
    def _driver_at(self, pool, d, t):
        drv = w.RunDriver(d, "t", pool, incremental=False)
        drv._event_len = len(pool.events)
        pool._next_tick = t + 1
        return drv

    def test_clean_pool_passes(self):
        pool = FakePool()
        with tempfile.TemporaryDirectory() as d:
            drv = self._driver_at(pool, d, 0)
            drv._guard(pool, 0)     # no raise

    def test_illegal_trit_raises(self):
        pool = FakePool()
        pool.nodes[0].mem[3] = 3
        with tempfile.TemporaryDirectory() as d:
            drv = self._driver_at(pool, d, 0)
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)

    def test_live_with_none_raises(self):
        pool = FakePool()
        pool.nodes[0].mem[3] = None
        with tempfile.TemporaryDirectory() as d:
            drv = self._driver_at(pool, d, 0)
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)

    def test_missing_list_stream_raises(self):
        pool = FakePool()
        pool.blocks = None
        with tempfile.TemporaryDirectory() as d:
            drv = self._driver_at(pool, d, 0)
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)

    def test_mistyped_relation_raises(self):
        pool = FakePool()
        pool.validated = []          # should be a set
        with tempfile.TemporaryDirectory() as d:
            drv = self._driver_at(pool, d, 0)
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)

    def test_cursor_mismatch_raises(self):
        pool = FakePool()
        with tempfile.TemporaryDirectory() as d:
            drv = self._driver_at(pool, d, 0)
            pool._next_tick = 99
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)

    def test_duplicate_birth_uid_raises(self):
        pool = FakePool()
        pool.events.append(("BIRTH", 0, 0, 1, 1, tuple([0] * 44)))
        pool.events.append(("BIRTH", 0, 0, 1, 1, tuple([0] * 44)))
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, incremental=False)
            drv._event_len = 0
            pool._next_tick = 1
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)

    def test_duplicate_trace_uid_raises(self):
        pool = FakePool()
        pool.trace.append(dict(tick=0, uid=0))
        pool.trace.append(dict(tick=0, uid=0))
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, incremental=False)
            drv._event_len = 0
            pool._next_tick = 1
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)

    def test_capacity_exceeded_raises(self):
        pool = FakePool(capacity=2)
        for uid in (1, 2):
            pool.nodes[uid] = FakeNode(uid, 0, 1, [0] * MEM, 0)
        with tempfile.TemporaryDirectory() as d:
            drv = self._driver_at(pool, d, 0)
            with self.assertRaises(w.EvidenceBreakage):
                drv._guard(pool, 0)


# ============================ driver execute ===============================
class ExecuteTests(unittest.TestCase):
    def test_normal_run_writes_typed_evidence(self):
        pool = FakePool(hook=_birth_hook(count=2))
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=6, record_every=3,
                              rotate_ticks=100)
            self.assertEqual(drv.execute(), 0)
            # endpoint ok
            ep = _load_json(os.path.join(d, "t.endpoint.json"))
            self.assertTrue(ep["ok"])
            self.assertEqual(ep["attempts"], 6)
            # node evidence CSV present and full-width
            node_rows, node_files = _all_csv_rows(d, "t.nodes")
            self.assertTrue(node_files)
            self.assertIn("m91", node_rows[0])
            # relation evidence typed & non-null (blocker 1)
            rel_rows, _ = _all_csv_rows(d, "t.relations")
            types = {r["relation_type"] for r in rel_rows}
            self.assertIn("validated_copy", types)
            self.assertIn("program_lease", types)
            self.assertIn("ancestry", types)
            for r in rel_rows:
                self.assertNotIn(r["value_json"], ("", "null"))
            # birth checkpoint binds BOTH births on one boundary (blocker 3)
            bidx = os.path.join(d, "t.birth_index.jsonl")
            lines = []
            with open(bidx, encoding="utf-8") as _fh:
                lines = [json.loads(x) for x in _fh if x.strip()]
            self.assertTrue(lines)
            self.assertEqual(len(lines[0]["birth_uids"]), 2)
            self.assertTrue(os.path.exists(
                os.path.join(d, lines[0]["file"])))
            # initial + final native checkpoints
            self.assertTrue(os.path.exists(
                os.path.join(d, "t.initial.checkpoint.json")))
            self.assertTrue(os.path.exists(
                os.path.join(d, "t.final.checkpoint.json")))
            # evidence index: every file <= 100 MiB
            idx = _load_json(os.path.join(d, "t.EVIDENCE_INDEX.json"))
            for f in idx["files"]:
                self.assertLessEqual(f["size"], w.MAX_FILE_BYTES)

    def test_incremental_store_replays_final_boundary(self):
        pool = FakePool()
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=9, record_every=4,
                              rotate_ticks=100)
            self.assertEqual(drv.execute(), 0)
            self.assertEqual(pool._next_tick, 9)
            from incremental_checkpoint import replay_from_manifest
            result = replay_from_manifest(os.path.join(d, "checkpoints"))
            self.assertEqual(result["payload"]["next_tick"], 9)

    def test_cap_reached(self):
        pool = FakePool()
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=3, record_every=10,
                              rotate_ticks=100)
            self.assertEqual(drv.execute(), 0)
            stop = _load_json(os.path.join(d, "t.STOP.json"))
            self.assertEqual(stop["reason"], "CAP_REACHED")
            self.assertEqual(pool._next_tick, 3)

    def test_no_live_stops_without_step(self):
        pool = FakePool()
        pool.nodes[0].live = False
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=10, record_every=10,
                              rotate_ticks=100)
            self.assertEqual(drv.execute(), 0)
            stop = _load_json(os.path.join(d, "t.STOP.json"))
            self.assertEqual(stop["reason"], "NO_LIVE")
            self.assertEqual(pool._next_tick, 0)

    def test_exception_preserves_partial_first_reason(self):
        pool = FakePool(hook=_raise_hook(at=2))
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=10, record_every=10,
                              rotate_ticks=100)
            with self.assertRaises(RuntimeError):
                drv.execute()
            # PARTIAL preserves nodes / relations / cursor / failing position
            part = _load_json(os.path.join(d, "t.PARTIAL.json"))
            self.assertTrue(part["partial"])
            self.assertEqual(part["tick"], 2)
            self.assertEqual(part["ordinal"], 3)
            self.assertIn("0", part["nodes"])          # node keys are str in JSON
            self.assertIsNotNone(part["relations"])
            self.assertIsNotNone(part["last_legal_boundary"])
            # first reason wins
            stop = _load_json(os.path.join(d, "t.STOP.json"))
            self.assertEqual(stop["reason"], "EXCEPTION")
            self.assertFalse(drv.log.stop("FINAL_CHECKPOINT_FAILED"))  # not overwritten
            # no legal final checkpoint on the failure path
            self.assertFalse(os.path.exists(
                os.path.join(d, "t.final.checkpoint.json")))
            # endpoint non-ok
            ep = _load_json(os.path.join(d, "t.endpoint.json"))
            self.assertFalse(ep["ok"])
            self.assertIn("FAILED", ep["result"])

    def test_evidence_breakage_stops_nonzero(self):
        pool = FakePool(hook=_illegal_trit_hook(at=2))
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=10, record_every=10,
                              rotate_ticks=100)
            with self.assertRaises(w.EvidenceBreakage):
                drv.execute()
            stop = _load_json(os.path.join(d, "t.STOP.json"))
            self.assertEqual(stop["reason"], "EVIDENCE_BREAKAGE")
            self.assertTrue(os.path.exists(os.path.join(d, "t.PARTIAL.json")))
            self.assertFalse(os.path.exists(
                os.path.join(d, "t.final.checkpoint.json")))

    def test_duplicate_start_refused(self):
        pool = FakePool()
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=2, record_every=10,
                              rotate_ticks=100)
            drv.execute()
            pool2 = FakePool()
            drv2 = w.RunDriver(d, "t", pool2, max_attempts=2, record_every=10,
                               rotate_ticks=100)
            with self.assertRaises(w.AlreadyStarted):
                drv2.execute()

    def test_file_size_ceiling_enforced(self):
        pool = FakePool()
        with tempfile.TemporaryDirectory() as d:
            drv = w.RunDriver(d, "t", pool, max_attempts=1, record_every=10,
                              rotate_ticks=100, incremental=False)
            drv._open()
            big = os.path.join(d, "big.bin")
            with open(big, "wb") as fh:
                fh.write(b"x" * 32)
            drv.produced.append(("big", big))
            old = w.MAX_FILE_BYTES
            try:
                w.MAX_FILE_BYTES = 16
                with self.assertRaises(w.HarnessError):
                    drv._write_index()
            finally:
                w.MAX_FILE_BYTES = old
                drv._close_writers()


class StartMarkerTests(unittest.TestCase):
    def test_duplicate_start_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            m = w.OneTimeStartMarker(d, "authz")
            m.begin({"x": 1})
            self.assertTrue(m.exists())
            with self.assertRaises(w.AlreadyStarted):
                m.begin({"x": 2})


if __name__ == "__main__":
    unittest.main()
