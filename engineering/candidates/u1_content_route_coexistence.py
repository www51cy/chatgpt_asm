"""Extend actual resident joint-token response to a distinct inactive receiving section.
No extra token, ISA slot, target UID or input schedule. Original response retains priority.
Local preservation is not whole-machine compatibility.
"""
from asm_core.state import unpack, flat, candidate_step
from .u1_rule_superposition import response, route
from .u1_coexisting_branch_condition import CoexistingBranchPool


def additional_route(z, ch, i, v):
    out, old, new, terms = response(z, ch, i, v)
    active = tuple(k for k in range(3) if k != i and
                   (r := route(k, z.base.T[k], z.rule[k])) is not None and terms[r] != 0)
    if old is not None or new is None or terms[new] == 0 or not active:
        return None
    base = flat(candidate_step(z, ch))
    changed = tuple(k for k, (a,b) in enumerate(zip(base,out)) if a != b)
    assert changed == (14*i+6,42+i) and out[45:] == base[45:]
    return out, new, terms, active, base


class ContentRouteCoexistencePool(CoexistingBranchPool):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.content_route_events=[]

    def _update_states(self,t):
        ready=[]
        for pair,(when,i,v) in sorted(self.joint_token.items()):
            u,c=map(self.nodes.get,pair)
            if when+1==t and u and c and u.live and c.live and u.child==c.uid and c.parent==u.uid:
                z=unpack(c.mem[:48]);hit=additional_route(z,self.input_tape[t],i,v)
                if hit is not None:
                    ready.append((pair,(when,i,v),hit))
        offset=len(self.joint_events)
        super()._update_states(t)
        for pair,token,hit in ready:
            out,new,terms,active,base=hit;c=self.nodes[pair[1]];i=token[1]
            match=[x for x in self.joint_events[offset:] if tuple(x['pair'])==pair and tuple(x['token'])==token]
            assert len(match)==1 and match[0]['kind']=='expire' and match[0]['reason']=='not_two_nonzero_routes'
            assert tuple(c.mem[:48])==base
            c.mem[:48]=out
            self.content_route_events.append(dict(tick=t,pair=pair,token=token,new_route=new,terms=terms,old_active=active,addresses=(14*i+6,42+i),before=(base[14*i+6],base[42+i]),after=(out[14*i+6],out[42+i])))

    def profile_record(self):
        d=super().profile_record();d['content_route_coexistence']='existing real joint token, native target route absent, supplementary route nonzero, at least one different native receiver nonzero; original joint response priority; two existing content coordinates only';return d
