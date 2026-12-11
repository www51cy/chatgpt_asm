"""Independent source-contingent WRITE continuation; preserve native WRITE."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_joint_relation_branch import JointRelationBranchPool


def read_continuation(mem, pc, source, ptr, reg):
    """Use a nonzero raw child-WRITE operand as a relative READ continuation.

    Return None unless the current source is not a matching READ and the
    destination is an existing READ. No fetch, mutation, or source synthesis.
    """
    op, raw = decode_instruction(mem, pc)
    if op != 2 or raw == 0 or raw % 2:
        return None
    if source and source['op'] == 1 and source['ptr'] == ptr and source['value'] == reg:
        return None
    target = (pc + 1 + raw) % 11
    return target if decode_instruction(mem, target)[0] == 1 else None


class SourceContinuationPool(JointRelationBranchPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.source_continuation_events = []

    def _instr_loop(self, t, order):
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                w = None
                if (n and n.live and not n.halt and not n.fault and
                    self.relative_flow and self.normalize_operands and
                    self.protection and 0 <= n.pc < 11 and 0 <= n.ptr < 92 and n.reg in (0,1,2)):
                    c = self.nodes.get(n.child)
                    if c and not c.live and c.parent == uid and self.active_key(n) is None:
                        src = self.reg_source.get(uid)
                        target = read_continuation(n.mem,n.pc,src,n.ptr,n.reg)
                        if target is not None:
                            w = (c,n.pc,n.ptr,n.reg,src,target,decode_instruction(n.mem,n.pc)[1],len(self.trace))
                yield uid
                if w is not None:
                    c,pc,ptr,reg,src,target,raw,k = w
                    if (self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and
                        n.child == c.uid and not c.live and not n.fault and
                        n.pc == pc+1 and c.mem[ptr] == reg and self.active_key(n) is None and
                        decode_instruction(n.mem,target)[0] == 1 and
                        any(x['uid']==uid and x['tick']==t and x['pc']==pc and x['op']==2 and
                            x['arg']==0 and x['ptr']==ptr and x['child']==c.uid for x in self.trace[k:])):
                        n.pc = target
                        self.source_continuation_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,ptr=ptr,
                            reg=reg,source=src,raw=raw,native_pc=pc+1,next_pc=target))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record()
        d.update(parent_profile=d['profile'],profile='U1/G14-J/source-continuation-v1',
                 source_continuation='unvalidated pending child actual WRITE, nonmatching source, nonzero raw even operand selects existing relative READ continuation; native write unchanged')
        return d
