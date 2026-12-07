"""Experimental mutation-responsive dormant organisms, no target instruction.

Content dynamics and the existing gate can act on dormant live nodes. A real
program change revives execution; content-only changes cannot. New physics.
"""
from .arms import GatedPool
from .fairpool import FairPool


class MutationRevivalPool(GatedPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.revivals=[]

    def instruction_order(self,t):
        order=FairPool.instruction_order(self,t)
        runnable=[]
        for uid in order:
            u=self.nodes.get(uid)
            if u is None or not u.live:continue
            dormant=u.fault or u.halt or not 0<=u.pc<11
            program=tuple(u.mem[48:])
            fired=self._gate_node(u,t) if self.arm!='baseline' else False
            if dormant and tuple(u.mem[48:])!=program:
                self.revivals.append(dict(tick=t,uid=uid,old_pc=u.pc,was_fault=u.fault,was_halt=u.halt))
                u.fault=False;u.halt=False;u.pc%=11
            if not fired or self.gate_isa=='simultaneous':runnable.append(uid)
        return runnable
