"""Bounded predecessor relation participates in the existing production contract.
No new arithmetic, synthetic WRITE, extra ISA slot or target-specific rule.
Primary relation still advances the cursor; predecessor relation only chooses a
location in an already established witnessed production contract. One additional
relation per resident, inherited only from a producer with actual advances.
"""
from .u1_product_feedback_consumer import ProductFeedbackConsumerPool
from .u1_witnessed_production_roles import production_destination

class OrganizationJointTransportPool(ProductFeedbackConsumerPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.predecessor_relation={}
        self.joint_transport_pending={}
        self.joint_transport_events=[]

    def _grant_birth_relation(self,tick,producer,child):
        old=self.delivery_stride.get(producer)
        count=self.delivery_counts.get((producer,child),0)
        super()._grant_birth_relation(tick,producer,child)
        new=self.delivery_stride.get(child)
        if count and old is not None and new is not None and old!=new:
            record=dict(producer=producer,child=child,old=old,new=new,birth=tick,advances=count)
            self.predecessor_relation[child]=record
            self.joint_transport_events.append(dict(kind='inherit',tick=tick,**record))

    def _scope(self,node,source):
        if node is None:return super()._scope(node,source)
        uid=node.uid; pair=(uid,node.child)
        self.joint_transport_pending.pop(uid,None)
        old=self.predecessor_relation.get(uid)
        contract=self.production_contracts.get(pair)
        primary=self.delivery_stride.get(uid)
        if old is None or contract is None or primary!=old['new']:
            return super()._scope(node,source)
        child=self.nodes.get(node.child)
        if child is None:return super()._scope(node,source)
        cursor=self.delivery_cursor.get(pair,node.ptr)
        # Scope invokes exactly the existing selection under the predecessor.
        self.delivery_stride[uid]=old['old']
        try: selected=super()._scope(node,source)
        finally:self.delivery_stride[uid]=primary
        if selected==pair:
            target=self.delivery_cursor[pair]
            # Read-only comparison uses the pre-WRITE material, no RNG or writes.
            reference=production_destination(child.mem,cursor,primary,node.reg,contract['cells'])
            assert target==production_destination(child.mem,cursor,old['old'],node.reg,contract['cells'])
            self.joint_transport_pending[uid]=dict(pair=pair,old=old['old'],new=primary,cursor=cursor,address=target,primary_address=reference,birth=old['birth'])
        return selected

    def _after_slot(self,tick,uid,trace_offset,check_offset,source):
        pending=self.joint_transport_pending.pop(uid,None)
        offset=len(self.delivery_events)
        super()._after_slot(tick,uid,trace_offset,check_offset,source)
        if pending is None:return
        for e in self.delivery_events[offset:]:
            if e['kind']=='advance' and tuple(e['pair'])==pending['pair'] and e['address']==pending['address']:
                assert e['stride']==pending['new']
                assert any(r['uid']==uid and r['tick']==tick and r['op']==2 and r['arg']==0 and r['ptr']==e['address'] and r['child']==pending['pair'][1] for r in self.trace[trace_offset:])
                self.joint_transport_events.append(dict(kind='consume',tick=tick,**pending,target=e['target'],source=e['source'].copy(),selection_changed=pending['address']!=pending['primary_address']))

    def _prune_relation_state(self,tick):
        super()._prune_relation_state(tick)
        for uid in list(self.predecessor_relation):
            if uid not in self.delivery_stride:
                old=self.predecessor_relation.pop(uid)
                self.joint_transport_events.append(dict(kind='release',tick=tick,**old))
        self.joint_transport_pending.clear()

    def profile_record(self):
        p=super().profile_record();p['organization_joint_transport']='bounded actual predecessor stride selects existing contract location; primary stride advances; no additional ISA slot; one predecessor record per resident';return p
