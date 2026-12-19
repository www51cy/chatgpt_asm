"""Finite inherited candidate: reuse an idempotent native child WRITE to fill
an empty trit of a compatible, continuously witnessed native generator word.
No new source, instruction, execution slot, protection, UID or clock target.
Unscoped slots only; existing scoped and role routing remains prior.
"""
from asm_core._bootstrap.isa import decode_code
from .u1_generated_supplier_coexistence import GeneratedSupplierCoexistencePool
from .u1_effective_source_inheritance import effective_source_address

def norm(w):
    op,arg=decode_code(w)
    return op,arg%2 if op==2 else arg

def blank_destination(memory,base,word,value):
    if len(word)!=4 or any(x not in (0,1,2) for x in word) or norm(word)!=(2,1):return None
    if any(x is not None and x!=y for x,y in zip(memory[base:base+4],word)):return None
    return next((base+i for i,v in enumerate(word) if v==value and memory[base+i] is None),None)

def generator_witness(p,n,t):
    # The current full word must have been the writer of a changed program trit.
    # Reject same-tick ambiguity and all intervening changed program material.
    for z in reversed(p.selfwrites_all):
        if z['writer']!=n.uid or not z['changed'] or z['band']!='program' or z['tick']>=t:continue
        base=48+4*z['pc']; word=list(n.mem[base:base+4])
        if norm(word)!=(2,1):continue
        if any(x['uid']==n.uid and x['changed'] and base<=x['address']<base+4 and x['tick']>=z['tick'] for x in p.generic_writes):continue
        if any(x['recipient']==n.uid and x['changed'] and base<=x['ptr']<base+4 and x['tick']>=z['tick'] for x in p.provenance):continue
        if not any(x['tick']==z['tick'] and x['uid']==n.uid and x['pc']==z['pc'] and x['op']==2 and x['arg']==1 and x['ptr']==z['ptr'] and x['reg']==z['new'] for x in p.trace):continue
        yield z,base,word

class GeneratorBlankDeliveryPool(GeneratedSupplierCoexistencePool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.generator_blank_events=[]
    def select_blank(self,t,n):
        if not n or not n.live or n.halt or n.fault or not self.normalize_operands or not 0<=n.pc<11 or not 0<=n.ptr<92 or n.reg not in (0,1,2):return None
        # Never compete with inherited scoped delivery or reserved roles.
        pair=(n.uid,n.child)
        if n.uid in self.delivery_stride or pair in self.writer_handoffs or pair in self.production_contracts:return None
        c=self.nodes.get(n.child);s=self.reg_source.get(n.uid)
        if not c or c.live or c.parent!=n.uid or None not in c.mem or c.mem[n.ptr]!=n.reg:return None
        if norm(n.mem[48+4*n.pc:52+4*n.pc])!=(2,0):return None
        if not s or s['op'] not in (1,6) or 'feedback_product' in s or s['value']!=n.reg or effective_source_address(dict(writer=n.uid,source=s),self.trace) is None:return None
        # Latest eligible actual writer origin, deterministic material order.
        for z,base,word in generator_witness(self,n,t):
            target=blank_destination(c.mem,base,word,n.reg)
            if target is not None:return c,z,base,word,target,dict(s)
        return None
    def observe(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);hit=self.select_blank(t,n)
                if hit is None:
                    yield uid;continue
                c,z,base,word,target,source=hit
                ptr=n.ptr;value=n.reg;pc=n.pc;filled=sum(x is not None for x in c.mem);before=list(c.mem);k=len(self.trace);p=len(self.provenance)
                n.ptr=target
                try:yield uid
                finally:n.ptr=ptr
                trace=[x for x in self.trace[k:] if (x['uid'],x['tick'],x['op'],x['arg'],x['pc'],x['ptr'],x['reg'],x['child'])==(uid,t,2,0,pc,target,value,c.uid)]
                prov=[x for x in self.provenance[p:] if x['writer']==uid and x['recipient']==c.uid and x['ptr']==target and x['old'] is None and x['new']==value and x['changed']]
                expected=before.copy();expected[target]=value
                if len(trace)!=1 or len(prov)!=1 or c.mem!=expected:raise AssertionError('redirect was not exactly one real blank native WRITE')
                self.generator_blank_events.append(dict(tick=t,parent=uid,child=c.uid,pc=pc,prior_destination=ptr,destination=target,value=value,source=source,origin=z.copy(),base=base,word=word,filled_before=filled,filled_after=filled+1,provenance_index=p))
        yield from super().observe(t,slots())
    def profile_record(self):
        p=super().profile_record();p['generator_blank_delivery']='unscoped idempotent native child WRITE -> blank compatible current actual program-selfwriter word; source, slot, original pointer and existing filled material retained';return p
