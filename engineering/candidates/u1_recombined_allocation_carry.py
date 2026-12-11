"""Keep a repurposed native ALLOC available until its verified handoff."""

from asm_core._bootstrap.isa import decode_instruction

from .u1_organization_factorial import FactorialOrganizationPool


def opcode_cells(pc):
    start = 48 + 4 * pc
    return start, start + 1


class RecombinedAllocationCarryPool(FactorialOrganizationPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.allocator_carries = {}
        self.allocator_carry_events = []

    def _allocation_origin(self, parent, pc, tick):
        """Bind the added allocator to actual inherited material and reuse."""
        cells = opcode_cells(pc)
        birth = next(
            (e for e in reversed(self.events) if e[0] == "BIRTH" and e[3] == parent.uid),
            None,
        )
        if birth is None or list(birth[5][4 * pc:4 * pc + 2]) != [0, 1]:
            return None

        mutation = next(
            (e for e in reversed(self.generic_writes)
             if e["uid"] == parent.uid and birth[1] < e["tick"] <= tick and e["changed"]
             and e["address"] in cells),
            None,
        )
        if mutation is None:
            return None
        start = 4 * pc
        if (mutation["program_before"][start:start + 2] != "01"
                or mutation["program_after"][start:start + 2] != "00"):
            return None
        if not any(
            birth[1] < e["tick"] < mutation["tick"] and e["uid"] == parent.uid
            and e["pc"] == pc and e["op"] == 1 for e in self.trace
        ):
            return None

        incoming = {
            e["ptr"]: e for e in self.copy_checks
            if e["writer"] == birth[2] and e["recipient"] == parent.uid
            and e["tick"] <= birth[1] and e["ptr"] in cells
        }
        receipts = [incoming.get(address) for address in cells]
        if any(e is None or not e["actual_read"] for e in receipts):
            return None
        if [e["source"]["value"] for e in receipts] != [0, 1]:
            return None
        roles = {(e["source"]["pc"], e["pc"]) for e in receipts}
        if len(roles) != 1:
            return None
        read_pc, write_pc = next(iter(roles))
        if len({pc, read_pc, write_pc}) != 3:
            return None
        if not self._source_consumer_present(parent, read_pc, write_pc):
            return None
        return {
            "pc": pc, "read_pc": read_pc, "write_pc": write_pc,
            "birth_tick": birth[1], "mutation_tick": mutation["tick"],
            "incoming_writes": [e["tick"] for e in receipts],
            "missing": list(cells),
        }

    @staticmethod
    def _source_consumer_present(parent, read_pc, write_pc):
        operation, argument = decode_instruction(parent.mem, write_pc)
        return (decode_instruction(parent.mem, read_pc)[0] == 1
                and operation == 2 and argument % 2 == 0)

    def _still_applicable(self, key, record):
        parent = self.nodes.get(key[0])
        child = self.nodes.get(key[1])
        return (
            parent is not None and parent.live and child is not None and not child.live
            and parent.child == child.uid and child.parent == parent.uid
            and decode_instruction(parent.mem, record["pc"])[0] == 0
            and self._source_consumer_present(parent, record["read_pc"], record["write_pc"])
            and not all(cell is not None for cell in child.mem)
        )

    def _prune_allocator_carries(self, tick):
        for key, record in list(self.allocator_carries.items()):
            if not self._still_applicable(key, record):
                del self.allocator_carries[key]
                self.allocator_carry_events.append(dict(tick=tick, kind="release", pair=key, reason="state"))

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
        if super()._veto_gate(ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
            return True
        parent = self.nodes.get(uid)
        if parent is None or not would_commit or old == new:
            return False
        key = uid, parent.child
        record = self.allocator_carries.get(key)
        if record and address in opcode_cells(record["pc"]) and self._still_applicable(key, record):
            self.allocator_carry_events.append(dict(
                tick=tick, kind="block", pair=key, address=address, old=old, new=new,
                digest=state_sha256,
            ))
            return True
        return False

    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                parent = self.nodes.get(uid)
                pc = parent.pc if parent is not None else -1
                origin = None
                if (
                    parent and parent.live and not parent.halt and not parent.fault
                    and parent.child == -1 and 0 <= pc < 11
                    and decode_instruction(parent.mem, pc)[0] == 0
                ):
                    origin = self._allocation_origin(parent, pc, tick)
                event_offset, check_offset = len(self.events), len(self.copy_checks)
                yield uid
                if origin is not None and self.nodes.get(uid) is parent:
                    key = uid, parent.child
                    if (any(tuple(e[:4]) == ("ALLOC", tick, *key) for e in self.events[event_offset:])
                            and self._still_applicable(key, origin)):
                        self.allocator_carries[key] = origin
                        self.allocator_carry_events.append(dict(
                            tick=tick, kind="grant", pair=key, pc=pc,
                            read_pc=origin["read_pc"], write_pc=origin["write_pc"],
                            birth_tick=origin["birth_tick"], mutation_tick=origin["mutation_tick"],
                            incoming_writes=origin["incoming_writes"],
                        ))
                for check in self.copy_checks[check_offset:]:
                    key = check["writer"], check["recipient"]
                    record = self.allocator_carries.get(key)
                    address = check["ptr"]
                    if record is None or address not in opcode_cells(record["pc"]):
                        continue
                    child = self.nodes.get(check["recipient"])
                    verified_zero = (check["actual_read"] and check["source"]["value"] == 0
                                     and child is not None and child.mem[address] == 0)
                    if verified_zero and address in record["missing"]:
                        record["missing"].remove(address)
                        self.allocator_carry_events.append(dict(
                            tick=tick, kind="verified", pair=key, address=address,
                            read_tick=check["source"]["tick"],
                        ))
                        if not record["missing"]:
                            del self.allocator_carries[key]
                            self.allocator_carry_events.append(dict(
                                tick=tick, kind="release", pair=key, reason="verified_opcode",
                            ))
                    elif not verified_zero and address not in record["missing"]:
                        record["missing"].append(address)
                        self.allocator_carry_events.append(dict(
                            tick=tick, kind="invalidate", pair=key, address=address,
                        ))
                self._prune_allocator_carries(tick)

        super()._instr_loop(tick, slots())

    def _step(self, tick):
        super()._step(tick)
        self._prune_allocator_carries(tick)

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/recombined-allocation-carry-v1",
            allocation_carry="keep actual repurposed ALLOC until both opcode trits are verified",
        )
        return profile
