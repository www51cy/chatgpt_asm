import copy
import random
import tempfile
import unittest
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

from checkpoint import (
    capture_checkpoint, read_checkpoint, restore_checkpoint,
    verify_checkpoint, write_checkpoint,
)


def mini_step(state, character):
    return state


class MiniNode:
    def __init__(self, uid, parent, gen, mem, born, live=True, pc=0, ptr=0,
                 reg=0, child=-1, halt=False, fault=False):
        self.uid, self.parent, self.gen, self.mem, self.born = uid, parent, gen, mem, born
        self.live, self.pc, self.ptr, self.reg = live, pc, ptr, reg
        self.child, self.halt, self.fault = child, halt, fault


class MiniPool:
    def __init__(self):
        self.capacity=1; self.budget=10; self.mode="test"; self.nextid=1; self.ttl=100
        self.scheduler="uid"; self.scheduler_seed=7; self.arm="default3"; self.gate_isa="simultaneous"
        self.input_law="widened"; self.reference=False; self.release_on_full=True
        self.completion_entry=True; self.exploration_entry=False; self.local_next=True
        self.relative_flow=True; self.normalize_operands=True; self.boundary_flag=False
        self.pair_only=False; self.soft_failures=True; self.persistent=True; self.protection=True
        self.wrap_missing=False; self._next_tick=2; self._ran=False; self._stepping=False
        self.founders=1; self.max_nodes=1; self.faults=0; self.denials=0
        self.allocation_attempts=0; self.reused=0; self.generic_triggers=0
        self.generic_changed=0; self.generic_program_changes=0; self.checked=0
        self.pair_checked=0; self.skipped_isa=0
        self._input_tape="纸带输入"
        self.input_tape_sha256=hashlib.sha256(self._input_tape.encode()).hexdigest()
        self.initial_state=(0,1,2)
        self.nodes={0:MiniNode(0,-1,0,[0]*92,0)}
        self.parent_map={0:(-1,0,0)}
        self.validated=set()
        self.leases={}
        self.reg_source={}
        self.events=[("ALLOC",0,0,-1)]
        self.active_steps=Counter({0:2})
        self.default_map=defaultdict(list)
        self.rng=random.Random(7)
        self.step_fn=mini_step

    def profile_record(self):
        return {"profile":"mini","capacity":self.capacity,
                "input_tape_sha256":self.input_tape_sha256}


class CheckpointTests(unittest.TestCase):
    def test_checkpoint_roundtrip_preserves_counter_and_defaultdict(self):
        source=MiniPool()
        checkpoint=capture_checkpoint(source,run_id="mini-run")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"checkpoint.json"
            write_checkpoint(path,checkpoint)
            loaded=read_checkpoint(path)
        target=MiniPool()
        restore_checkpoint(target,loaded)
        self.assertEqual(target._next_tick,2)
        self.assertEqual(target.nodes[0].mem,[0]*92)
        self.assertIsInstance(target.active_steps,Counter)
        self.assertEqual(target.active_steps[999],0)
        self.assertIsInstance(target.default_map,defaultdict)
        self.assertEqual(target.default_map["missing"],[])
        self.assertEqual(target.rng.getstate(),source.rng.getstate())

    def test_checkpoint_integrity_rejects_tampering(self):
        checkpoint=capture_checkpoint(MiniPool(),run_id="mini-run")
        altered=copy.deepcopy(checkpoint)
        altered["payload"]["next_tick"]=99
        with self.assertRaisesRegex(ValueError,"SHA256 mismatch"):
            verify_checkpoint(altered)

    def test_restore_rejects_wrong_profile(self):
        checkpoint=capture_checkpoint(MiniPool(),run_id="mini-run")
        target=MiniPool()
        target.capacity=2
        with self.assertRaisesRegex(ValueError,"profile/configuration"):
            restore_checkpoint(target,checkpoint)

    def test_capture_rejects_mid_tick(self):
        pool=MiniPool()
        pool._stepping=True
        with self.assertRaisesRegex(RuntimeError,"during a tick"):
            capture_checkpoint(pool,run_id="mini-run")


if __name__ == "__main__":
    unittest.main()
