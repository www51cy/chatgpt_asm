"""Experimental distributed sensing gate; no instruction or reproduction targets.

The original gate senses only x[0:12]. This variant derives the trigger,
address and value from all 48 evolved state trits. It does not map Unicode to
four symbols, read a desired program, or privilege a memory address/opcode.
"""
from hashlib import sha256
from .arms import GatedPool


class DistributedGatePool(GatedPool):
    def _gate_node(self, u, t):
        x = tuple(u.mem[:48])
        digest = sha256(bytes(x)).digest()
        # Independent fields; nominal trigger probability ~1/27.
        if int.from_bytes(digest[:8], 'big') % 27:
            return False
        addr = int.from_bytes(digest[8:16], 'big') % 92
        val = int.from_bytes(digest[16:24], 'big') % 3
        old = u.mem[addr]
        before = ''.join(map(str, u.mem[48:]))
        commit = not self._veto_gate(len(self.generic_writes), t, u.uid, u.pc, addr, old, val,
                                     digest.hex(), True)
        if commit:
            u.mem[addr] = val
        changed = commit and old != val
        self.generic_triggers += 1
        self.generic_changed += int(changed)
        self.generic_program_changes += int(changed and addr >= 48)
        self.generic_writes.append(dict(tick=t,uid=u.uid,address=addr,old=old,new=val,
                                       changed=int(changed),state_sha256=digest.hex(),
                                       program_before=before,program_after=''.join(map(str,u.mem[48:]))))
        return True
