"""Finite topology-based resource exchange; never claims lossless retirement."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_allocation_arc_continuity import AllocationArcContinuityPool
from .u1_resource_succession import demand_triplet

class TopologicalExchangePool(AllocationArcContinuityPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.exchange_events=[]
        self.contribution_events=[]
        self.exchange_config={'ablate':False}

    def _step(self,t):
        offset=len(self.refusal_events)
        super()._step(t)
        for refusal in self.refusal_events[offset:]:
            c=self.nodes.get(refusal['uid'])
            if not (c and c.live and not c.fault and not c.halt and c.child==-1 and len(self.nodes)==self.capacity):continue
            p=self.nodes.get(c.parent)
            if not (p and p.live and p.child==c.uid):continue
            if not any(x[0]=='BIRTH' and tuple(x[2:4])==(p.uid,c.uid) and x[1]==c.born for x in self.events):continue
            trace=[x for x in self.trace if x['uid']==c.uid][-3:]
            soft={(x['tick'],x['uid'],x['pc']) for x in self.soft_events[-32:]}
            src=self.reg_source.get(c.uid)
            address=demand_triplet(trace,soft,refusal,src)
            if address is None:continue
            eligible=[]
            for n in self.nodes.values():
                if n.uid in (p.uid,c.uid) or not n.live or n.child<0 or n.child in self.nodes or n.parent in self.nodes:continue
                if any(m.uid!=n.uid and (m.parent==n.uid or m.child==n.uid) for m in self.nodes.values()):continue
                if self.active_key(n) is not None or n.uid in self.waiting_organizations:continue
                if not any(x[0]=='RECLAIM' and x[2]==n.child for x in self.events):continue
                last=next((x for x in reversed(self.trace) if x['uid']==n.uid),None)
                if not last or last['child']!=n.child or not (last['op']==4 or (last['op'],last['arg'])==(2,0)) or (last['tick'],n.uid,last['pc']) not in soft:continue
                eligible.append((n,last))
            if len(eligible)!=1:continue
            n,last=eligible[0]; old_ids=sorted(self.nodes)
            self.exchange_events.append(dict(tick=t,parent=p.uid,child=c.uid,retired=n.uid,retired_child=n.child,retired_last=last.copy(),demand=trace,source=src.copy(),refusal=refusal.copy(),address=address,old_ids=old_ids,new_ids=[i for i in old_ids if i!=n.uid]))
            del self.nodes[n.uid]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid);c=self.nodes.get(n.child) if n else None
                observe=(n and c and n.live and c.live and c.parent==uid and not n.fault and not n.halt and 0<=n.pc<11 and 0<=n.ptr<48 and n.reg in (0,1,2) and any((x['parent'],x['child'])==(uid,c.uid) for x in self.exchange_events))
                if not observe or (lambda oa:(oa[0],oa[1]%2))(decode_instruction(n.mem,n.pc))!=(2,0):
                    yield uid;continue
                pc,addr,value=n.pc,n.ptr,n.reg;before=c.mem[addr];offset=len(self.trace);prov=len(self.provenance);checks=len(self.copy_checks)
                yield uid
                hits=[x for x in self.trace[offset:] if x['uid']==uid and x['tick']==t]
                assert hits==[dict(tick=t,uid=uid,pc=pc,op=2,arg=0,ptr=addr,reg=value,child=c.uid)] and c.mem[addr]==value
                assert len(self.provenance)==prov and len(self.copy_checks)==checks
                if self.exchange_config['ablate']:c.mem[addr]=before
                self.contribution_events.append(dict(tick=t,parent=uid,child=c.uid,address=addr,before=before,native_after=value,actual_after=c.mem[addr],ablate=self.exchange_config['ablate'],trace=hits[0]))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/topological-resource-exchange-v1',topological_exchange='unique disconnected completed-child-reclaimed producer with actual soft request; real demand releases slot, preserves linked parent; explicit matched live-child write ablation option');return d
