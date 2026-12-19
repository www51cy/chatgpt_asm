"""Protect only actual pending-transaction guard opcodes, not fetched HALT."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_active_content_reentry import ActiveContentReentryPool


class TransactionControlLeasePool(ActiveContentReentryPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.control_lease_events=[]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);w=None
                if (n and n.live and not n.halt and not n.fault and self.pair_only and self.protection and 0<=n.pc<11):
                    key=self.active_key(n);op,arg=decode_instruction(n.mem,n.pc)
                    if key is not None and op in (0,4):
                        c=self.nodes[key[1]]
                        if c.parent==uid and not c.live and any(v is None for v in c.mem):
                            w=(key,c,n.pc,op,tuple(n.mem[48+4*n.pc:50+4*n.pc]),len(self.trace),len(self.soft_events))
                yield uid
                if w is not None:
                    key,c,pc,op,word,k,j=w
                    # Actual persistent ALLOC reuse, or incomplete SEAL with native soft continuation.
                    if (self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and self.active_key(n)==key
                            and n.child==c.uid and not n.fault and not n.halt and n.pc==(pc+1)%11
                            and tuple(n.mem[48+4*pc:50+4*pc])==word
                            and any(x['uid']==uid and x['tick']==t and x['pc']==pc and x['op']==op and x['child']==c.uid for x in self.trace[k:])
                            and (op==0 or any(x['uid']==uid and x['tick']==t and x['pc']==pc for x in self.soft_events[j:]))):
                        lease=self.leases.setdefault(key,set());added=set(range(48+4*pc,50+4*pc))-lease
                        if added:
                            lease.update(added);self.control_lease_events.append(dict(tick=t,pair=key,pc=pc,op=op,word=word,added=sorted(added)))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/transaction-control-lease-v1',control_lease='actual incomplete validated pending transaction ALLOC reuse or SEAL soft continuation leases only opcode trits, no extra material or guard bypass');return d
