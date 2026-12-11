"""One bounded resident-material relation, formed by actual demand; no node eviction."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_allocation_arc_continuity import AllocationArcContinuityPool
from .u1_resource_succession import demand_triplet

class ResidentRelationPool(AllocationArcContinuityPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.reuse_links={}
        self.reuse_events=[]

    def isolated(self,n):
        return (n and n.live and not n.halt and n.child>=0 and n.child not in self.nodes
                and n.parent not in self.nodes and self.active_key(n) is None
                and n.uid not in self.waiting_organizations
                and not any(m.uid!=n.uid and (m.parent==n.uid or m.child==n.uid) for m in self.nodes.values()))

    def valid_link(self,u,v):
        n,p=self.nodes.get(u),self.nodes.get(v)
        return (n and n.live and not n.halt and n.child==-1 and self.isolated(p)
                and (q:=self.nodes.get(n.parent)) and q.live and q.child==u and u!=v)

    def prune_reuse(self,t):
        for u,v in list(self.reuse_links.items()):
            if not self.valid_link(u,v):
                del self.reuse_links[u]
                self.reuse_events.append(dict(tick=t,kind='release',source=u,partner=v))

    def _step(self,t):
        offset=len(self.refusal_events)
        super()._step(t)
        self.prune_reuse(t)
        # Exactly one new material relation, no new node, slot, or lineage edge.
        if self.reuse_links:return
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
                if n.uid in (p.uid,c.uid) or not self.isolated(n):continue
                if not any(x[0]=='RECLAIM' and x[2]==n.child for x in self.events):continue
                last=next((x for x in reversed(self.trace) if x['uid']==n.uid),None)
                if not last or last['child']!=n.child or not (last['op']==4 or (last['op'],last['arg'])==(2,0)) or (last['tick'],n.uid,last['pc']) not in soft:continue
                eligible.append((n,last))
            if len(eligible)!=1:continue
            n,last=eligible[0];self.reuse_links[c.uid]=n.uid
            self.reuse_events.append(dict(tick=t,kind='grant',source=c.uid,partner=n.uid,parent=p.uid,address=address,demand=trace,reg_source=src.copy(),refusal=refusal.copy(),partner_last=last.copy(),occupancy=len(self.nodes)))
            break

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                self.prune_reuse(t)
                v=self.reuse_links.get(uid);n=self.nodes.get(uid);record=None
                if v is not None and self.valid_link(uid,v) and not n.fault and 0<=n.pc<11 and 0<=n.ptr<92 and n.reg in (0,1,2):
                    op,arg=decode_instruction(n.mem,n.pc);src=self.reg_source.get(uid)
                    if op==2 and arg%2==0 and src and src['op'] in (1,6) and src['value']==n.reg:
                        receipt=next((x for x in reversed(self.trace) if x['uid']==uid and x['tick']==src['tick'] and x['pc']==src['pc'] and x['op']==src['op']),None)
                        if receipt is not None:
                            target=self.nodes[v];record=(target,n.pc,n.ptr,n.reg,target.mem[n.ptr],src.copy(),receipt.copy(),len(self.trace),len(self.soft_events),len(self.copy_checks))
                yield uid
                if record is not None:
                    target,pc,addr,value,before,src,receipt,a,b,k=record
                    hit=next((x for x in self.trace[a:] if x==dict(tick=t,uid=uid,pc=pc,op=2,arg=0,ptr=addr,reg=value,child=-1)),None)
                    if (hit and any(x['tick']==t and x['uid']==uid and x['pc']==pc for x in self.soft_events[b:])
                            and self.nodes.get(v) is target and self.valid_link(uid,v) and self.nodes.get(uid) is n
                            and self.reg_source.get(uid)==src and target.mem[addr]==before):
                        assert len(self.copy_checks)==k
                        target.mem[addr]=value
                        self.reuse_events.append(dict(tick=t,kind='transfer',source=uid,partner=v,address=addr,before=before,after=value,reg_source=src,source_trace=receipt,consumer_trace=hit))
                self.prune_reuse(t)
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/resident-resource-relation-v1',resident_resource='one bounded non-genealogical edge from actual failed demand and isolated failed consumer; actual soft child WRITE slot supplies one existing live partner cell, no new slot or node, explicit candidate transfer, no synthetic copy check');return d
