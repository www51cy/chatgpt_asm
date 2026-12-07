"""Factorial shadow code protection and nonfatal execution failures.

Pair protection locks only actual source READ and destination WRITE words in a
verified program transfer, not predetermined PCs. Other code can still evolve.
Soft failures consume a slot and fall through; they never fill a cell or birth.
"""
from .isa import decode_code
from .local_flow import LocalFlowPool


class DataflowLeasePool(LocalFlowPool):
    def __init__(self,*a,pair_only=False,soft_failures=False,**kw):
        super().__init__(*a,**kw);self.pair_only=pair_only;self.soft_failures=soft_failures
        self.pair_checked=0;self.soft_events=[]
    def _fetch_code(self,n,pc):
        if not self.pair_only:return super()._fetch_code(n,pc)
        code=tuple(n.mem[48+4*pc:52+4*pc])
        if not self.normalize_operands:return code
        op,arg=decode_code(code)
        if op==2:arg%=2
        elif op==3:arg=(0,2,3)[arg%3]
        else:return code
        return code[0],code[1],arg//3,arg%3
    def _instr_loop(self,t,order):
        for uid in order:
            n=self.nodes.get(uid)
            eligible=bool(n and n.live and not n.halt and not n.fault and 0<=n.pc<11)
            pc=n.pc if eligible else None
            super()._instr_loop(t,[uid])
            if self.pair_only:
                for e in self.copy_checks[self.pair_checked:]:
                    if e['actual_read'] and e['writer']!=e['recipient']:
                        key=(e['writer'],e['recipient'])
                        for source_pc in [e['source']['pc'],e['pc']]:
                            self.leases.setdefault(key,set()).update(range(48+4*source_pc,52+4*source_pc))
                self.pair_checked=len(self.copy_checks)
            if self.soft_failures and eligible and n.uid in self.nodes and n.fault:
                self.soft_events.append(dict(tick=t,uid=uid,pc=pc))
                n.fault=False;n.pc=(pc+1)%11
