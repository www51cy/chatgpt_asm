"""Coverage at actual READ boundary, never between READ-fed WRITEs."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_verified_rule_carry import VerifiedRuleCarryPool
from .u1_verified_coverage_cursor import next_empty

PROFILE='U1/G14-J/read-boundary-coverage-v1'

class ReadBoundaryCoveragePool(VerifiedRuleCarryPool):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.coverage_ready={}
        self.coverage_events=[]

    def _prune_coverage(self,t):
        for key in sorted(self.coverage_ready):
            n=self.nodes.get(key[0])
            if n is None or not n.live or self.active_key(n)!=key:
                del self.coverage_ready[key]
                self.coverage_events.append(dict(tick=t,kind='release',pair=key))

    def _instr_loop(self,t,order):
        self._prune_coverage(t)
        def slots():
            for uid in order:
                n=self.nodes.get(uid); w=None; move=None; key=None; op=None
                a,b,f=len(self.trace),len(self.copy_checks),len(self.flow_events)
                if n and n.live and not n.halt and not n.fault and 0<=n.pc<11 and 0<=n.ptr<92 and self.protection:
                    key=self.active_key(n)
                    if key is not None:
                        c=self.nodes[key[1]]; p=n.ptr; op,arg=decode_instruction(n.mem,n.pc); s=self.reg_source.get(uid)
                        old=self.address_token.get(key)
                        repeat=(p>=48 and old is not None and old[1]==p and c.mem[p]==n.reg and n.reg in (0,1,2))
                        if (key in self.coverage_ready or repeat) and op==2 and arg%2==0 and s and s['op']==1 and s['ptr']==p and s['value']==n.reg and n.reg in (0,1,2):
                            w=(key,p,n.pc,n.reg,repeat)
                        if op==1 and key in self.coverage_ready and self.coverage_ready[key]==p and c.mem[p]==n.mem[p] and c.mem[p] in (0,1,2):
                            target=next_empty(c.mem,p,n.mem[45+p%3])
                            if target is not None:
                                n.ptr=target;move=(key,p,target,n.pc)
                yield uid
                if move is not None:
                    k,p,q,pc=move
                    assert any(e['uid']==uid and e['op']==1 and e['pc']==pc and e['ptr']==q for e in self.trace[a:])
                    self.coverage_ready[k]=None
                    self.coverage_events.append(dict(tick=t,kind='read_advance',pair=k,address=p,target=q))
                if key in self.coverage_ready and any(e['uid']==uid and e['op']==3 for e in self.flow_events[f:]):
                    self.coverage_ready[key]=None
                    self.coverage_events.append(dict(tick=t,kind='next_priority',pair=key))
                if w is not None:
                    k,p,pc,v,repeat=w
                    if (self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and n.child==c.uid and n.pc==pc+1 and not n.fault and n.ptr==p and c.mem[p]==v and any(e['uid']==uid and e['op']==2 and e['pc']==pc and e['ptr']==p and e['child']==c.uid for e in self.trace[a:]) and (p<48 or any(e['actual_read'] and e['writer']==uid and e['recipient']==c.uid and e['ptr']==p for e in self.copy_checks[b:]))):
                        if k not in self.coverage_ready and repeat:
                            self.coverage_events.append(dict(tick=t,kind='activate',pair=k,address=p))
                        if k in self.coverage_ready or repeat:
                            self.coverage_ready[k]=p
                self._prune_coverage(t)
        super()._instr_loop(t,slots())
        self._prune_coverage(t)

    def _step(self,t):
        super()._step(t)
        self._prune_coverage(t)

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile=PROFILE,read_boundary_coverage='same repeat activation; remember last actual transfer; only redirect redundant READ if no intervening NEXT; NEXT clears readiness, no post-WRITE pointer edit');return d
