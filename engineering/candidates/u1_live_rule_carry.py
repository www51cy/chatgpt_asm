"""Extend verified rule carry to a reciprocal live child; no new state slots."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_allocation_refusal import AllocationRefusalPool

class LiveRuleCarryPool(AllocationRefusalPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.live_rule_carries=[]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid); w=None; k=len(self.copy_checks)
                if n and n.live and not n.halt and not n.fault and self.protection and 0<=n.pc<11 and 48<=n.ptr<92:
                    c=self.nodes.get(n.child); s=self.reg_source.get(uid); p=n.ptr
                    op,arg=decode_instruction(n.mem,n.pc); r=45+(p-48)%3
                    if c and c.live and c.parent==uid and c.uid!=uid and op==2 and arg%2==0 and s and s['op']==1 and s['ptr']==p and s['value']==n.reg and n.reg in (0,1,2) and n.mem[r] in (0,1,2) and c.mem[r] in (0,1,2) and n.mem[r]!=c.mem[r]:
                        w=(c,p,r,n.mem[r],c.mem[r],s['tick'])
                yield uid
                if w:
                    c,p,r,v,old,read=w
                    if self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and n.child==c.uid and c.live and c.parent==uid and c.mem[r]==old and any(x['actual_read'] and x['writer']==uid and x['recipient']==c.uid and x['ptr']==p and x['source']['tick']==read for x in self.copy_checks[k:]):
                        c.mem[r]=v
                        self.live_rule_carries.append(dict(tick=t,writer=uid,recipient=c.uid,ptr=p,rule=r,old=old,new=v,read_tick=read))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/live-rule-carry-v1',live_rule_carry='existing selected rule carried on actual verified program WRITE to reciprocal live child');return d
