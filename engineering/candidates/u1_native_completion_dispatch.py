"""Use ordinary slots to satisfy the last obligations of a witnessed writer."""

from asm_core._bootstrap.constants import N
from asm_core._bootstrap.isa import PROGRAM_BASE, decode_instruction

from .u1_effective_source_inheritance import effective_source_address
from .u1_read_delivery_scope import ReadDeliveryScopePool


class NativeCompletionDispatchPool(ReadDeliveryScopePool):
    """Matched counterfactual. The next native instruction may be redirected."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.read_scope_pair = []
        self.completion_dispatch_events = []

    def _dispatch_completion(self, tick):
        pair = tuple(self.read_scope_pair)
        contract = self.writer_handoffs.get(pair)
        if contract is None or pair[0] not in self.delivery_stride:
            return
        parent, child = (self.nodes.get(uid) for uid in pair)
        if (parent is None or child is None or not parent.live or parent.halt or parent.fault
                or child.live or parent.child != child.uid or child.parent != parent.uid
                or not self.normalize_operands or not 0 <= parent.ptr < N):
            return

        base, word = contract["base"], contract["word"]
        missing = [cell for cell, value in enumerate(child.mem) if value is None]
        if any(not base <= cell < base + len(word) for cell in missing):
            return
        if any(child.mem[base + i] not in (None, trit) for i, trit in enumerate(word)):
            return
        obligations = [[cell, word[cell - base]] for cell in missing]

        if not missing:
            for pc in sorted(self.witnessed_child_seals.get(pair, ())):
                if decode_instruction(parent.mem, pc)[0] == 4:
                    self._redirect(tick, pair, parent, pc, "seal", obligations)
                    return
            return

        writer_pc = (base - PROGRAM_BASE) // 4
        op, arg = decode_instruction(parent.mem, writer_pc)
        if op != 2 or arg % 2:
            return
        demand = {trit for _, trit in obligations}
        source = self.reg_source.get(parent.uid)
        if source and source["value"] == parent.reg and parent.reg in demand:
            address = effective_source_address(dict(writer=parent.uid, source=source), self.trace)
            if address is not None:
                self._redirect(tick, pair, parent, writer_pc, "write", obligations,
                               address=address, source=source.copy())
                return

        for pc in range((N - PROGRAM_BASE) // 4):
            op, arg = decode_instruction(parent.mem, pc)
            if op not in (1, 6):
                continue
            address = arg if op == 6 and arg < 8 else parent.ptr
            value = parent.mem[address]
            if value in demand:
                self._redirect(tick, pair, parent, pc, "read", obligations,
                               address=address, op=op, preview=value)
                return

    def _redirect(self, tick, pair, parent, pc, action, obligations, **evidence):
        if parent.pc != pc:
            self.completion_dispatch_events.append(dict(
                tick=tick, pair=pair, before_pc=parent.pc, pc=pc, action=action,
                obligations=obligations, **evidence,
            ))
            parent.pc = pc

    def _instr_loop(self, tick, order):
        self._dispatch_completion(tick)
        super()._instr_loop(tick, order)

    def profile_record(self):
        profile = super().profile_record()
        profile["native_completion_dispatch"] = (
            "with only witnessed writer cells missing, dispatch existing READ/LOAD then "
            "existing child WRITE using authenticated native supply; dispatch an observed "
            "SEAL only after complete material; no new slot or direct material writes"
        )
        return profile
