"""Trace the natural child construction after the UID1 joint-seal witness."""
from collections import Counter, defaultdict
from pathlib import Path

from asm_core import BootstrapPool
from asm_core._bootstrap.isa import decode_code
from asm_core.csv_export import write_bundle
from asm_core.tests.reproduce_d12 import SEED, build_tape, coverage

PULSE, BIRTH, ALLOCATION, UID = 15146, 15170, 15724, 3
RUN = "pulse15146_u03b2"


class Probe(BootstrapPool):
    actor = UID
    track_start = BIRTH

    def __init__(self, tape):
        super().__init__(SEED, input_tape=tape, budget=len(tape), capacity=3,
                         ttl=40000, input_law="widened")
        self.writes = []
        self.stops = []

    def _instr_loop(self, tick, order):
        if tick < self.track_start:
            return super()._instr_loop(tick, order)
        for uid in order:
            if uid != self.actor:
                super()._instr_loop(tick, [uid])
                continue
            node = self.nodes[uid]
            child = self.nodes.get(node.child)
            pc, ptr, reg = node.pc, node.ptr, node.reg
            eligible = node.live and not node.halt and not node.fault and 0 <= pc < 11
            code = self._fetch_code(node, pc) if eligible else None
            write = (code is not None and decode_code(code) == (2, 0) and child
                     and 0 <= ptr < 92 and reg is not None)
            source = self.reg_source.get(uid) or {}
            old = child.mem[ptr] if write else None
            before = node.halt, node.fault
            super()._instr_loop(tick, [uid])
            if write:
                assert child.mem[ptr] == reg
                self.writes.append(dict(run_id=RUN, tick=tick, uid=child.uid, address=ptr,
                                        pc=pc, value=reg, previous=old,
                                        source_tick=source.get("tick"), source_op=source.get("op"),
                                        source_address=source.get("ptr") if source.get("op") == 1 else None))
            if (node.halt, node.fault) != before:
                self.stops.append(dict(run_id=RUN, tick=tick, uid=uid, pc=pc,
                                       halted=node.halt, fault=node.fault,
                                       word="".join(map(str, code)) if code else None))


def main():
    tape = build_tape()
    assert tape[PULSE] == "A"
    tape = tape[:PULSE] + "β" + tape[PULSE + 1:]
    pool = Probe(tape)
    for tick in range(len(tape)):
        pool.step(tick)
        if not any(node.live for node in pool.nodes.values()):
            break
    birth = next(e for e in pool.events if e[:4] == ("BIRTH", BIRTH, 1, UID))
    assert coverage(pool, UID, 1, BIRTH, birth[-1]) == 44
    allocations = [e for e in pool.events if e[0] == "ALLOC" and e[2] == UID]
    assert len(allocations) == 1 and allocations[0][1] == ALLOCATION
    child = allocations[0][3]
    births = [e for e in pool.events if e[0] == "BIRTH" and e[2] == UID]
    assert not births
    by_address = defaultdict(list)
    for w in pool.writes:
        assert w["uid"] == child
        by_address[w["address"]].append(w)
    checked = {(c["tick"], c["ptr"]) for c in pool.copy_checks if c["writer"] == UID
               and c["recipient"] == child and c["actual_read"]}
    assert checked <= {(w["tick"], w["address"]) for w in pool.writes}
    rows = []
    for address in range(92):
        writes = by_address[address]
        last = writes[-1] if writes else None
        rows.append(dict(run_id=RUN, tick=tick, uid=child, address=address,
                         writes=len(writes), first_write=writes[0]["tick"] if writes else None,
                         last_write=last["tick"] if last else None,
                         last_source_tick=last["source_tick"] if last else None,
                         verified_writes=sum((w["tick"], address) in checked for w in writes),
                         final_observed_write_verified=bool(last and (last["tick"], address) in checked)))
    attempts = Counter()
    for w in pool.writes:
        if w["address"] < 48 and w["source_op"] in (1, 6):
            attempts[w["source_tick"], w["address"]] += 1
    group_sizes = Counter(source for source, _ in attempts)
    trace = [e for e in pool.trace if e["uid"] == UID and e["tick"] >= ALLOCATION]
    flows = [e for e in pool.flow_events if e["uid"] == UID and e["tick"] >= ALLOCATION]
    selected = {e["next_ptr"] for e in flows if e["op"] == 3}
    final_fetch = max((e["tick"] for e in trace + flows), default=None)
    summary = dict(run_id=RUN, tape_sha=pool.input_tape_sha256, uid3_birth=BIRTH,
                   allocation=ALLOCATION, child_uid=child, last_tick=tick, last_fetch=final_fetch,
                   next_selected_addresses=len(selected), writes=len(pool.writes),
                   distinct_written_addresses=sum(bool(r["writes"]) for r in rows),
                   written_content=sum(bool(r["writes"]) and r["address"] < 48 for r in rows),
                   written_program=sum(bool(r["writes"]) and r["address"] >= 48 for r in rows),
                   distinct_ever_verified=sum(bool(r["verified_writes"]) for r in rows),
                   final_observed_verified=sum(r["final_observed_write_verified"] for r in rows),
                   seal_fetches=sum(e["op"] == 4 for e in trace),
                   fanout_groups=sum(n >= 2 for n in group_sizes.values()),
                   halt_transitions=sum(r["halted"] for r in pool.stops),
                   fault_transitions=sum(r["fault"] for r in pool.stops), births=len(births))
    tables = {"addresses": rows, "writes": pool.writes, "stops": pool.stops}
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=[summary], tables={
        name: dict(columns=list(data[0]) if data else ["run_id", "tick", "uid"], rows=data)
        for name, data in tables.items()}), prefix="uid1_joint_seal_successor_")


if __name__ == "__main__":
    main()
