"""Reciprocal use of an actually displaced rule through existing joint response."""
from asm_core.state import unpack, flat, candidate_step
from .u1_rule_superposition import response
from .u1_allocation_arc_continuity import AllocationArcContinuityPool

class ReciprocalRulePool(AllocationArcContinuityPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.return_tokens={}
        self.return_events=[]

    def _instr_loop(self,t,order):
        start=len(self.rule_carries)
        super()._instr_loop(t,order)
        for when,key,receipt,cell,displaced,donor in self.rule_carries[start:]:
            u,c=map(self.nodes.get,key)
            if (when==t and u and c and u.live and not c.live and u.child==c.uid
                    and c.parent==u.uid and displaced!=donor and c.mem[cell]==donor
                    and u.mem[cell]==donor):
                assert key not in self.return_tokens
                token=(t,cell-45,displaced,donor,receipt)
                self.return_tokens[key]=token
                self.return_events.append(dict(tick=t,kind='capture',pair=key,token=token))

    def _update_states(self,t):
        tokens=self.return_tokens; self.return_tokens={}; ready=[]
        for key,token in sorted(tokens.items()):
            u,c=map(self.nodes.get,key);when,i,extra,donor,_=token
            if (when+1==t and u and c and u.live and not c.live and u.child==c.uid
                    and c.parent==u.uid and u.mem[45+i]==c.mem[45+i]==donor):
                ready.append((key,token,unpack(u.mem[:48])))
            else:self.return_events.append(dict(tick=t,kind='expire',pair=key,token=token,reason='inactive'))
        super()._update_states(t)
        for key,token,z in ready:
            u=self.nodes[key[0]];_,i,extra,_,_=token;ch=self.input_tape[t]
            base=flat(candidate_step(z,ch));out,o,n,terms=response(z,ch,i,extra)
            if tuple(u.mem[:48])==base and o is not None and n is not None and o!=n and terms[o]!=0 and terms[n]!=0:
                before=list(u.mem[:48]);u.mem[:48]=out
                self.return_events.append(dict(tick=t,kind='compose',pair=key,token=token,old_route=o,new_route=n,terms=terms,before=before,after=list(out)))
            else:self.return_events.append(dict(tick=t,kind='expire',pair=key,token=token,reason='not_distinct_nonzero_native_routes'))

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/reciprocal-rule-composition-v1',reciprocal_rule='actual verified pending-child rule carry returns displaced rule as one-tick supplementary parent donor; distinct nonzero native routes only; native rule-update unchanged');return d
