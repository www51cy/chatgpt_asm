"""Retain actually displaced pending-child rules; consume only after native birth."""
from asm_core.state import unpack, flat, candidate_step
from .u1_rule_superposition import response
from .u1_allocation_arc_continuity import AllocationArcContinuityPool

class BirthBoundaryPool(AllocationArcContinuityPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.pending_history={}
        self.delivered_history={}
        self.boundary_events=[]

    def _instr_loop(self,t,order):
        start=len(self.rule_carries); event_start=len(self.events)
        super()._instr_loop(t,order)
        for when,key,receipt,cell,old,new in self.rule_carries[start:]:
            p,c=map(self.nodes.get,key)
            if when==t and p and c and p.live and not c.live and p.child==c.uid and c.parent==p.uid and c.mem[cell]==new and old!=new:
                token=(t,cell-45,old,new,receipt)
                self.pending_history.setdefault(key,{})[cell-45]=token
                self.boundary_events.append(dict(tick=t,kind='capture',pair=key,token=token))
        for ev in self.events[event_start:]:
            if ev[0]!='BIRTH': continue
            _,when,p,c,*_=ev; key=(p,c)
            tokens=self.pending_history.pop(key,{})
            child=self.nodes.get(c)
            if tokens and child and child.live and child.parent==p:
                valid=[token for i,token in sorted(tokens.items()) if child.mem[45+i]==token[3]]
                if valid:
                    self.delivered_history[key]=(when,valid)
                    self.boundary_events.append(dict(tick=t,kind='deliver',pair=key,tokens=valid))
        for key in list(self.pending_history):
            p,c=map(self.nodes.get,key)
            if not (p and c and p.live and not c.live and p.child==c.uid and c.parent==p.uid):
                self.pending_history.pop(key)
                self.boundary_events.append(dict(tick=t,kind='release',pair=key))

    def _update_states(self,t):
        delivered=self.delivered_history; self.delivered_history={}; ready=[]
        for key,(when,tokens) in sorted(delivered.items()):
            c=self.nodes.get(key[1])
            if c and c.live and c.parent==key[0] and c.born==when and t==when+1:
                ready.append((key,tokens,unpack(c.mem[:48])))
            else:self.boundary_events.append(dict(tick=t,kind='expire_delivery',pair=key))
        super()._update_states(t)
        for key,tokens,z in ready:
            c=self.nodes[key[1]]; ch=self.input_tape[t]; base=flat(candidate_step(z,ch))
            assert tuple(c.mem[:48])==base
            out=list(base); terms_log=[]
            for token in tokens:
                _,i,extra,donor,_=token
                proposal,o,n,terms=response(z,ch,i,extra)
                accepted=z.rule[i]==donor and o is not None and n is not None and o!=n and terms[o]!=0 and terms[n]!=0
                if accepted:
                    for j in (14*i+6,42+i): out[j]=proposal[j]
                terms_log.append(dict(token=token,old_route=o,new_route=n,terms=terms,accepted=accepted))
            c.mem[:48]=out
            self.boundary_events.append(dict(tick=t,kind='consume',pair=key,terms=terms_log,before=list(base),after=out.copy()))

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/birth-boundary-composition-v1',birth_boundary='latest verified displaced rule per section; actual native birth delivers matching rule values; first live update consumes distinct nonzero donor routes');return d
