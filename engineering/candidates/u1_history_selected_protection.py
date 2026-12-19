"""One fixed law: select existing protection mode from an actual content handoff."""
from .u1_active_content_reentry import ActiveContentReentryPool


class HistorySelectedProtectionPool(ActiveContentReentryPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.protection_selection_events=[]

    def _select_protection(self,t,offset):
        # Never change protection of an already active transaction globally.
        if self.pair_only or not self.protection or any(self.active_key(n) for n in self.nodes.values()):
            return
        for e in self.content_bootstrap_events[offset:]:
            n=self.nodes.get(e['uid']);c=self.nodes.get(e['child'])
            if (e['tick']==t and n and n.live and not n.fault and not n.halt and c and not c.live
                    and n.child==c.uid and c.parent==n.uid and c.mem[e['ptr']]==e['new']
                    and n.pc==e['next_pc'] and n.ptr==e['next_ptr']):
                self.pair_only=True;self.pair_checked=len(self.copy_checks)
                self.protection_selection_events.append(dict(tick=t,pair=(n.uid,c.uid),checked=self.pair_checked,bootstrap=e.copy()))
                break

    def _step(self,t):
        offset=len(self.content_bootstrap_events)
        super()._step(t)
        self._select_protection(t,offset)

    def profile_record(self):
        d=super().profile_record();d.update(parent_profile=d['profile'],profile='U1/G14-J/history-selected-protection-v1',protection_selection='one-way mode selection after actual content bootstrap at tick boundary with no active validated pair; old checks skipped; no timed switch');return d
