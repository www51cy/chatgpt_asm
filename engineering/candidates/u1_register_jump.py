"""Independent U1 candidate, not a frozen-profile alias.

Change only relative JUMP's target: use the existing register as the high trit.
The same instruction slot, actual fetch/lease, memory, state law, capacity,
TTL, resource rules and all non-JUMP dispatch are inherited. No address/UID
special case, extra relation, learned function or observer-driven decision.
"""
from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.isa import decode_code
from engineering.candidates.register_jump import jump_target

PROFILE = "U1/G14-J/register-relative-jump-v1"


class RegisterRelativeJumpPool(BootstrapPool):
    def profile_record(self):
        record = super().profile_record()
        record.update(parent_profile=record["profile"], profile=PROFILE,
                      configuration_matches_defaults=False,
                      jump_semantics="pc+1+arg+9*reg_mod11;None=0")
        return record

    def _instr_loop(self, t, order):
        if not (self.relative_flow and self.local_next and self.normalize_operands
                and self.soft_failures and not self.pair_only):
            raise RuntimeError("candidate only supports the inherited dispatch configuration")
        for uid in order:
            n = self.nodes.get(uid)
            eligible = bool(n and n.live and not n.halt and not n.fault and 0 <= n.pc < 11)
            # This pre-read is pure, not a fetch. All actual non-JUMP fetches
            # and dispatch remain in the inherited implementation.
            if not eligible or decode_code(n.mem[48+4*n.pc:52+4*n.pc])[0] != 8:
                super()._instr_loop(t, [uid])
                continue
            pc, ptr, reg = n.pc, n.ptr, n.reg
            op, arg = decode_code(self._fetch_code(n, pc))
            if op != 8:
                raise RuntimeError("JUMP dispatch identity changed")
            self.active_steps[uid] += 1
            n.pc = jump_target(pc, arg, reg)
            self.flow_events.append(dict(tick=t, uid=uid, op=op, arg=arg,
                pc=pc, ptr=ptr, next_pc=n.pc, next_ptr=n.ptr, fault=n.fault,
                jump_reg=reg, base_next_pc=(pc+1+arg)%11))
