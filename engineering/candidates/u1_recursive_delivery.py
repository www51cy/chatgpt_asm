"""History-derived delivery relation plus conserved work-slot recycling.

Independent §155 candidate. It extends the §148 topology exchange without
changing frozen U1. A program-delivery stride is compiled from the final
cross-address program-transfer relation that actually produced a node. The
stride is then reused only when that node later owns a pending child and
executes an actual source-backed child WRITE.

When §148 retires one live node to free capacity, the retired instruction
opportunity becomes one bounded work credit for the requesting descendant.
"""
from math import gcd

from asm_core._bootstrap.constants import N
from asm_core._bootstrap.isa import PROGRAM_BASE
from .u1_topological_resource_exchange import TopologicalExchangePool

PROGRAM_TRITS = N - PROGRAM_BASE


def derive_stride(checks):
    """Compile one surviving cross-address relation from final program writes."""
    final = {}
    for check in checks:
        ptr = check.get("ptr")
        if isinstance(ptr, int) and PROGRAM_BASE <= ptr < N:
            final[ptr] = check
    if len(final) != PROGRAM_TRITS:
        return None
    candidates = []
    for ptr, check in final.items():
        source = check.get("source") or {}
        source_ptr = source.get("ptr")
        if check.get("actual_read") or not isinstance(source_ptr, int):
            continue
        stride = (ptr - source_ptr) % N
        if stride and gcd(stride, N) == 1:
            candidates.append((check.get("tick", -1), ptr, source_ptr, stride))
    if not candidates:
        return None
    tick, ptr, source_ptr, stride = max(candidates)
    return dict(tick=tick, destination=ptr, source=source_ptr, stride=stride)


class RecursiveDeliveryPool(TopologicalExchangePool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.relation_builders = {}
        self.delivery_stride = {}
        self.delivery_counts = {}
        self.work_credit = {}
        self.delivery_events = []
        self.work_events = []

    def _update_relation_builder(self, check):
        ptr = check.get("ptr")
        if not isinstance(ptr, int) or not PROGRAM_BASE <= ptr < N:
            return
        key = check.get("writer"), check.get("recipient")
        if None in key:
            return
        builder = self.relation_builders.setdefault(key, {})
        source = check.get("source") or {}
        source_ptr = source.get("ptr")
        if check.get("actual_read") or not isinstance(source_ptr, int):
            builder.pop(ptr, None)
            return
        stride = (ptr - source_ptr) % N
        if stride and gcd(stride, N) == 1:
            builder[ptr] = (check.get("tick", -1), source_ptr, stride)
        else:
            builder.pop(ptr, None)

    def _grant_birth_relation(self, tick, producer, child):
        key = producer, child
        builder = self.relation_builders.pop(key, {})
        candidates = [
            (when, ptr, source, stride)
            for ptr, (when, source, stride) in builder.items()
        ]
        if candidates:
            when, ptr, source, stride = max(candidates)
            self.delivery_stride[child] = stride
            self.delivery_events.append(dict(
                kind="grant", tick=tick, uid=child, producer=producer,
                origin="final_cross_program_relation", relation_tick=when,
                source=source, destination=ptr, stride=stride,
                state_cost="one stride token",
            ))
            return
        if producer in self.delivery_stride and self.delivery_counts.get(key, 0):
            stride = self.delivery_stride[producer]
            self.delivery_stride[child] = stride
            self.delivery_events.append(dict(
                kind="grant", tick=tick, uid=child, producer=producer,
                origin="completed_delivery_relation", stride=stride,
                state_cost="one stride token",
            ))

    def _prune_relation_state(self, tick):
        live_ids = set(self.nodes)
        for key in list(self.relation_builders):
            if key[0] not in live_ids or key[1] not in live_ids:
                del self.relation_builders[key]
        for uid in list(self.delivery_stride):
            if uid not in live_ids:
                stride = self.delivery_stride.pop(uid)
                self.delivery_events.append(
                    dict(kind="release", tick=tick, uid=uid, stride=stride))
        for key in list(self.delivery_counts):
            if key[0] not in live_ids or key[1] not in live_ids:
                del self.delivery_counts[key]
        for uid in list(self.work_credit):
            if uid not in live_ids:
                credit = self.work_credit.pop(uid)
                self.work_events.append(
                    dict(kind="release", tick=tick, uid=uid,
                         credit=credit, reason="requester_absent"))
                continue
            node = self.nodes[uid]
            child = self.nodes.get(node.child)
            if child is not None and child.live:
                credit = self.work_credit.pop(uid)
                self.work_events.append(
                    dict(kind="release", tick=tick, uid=uid,
                         credit=credit, reason="child_live"))

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        for check in self.copy_checks[check_offset:]:
            if check.get("writer") == uid:
                self._update_relation_builder(check)

        stride = self.delivery_stride.get(uid)
        if stride is None:
            return
        node = self.nodes.get(uid)
        if node is None:
            return
        child = self.nodes.get(node.child)
        if child is None or child.live or child.parent != uid:
            return
        hits = [
            entry for entry in self.trace[trace_offset:]
            if entry.get("uid") == uid and entry.get("tick") == tick
            and entry.get("op") == 2 and entry.get("arg") == 0
            and entry.get("child") == child.uid
        ]
        if len(hits) != 1:
            return
        hit = hits[0]
        address = hit["ptr"]
        if node.ptr != address or child.mem[address] != hit["reg"]:
            return
        if not source or source.get("op") not in (1, 6):
            return
        if source.get("value") != hit["reg"]:
            return
        target = (address + stride) % N
        node.ptr = target
        key = uid, child.uid
        self.delivery_counts[key] = self.delivery_counts.get(key, 0) + 1
        self.delivery_events.append(dict(
            kind="advance", tick=tick, pair=key, address=address,
            target=target, stride=stride, source=source.copy(),
            program_write=PROGRAM_BASE <= address < N,
            work="one bounded pointer relation update",
        ))

    def _instr_loop(self, tick, order):
        base_order = list(order)

        def one(uid, extra):
            trace_offset = len(self.trace)
            check_offset = len(self.copy_checks)
            source = self.reg_source.get(uid)
            source = source.copy() if isinstance(source, dict) else source
            yield uid
            self._after_slot(tick, uid, trace_offset, check_offset, source)
            if extra:
                hits = [
                    entry for entry in self.trace[trace_offset:]
                    if entry.get("uid") == uid and entry.get("tick") == tick
                ]
                self.work_events.append(dict(
                    kind="spend", tick=tick, uid=uid,
                    credit=self.work_credit.get(uid, 0),
                    executed=bool(hits),
                ))

        def slots():
            for uid in base_order:
                yield from one(uid, False)
            for uid in sorted(self.work_credit):
                node = self.nodes.get(uid)
                child = self.nodes.get(node.child) if node is not None else None
                if (node is None or not node.live or node.halt or node.fault
                        or child is None or child.live or child.parent != uid):
                    continue
                yield from one(uid, True)

        super()._instr_loop(tick, slots())

    def _step(self, tick):
        event_offset = len(self.events)
        exchange_offset = len(self.exchange_events)
        super()._step(tick)

        for event in self.events[event_offset:]:
            if event[0] == "BIRTH":
                self._grant_birth_relation(event[1], event[2], event[3])

        for event in self.exchange_events[exchange_offset:]:
            uid = event["child"]
            if uid not in self.work_credit:
                self.work_credit[uid] = 1
                self.work_events.append(dict(
                    kind="grant", tick=tick, uid=uid, credit=1,
                    retired=event["retired"],
                    reason="one retired live instruction opportunity",
                ))

        self._prune_relation_state(tick)

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/recursive-delivery-work-recycle-v1",
            recursive_delivery=(
                "compile surviving cross-address program relation at birth "
                "to one coprime stride token; reuse only on actual source-backed "
                "pending-child WRITEs; successful relation use may carry through birth"
            ),
            work_recycle=(
                "one retired live slot becomes one extra requester instruction "
                "per tick only while its child is pending; total trace slots "
                "remain bounded by pool capacity"
            ),
        )
        return profile
