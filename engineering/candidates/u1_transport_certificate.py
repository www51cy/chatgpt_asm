"""Independent transport certificate; never relabel a cross-address WRITE as a copy.
The existing active transaction interface admits an additional witnessed relation.
All existing active-key consumers (including protection) see that admission.
"""
from asm_core._bootstrap.constants import N
from asm_core._bootstrap.isa import PROGRAM_BASE
from .u1_product_feedback_consumer import ProductFeedbackConsumerPool
from .u1_effective_source_inheritance import effective_source_address

class TransportCertificatePool(ProductFeedbackConsumerPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.transport_certificates={}
        self.transport_certificate_events=[]

    def active_key(self,node):
        key=super().active_key(node)
        if key is not None:return key
        pair=(node.uid,node.child)
        child=self.nodes.get(node.child)
        cert=self.transport_certificates.get(pair)
        if (cert and node.live and not node.halt and not node.fault and child
                and not child.live and child.parent==node.uid
                and not (self.release_on_full and all(v is not None for v in child.mem))
                and self.delivery_stride.get(node.uid)==cert['stride']):
            return pair
        return None

    def _after_slot(self,tick,uid,trace_offset,check_offset,source):
        offset=len(self.delivery_events)
        super()._after_slot(tick,uid,trace_offset,check_offset,source)
        for e in self.delivery_events[offset:]:
            if e['kind']!='advance':continue
            pair=tuple(e['pair']); node=self.nodes.get(uid); child=self.nodes.get(pair[1])
            if (not self.protection or not node or not child or child.live
                    or child.parent!=uid or node.child!=child.uid or pair[0]!=uid
                    or pair not in self.production_contracts or self.active_key(node) is not None):continue
            src=e['source']; addr=e['address']
            if src['op']!=1 or 'feedback_product' in src:continue
            a=effective_source_address(dict(writer=uid,source=src),self.trace)
            if a is None or not PROGRAM_BASE<=a<N or not PROGRAM_BASE<=addr<N or a==addr:continue
            prev=next((x for x in reversed(self.delivery_events[:offset]) if x['kind']=='advance' and tuple(x['pair'])==pair),None)
            if not prev or prev['target']!=addr or prev['stride']!=e['stride']:continue
            if not any(x['writer']==uid and x['recipient']==child.uid and x['tick']==tick and x['ptr']==addr and x['source']==src and not x['actual_read'] for x in self.copy_checks[check_offset:]):continue
            if not any(x['uid']==uid and x['tick']==tick and x['op']==2 and x['arg']==0 and x['child']==child.uid and x['ptr']==addr and x['reg']==src['value'] for x in self.trace[trace_offset:]):continue
            if child.mem[addr]!=src['value']:continue
            cert=dict(tick=tick,pair=pair,source=src.copy(),address=addr,stride=e['stride'],previous_tick=prev['tick'],previous_address=prev['address'])
            self.transport_certificates[pair]=cert
            self.transport_certificate_events.append(dict(kind='certify',**cert))

    def _prune_relation_state(self,tick):
        super()._prune_relation_state(tick)
        for pair in list(self.transport_certificates):
            p,c=map(self.nodes.get,pair)
            if not p or not c or not p.live or p.halt or p.fault or c.live or p.child!=c.uid or c.parent!=p.uid or self.delivery_stride.get(p.uid)!=self.transport_certificates[pair]['stride']:
                self.transport_certificate_events.append(dict(kind='release',tick=tick,pair=pair,certificate=self.transport_certificates.pop(pair)))

    def profile_record(self):
        p=super().profile_record();p['transport_certificate']='actual native cross-program READ/WRITE and prior delivery continuation in witnessed role contract admit existing active transaction consumers; separate from same-address validated set';return p
