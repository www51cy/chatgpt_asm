"""Independent U1 candidate: combine a single self-write alias with its old value.

Only the original raw word ``0221`` (op2, raw_arg 7 -> the self alias) changes:
its stored value goes from ``reg`` to ``(old + reg) % 3`` where ``old`` is the
actual previous trit at the target address. Every other raw word, every other
write alias, all non-WRITE dispatch, memory/state law, capacity, TTL, resources,
birth guards and gate behaviour are the inherited frozen base.

This is a candidate *engine*, not an alias of the frozen native profile. It
intercepts one instruction inside ``_instr_loop`` (the same minimal pattern the
§60 register-relative-jump candidate used for op8) and reproduces the inherited
bookkeeping for that instruction at the real write point. The combination value
itself is taken from the pure algebra ``self_write_combine.write_value`` so the
differential proof can force it back to ``reg`` and recover the frozen base
byte-for-byte.
"""
from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.isa import decode_code
from engineering.candidates.self_write_combine import write_value

PROFILE = "U1/G14-J/self-write-combine-v1"

# raw word "0221": op = 3*0 + 2 = 2 (WRITE); raw_arg = 3*2 + 1 = 7 (self alias)
COMBINE_RAW_ARG = 7


class SelfWriteCombinePool(BootstrapPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        # observation-only ledger (list -> covered as a runtime ledger). It is
        # never read back by the dynamics.
        self.combine_writes = []

    def profile_record(self):
        record = super().profile_record()
        record.update(
            parent_profile=record["profile"], profile=PROFILE,
            configuration_matches_defaults=False,
            self_write_semantics="raw0221_self: new=(old+reg)%3; all other raw words assigned",
        )
        return record

    # ------------------------------------------------------------------ helpers
    def _require_inherited_dispatch(self):
        # The manual replay below reproduces exactly this inherited configuration.
        if not (self.relative_flow and self.local_next and self.normalize_operands
                and self.soft_failures and not self.pair_only):
            raise RuntimeError("candidate only supports the inherited dispatch configuration")
        if self.mode != "repair":
            raise RuntimeError("self-write combination is defined only for repair mode")

    @staticmethod
    def _raw_word(n, pc):
        return "".join(str(v) for v in n.mem[48 + 4 * pc:52 + 4 * pc])

    # -------------------------------------------------------------- write point
    def _combine_self_write(self, t, uid, n, code):
        """Reproduce the inherited op2/self instruction with value=(old+reg)%3.

        The bookkeeping mirrors, for this one instruction, the layers the
        inherited chain would run: Pool.write + selfwrites_all + provenance + pc,
        TraceCombined.observe trace/copy_checks, ValidatedCopyLeases validated.
        """
        op, arg = decode_code(code)
        if not (op == 2 and arg == 1):
            raise RuntimeError("dispatch identity changed at combine slot")

        pc, ptr, reg, child = n.pc, n.ptr, n.reg, n.child          # pre-step snapshot
        raw_word = self._raw_word(n, pc)                           # original word, pre-write
        old = n.mem[ptr]
        if type(old) not in (int,) or old not in (0, 1, 2):
            # A live node's own memory is always filled; None here would be a bug.
            raise RuntimeError("live self-write target is not a real trit")
        source = self.reg_source.get(uid)                          # same as observe()
        before_len = len(self.provenance)

        # --- Pool._instr_loop op2 body (repair / self), value substituted ---
        self.active_steps[uid] += 1
        value = write_value(COMBINE_RAW_ARG, old, reg)
        n.mem[ptr] = value
        self.selfwrites_all.append({
            'tick': t, 'writer': uid, 'ptr': ptr, 'old': old, 'new': value,
            'changed': int(old != value), 'reg': reg, 'pc': pc,
            'band': 'program' if ptr >= 48 else 'content'})
        if ptr >= 48:
            self.provenance.append({
                'tick': t, 'writer': uid, 'recipient': n.uid,
                'generation': n.gen, 'ptr': ptr, 'old': old, 'new': value,
                'source': 'TEST x5', 'source_value': reg, 'instruction_pc': pc,
                'selfwrite': 1, 'changed': int(old != value)})
        n.pc += 1

        # --- TraceCombined.observe post-yield for this uid ---
        for e in self.provenance[before_len:]:
            self.copy_checks.append(dict(
                tick=t, writer=uid, pc=pc, ptr=ptr, recipient=e['recipient'],
                actual_read=bool(source and source['op'] == 1
                                 and source['ptr'] == ptr and source['value'] == reg),
                source=source))
        self.trace.append(dict(tick=t, uid=uid, pc=pc, op=op, arg=arg,
                               ptr=ptr, reg=reg, child=child))

        # --- ValidatedCopyLeases post-instruction ---
        for e in self.copy_checks[self.checked:]:
            if e['actual_read'] and e['writer'] != e['recipient']:
                self.validated.add((e['writer'], e['recipient']))
        self.checked = len(self.copy_checks)

        # --- candidate observation record (never feeds dynamics) ---
        self.combine_writes.append(dict(
            tick=t, uid=uid, raw_word=raw_word, raw_arg=COMBINE_RAW_ARG,
            old=old, entry_reg=reg,
            reg_source=None if source is None else dict(source),
            value=value, target_uid=n.uid, ptr=ptr, pc=pc))
        self.max_nodes = max(self.max_nodes, len(self.nodes))

    # ----------------------------------------------------------------- dispatch
    def _instr_loop(self, t, order):
        self._require_inherited_dispatch()
        for uid in order:
            n = self.nodes.get(uid)
            eligible = bool(n and n.live and not n.halt and not n.fault
                            and 0 <= n.pc < 11)
            # pure pre-read: not a fetch, no side effect. Only a *legal* raw7
            # self-write is intercepted; illegal holes/guards fall through to the
            # inherited implementation unchanged.
            target = False
            if eligible:
                op, raw_arg = decode_code(n.mem[48 + 4 * n.pc:52 + 4 * n.pc])
                target = (op == 2 and raw_arg == COMBINE_RAW_ARG
                          and n.ptr < len(n.mem) and n.reg is not None)
            if not target:
                super()._instr_loop(t, [uid])
                continue
            code = self._fetch_code(n, n.pc)   # one real fetch; lease set update is idempotent
            self._combine_self_write(t, uid, n, code)
