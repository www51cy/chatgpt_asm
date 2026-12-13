"""Ordinary written operands constrain the next admissible trit of a native writer.
No extra ISA, register supply, content write, slot, or privileged lineage.
The old contract role opcodes remain fixed; only the writer's operand encoding
is a relation over its actual pending child cells instead of a frozen literal.
"""
from asm_core._bootstrap.constants import K, N
from asm_core._bootstrap.isa import PROGRAM_BASE, decode_instruction
from .u1_product_feedback_consumer import ProductFeedbackConsumerPool
from .u1_effective_source_inheritance import effective_source_address

TRITS = (0, 1, 2)


def writer_operands(contract):
    a = PROGRAM_BASE + 4 * contract['roles']['write'][1] + 2
    return a, a + 1


def completions(a, b):
    """All raw trit encodings with existing normalized child-WRITE semantics."""
    return [(x,y) for x in TRITS for y in TRITS
            if (3*x+y)%2==0 and a in (None,x) and b in (None,y)]


def allowed(memory, contract):
    a,b=writer_operands(contract)
    opts=completions(memory[a],memory[b])
    assert opts, ('invalid writer operand state',a,b,memory[a],memory[b])
    return {i: sorted({p[0] for p in opts}) if i==a else
               sorted({p[1] for p in opts}) if i==b else [v]
            for i,v in contract['cells']}


def destination(memory,cursor,stride,value,contract):
    choices=allowed(memory,contract)
    for i,values in choices.items():
        if memory[i] is None and value in values:
            return i
    # Fallback must not re-admit a dynamically forbidden reserved operand.
    reserved=set(choices); same=None; fallback=None
    for offset in range(N):
        i=(cursor+offset*stride)%N
        if i in reserved:continue
        if memory[i] is None:return i
        if same is None and memory[i]==value:same=i
        if fallback is None:fallback=i
    return same if same is not None else fallback


class ContentConditionLanguagePool(ProductFeedbackConsumerPool):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw)
        self.condition_pending={}
        self.condition_events=[]

    def _scope(self,node,source):
        key=(node.uid,node.child) if node else None
        cursor=self.delivery_cursor.get(key,node.ptr) if node else None
        pair=super()._scope(node,source)
        if pair is None or pair not in self.production_contracts:
            return pair
        c=self.production_contracts[pair]; child=self.nodes[pair[1]]
        old=self.delivery_cursor[pair]
        # Preserve the old fallback cursor and derive choice from actual material.
        target=destination(child.mem,cursor,self.delivery_stride[node.uid],node.reg,c)
        assert target is not None
        self.delivery_cursor[pair]=target
        if target in writer_operands(c) and child.mem[target] is None:
            assert pair not in self.condition_pending
            self.condition_pending[pair]=dict(tick=self._next_tick, address=target,
                value=node.reg, before=[child.mem[i] for i in writer_operands(c)],
                allowed=allowed(child.mem,c)[target],old_target=old,
                source=dict(source),writer_pc=c['roles']['write'][1])
        return pair

    def _after_slot(self,tick,uid,trace_offset,check_offset,source):
        # Scope executes before an actual native WRITE. Commit only after its trace.
        keys=[key for key in self.condition_pending if key[0]==uid]
        for pair in keys:
            p=self.condition_pending.pop(pair); c=self.production_contracts[pair]
            child=self.nodes[pair[1]]; address=p['address']; value=p['value']
            hits=[r for r in self.trace[trace_offset:] if (r['tick'],r['uid'],r['child'],r['op'],r['arg'],r['ptr'],r['reg'])==(tick,uid,child.uid,2,0,address,value)]
            assert len(hits)==1 and child.mem[address]==value
            a,b=writer_operands(c); before=p['before']; after=[child.mem[a],child.mem[b]]
            assert completions(*after)
            # Replace only the cell just actually written; initial event remains immutable.
            c['cells']=[[i,value if i==address else v] for i,v in c['cells']]
            self.condition_events.append(dict(kind='condition_write',pair=pair,**p,
                after=after,choices_before=completions(*before),choices_after=completions(*after),
                next_allowed=allowed(child.mem,c)))
        super()._after_slot(tick,uid,trace_offset,check_offset,source)

    def _dispatch_obligations(self,tick,pair,contract):
        node,child=(self.nodes.get(uid) for uid in pair)
        if (node is None or child is None or not node.live or node.fault or node.halt
                or child.live or node.child!=child.uid or child.parent!=node.uid
                or not 0<=node.ptr<N):
            return
        opts=allowed(child.mem,contract)
        missing=[i for i,v in enumerate(child.mem) if v is None]
        if not missing or any(i not in opts for i in missing):return
        writer_pc=contract['roles']['write'][1]
        op,arg=decode_instruction(node.mem,writer_pc)
        if (op,arg%2)!=(2,0):return
        demand={v for i in missing for v in opts[i]}
        source=self.reg_source.get(node.uid)
        if (source and source['value']==node.reg and node.reg in demand
                and effective_source_address(dict(writer=node.uid,source=source),self.trace) is not None):
            self._redirect(tick,pair,node,writer_pc,'write',missing);return
        for pc in range(K):
            op,arg=decode_instruction(node.mem,pc)
            if op in (1,6):
                address=arg if op==6 and arg<8 else node.ptr
                if node.mem[address] in demand:
                    self._redirect(tick,pair,node,pc,'read',missing);return

    def profile_record(self):
        p=super().profile_record();p['content_condition_language']='existing writer operand constraint: actual partial child word restricts legal next native supply; no additional trit or slot';return p
