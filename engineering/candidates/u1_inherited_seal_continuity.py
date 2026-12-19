"""Keep a re-expressed inherited completion opcode during its pending transaction."""
from hashlib import sha256
from asm_core._bootstrap.isa import decode_instruction
from .u1_history_selected_protection import HistorySelectedProtectionPool


class InheritedSealContinuityPool(HistorySelectedProtectionPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.inherited_seals={};self.inherited_seal_events=[]

    def _pending(self,n):
        c=self.nodes.get(n.child)
        return c if n.live and c and not c.live and c.parent==n.uid and any(v is None for v in c.mem) else None

    def _birth_source(self,n,pc):
        b=next((e for e in reversed(self.events) if e[0]=='BIRTH' and e[3]==n.uid),None)
        if not b or b[2]!=n.parent or b[5][4*pc:4*pc+2] not in ([1,1],(1,1)):
            return None
        return b[1] if any(x['tick']==b[1] and x['uid']==b[2] and x['op']==4 and x['pc']==pc and x['child']==n.uid for x in reversed(self.trace)) else None

    def _prune_seals(self,t):
        for key in list(self.inherited_seals):
            u,c,pc=key;n=self.nodes.get(u);child=self._pending(n) if n else None
            if not child or child.uid!=c or n.mem[48+4*pc:50+4*pc]!=[1,1]:
                del self.inherited_seals[key];self.inherited_seal_events.append(dict(kind='release',tick=t,key=key))

    def _instr_loop(self,t,order):
        def slots():
            for uid in order:
                self._prune_seals(t);n=self.nodes.get(uid);w=None
                if n and n.live and not n.halt and not n.fault and self.protection and 0<=n.pc<11 and decode_instruction(n.mem,n.pc)[0]==4:
                    c=self._pending(n);key=(uid,n.child,n.pc)
                    if c and key not in self.inherited_seals:
                        b=self._birth_source(n,n.pc)
                        if b is not None:w=(key,b,len(self.trace),len(self.soft_events))
                yield uid
                if w is not None:
                    key,b,i,j=w;pc=key[2]
                    if (self.nodes.get(uid) is n and self._pending(n) is c and n.pc==(pc+1)%11 and not n.fault and not n.halt
                        and n.mem[48+4*pc:50+4*pc]==[1,1]
                        and any(x['tick']==t and x['uid']==uid and x['pc']==pc and x['op']==4 and x['child']==c.uid for x in self.trace[i:])
                        and any(x['tick']==t and x['uid']==uid and x['pc']==pc for x in self.soft_events[j:])):
                        self.inherited_seals[key]=(b,t);self.inherited_seal_events.append(dict(kind='grant',tick=t,key=key,birth=b,addresses=[48+4*pc,49+4*pc]))
                self._prune_seals(t)
        super()._instr_loop(t,slots())

    def _gate_node(self,n,t):
        self._prune_seals(t);c=self._pending(n)
        if self.protection and c:
            d=sha256(bytes(n.mem[:48])).digest();a=int.from_bytes(d[8:16],'big')%92;v=int.from_bytes(d[16:24],'big')%3
            pc=(a-48)//4;key=(n.uid,c.uid,pc)
            if (key in self.inherited_seals and a in (48+4*pc,49+4*pc) and n.mem[a]!=v and int.from_bytes(d[:8],'big')%27==0
                and not (self.active_key(n) and a in self.leases.get(self.active_key(n),set()))):
                self.blocks.append(dict(tick=t,uid=n.uid,address=a,old=n.mem[a],new=v))
                self.inherited_seal_events.append(dict(kind='block',tick=t,key=key,address=a,old=n.mem[a],new=v));return False
        return super()._gate_node(n,t)

    def _step(self,t):
        super()._step(t);self._prune_seals(t)

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/inherited-seal-continuity-v1',inherited_seal='actual parental birth SEAL at same PC, birth opcode retained at current actual incomplete SEAL soft continuation; separate transaction-local opcode grant, released at full/loss; no fabricated validation; history receipts future-effective');return d
