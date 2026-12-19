"""Shadow generic fetched-code protection activated by verified program dataflow.

No exact event time, address or opcode is a target. A child transaction becomes
eligible only after a real same-address program READ/WRITE. Already fetched
instruction bytes are then leased during that transaction. This does not fill
missing memory, install SEAL or generate a copy program.
"""
from hashlib import sha256
from .verify_transfer import TraceCombined


class ValidatedCopyLeases(TraceCombined):
    def __init__(self,*a,protection=True,**kw):
        super().__init__(*a,**kw);self.protection=protection;self.validated=set();self.leases={};self.blocks=[];self.checked=0
    def _instr_loop(self,t,order):
        super()._instr_loop(t,order)
        for e in self.copy_checks[self.checked:]:
            if e['actual_read'] and e['writer']!=e['recipient']:
                self.validated.add((e['writer'],e['recipient']))
        self.checked=len(self.copy_checks)
    def active_key(self,n):
        key=(n.uid,n.child);child=self.nodes.get(n.child)
        return key if key in self.validated and child and not child.live else None
    def _fetch_code(self,n,pc):
        key=self.active_key(n)
        if self.protection and key is not None:self.leases.setdefault(key,set()).update(range(48+4*pc,52+4*pc))
        return tuple(n.mem[48+4*pc:52+4*pc])
    def _gate_node(self,n,t):
        key=self.active_key(n)
        if self.protection and key is not None:
            d=sha256(bytes(n.mem[:48])).digest()
            if int.from_bytes(d[:8],'big')%27==0:
                addr=int.from_bytes(d[8:16],'big')%92;val=int.from_bytes(d[16:24],'big')%3
                if addr in self.leases.get(key,set()) and n.mem[addr]!=val:
                    self.blocks.append(dict(tick=t,uid=n.uid,address=addr,old=n.mem[addr],new=val));return False
        return super()._gate_node(n,t)
