"""Observed B103 execution and explicitly declared retrospective interventions."""
from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from .arms import GatedPool
from .constants import K, N
from .isa import decode_code
from .state import candidate_step, reference_step

NODE_STATE_FIELDS = ("uid", "parent", "gen", "born", "live", "pc", "ptr", "reg",
                     "child", "halt", "fault")


def digits(values: Iterable[int]) -> str:
    return "".join(map(str, values))


@dataclass(frozen=True)
class ContentPatch:
    tick: int
    uid: int
    pc: int
    before: tuple[int, ...]
    after: tuple[int, ...]
    offset: int = 0

    def __post_init__(self):
        if (type(self.tick) is not int or self.tick < 0
                or type(self.uid) is not int or self.uid < 0
                or type(self.pc) is not int or not 0 <= self.pc < K
                or type(self.offset) is not int or self.offset < 0):
            raise ValueError("invalid content patch coordinates")
        before, after = tuple(self.before), tuple(self.after)
        if (not before or len(before) != len(after) or self.offset + len(before) > 48
                or any(type(v) is not int or v not in (0, 1, 2) for v in before + after)):
            raise ValueError("content patch requires equal-length trit bands within content")
        object.__setattr__(self, "before", before)
        object.__setattr__(self, "after", after)


@dataclass(frozen=True)
class GateVeto:
    ordinal: int
    tick: int
    uid: int
    pc: int
    address: int
    old: int
    new: int
    state_sha256: str

    def __post_init__(self):
        fields = (self.ordinal, self.tick, self.uid, self.pc, self.address, self.old, self.new)
        if (any(type(v) is not int or v < 0 for v in fields) or self.pc >= K
                or not 48 <= self.address < N or self.old > 2 or self.new > 2
                or self.old == self.new or not isinstance(self.state_sha256, str)
                or len(self.state_sha256) != 64
                or any(c not in "0123456789abcdef" for c in self.state_sha256)):
            raise ValueError("invalid gate veto identity")


class ObservedPool(GatedPool):
    """A gated world with passive traces and optional, logged interventions."""

    def __init__(self, founders, *, patch: ContentPatch | None = None,
                 veto: GateVeto | None = None, snapshot_ticks: Iterable[int] = (), **kwargs):
        super().__init__(founders, **kwargs)
        self.snapshot_ticks = frozenset(snapshot_ticks)
        if any(type(tick) is not int or tick < 0 for tick in self.snapshot_ticks):
            raise ValueError("snapshot ticks must be non-negative integers")
        self.pre_gate_states = {}
        self.patch = patch
        self.veto = veto
        self.applied_patch = None
        self.patch_checkpoint = None
        self.applied_veto = None
        self.completed = False
        self.exec_states = []
        self.read_events = []
        self.value_writes = []
        self.next_events = []
        self.progress_events = []
        self.hist = {uid: dict(alloc_tick=-1) for uid in self.nodes}
        self.origins = {uid: [f"founder:{uid}:{address}" for address in range(N)]
                        for uid in self.nodes}
        self.register_origins = dict.fromkeys(self.nodes)
        self.mutation_tags = set()
        self.write_index = 0

    @property
    def intervened(self) -> bool:
        return any(action is not None for action in
                   (self.patch, self.veto, self.applied_patch, self.applied_veto))

    @property
    def uses_frozen_law(self) -> bool:
        return self.step_fn is candidate_step or self.step_fn is reference_step

    def _update_states(self, t: int) -> None:
        super()._update_states(t)
        for uid, node in self.nodes.items():
            if node.live:
                self.origins[uid][:48] = [f"dynamics:{t}:{uid}:{i}" for i in range(48)]

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256,
                   would_commit) -> bool:
        if self.veto is None or ordinal != self.veto.ordinal:
            return False
        actual = GateVeto(ordinal, tick, uid, pc, address, old, new, state_sha256)
        if actual != self.veto or address < 48 or old == new or not would_commit:
            raise ValueError(f"gate veto identity mismatch or ineffective target: {actual}")
        self.applied_veto = actual
        return True

    def _step(self, t: int) -> None:
        super()._step(t)
        if self.veto is not None and t == self.veto.tick and self.applied_veto is None:
            raise ValueError("gate veto target did not fire at its declared tick")

    def run(self) -> ObservedPool:
        if any(action is not None and not 0 <= action.tick < self.budget
               for action in (self.patch, self.veto)):
            raise ValueError("intervention tick is outside the run budget")
        super().run()
        self.completed = True
        return self

    def instruction_order(self, t: int) -> list[int]:
        if t in self.snapshot_ticks:
            self.pre_gate_states[t] = tuple(
                (tuple(getattr(node, name) for name in NODE_STATE_FIELDS), tuple(node.mem))
                for _, node in sorted(self.nodes.items())
            )
        if self.patch is not None and self.patch.tick == t:
            patch = self.patch
            node = self.nodes.get(patch.uid)
            band = slice(patch.offset, patch.offset + len(patch.before))
            if (node is None or not node.live or node.halt or node.fault
                    or node.pc != patch.pc or tuple(node.mem[band]) != patch.before):
                raise ValueError("content patch checkpoint mismatch")
            self.patch_checkpoint = dict(ptr=node.ptr, child=node.child,
                                         program=digits(node.mem[48:]))
            node.mem[band] = patch.after
            for offset, (old, new) in enumerate(zip(patch.before, patch.after), patch.offset):
                if old != new:
                    self.origins[patch.uid][offset] = f"external-content:{t}:{patch.uid}:{offset}"
            self.applied_patch = patch
        start = len(self.generic_writes)
        order = super().instruction_order(t)
        for ordinal in range(start, len(self.generic_writes)):
            event = self.generic_writes[ordinal]
            if event["changed"]:
                uid, address = event["uid"], event["address"]
                token = f"content-rule:{t}:{uid}:{ordinal}"
                self.origins[uid][address] = token
                if address >= 48:
                    self.mutation_tags.add(token)
        return order

    def _instr_loop(self, t: int, order: Iterable[int]) -> None:
        super()._instr_loop(t, self._observe_instructions(t, order))

    def _observe_instructions(self, t: int, order: Iterable[int]) -> Iterator[int]:
        # The core consumes one uid at a time. Observe exactly before and after its
        # slot, including instructions that fault or reclaim the executing node.
        for uid in order:
            node = self.nodes.get(uid)
            if (node is None or not node.live or node.halt or node.fault
                    or not 0 <= node.pc < K):
                yield uid
                continue
            pc, ptr, reg, child = node.pc, node.ptr, node.reg, node.child
            offset = 48 + 4 * pc
            code = self._fetch_code(node, pc) if hasattr(self, "_fetch_code") else node.mem[offset:offset + 4]
            op, arg = decode_code(code)
            mutations = [(address, self.origins[uid][address])
                         for address in range(offset, offset + 4)
                         if self.origins[uid][address] in self.mutation_tags]
            program = digits(node.mem[48:])
            target = self.nodes.get(child) if arg == 0 else node
            old = target.mem[ptr] if op == 2 and target is not None and ptr < N else None
            nextid = self.nextid
            yield uid
            after = self.nodes.get(uid)
            self.exec_states.append(dict(
                tick=t, uid=uid, gen=node.gen, pc=pc, op=op, arg=arg,
                code=digits(code), program=program,
                fetched_mutation_tokens=[token for _, token in mutations],
                fetched_mutation_addresses=[address for address, _ in mutations],
                ptr_before=ptr, reg_before=reg, child_before=child,
                ptr_after=after.ptr if after else None,
                reg_after=after.reg if after else None,
                child_after=after.child if after else None))
            if self.nextid != nextid:
                self.origins[nextid] = [None] * N
                self.register_origins[nextid] = None
                self.hist[nextid] = dict(alloc_tick=t)
            if op in (1, 6):
                address = arg if op == 6 and arg <= 7 else ptr
                if 0 <= address < N:
                    origin = self.origins[uid][address]
                    self.register_origins[uid] = origin
                    self.read_events.append(dict(tick=t, uid=uid, pc=pc,
                        kind="READ" if op == 1 else "TEST", address=address,
                        value=node.reg, origin=origin))
            elif op == 2 and not node.fault:
                value = target.mem[ptr]
                source = self.register_origins[uid]
                origin = source
                if arg == 1 and old != value and ptr >= 48:
                    origin = f"mutation:{t}:{uid}:{self.write_index}"
                    self.write_index += 1
                    self.mutation_tags.add(origin)
                if old != value or arg == 0:
                    self.origins[target.uid][ptr] = origin
                self.value_writes.append(dict(tick=t, writer=uid, recipient=target.uid,
                                              pc=pc, address=ptr, value=value,
                                              source_token=source, new_cell=int(old is None),
                                              committed_token=self.origins[target.uid][ptr]))
                if arg == 0:
                    self.progress_events.append(dict(tick=t, writer=uid, child=target.uid,
                        address=ptr, value=value, new_cell=int(old is None),
                        progress_after=sum(value is not None for value in target.mem),
                        origin_token=str(self.origins[target.uid][ptr])))
            elif (op, arg) == (3, 0):
                self.next_events.append(dict(kind="NEXT0", tick=t, actor=uid, pc=pc,
                                             recipient=child, address=ptr, value=node.ptr,
                                             source_token="", new_cell=""))
