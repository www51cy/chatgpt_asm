"""§83: compare register with material of the current validated pending child."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_resource_composition import ResourceCompositionPool

PROFILE = 'U1/G14-J/relation-branch-v1'

class RelationBranchPool(ResourceCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.relation_branch_events = []

    def _instr_loop(self, t, order):
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                c = self.nodes.get(n.child) if n else None
                if (n and n.live and not n.halt and not n.fault and
                    self.relative_flow and self.protection and 0 <= n.pc < 11 and
                    0 <= n.ptr < 92 and n.reg in (0,1,2) and c and c.parent == uid and
                    c.mem[n.ptr] in (0,1,2) and self.active_key(n) is not None and
                    decode_instruction(n.mem,n.pc)[0] == 7):
                    reg, value, pc, ptr = n.reg, c.mem[n.ptr], n.pc, n.ptr
                    arg = decode_instruction(n.mem,n.pc)[1]
                    # LocalFlow consumes reg only as zero predicate on BRANCH.
                    # Restore register and leave reg_source unchanged.
                    n.reg = (reg-value)%3
                    try:
                        yield uid
                    finally:
                        n.reg = reg
                    self.relation_branch_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,ptr=ptr,arg=arg,reg=reg,value=value,native_hit=reg==0,relation_hit=reg==value,next_pc=n.pc))
                else:
                    yield uid
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record()
        d.update(parent_profile=d['profile'],profile=PROFILE,relation_branch='active validated pending child filled cell: branch tests reg==child[ptr]; register restored; native branch otherwise')
        return d
