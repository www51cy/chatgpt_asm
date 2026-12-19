"""One transient supplementary donor, consumed at the next native dynamics."""
from asm_core._bootstrap.isa import decode_instruction
from asm_core.state import unpack,flat,candidate_step
from .u1_allocation_refusal import AllocationRefusalPool
from .u1_rule_superposition import response

class JointRuleResponsePool(AllocationRefusalPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.joint_token={}
        self.joint_events=[]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid); w=None; k=len(self.copy_checks)
                if n and n.live and not n.halt and not n.fault and self.protection and 0<=n.pc<11 and 48<=n.ptr<92:
                    c=self.nodes.get(n.child);s=self.reg_source.get(uid);p=n.ptr;i=(p-48)%3;r=45+i
                    op,arg=decode_instruction(n.mem,n.pc)
                    if c and c.live and c.parent==uid and c.uid!=uid and op==2 and arg%2==0 and s and s['op']==1 and s['ptr']==p and s['value']==n.reg and n.reg in (0,1,2) and n.mem[r] in (0,1,2) and c.mem[r] in (0,1,2) and n.mem[r]!=c.mem[r]:
                        w=(c,p,i,n.mem[r],s['tick'])
                yield uid
                if w:
                    c,p,i,v,read=w;key=(uid,c.uid)
                    if self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and n.child==c.uid and c.live and c.parent==uid and any(x['actual_read'] and x['writer']==uid and x['recipient']==c.uid and x['ptr']==p and x['source']['tick']==read for x in self.copy_checks[k:]):
                        assert key not in self.joint_token
                        self.joint_token[key]=(t,i,v)
                        self.joint_events.append(dict(tick=t,kind='capture',pair=key,ptr=p,token=(t,i,v),read_tick=read))
        super()._instr_loop(t,slots())

    def _update_states(self,t):
        tokens=self.joint_token;self.joint_token={};ready=[]
        for key,(when,i,v) in sorted(tokens.items()):
            u,c=map(self.nodes.get,key)
            if when+1==t and u and c and u.live and c.live and u.child==c.uid and c.parent==u.uid:
                ready.append((key,(when,i,v),unpack(c.mem[:48])))
            else:self.joint_events.append(dict(tick=t,kind='expire',pair=key,token=(when,i,v),reason='inactive'))
        super()._update_states(t)
        ch=self.input_tape[t]
        for key,token,z in ready:
            _,i,v=token;c=self.nodes[key[1]];base=flat(candidate_step(z,ch));assert tuple(c.mem[:48])==base
            out,o,n,terms=response(z,ch,i,v)
            if o is not None and n is not None and o!=n and terms[o]!=0 and terms[n]!=0:
                c.mem[:48]=out
                self.joint_events.append(dict(tick=t,kind='compose',pair=key,token=token,old_route=o,new_route=n,terms=terms,before=[base[14*i+6],base[42+i]],after=[out[14*i+6],out[42+i]]))
            else:self.joint_events.append(dict(tick=t,kind='expire',pair=key,token=token,reason='not_two_nonzero_routes'))

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/joint-rule-response-v1',joint_rule_response='verified reciprocal live child WRITE captures one supplementary rule; next native dynamics adds distinct nonzero donor term without replacing native rule update; one-tick lifetime');return d
