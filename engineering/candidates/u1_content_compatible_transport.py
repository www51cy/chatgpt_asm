"""Relation role compatibility: preserve existing continuation and material band.
Independent candidate. Old relation remains available only when its proposed
selection does not change the primary proposal's band or interrupt an actual
previous delivery target. No specified UID, address, stride or time.
"""
from asm_core._bootstrap.isa import PROGRAM_BASE
from .u1_organization_joint_transport import OrganizationJointTransportPool
from .u1_witnessed_production_roles import production_destination

class ContentCompatibleTransportPool(OrganizationJointTransportPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.compatibility_events=[]
    def _scope(self,node,source):
        if node is None:return super()._scope(node,source)
        uid=node.uid; pair=(uid,node.child)
        old=self.predecessor_relation.get(uid); contract=self.production_contracts.get(pair)
        primary=self.delivery_stride.get(uid); child=self.nodes.get(node.child)
        if old is None or contract is None or primary!=old['new'] or child is None:
            return super()._scope(node,source)
        cursor=self.delivery_cursor.get(pair,node.ptr)
        a=production_destination(child.mem,cursor,primary,node.reg,contract['cells'])
        b=production_destination(child.mem,cursor,old['old'],node.reg,contract['cells'])
        prior=next((x for x in reversed(self.delivery_events) if x['kind']=='advance' and tuple(x['pair'])==pair),None)
        band=(a is not None and b is not None and (a<PROGRAM_BASE)==(b<PROGRAM_BASE))
        continuity=bool(prior and prior['target']==a and prior['stride']==primary and a!=b)
        allow=band and not continuity
        if allow:
            selected=super()._scope(node,source)
        else:
            self.joint_transport_pending.pop(uid,None)
            selected=super(OrganizationJointTransportPool,self)._scope(node,source)
        if selected==pair:
            actual=self.delivery_cursor[pair]
            assert actual==(b if allow else a)
            self.compatibility_events.append(dict(tick=self._next_tick,pair=pair,primary=primary,old=old['old'],cursor=cursor,primary_address=a,old_address=b,actual=actual,band_compatible=band,continuation_required=continuity,old_selected=allow,previous_target=prior['target'] if prior else None,value=node.reg))
        return selected
    def profile_record(self):
        p=super().profile_record();p['content_compatible_transport']='primary continuation and material-band compatibility gate on inherited selector; no new ISA slots';return p
