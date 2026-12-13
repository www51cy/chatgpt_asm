"""§181: retain a real composite delivery as the next resident product.
No new arithmetic, synthetic WRITE, address selection, extra ISA slot, or
preloaded product. Existing §180 carry capture takes priority. This changes
candidate physics; recursive material use alone is not mechanism accumulation.
"""
from .u1_product_feedback_consumer import ProductFeedbackConsumerPool

class RecursiveProductFeedbackPool(ProductFeedbackConsumerPool):
    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        offset = len(self.delivery_events)
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        for event in self.delivery_events[offset:]:
            pair = tuple(event['pair'])
            src = event['source']
            hit = src.get('feedback_product')
            if (event['kind'] != 'advance' or not hit or pair[0] != uid
                    or pair in self.feedback_products or not self._active_feedback(pair)
                    or tuple(hit['pair']) != pair or hit['result'] != src['value']
                    or src['tick'] != hit['tick'] or tick < hit['tick']):
                continue
            address = event['address']; child = self.nodes[pair[1]]; value = src['value']
            if child.mem[address] != value or not any(
                r['uid']==uid and r['tick']==tick and r['op']==2 and r['arg']==0
                and r['child']==child.uid and r['ptr']==address and r['reg']==value
                for r in self.trace[trace_offset:]):
                continue
            old = hit['product']
            product = dict(tick=tick, pair=pair, address=address, value=value,
                carry_tick=old['carry_tick'], carry_token=old['carry_token'],
                trace_offset=len(self.trace), source=dict(src), recapture=True)
            self.feedback_products[pair] = product
            self.feedback_events.append(dict(kind='capture', **product))

    def profile_record(self):
        p = super().profile_record()
        p['recursive_product_feedback'] = 'real composite delivery recapture only when vacant; inherited residency/overwrite and READ consumption; carry capture priority'
        return p
