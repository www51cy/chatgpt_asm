"""Execution provenance used to validate and protect actual program transfers."""
from .isa import decode_code
from .combined_trial import CombinedPool


class TraceCombined(CombinedPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.trace=[];self.reg_source={};self.copy_checks=[]
    def _instr_loop(self,t,order):
        super()._instr_loop(t,self.observe(t,order))
    def observe(self,t,order):
        for uid in order:
            n=self.nodes.get(uid)
            if not n or not n.live or n.fault or n.halt or not 0<=n.pc<11:
                yield uid;continue
            pc=n.pc;ptr=n.ptr;reg=n.reg;child=n.child
            code=self._fetch_code(n,pc) if hasattr(self, '_fetch_code') else n.mem[48+4*pc:52+4*pc]
            op,arg=decode_code(code)
            source=self.reg_source.get(uid);before=len(self.provenance)
            yield uid
            if op in [1,6]:
                self.reg_source[uid]=dict(tick=t,op=op,pc=pc,ptr=ptr,value=n.reg)
            if len(self.provenance)>before:
                for e in self.provenance[before:]:
                    self.copy_checks.append(dict(tick=t,writer=uid,pc=pc,ptr=ptr,recipient=e['recipient'],
                                                actual_read=bool(source and source['op']==1 and source['ptr']==ptr and source['value']==reg),source=source))
            self.trace.append(dict(tick=t,uid=uid,pc=pc,op=op,arg=arg,ptr=ptr,reg=reg,child=child))
