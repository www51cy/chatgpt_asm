"""Shadow mutation entry for dormant nodes with completed pending construction.

A real program mutation resumes execution at the changed instruction instead
of repeatedly retrying the old fault location. Only applies after child storage
is full; it does not inspect the opcode, edit memory or activate the child.
"""
from .cyclic_construction import CyclicConstructionPool


class CompletionEntryPool(CyclicConstructionPool):
    def __init__(self,*a,completion_entry=False,**kw):
        super().__init__(*a,**kw);self.completion_entry=completion_entry;self.entries=[]
    def _gate_node(self,n,t):
        child=self.nodes.get(n.child)
        eligible=bool(self.completion_entry and (n.fault or n.halt or not 0<=n.pc<11)
                      and child and not child.live and all(v is not None for v in child.mem))
        before=tuple(n.mem[48:]) if eligible else None
        result=super()._gate_node(n,t)
        if eligible and tuple(n.mem[48:])!=before:
            i=next(i for i,(a,b) in enumerate(zip(before,n.mem[48:])) if a!=b)
            old=n.pc;n.pc=i//4
            self.entries.append(dict(tick=t,uid=n.uid,old_pc=old,new_pc=n.pc))
        return result
