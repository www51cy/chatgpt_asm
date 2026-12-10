"""Allocation refusal consumes one ordinary slot, then falls through; no extra capacity."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_resource_composition import ResourceCompositionPool
from .u1_mature_coverage import MatureCoveragePool

class RefusalLayer(ResourceCompositionPool):
    def _instr_loop(self,t,order):
        deferred=[]
        def dispatch(uid):
            n=self.nodes.get(uid); pc=n.pc if n else None; before=self.denials
            super(ResourceCompositionPool,self)._instr_loop(t,[uid])
            if self.denials!=before:
                assert self.denials==before+1 and self.nodes.get(uid) is n and n.live and n.pc==pc
                assert decode_instruction(n.mem,pc)[0]==0
                n.pc=(pc+1)%11
                self.refusal_events.append(dict(tick=t,uid=uid,pc=pc,next_pc=n.pc,occupancy=len(self.nodes)))
        # Inherit the exact §78 arbitration; only the native refusal result differs.
        for uid in order:
            n=self.nodes.get(uid);child=self.nodes.get(n.child) if n else None
            if (n and n.live and not n.halt and not n.fault and 0<=n.pc<11
                    and decode_instruction(n.mem,n.pc)[0]==0 and len(self.nodes)>=self.capacity
                    and not (self.persistent and child and not child.live and child.parent==uid)):
                deferred.append(uid);continue
            dispatch(uid)
        for uid in sorted(deferred):
            before=len(self.nodes);start=len(self.events)
            dispatch(uid)
            self.resource_events.append(dict(tick=t,uid=uid,occupancy=before,events=self.events[start:]))

class AllocationRefusalPool(MatureCoveragePool,RefusalLayer):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.refusal_events=[]
    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/allocation-refusal-v1',allocation_refusal='native full-capacity ALLOC denial consumes its slot and advances PC mod11; unchanged arbitration, no extra slot or capacity');return d
