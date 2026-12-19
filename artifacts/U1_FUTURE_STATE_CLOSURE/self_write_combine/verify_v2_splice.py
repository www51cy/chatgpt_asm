"""Static reversible splice check + actual Python class MRO check, no machine steps.
Run from repository root with frozen source on PYTHONPATH.
"""
import inspect
import json
from pathlib import Path
from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.pool import Pool
from engineering.candidates.u1_self_write_combine_v2 import CombineWritePoint, SelfWriteCombinePoolV2

anchor = "                target.mem[u.ptr] = value\n"
insertion = "                combining = (arg == 1 and self.mode == 'repair'\n                             and tuple(u.mem[opcell:opcell + 4]) == (0, 2, 2, 1))\n                if combining:\n                    value = write_value(7, before, u.reg)\n                target.mem[u.ptr] = value\n                if combining:\n                    source = self.reg_source.get(uid)\n                    self.combine_writes.append(dict(\n                        tick=t, uid=uid, raw_word='0221', raw_arg=7,\n                        old=before, entry_reg=u.reg,\n                        reg_source=None if source is None else dict(source),\n                        value=value, target_uid=target.uid, ptr=u.ptr, pc=u.pc))\n"
old = inspect.getsource(Pool._instr_loop).rstrip() + "\n"
new = inspect.getsource(CombineWritePoint._instr_loop).rstrip() + "\n"
assert old.count(anchor) == 1 and new.count(insertion) == 1
assert new.replace(insertion, anchor) == old
base = BootstrapPool.__mro__
candidate = SelfWriteCombinePoolV2.__mro__
assert tuple(c for c in candidate if c not in (SelfWriteCombinePoolV2, CombineWritePoint)) == base
assert candidate[candidate.index(Pool)-1] is CombineWritePoint
assert "_instr_loop" not in SelfWriteCombinePoolV2.__dict__
print(json.dumps(dict(reversible_splice=True, base_mro=[c.__name__ for c in base],
                      candidate_mro=[c.__name__ for c in candidate]), indent=2))
