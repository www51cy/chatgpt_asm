"""Independent candidate: real delivery continuation can regenerate native address token."""
from asm_core._bootstrap.constants import N
from asm_core._bootstrap.isa import PROGRAM_BASE
from .u1_waiting_source_writer import WaitingSourceWriterPool
from .u1_effective_source_inheritance import effective_source_address


class DeliveryAddressBridgePool(WaitingSourceWriterPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.delivery_address_events = []

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        offset = len(self.delivery_events)
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        for delivery in self.delivery_events[offset:]:
            pair = tuple(delivery['pair'])
            node = self.nodes.get(uid)
            if (node is None or pair[0] != uid or not self.protection
                    or self.active_key(node) != pair or pair in self.address_token
                    or source is None or source['op'] != 1):
                continue
            address = delivery['address']
            src = effective_source_address(dict(writer=uid, source=source), self.trace)
            if src is None or not PROGRAM_BASE <= src < N or not PROGRAM_BASE <= address < N or src == address:
                continue
            # The actual preceding advance, not a chosen UID, time, or address.
            previous = next((e for e in reversed(self.delivery_events[:offset])
                             if e['kind'] == 'advance' and tuple(e['pair']) == pair), None)
            if (previous is None or previous['target'] != address
                    or previous['stride'] != delivery['stride']):
                continue
            if not any(c['writer'] == uid and c['recipient'] == pair[1] and c['ptr'] == address
                       and c['tick'] == tick and c['source'] == source
                       for c in self.copy_checks[check_offset:]):
                continue
            # Reuse the existing token, existing NEXT consumer and release rules.
            # Never overwrite a token that the original physical path generated.
            token = (tick, address)
            self.address_token[pair] = token
            self.delivery_address_events.append(dict(tick=tick, pair=pair, token=token,
                source=source.copy(), previous_tick=previous['tick'],
                previous_address=previous['address'], stride=delivery['stride']))

    def profile_record(self):
        p = super().profile_record()
        p['delivery_address_bridge'] = ('a witnessed cross-program READ/WRITE at the preceding real delivery target '
            'may regenerate the existing vacant address token for native NEXT, only on an active verified pair')
        return p
