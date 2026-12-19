"""Compose existing source continuation with existing coverage address selection.
Only an actual changed READ-fed content child WRITE admits this handoff.
No program installation, synthetic READ, new memory write or new execution slot.
"""
from asm_core._bootstrap.isa import decode_instruction
from .u1_source_continuation import SourceContinuationPool
from .u1_source_port_contract import matching_read
from .u1_verified_coverage_cursor import next_empty


def continuation(mem,pc,ptr,reg,source,child):
    op,raw=decode_instruction(mem,pc)
    if not (op==2 and raw and raw%2==0 and 0<=ptr<48 and matching_read(source,ptr,reg) and child[ptr]!=reg):
        return None
    q=(pc+1+raw)%11
    if decode_instruction(mem,q)[0]!=1:
        return None
    target=next_empty(child,ptr,mem[45+ptr%3])
    # next_empty is evaluated on the post-WRITE material, without mutating it.
    if target==ptr:
        material=list(child);material[ptr]=reg
        target=next_empty(material,ptr,mem[45+ptr%3])
    return (q,target) if target is not None else None


class ContentRelationBootstrapPool(SourceContinuationPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.content_bootstrap_events=[]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);w=None
                if (n and n.live and not n.halt and not n.fault and 0<=n.pc<11 and 0<=n.ptr<48 and n.reg in (0,1,2)
                    and self.protection and self.relative_flow and self.normalize_operands and self.active_key(n) is None):
                    c=self.nodes.get(n.child);src=self.reg_source.get(uid)
                    if c and not c.live and c.parent==uid:
                        result=continuation(n.mem,n.pc,n.ptr,n.reg,src,c.mem)
                        if result is not None:
                            w=(c,n.pc,n.ptr,n.reg,src,c.mem[n.ptr],result,len(self.trace))
                yield uid
                if w is not None:
                    c,pc,ptr,reg,src,old,(q,target),k=w
                    if (self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and n.child==c.uid and not c.live and not n.fault
                        and n.pc==pc+1 and n.ptr==ptr and c.mem[ptr]==reg and c.mem[target] is None
                        and self.active_key(n) is None and decode_instruction(n.mem,q)[0]==1
                        and any(x['uid']==uid and x['tick']==t and x['op']==2 and x['arg']==0 and x['pc']==pc and x['ptr']==ptr and x['child']==c.uid for x in self.trace[k:])):
                        n.ptr=target;n.pc=q
                        self.content_bootstrap_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,ptr=ptr,old=old,new=reg,source=src,next_pc=q,next_ptr=target))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/content-relation-bootstrap-v1',content_bootstrap='changed actual READ-fed content child WRITE on unvalidated pending pair selects inherited next_empty and encoded existing READ continuation; native WRITE and validation unchanged');return d
