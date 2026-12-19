"""Reconstruct a single material comparison from a completed production."""
from .u1_product_feedback_consumer import ProductFeedbackConsumerPool


class DescendantComparisonPool(ProductFeedbackConsumerPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.comparison_right = {}
        self.comparison_product = {}
        self.comparison_witness = {}
        self.comparison_events = []

    def _step(self, tick):
        offset = len(self.relation_branch_events)
        super()._step(tick)
        for event in self.relation_branch_events[offset:]:
            if event["native_hit"] != event["relation_hit"]:
                pair = event["uid"], event["child"]
                self.comparison_witness.setdefault(pair, ("branch", tick))
        for table in (self.comparison_product, self.comparison_witness):
            for pair in list(table):
                child = self.nodes.get(pair[1])
                if pair[0] not in self.nodes or child is None or child.live:
                    del table[pair]
        for uid in list(self.comparison_right):
            if uid not in self.nodes:
                del self.comparison_right[uid]

    def _grant_birth_relation(self, tick, producer, child):
        super()._grant_birth_relation(tick, producer, child)
        pair = producer, child
        witness = self.comparison_witness.get(pair)
        if witness and self.delivery_counts.get(pair) and child in self.delivery_stride:
            self.comparison_right[child] = tick
            self.comparison_events.append(dict(kind="grant",tick=tick,pair=pair,witness=witness))

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        offset = len(self.delivery_events)
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        for event in self.delivery_events[offset:]:
            if event["kind"] != "advance":
                continue
            pair = tuple(event["pair"])
            src = event["source"]
            hit = src.get("feedback_product", {})
            if hit.get("comparison") and hit["native"] != hit["result"]:
                self.comparison_witness[pair] = ("changed_write", tick)
                self.comparison_events.append(dict(kind="changed_write",tick=tick,pair=pair,
                    address=event["address"],read_tick=hit["tick"],value=src["value"]))
            if uid in self.comparison_right:
                self.comparison_product[pair] = dict(tick=tick,address=event["address"],
                    value=src["value"],trace_offset=len(self.trace))

    def _read_value(self, node):
        pair = node.uid, node.child
        product = self.comparison_product.get(pair)
        if node.uid not in self.comparison_right or product is None or pair in self.feedback_products:
            return super()._read_value(node)
        child = self.nodes.get(node.child)
        native = node.mem[node.ptr]
        if child is None or child.live or child.parent != node.uid or native not in (0,1,2):
            return super()._read_value(node)
        address = product["address"]
        if child.mem[address] != product["value"] or any(
            r["op"]==2 and r["arg"]==0 and r["child"]==child.uid and r["ptr"]==address
            for r in self.trace[product["trace_offset"]:]
        ):
            return super()._read_value(node)
        granted = self.comparison_right.pop(node.uid)
        del self.comparison_product[pair]
        result = (native-child.mem[address]) % 3
        event = dict(kind="consume",comparison=True,tick=self._next_tick,pair=pair,
                     pc=node.pc,ptr=node.ptr,native=native,product=product,result=result,
                     extra_reads=1,grant_tick=granted)
        self.feedback_events.append(event)
        self.comparison_events.append(event.copy())
        return result
