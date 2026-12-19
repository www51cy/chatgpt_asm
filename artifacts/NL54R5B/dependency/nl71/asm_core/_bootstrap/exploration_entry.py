"""Shadow exploration entry until dataflow validates a copy transaction.

Dormant nodes may resume at a real mutation's instruction when there is no
validated, incomplete program-copy transaction. Existing construction leases
protect validated copying. No generation or desired opcode is inspected.
"""
from .completion_entry import CompletionEntryPool


class ExplorationEntryPool(CompletionEntryPool):
    def __init__(self,*a,exploration_entry=False,**kw):
        super().__init__(*a,**kw);self.exploration_entry=exploration_entry;self.exploration_entries=[]
    def _gate_node(self,n,t):
        child=self.nodes.get(n.child)
        validated_incomplete=bool(child and not child.live and (n.uid,n.child) in self.validated
                                  and any(v is None for v in child.mem))
        eligible=bool(self.exploration_entry and not validated_incomplete
                      and (n.fault or n.halt or not 0<=n.pc<11))
        before=tuple(n.mem[48:]) if eligible else None
        result=super()._gate_node(n,t)
        if eligible and tuple(n.mem[48:])!=before:
            i=next(i for i,(a,b) in enumerate(zip(before,n.mem[48:])) if a!=b)
            old=n.pc;n.pc=i//4
            self.exploration_entries.append(dict(tick=t,uid=n.uid,old_pc=old,new_pc=n.pc))
        return result
