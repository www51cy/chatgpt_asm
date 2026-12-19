"""Transfer jointly witnessed production roles using only real native supplies."""

from asm_core._bootstrap.constants import K, N
from asm_core._bootstrap.isa import PROGRAM_BASE, decode_instruction

from .u1_effective_source_inheritance import effective_source_address
from .u1_pending_slot_step import PendingSlotStepPool


def production_contract(parent, child, source, trace, events, tick):
    """Derive the transferable cells from the actual pending transaction."""
    writer = parent.pc
    reader = source["pc"]
    if reader == writer or source["tick"] < child.born:
        return None

    slots = []
    for row in reversed(trace):
        if row["tick"] < child.born:
            break
        if row["uid"] == parent.uid:
            slots.append(row)
    if ("ALLOC", child.born, parent.uid, child.uid) not in events:
        return None
    alloc = next((r for r in slots if r["tick"] == child.born and r["op"] == 0
                  and r["pc"] not in (reader, writer)), None)
    if alloc is None:
        return None
    seal = next((r for r in slots if r["op"] == 4 and r["child"] == child.uid
                 and r["pc"] not in (alloc["pc"], reader, writer)), None)
    if seal is None:
        return None

    roles = dict(allocate=[alloc["tick"], alloc["pc"]], read=[source["tick"], reader],
                 write=[tick, writer], seal=[seal["tick"], seal["pc"]])
    cells = {}
    for role, op in (("allocate", 0), ("read", 1), ("seal", 4)):
        base = PROGRAM_BASE + roles[role][1] * 4
        cells[base], cells[base + 1] = divmod(op, 3)
    base = PROGRAM_BASE + writer * 4
    cells.update(enumerate(parent.mem[base:base + 4], base))
    if any(child.mem[address] not in (None, trit) for address, trit in cells.items()):
        return None
    return dict(roles=roles, cells=[list(item) for item in sorted(cells.items())])


def production_destination(memory, cursor, stride, value, cells):
    for address, wanted in cells:
        if memory[address] is None and wanted == value:
            return address
    reserved = {address for address, _ in cells}
    fallback = None
    same = None
    for offset in range(N):
        address = (cursor + offset * stride) % N
        if address in reserved:
            continue
        if memory[address] is None:
            return address
        if same is None and memory[address] == value:
            same = address
        if fallback is None:
            fallback = address
    return same if same is not None else fallback


class WitnessedProductionRolesPool(PendingSlotStepPool):
    """Use a new route when a recursive transaction starts with native READ."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.production_contracts = {}
        self.production_role_events = []

    def _scope(self, node, source):
        if node is None:
            return super()._scope(node, source)
        pair = node.uid, node.child
        contract = self.production_contracts.get(pair)
        if contract is None and (source is None or source["op"] != 1
                                 or node.uid not in self.recursive_slot_eligible
                                 or self.pending_slot_owners.get(node.uid) != node.child
                                 or self.delivery_counts.get(pair, 0)):
            return super()._scope(node, source)
        child = self.nodes.get(node.child)
        if (child is None or child.live or child.parent != node.uid or not node.live
                or node.fault or node.halt or not self.normalize_operands
                or node.uid not in self.delivery_stride or not 0 <= node.pc < K
                or not 0 <= node.ptr < N or source is None or source["value"] != node.reg
                or node.reg not in (0, 1, 2)):
            return None
        op, arg = decode_instruction(node.mem, node.pc)
        if (op, arg % 2) != (2, 0):
            return None
        if effective_source_address(dict(writer=node.uid, source=source), self.trace) is None:
            return None
        if contract is None:
            contract = production_contract(node, child, source, self.trace, self.events, self._next_tick)
            if contract is None:
                return None
            self.production_contracts[pair] = contract
            self.production_role_events.append(dict(tick=self._next_tick, pair=pair, kind="contract",
                                                    **contract))

        address = production_destination(child.mem, self.delivery_cursor.get(pair, node.ptr),
                                         self.delivery_stride[node.uid], node.reg, contract["cells"])
        if address is not None:
            self.delivery_cursor[pair] = address
            return pair
        return None

    def _dispatch_obligations(self, tick, pair, contract):
        node, child = (self.nodes.get(uid) for uid in pair)
        if (node is None or child is None or not node.live or node.fault or node.halt
                or child.live or node.child != child.uid or child.parent != node.uid
                or not 0 <= node.ptr < N):
            return
        reserved = dict(contract["cells"])
        missing = [address for address, trit in enumerate(child.mem) if trit is None]
        if not missing or any(address not in reserved for address in missing):
            return
        writer_pc = contract["roles"]["write"][1]
        op, arg = decode_instruction(node.mem, writer_pc)
        if (op, arg % 2) != (2, 0):
            return
        demand = {reserved[address] for address in missing}
        source = self.reg_source.get(node.uid)
        if (source and source["value"] == node.reg and node.reg in demand
                and effective_source_address(dict(writer=node.uid, source=source), self.trace) is not None):
            self._redirect(tick, pair, node, writer_pc, "write", missing)
            return
        for pc in range(K):
            op, arg = decode_instruction(node.mem, pc)
            if op in (1, 6):
                address = arg if op == 6 and arg < 8 else node.ptr
                if node.mem[address] in demand:
                    self._redirect(tick, pair, node, pc, "read", missing)
                    return

    def _redirect(self, tick, pair, node, pc, action, missing):
        if node.pc != pc:
            self.production_role_events.append(dict(tick=tick, pair=pair, kind="redirect",
                                                    before_pc=node.pc, pc=pc, action=action,
                                                    missing=missing))
            node.pc = pc

    def _instr_loop(self, tick, order):
        for pair, contract in self.production_contracts.items():
            self._dispatch_obligations(tick, pair, contract)
        super()._instr_loop(tick, order)

    def _prune_relation_state(self, tick):
        super()._prune_relation_state(tick)
        for pair, contract in list(self.production_contracts.items()):
            parent, child = (self.nodes.get(uid) for uid in pair)
            if parent and child and parent.child == child.uid and child.parent == parent.uid:
                if not child.live:
                    continue
                matches = [address for address, value in contract["cells"] if child.mem[address] == value]
                self.production_role_events.append(dict(tick=tick, pair=pair, kind="birth",
                                                        matching_cells=matches))
            del self.production_contracts[pair]

    def profile_record(self):
        profile = super().profile_record()
        profile["witnessed_production_roles"] = (
            "in a recursive production starting with READ, derive distinct native alloc, read, "
            "write and seal obligations from actual transaction slots and satisfy them via "
            "native supply and scoped writes"
        )
        return profile
