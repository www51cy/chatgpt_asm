"""Start inherited coverage only after a redundant verified program transfer."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_verified_rule_carry import VerifiedRuleCarryPool
from .u1_verified_coverage_cursor import next_empty

PROFILE='U1/G14-J/mature-coverage-v1'

class MatureCoveragePool(VerifiedRuleCarryPool):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.coverage_active=set()
        self.coverage_events=[]

    def _prune_coverage(self,t):
        for key in sorted(self.coverage_active):
            n=self.nodes.get(key[0])
            if n is None or not n.live or self.active_key(n)!=key:
                self.coverage_active.remove(key)
                self.coverage_events.append(dict(tick=t,kind='release',pair=key))

    def _instr_loop(self,t,order):
        self._prune_coverage(t)
        def slots():
            for uid in order:
                n=self.nodes.get(uid); w=None
                if n and n.live and not n.halt and not n.fault and 0<=n.pc<11 and 0<=n.ptr<92 and self.protection:
                    key=self.active_key(n)
                    if key is not None:
                        c=self.nodes[key[1]]; p=n.ptr; op,arg=decode_instruction(n.mem,n.pc); s=self.reg_source.get(uid)
                        old=self.address_token.get(key)
                        repeat=(p>=48 and old is not None and old[1]==p and c.mem[p]==n.reg and n.reg in (0,1,2))
                        if (key in self.coverage_active or repeat) and op==2 and arg%2==0 and s and s['op']==1 and s['ptr']==p and s['value']==n.reg and n.reg in (0,1,2):
                            w=(key,p,n.pc,n.reg,repeat,len(self.trace),len(self.copy_checks))
                yield uid
                if w is not None:
                    key,p,pc,v,repeat,a,b=w
                    if (self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and n.child==c.uid and n.pc==pc+1 and not n.fault and n.ptr==p and c.mem[p]==v and any(e['uid']==uid and e['op']==2 and e['pc']==pc and e['ptr']==p and e['child']==c.uid for e in self.trace[a:]) and (p<48 or any(e['actual_read'] and e['writer']==uid and e['recipient']==c.uid and e['ptr']==p for e in self.copy_checks[b:]))):
                        if key not in self.coverage_active and repeat:
                            self.coverage_active.add(key)
                            self.coverage_events.append(dict(tick=t,kind='activate',pair=key,address=p))
                        if key in self.coverage_active:
                            target=next_empty(c.mem,p,n.mem[45+p%3])
                            if target is not None:
                                n.ptr=target
                                self.coverage_events.append(dict(tick=t,kind='advance',pair=key,address=p,target=target))
                self._prune_coverage(t)
        super()._instr_loop(t,slots())
        self._prune_coverage(t)

    def _step(self,t):
        super()._step(t)
        self._prune_coverage(t)

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile=PROFILE,mature_coverage='activate on same-address same-value verified program repeat with prior unconsumed token; advance after actual READ-fed child WRITE until pair inactive');return d
