"""Extend verified rule carry to empty rule cells; never overwrite filled targets here."""
from .u1_read_boundary_coverage import ReadBoundaryCoveragePool

class RuleInitializationPool(ReadBoundaryCoveragePool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.rule_initializations=[]

    def _instr_loop(self,tick,order):
        def slots():
            for uid in order:
                a,b=len(self.copy_checks),len(self.address_events)
                yield uid
                for e in self.address_events[b:]:
                    if e['kind']!='capture' or e['pair'][0]!=uid:continue
                    key,token=e['pair'],e['token'];p=self.nodes.get(uid);c=self.nodes.get(key[1]);addr=token[1]
                    if p is None or c is None or self.active_key(p)!=key or self.address_token.get(key)!=token:continue
                    if not any(x['actual_read'] and x['writer']==uid and x['recipient']==c.uid and x['ptr']==addr for x in self.copy_checks[a:]):continue
                    r=45+(addr-48)%3;v=p.mem[r]
                    if c.mem[r] is None and v in (0,1,2):
                        c.mem[r]=v
                        self.rule_initializations.append(dict(tick=tick,pair=key,token=token,rule=r,value=v))
        super()._instr_loop(tick,slots())

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/rule-initialization-v1',rule_initialization='actual verified program capture can initialize absent selected child rule from parent trit; filled rule carry unchanged');return d
