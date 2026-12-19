"""§63 candidate v2: insert the write-point override immediately before Pool.
Source-derived _instr_loop from frozen Pool blob 3977419428dd35781f2e7ff950044406332961ae.
No original source is modified. All native dispatch wrappers remain in the MRO.
The only source splice is the raw0221 value selection and observation record.
This is unvalidated engineering until real-engine fixtures and D pass.
"""
from __future__ import annotations
from typing import Iterable
from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.pool import Pool
from asm_core._bootstrap.constants import N
from asm_core._bootstrap.node import Node
from asm_core._bootstrap.isa import decode_code
from engineering.candidates.self_write_combine import write_value

PROFILE = "U1/G14-J/self-write-combine-v2"


class CombineWritePoint(Pool):
    def _instr_loop(self, t: int, order: Iterable[int]) -> None:
        for uid in order:
            if uid not in self.nodes:
                continue
            u = self.nodes[uid]
            if not u.live or u.halt or u.fault:
                continue
            if not 0 <= u.pc < 11:
                u.fault = True
                self.faults += 1
                continue
            self.active_steps[uid] += 1
            opcell = 48 + 4 * u.pc
            code = self._fetch_code(u, u.pc) if hasattr(self, "_fetch_code") else tuple(u.mem[opcell:opcell + 4])
            op, arg = decode_code(code)
            if op == 0:  # ALLOC
                self.allocation_attempts += 1
                if len(self.nodes) >= self.capacity:
                    self.denials += 1
                    continue
                j = self.nextid
                self.nextid += 1
                self.nodes[j] = Node(j, uid, u.gen + 1, [None] * N, t, live=False)
                u.child = j
                u.pc += 1
                self.events.append(('ALLOC', t, uid, j))
                pa = self.parent_map[uid]
                self.parent_map[j] = (uid, pa[1], pa[2] + 1)
                if hasattr(self, 'alloc_band'):
                    self.alloc_band[j] = tuple(u.mem[48:])
            elif op == 1:  # READ
                if u.ptr >= N:
                    u.fault = True
                    self.faults += 1
                    continue
                u.reg = self._read_value(u) if hasattr(self, "_read_value") else u.mem[u.ptr]
                u.pc += 1
            elif op == 2:  # WRITE child(arg0) / self(arg1)
                if u.ptr >= N or u.reg is None:
                    u.fault = True
                    self.faults += 1
                    continue
                if arg == 0:
                    if u.child not in self.nodes:
                        u.fault = True
                        self.faults += 1
                        continue
                    target = self.nodes[u.child]
                elif arg == 1:
                    target = u
                else:
                    u.fault = True
                    self.faults += 1
                    continue
                before = target.mem[u.ptr]
                value = u.reg
                if arg == 1 and self.mode == 'disabled':
                    value = before
                if arg == 1 and self.mode == 'wrong_value':
                    value = (u.reg + 1) % 3
                combining = (arg == 1 and self.mode == 'repair'
                             and tuple(u.mem[opcell:opcell + 4]) == (0, 2, 2, 1))
                if combining:
                    value = write_value(7, before, u.reg)
                target.mem[u.ptr] = value
                if combining:
                    source = self.reg_source.get(uid)
                    self.combine_writes.append(dict(
                        tick=t, uid=uid, raw_word='0221', raw_arg=7,
                        old=before, entry_reg=u.reg,
                        reg_source=None if source is None else dict(source),
                        value=value, target_uid=target.uid, ptr=u.ptr, pc=u.pc))
                if arg == 1:
                    self.selfwrites_all.append({
                        'tick': t, 'writer': uid, 'ptr': u.ptr, 'old': before,
                        'new': value, 'changed': int(before != value),
                        'reg': u.reg, 'pc': u.pc,
                        'band': 'program' if u.ptr >= 48 else 'content'})
                if u.ptr >= 48:
                    self.provenance.append({
                        'tick': t, 'writer': uid, 'recipient': target.uid,
                        'generation': u.gen, 'ptr': u.ptr, 'old': before,
                        'new': value,
                        'source': 'TEST x5' if arg == 1 else 'READ at pointer',
                        'source_value': u.reg, 'instruction_pc': u.pc,
                        'selfwrite': int(arg == 1),
                        'changed': int(before != value)})
                u.pc += 1
            elif op == 3:  # NEXT
                if arg == 0:
                    u.ptr += 1
                    u.pc = 6 if u.ptr < N else 9
                elif arg == 2:
                    u.ptr = (sum(u.mem[i] * 3 ** i for i in range(5))) % N
                    u.pc += 1
                elif arg == 3:
                    u.ptr = 0
                    u.pc += 1
                else:
                    u.fault = True
                    self.faults += 1
            elif op == 4:  # SEAL
                ch = self.nodes.get(u.child)
                if ch is None or any(v is None for v in ch.mem):
                    u.fault = True
                    self.faults += 1
                    continue
                if ch.live:
                    self.events.append(('RESEAL_IGNORED', t, uid, ch.uid))
                    u.pc += 1
                    continue
                ch.live = True
                ch.born = t
                self.events.append(('BIRTH', t, uid, ch.uid, ch.gen,
                                    tuple(ch.mem[48:])))
                if hasattr(self, 'alloc_band') and ch.uid in self.alloc_band:
                    self.seal_band.append(
                        (ch.uid, self.alloc_band[ch.uid] == tuple(ch.mem[48:])))
                u.pc += 1
            elif op == 5:  # HALT
                u.halt = True
                if u.child in self.nodes and self.nodes[u.child].live:
                    self.events.append(('RECLAIM', t, uid))
                    del self.nodes[uid]
            elif op == 6:  # TEST/LOAD immediate address (arg<=7) or ptr
                address = arg if arg <= 7 else u.ptr
                if not 0 <= address < N:
                    u.fault = True
                    self.faults += 1
                    continue
                u.reg = u.mem[address]
                u.pc += 1
            elif op == 7:  # branch if reg==0 to arg
                hit = u.reg == 0
                self.branches.append((t, uid, hit, arg))
                u.pc = arg if hit else u.pc + 1
            elif op == 8:  # jump
                u.pc = arg
            else:
                u.fault = True
                self.faults += 1
        self.max_nodes = max(self.max_nodes, len(self.nodes))


class SelfWriteCombinePoolV2(BootstrapPool, CombineWritePoint):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        if not (self.mode == "repair" and self.relative_flow and self.local_next
                and self.normalize_operands and self.soft_failures and not self.pair_only
                and not self.boundary_flag):
            raise RuntimeError("unsupported inherited dispatch configuration")
        self.combine_writes = []

    def profile_record(self):
        record = super().profile_record()
        record.update(parent_profile=record["profile"], profile=PROFILE,
                      configuration_matches_defaults=False,
                      self_write_semantics="raw0221_self: new=(old+reg)%3; all other raw words assigned")
        return record
