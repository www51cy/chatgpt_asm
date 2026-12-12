"""Fill a witnessed child-WRITE word using values already supplied to native WRITE."""

from asm_core._bootstrap.constants import N
from asm_core._bootstrap.isa import decode_instruction

from .u1_effective_source_inheritance import EffectiveSourceInheritancePool


def handoff_destination(memory, address, stride, value, word_base, word):
    reserved = range(word_base, word_base + len(word))
    for cell, trit in zip(reserved, word):
        if memory[cell] is None and trit == value:
            return cell
    for offset in range(N):
        cell = (address + offset * stride) % N
        if cell not in reserved and memory[cell] is None:
            return cell
    for offset in range(N):
        cell = (address + offset * stride) % N
        if cell not in reserved and memory[cell] == value:
            return cell
    return next(((address + offset * stride) % N for offset in range(N)
                 if (address + offset * stride) % N not in reserved), None)


class WitnessedWriterHandoffPool(EffectiveSourceInheritancePool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.writer_handoffs = {}
        self.writer_handoff_events = []

    def _scope(self, node, source):
        pair = super()._scope(node, source)
        contract = self.writer_handoffs.get(pair)
        if contract is None:
            return pair
        child = self.nodes[pair[1]]
        address = self.delivery_cursor.get(pair, node.ptr)
        target = handoff_destination(child.mem, address, self.delivery_stride[node.uid],
                                     node.reg, contract["base"], contract["word"])
        if target is not None:
            self.delivery_cursor[pair] = target
        return pair

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        offset = len(self.delivery_events)
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        for delivery in self.delivery_events[offset:]:
            pair = tuple(delivery["pair"])
            child = self.nodes[pair[1]]
            contract = self.writer_handoffs.get(pair)
            if contract is None:
                (writer,) = [x for x in self.trace[trace_offset:]
                             if (x["uid"],x["op"],x["arg"],x["child"],x["ptr"]) ==
                             (uid,2,0,child.uid,delivery["address"])]
                parent = self.nodes[uid]
                pc = writer["pc"]
                op, arg = decode_instruction(parent.mem, pc)
                if op != 2 or arg % 2:
                    continue
                base = 48 + 4 * pc
                word = tuple(parent.mem[base:base+4])
                if any(v is not None and v != trit for v,trit in zip(child.mem[base:base+4],word)):
                    continue
                contract = dict(base=base, word=word)
                self.writer_handoffs[pair] = contract
                self.writer_handoff_events.append(dict(
                    tick=tick, kind="witness", pair=pair, writer_pc=pc,
                    base=base, word=word, source_tick=source["tick"],
                ))
            address = delivery["address"]
            slot = address - contract["base"]
            if 0 <= slot < len(contract["word"]):
                self.writer_handoff_events.append(dict(
                    tick=tick, kind="reserved_write", pair=pair, address=address,
                    value=child.mem[address], expected=contract["word"][slot],
                    source_tick=delivery["source"]["tick"],
                ))

    def _prune_relation_state(self, tick):
        super()._prune_relation_state(tick)
        for pair in list(self.writer_handoffs):
            parent, child = (self.nodes.get(uid) for uid in pair)
            if (parent is None or child is None or child.live
                    or parent.child != child.uid or child.parent != parent.uid):
                del self.writer_handoffs[pair]

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/witnessed-writer-handoff-v1",
            witnessed_writer_handoff="route native supplied values to one witnessed writer word",
        )
        return profile
