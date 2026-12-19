"""Reuse a formed and protected source/consumer pair after changed content WRITE."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_content_relation_bootstrap import ContentRelationBootstrapPool, continuation


def reentry(mem, pc, ptr, reg, source, child, lease):
    result=continuation(mem,pc,ptr,reg,source,child)
    if result is None:
        return None
    q,target=result
    words=set(range(48+4*pc,52+4*pc))|set(range(48+4*q,52+4*q))
    return result if source['pc']==q and words<=lease else None


class ActiveContentReentryPool(ContentRelationBootstrapPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.active_reentry_events=[]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);w=None
                if (n and n.live and not n.halt and not n.fault and self.pair_only and self.protection
                        and self.relative_flow and self.normalize_operands and 0<=n.pc<11 and 0<=n.ptr<48):
                    key=self.active_key(n);src=self.reg_source.get(uid)
                    if key is not None and key not in self.coverage_active:
                        c=self.nodes[key[1]]
                        result=reentry(n.mem,n.pc,n.ptr,n.reg,src,c.mem,self.leases.get(key,set()))
                        if result is not None:
                            w=(key,c,n.pc,n.ptr,n.reg,src,c.mem[n.ptr],result,len(self.trace))
                yield uid
                if w is not None:
                    key,c,pc,ptr,reg,src,old,(q,target),k=w
                    if (self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and self.active_key(n)==key
                            and not n.fault and n.pc==pc+1 and n.ptr==ptr and c.mem[ptr]==reg and c.mem[target] is None
                            and key not in self.coverage_active and decode_instruction(n.mem,q)[0]==1
                            and any(x['uid']==uid and x['tick']==t and x['op']==2 and x['arg']==0 and x['pc']==pc and x['ptr']==ptr and x['child']==c.uid for x in self.trace[k:])):
                        n.ptr=target;n.pc=q
                        self.active_reentry_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,ptr=ptr,old=old,new=reg,source=src,next_pc=q,next_ptr=target))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/active-content-reentry-v1',active_reentry='reuse inherited content continuation on changed native content WRITE, only actual source and encoded continuation equal protected pair, mature coverage excluded');return d
