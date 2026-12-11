"""Matched two-slot material-effect ablation; not a natural candidate law."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_allocation_arc_continuity import AllocationArcContinuityPool

TARGETS = {26047: 8, 26048: 9}

class PostbirthWriteAblationPool(AllocationArcContinuityPool):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.ablation_events=[]

    def _instr_loop(self,t,order):
        if t not in TARGETS:
            return super()._instr_loop(t,order)
        hits=len(self.ablation_events)
        def slots():
            for uid in order:
                if uid!=8:
                    yield uid
                    continue
                n=self.nodes[uid];c=self.nodes.get(n.child)
                assert n.live and not n.fault and not n.halt and n.pc==TARGETS[t]
                assert c and c.uid==9 and c.live and c.parent==uid and n.ptr==24 and n.reg==2
                op,arg=decode_instruction(n.mem,n.pc)
                assert (op,arg%2)==(2,0)
                pc=n.pc;address=n.ptr;value=n.reg;before=c.mem[address]
                offset=len(self.trace);prov=len(self.provenance);checks=len(self.copy_checks)
                yield uid
                trace=[x for x in self.trace[offset:] if x['uid']==uid and x['tick']==t]
                assert trace==[dict(tick=t,uid=uid,pc=pc,op=2,arg=0,ptr=address,reg=value,child=c.uid)]
                assert self.nodes.get(c.uid) is c and n.pc==pc+1 and c.mem[address]==value
                assert len(self.provenance)==prov and len(self.copy_checks)==checks
                c.mem[address]=before
                self.ablation_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,address=address,before=before,native_after=value,restored=before,changed=before!=value,trace=trace[0]))
        super()._instr_loop(t,slots())
        assert len(self.ablation_events)==hits+1,('missing target',t)

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/postbirth-write-ablation-v1',postbirth_ablation='execute two exact native live-child WRITE slots, restore only recipient content cell before next slot; explicit matched counterfactual');return d
