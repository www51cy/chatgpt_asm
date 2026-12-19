"""Route actual native supplies to a newly self-generated, actually consumed supplier word.
Independent candidate. No extra ISA, slot, source or UID/tick/address table.
Only after full child coverage. Old writer and production role cells take precedence.
This is a material replacement candidate, not an assertion of functional inheritance.
"""
from asm_core._bootstrap.isa import decode_code
from .u1_coexisting_branch_condition import CoexistingBranchPool
from .u1_effective_source_inheritance import effective_source_address

def norm(w):
    op,arg=decode_code(w)
    return op, arg%2 if op==2 else (0,2,3)[arg%3] if op==3 else arg

def destination(mem, base, word, protected, value):
    if None in mem or any(a in protected for a in range(base,base+4)):
        return None
    if norm(mem[base:base+4])==norm(word): return None
    return next((a for a in range(base,base+4) if mem[a]!=word[a-base] and word[a-base]==value),None)

class GeneratedSupplierCoexistencePool(CoexistingBranchPool):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.generated_supplier_events=[]
    def _scope(self,node,source):
        pair=super()._scope(node,source)
        if pair is None or node is None or source is None or source['op'] not in (1,6) or 'feedback_product' in source or source['value']!=node.reg:
            return pair
        child=self.nodes[pair[1]]
        if None in child.mem or not self.normalize_operands: return pair
        pc=source['pc']; base=48+4*pc
        word=list(node.mem[base:base+4]); op,arg=norm(word)
        if op!=source['op'] or effective_source_address(dict(writer=node.uid,source=source),self.trace) is None: return pair
        # Native origin, strictly earlier than the actual source fetch; reject any later
        # changed word cell (including gate/parent/self writes). The reconstruction of
        # the previous word uses the single actual native changed trit.
        z=next((x for x in reversed(self.selfwrites_all) if x['writer']==node.uid and x['changed'] and base<=x['ptr']<base+4),None)
        if z is None or z['tick']>=source['tick'] or word[z['ptr']-base]!=z['new']: return pair
        if any(x['uid']==node.uid and x['changed'] and base<=x['address']<base+4 and x['tick']>=z['tick'] for x in self.generic_writes): return pair
        changes=[x for x in self.provenance if x['recipient']==node.uid and x['changed'] and base<=x['ptr']<base+4 and x['tick']>=z['tick']]
        if len(changes)!=1 or changes[0]['tick']!=z['tick'] or changes[0]['ptr']!=z['ptr'] or not changes[0]['selfwrite']: return pair
        old=word.copy();old[z['ptr']-base]=z['old']
        if norm(old)==norm(word): return pair
        protected=set()
        wh=self.writer_handoffs.get(pair)
        if wh: protected.update(range(wh['base'],wh['base']+4))
        contract=self.production_contracts.get(pair)
        if contract: protected.update(a for a,v in contract['cells'])
        if not protected: return pair
        before=self.delivery_cursor.get(pair,node.ptr)
        if before in protected: return pair
        target=destination(child.mem,base,word,protected,node.reg)
        if target is None or target==before: return pair
        self.delivery_cursor[pair]=target
        self.generated_supplier_events.append(dict(tick=self._next_tick,pair=pair,origin=z.copy(),source=source.copy(),word=word,old_word=old,source_pc=pc,prior_destination=before,address=target,old=child.mem[target],value=node.reg,protected=sorted(protected)))
        return pair
    def profile_record(self):
        p=super().profile_record();p['generated_supplier_coexistence']='full-covered pending child; actual self-generated and consumed source word; redirect one existing source-backed native WRITE to same-PC nonreserved differing trit; old reservations priority; no added slot';return p
