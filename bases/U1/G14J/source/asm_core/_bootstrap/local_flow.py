"""Shadow generic local control flow, no privileged copying-loop PCs.

NEXT updates a pointer and falls through, with circular bounds. Relative branches
and jumps are optional. Operand normalization maps WRITE to child/self and NEXT
to its three existing primitive modes, without installing any opcode.
"""
from .isa import decode_code
from .exploration_entry import ExplorationEntryPool


class LocalFlowPool(ExplorationEntryPool):
    def __init__(self,*a,local_next=False,relative_flow=False,normalize_operands=False,boundary_flag=False,**kw):
        super().__init__(*a,**kw)
        self.local_next=local_next;self.relative_flow=relative_flow;self.normalize_operands=normalize_operands
        self.boundary_flag=boundary_flag;self.flow_events=[]
    def _fetch_code(self,n,pc):
        code=tuple(super()._fetch_code(n,pc))
        if not self.normalize_operands:return code
        op,arg=decode_code(code)
        if op==2:arg%=2
        elif op==3:arg=(0,2,3)[arg%3]
        else:return code
        return (code[0],code[1],arg//3,arg%3)
    def _instr_loop(self,t,order):
        for uid in order:
            n=self.nodes.get(uid)
            if not n or not n.live or n.fault or n.halt or not 0<=n.pc<11:
                super()._instr_loop(t,[uid]);continue
            op,arg=decode_code(self._fetch_code(n,n.pc))
            if not ((self.local_next and op==3) or (self.relative_flow and op in [7,8])):
                super()._instr_loop(t,[uid]);continue
            pc,ptr=n.pc,n.ptr;self.active_steps[uid]+=1
            if op==3:
                if arg==0:
                    n.ptr=(n.ptr+1)%92
                    if self.boundary_flag:
                        n.reg=int(n.ptr==0)
                        self.reg_source[uid]=dict(tick=t,op=3,ptr=ptr,value=n.reg)
                elif arg==2:n.ptr=sum(n.mem[i]*3**i for i in range(5))%92
                elif arg==3:n.ptr=0
                else:n.fault=True;self.faults+=1
                if not n.fault:n.pc=(pc+1)%11
            elif op==8:n.pc=(pc+1+arg)%11
            else:
                hit=n.reg==0;self.branches.append((t,uid,hit,arg))
                n.pc=(pc+1+arg)%11 if hit else (pc+1)%11
            self.flow_events.append(dict(tick=t,uid=uid,op=op,arg=arg,pc=pc,ptr=ptr,
                                         next_pc=n.pc,next_ptr=n.ptr,fault=n.fault))
