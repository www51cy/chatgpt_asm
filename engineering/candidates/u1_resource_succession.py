"""Independent lifecycle candidate: actual descendant demand may release a faulted completed parent."""
from .u1_allocation_arc_continuity import AllocationArcContinuityPool


def demand_triplet(trace, soft, refusal, source):
    """Three consecutive own slots; LOAD uses its actual address, not trace.ptr."""
    if len(trace) != 3 or source is None:
        return None
    a,w,d=trace
    if not (a['uid']==w['uid']==d['uid']==refusal['uid'] and
            a['tick']<w['tick']<d['tick']==refusal['tick'] and
            a['op'] in (1,6) and w['op']==2 and w['arg']==0 and w['child']==-1 and
            d['op']==0 and d['pc']==refusal['pc'] and d['child']==-1 and
            (w['tick'],w['uid'],w['pc']) in soft):
        return None
    address=a['ptr'] if a['op']==1 or a['arg']==8 else a['arg']
    if not (source['tick']==a['tick'] and source['op']==a['op'] and source['pc']==a['pc'] and
            source['value']==w['reg']==d['reg'] and address==w['ptr']==d['ptr']):
        return None
    return address


class ResourceSuccessionPool(AllocationArcContinuityPool):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.succession_events=[]

    def _step(self,t):
        offset=len(self.refusal_events)
        super()._step(t)
        for refusal in self.refusal_events[offset:]:
            c=self.nodes.get(refusal['uid'])
            if not (c and c.live and not c.fault and not c.halt and c.child==-1 and len(self.nodes)==self.capacity):
                continue
            p=self.nodes.get(c.parent)
            if not (p and p.live and p.fault and p.child==c.uid and self.active_key(p) is None):
                continue
            if any(n.uid!=c.uid and n.uid!=p.uid and (n.parent==p.uid or n.child==p.uid) for n in self.nodes.values()):
                continue
            birth=next((x for x in reversed(self.events) if x[0]=='BIRTH' and tuple(x[2:4])==(p.uid,c.uid)),None)
            if birth is None or birth[1]!=c.born:continue
            trace=[x for x in self.trace if x['uid']==c.uid][-3:]
            soft={(x['tick'],x['uid'],x['pc']) for x in self.soft_events[-32:]}
            src=self.reg_source.get(c.uid)
            address=demand_triplet(trace,soft,refusal,src)
            if address is None:continue
            before=len(self.nodes)
            self.succession_events.append(dict(tick=t,parent=p.uid,child=c.uid,birth_tick=birth[1],address=address,trace=trace,source=src.copy(),refusal=refusal.copy(),parent_fault=p.fault,parent_pc=p.pc,occupancy_before=before,occupancy_after=before-1))
            del self.nodes[p.uid]

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/resource-succession-v1',resource_succession='actual same-address READ/LOAD, childless soft WRITE, native full ALLOC denial; after ordinary tick release faulted reciprocal completed parent with no other current node references; no forced allocation');return d
