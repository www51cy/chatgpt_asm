"""§178: route the result of a witnessed §177 NEXT consumption into the
existing delivery cursor of the same active pending production transaction.
No extra instruction, memory write, source supply, role or time/UID selection.
"""
from asm_core._bootstrap.constants import N
from .u1_delivery_address_bridge import DeliveryAddressBridgePool


class ProductiveContributionCarryPool(DeliveryAddressBridgePool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.carry_progress = {'address_offset': 0}
        self.carry_events = []

    def _prune_address(self, tick):
        super()._prune_address(tick)
        # The ancestor calls this immediately after its native address consumer.
        # Process each event once, including events on extra pending-child slots.
        start = self.carry_progress['address_offset']
        end = len(self.address_events)
        self.carry_progress['address_offset'] = end
        for index in range(start, end):
            event = self.address_events[index]
            if event['kind'] != 'consume' or event['tick'] != tick:
                continue
            pair = tuple(event['pair'])
            token = tuple(event['token'])
            origin = next((r for r in reversed(self.delivery_address_events)
                           if tuple(r['pair']) == pair and tuple(r['token']) == token), None)
            if origin is None:
                continue
            # A native capture can supersede an earlier bridge token; do not
            # mistake that separate established producer for a new contribution.
            if any(r['kind'] == 'capture' and tuple(r['pair']) == pair
                   and tuple(r['token']) == token for r in reversed(self.address_events[:index])):
                continue
            parent, child = (self.nodes.get(uid) for uid in pair)
            if (parent is None or child is None or not parent.live or child.live
                    or parent.child != child.uid or child.parent != parent.uid
                    or self.active_key(parent) != pair or pair not in self.delivery_cursor):
                continue
            before = self.delivery_cursor[pair]
            delta = (event['result'] - event['native']) % N
            after = (before + delta) % N
            self.delivery_cursor[pair] = after
            self.carry_events.append(dict(tick=tick, pair=pair, token=token,
                                          native=event['native'], result=event['result'],
                                          before=before, delta=delta, after=after,
                                          formation=origin['tick'], source=origin['source'].copy()))

    def profile_record(self):
        p = super().profile_record()
        p['productive_contribution_carry'] = ('a real newly generated address-token consumer '
            'translates its active pending production cursor by the actual NEXT result delta; '
            'existing role routing, work, source and lifecycle guards remain in force')
        return p
