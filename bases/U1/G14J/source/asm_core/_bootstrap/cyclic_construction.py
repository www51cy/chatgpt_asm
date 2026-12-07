"""Shadow end-of-scan retry and completion-time lease release.

No holes are filled by the host; only an existing sequential NEXT may wrap the
cursor after reaching memory end with an incomplete pending child. Program
leases may be released when construction storage is full, not only at birth.
"""
from .isa import decode_instruction
from .validated_copy_leases import ValidatedCopyLeases


class CyclicConstructionPool(ValidatedCopyLeases):
    def __init__(self,*a,wrap_missing=False,release_on_full=False,**kw):
        super().__init__(*a,**kw);self.wrap_missing=wrap_missing;self.release_on_full=release_on_full
        self.wraps=[];self.full_snapshots=[];self.full_seen=set()
    def active_key(self,n):
        key=super().active_key(n)
        if key and self.release_on_full and all(v is not None for v in self.nodes[n.child].mem):return None
        return key
    def _instr_loop(self,t,order):
        for uid in order:
            n=self.nodes.get(uid);child=self.nodes.get(n.child) if n else None
            boundary=bool(self.wrap_missing and n and n.live and not n.fault and not n.halt
                          and 0<=n.pc<11 and decode_instruction(n.mem,n.pc)==(3,0)
                          and n.ptr==91 and child and not child.live and any(v is None for v in child.mem))
            super()._instr_loop(t,[uid])
            if boundary and n.uid in self.nodes and n.ptr==92:
                self.wraps.append(dict(tick=t,uid=uid,child=child.uid,missing=[i for i,v in enumerate(child.mem) if v is None]))
                n.ptr=0;n.pc=6
    def _step(self,t):
        super()._step(t)
        for n in self.nodes.values():
            if n.parent>=0 and n.uid not in self.full_seen and all(v is not None for v in n.mem):
                self.full_seen.add(n.uid);self.full_snapshots.append(dict(tick=t,uid=n.uid,program=n.mem[48:].copy()))
