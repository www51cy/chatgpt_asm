"""Extend an existing relation predicate only where its original material is absent.
The last real cross-address READ-fed delivery can supply the missing predicate.
No old contract, source value, slot, native ISA, or existing relation branch is replaced.
"""
from asm_core._bootstrap.isa import decode_instruction
from .u1_relation_branch import RelationBranchPool
from .u1_product_feedback_consumer import ProductFeedbackConsumerPool


def alternate_material(pool,n,c):
    pair=(n.uid,c.uid)
    if c.mem[n.ptr] is not None or pool.active_key(n)!=pair:
        return None
    last=next((x for x in reversed(pool.delivery_events) if x['kind']=='advance' and tuple(x['pair'])==pair),None)
    if last is None:return None
    source=last['source']; addr=last['address']
    if source['op']!=1 or 'feedback_product' in source or source['ptr']!=n.ptr or addr==n.ptr or c.mem[addr]!=source['value'] or c.mem[addr] not in (0,1,2):return None
    w=next((x for x in reversed(pool.trace) if x['op']==2 and x['arg']==0 and x['child']==c.uid and x['ptr']==addr),None)
    if w is None or (w['tick'],w['uid'],w['reg'])!=(last['tick'],n.uid,source['value']):return None
    return last

class AlternateBranchLayer(RelationBranchPool):
    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);c=self.nodes.get(n.child) if n else None
                if not(n and n.live and not n.halt and not n.fault and self.relative_flow and self.protection and 0<=n.pc<11 and 0<=n.ptr<92 and n.reg in (0,1,2) and c and c.parent==uid and not c.live and decode_instruction(n.mem,n.pc)[0]==7):
                    yield uid;continue
                last=alternate_material(self,n,c)
                if last is None:
                    yield uid;continue
                reg=n.reg;pc=n.pc;ptr=n.ptr;value=c.mem[last['address']];arg=decode_instruction(n.mem,pc)[1]; offset=len(self.flow_events)
                n.reg=(reg-value)%3
                try:yield uid
                finally:n.reg=reg
                hits=[x for x in self.flow_events[offset:] if (x['tick'],x['uid'],x['pc'],x['op'])==(t,uid,pc,7)]
                assert len(hits)==1 and hits[0]['next_pc']==(pc+1+(arg if reg==value else 0))%11
                self.alternate_branch_events.append(dict(tick=t,pair=[uid,c.uid],pc=pc,ptr=ptr,arg=arg,reg=reg,value=value,material_address=last['address'],delivery_tick=last['tick'],source=last['source'],native_hit=reg==0,relation_hit=reg==value,next_pc=n.pc))
        super()._instr_loop(t,slots())

class CoexistingBranchPool(ProductFeedbackConsumerPool,AlternateBranchLayer):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.alternate_branch_events=[]
