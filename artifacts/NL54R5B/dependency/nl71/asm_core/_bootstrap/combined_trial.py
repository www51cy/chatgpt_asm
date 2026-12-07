"""Persistent pending-child construction from the frozen bootstrap engine."""
from .isa import decode_instruction
from .mutation_revival import MutationRevivalPool
from .distributed_gate import DistributedGatePool


class CombinedPool(MutationRevivalPool,DistributedGatePool):
    def __init__(self,*a,persistent=True,**kw):
        super().__init__(*a,**kw);self.persistent=persistent;self.reused=0
    def _instr_loop(self,t,order):
        for uid in order:
            n=self.nodes.get(uid);child=self.nodes.get(n.child) if n else None
            if (self.persistent and n and n.live and not n.fault and not n.halt
                and 0<=n.pc<11 and child and not child.live and child.parent==uid
                and decode_instruction(n.mem,n.pc)[0]==0):
                n.pc+=1;self.reused+=1;self.active_steps[uid]+=1;self.allocation_attempts+=1
            else:super()._instr_loop(t,[uid])
