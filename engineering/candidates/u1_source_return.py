"""A native JUMP may return to a skipped historical producer after stale child WRITE."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_transaction_control_lease import TransactionControlLeasePool


def return_pc(mem, pc, ptr, reg, source, prior, prior_flow, child, uid):
    op, arg = decode_instruction(mem, pc)
    if op != 8 or not source or not prior or source['op'] != 1:
        return None
    if (source['ptr'] == ptr or source['value'] != reg or source['tick'] >= prior['tick']
            or (prior_flow and prior_flow['tick'] >= prior['tick'])):
        return None
    if (prior['uid'], prior['op'], prior['arg'], prior['child'], prior['ptr'], prior['reg']) != (uid, 2, 0, child.uid, ptr, reg):
        return None
    if child.mem[ptr] != reg:
        return None
    q = source['pc']
    return q if 0 <= q < 11 and (q-pc-1)%11 < arg and decode_instruction(mem,q)[0] == 1 else None


class SourceReturnPool(TransactionControlLeasePool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.source_return_events=[]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);w=None
                if (n and n.live and not n.halt and not n.fault and self.relative_flow and self.normalize_operands
                        and self.protection and 0<=n.pc<11 and 0<=n.ptr<92 and n.reg in (0,1,2)
                        and self.active_key(n) is None and decode_instruction(n.mem,n.pc)[0]==8):
                    c=self.nodes.get(n.child);s=self.reg_source.get(uid)
                    if c and not c.live and c.parent==uid and any(v is None for v in c.mem):
                        prior=next((x for x in reversed(self.trace) if x['uid']==uid),None)
                        flow=next((x for x in reversed(self.flow_events) if x['uid']==uid),None)
                        q=return_pc(n.mem,n.pc,n.ptr,n.reg,s,prior,flow,c,uid)
                        if q is not None:
                            arg=decode_instruction(n.mem,n.pc)[1];w=(c,n.pc,n.ptr,n.reg,s,prior,q,(n.pc+1+arg)%11,len(self.flow_events))
                yield uid
                if w is not None:
                    c,pc,ptr,reg,s,prior,q,native,k=w
                    if (self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and n.child==c.uid and not c.live
                            and self.active_key(n) is None and not n.fault and not n.halt and n.pc==native and n.ptr==ptr and n.reg==reg
                            and self.reg_source.get(uid)==s and decode_instruction(n.mem,q)[0]==1
                            and any(x['uid']==uid and x['tick']==t and x['pc']==pc and x['op']==8 and x['next_pc']==native for x in self.flow_events[k:])):
                        n.pc=q;self.source_return_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,ptr=ptr,reg=reg,source=s,write_tick=prior['tick'],native_pc=native,next_pc=q))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/source-return-v1',source_return='actual previous child WRITE with stale READ source, unvalidated incomplete reciprocal pair: native JUMP may select still-READ source PC inside its skipped arc; last trace and flow receipts are future-effective');return d
