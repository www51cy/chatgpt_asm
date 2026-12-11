"""A waiting READ/WRITE organization may use an existing skipped ALLOC entry."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_inherited_seal_continuity import InheritedSealContinuityPool
from .u1_source_port_contract import matching_read


def allocation_arc(mem, read, write, jump):
    if len({read,write,jump}) != 3:
        return ()
    op,arg=decode_instruction(mem,jump)
    w,a=decode_instruction(mem,write)
    if op!=8 or (jump+1+arg)%11!=write or (w,a%2)!=(2,0) or decode_instruction(mem,read)[0]!=1:
        return ()
    return tuple(q for k in range(arg) if (q:=(jump+1+k)%11) not in (read,write,jump) and decode_instruction(mem,q)[0]==0)


class FactorialOrganizationPool(InheritedSealContinuityPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.waiting_organizations={};self.organization_events=[];self.factorial={"retain":True,"route":True}

    def _waiting(self,n):
        return n and n.live and not n.fault and not n.halt and n.child==-1 and self.protection and self.relative_flow and self.normalize_operands

    def _prune_organizations(self,t):
        for uid,w in list(self.waiting_organizations.items()):
            n=self.nodes.get(uid)
            if not self._waiting(n) or not allocation_arc(n.mem,*w['roles']):
                del self.waiting_organizations[uid];self.organization_events.append(dict(kind='release',tick=t,uid=uid))

    def _veto_gate(self,ordinal,tick,uid,pc,address,old,new,state_sha256,would_commit):
        n=self.nodes.get(uid);w=self.waiting_organizations.get(uid)
        if self.factorial["retain"] and w and self._waiting(n) and would_commit and old!=new and address>=48:
            read,write,jump=w['roles'];q=(address-48)//4
            if q in (read,write) and allocation_arc(n.mem,read,write,jump):
                m=n.mem.copy();m[address]=new
                if not allocation_arc(m,read,write,jump):
                    self.organization_events.append(dict(kind='block',tick=tick,uid=uid,address=address,old=old,new=new,roles=w['roles'],digest=state_sha256));return True
        return super()._veto_gate(ordinal,tick,uid,pc,address,old,new,state_sha256,would_commit)

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                self._prune_organizations(t);n=self.nodes.get(uid);w=None;route=None
                if self._waiting(n) and 0<=n.pc<11:
                    pc=n.pc;op,arg=decode_instruction(n.mem,pc);src=self.reg_source.get(uid)
                    if uid not in self.waiting_organizations and (op,arg%2)==(2,0) and matching_read(src,n.ptr,n.reg):
                        j=next((x for x in reversed(self.flow_events) if x['uid']==uid),None)
                        denied=next((x for x in reversed(self.refusal_events) if x['uid']==uid),None)
                        if j and denied and j['op']==8 and src['tick']<j['tick']<t and j['next_pc']==pc and denied['tick']<t:
                            roles=(src['pc'],pc,j['pc'])
                            if allocation_arc(n.mem,*roles):w=(roles,src.copy(),j['tick'],denied['tick'],len(self.trace),len(self.soft_events))
                    org=self.waiting_organizations.get(uid)
                    if self.factorial["route"] and org and op==8 and pc==org['roles'][2] and len(self.nodes)<self.capacity and matching_read(src,n.ptr,n.reg) and src['pc']==org['roles'][0]:
                        arc=allocation_arc(n.mem,*org['roles'])
                        if arc:route=(arc[0],org['roles'],src.copy(),len(self.flow_events),(pc+1+arg)%11)
                yield uid
                if w is not None:
                    roles,src,jump_tick,denied_tick,k,l=w;pc=roles[1]
                    if self.nodes.get(uid) is n and self._waiting(n) and n.pc==(pc+1)%11 and allocation_arc(n.mem,*roles) and any(x['uid']==uid and x['tick']==t and x['op']==2 and x['arg']==0 and x['pc']==pc and x['child']==-1 for x in self.trace[k:]) and any(x['uid']==uid and x['tick']==t and x['pc']==pc for x in self.soft_events[l:]):
                        self.waiting_organizations[uid]=dict(roles=roles,source=src,write_tick=t,jump_tick=jump_tick,denied_tick=denied_tick)
                        self.organization_events.append(dict(kind='grant',tick=t,uid=uid,**self.waiting_organizations[uid]))
                if route is not None:
                    q,roles,src,k,native=route
                    if self.nodes.get(uid) is n and self._waiting(n) and len(self.nodes)<self.capacity and n.pc==native and q in allocation_arc(n.mem,*roles) and self.reg_source.get(uid)==src and any(x['uid']==uid and x['tick']==t and x['pc']==roles[2] and x['op']==8 and x['next_pc']==native for x in self.flow_events[k:]):
                        n.pc=q;self.organization_events.append(dict(kind='route',tick=t,uid=uid,roles=roles,native_pc=native,next_pc=q,source=src))
                self._prune_organizations(t)
        super()._instr_loop(t,slots())

    def _step(self,t):
        super()._step(t);self._prune_organizations(t)

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/organization-resource-arc-v1',organization='real refused allocation plus READ-fed childless WRITE and native cyclic JUMP; protect source/consumer roles only while distinct existing skipped ALLOC, route native JUMP to first such entry with actual source and free capacity; release on child or role loss');return d
