"""Use a superseded verified address in a distinct child content consumer."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_address_composition import AddressCompositionPool
PROFILE='U1/G14-J/dual-consumer-v1'

class DualConsumerPool(AddressCompositionPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.dual_events=[]

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                n=self.nodes.get(uid); w=None
                if n and n.live and not n.halt and not n.fault and self.protection and 0<=n.pc<11 and 48<=n.ptr<92:
                    key=self.active_key(n); token=self.address_token.get(key)
                    if token and token[1]!=n.ptr:
                        c=self.nodes[key[1]]; q=token[1]; p=n.ptr
                        op,arg=decode_instruction(n.mem,n.pc); s=self.reg_source.get(uid)
                        b,z=c.mem[q],c.mem[q-48]
                        if (op==2 and arg%2==0 and n.reg in (0,1,2) and s and s['op']==1 and s['ptr']==p and s['value']==n.reg and b in (0,1,2) and z in (0,1,2)):
                            w=(key,token,p,b,z)
                yield uid
                if w:
                    key,token,p,b,z=w; q=token[1]
                    if self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and self.address_token.get(key)==(t,p) and c.mem[q]==b and c.mem[q-48]==z:
                        c.mem[q-48]=(z+b)%3
                        self.dual_events.append(dict(tick=t,pair=key,token=token,new_token=(t,p),source_value=b,address=q-48,old=z,new=c.mem[q-48]))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile=PROFILE,dual_consumer='at actual verified address replacement q->p, q!=p, add child[q] to filled child[q-48] mod3; preserve native write, material composition and address composition');return d
