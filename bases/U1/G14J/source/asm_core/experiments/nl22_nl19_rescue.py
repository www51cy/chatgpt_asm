"""Replay rare value-changing witnesses from tick zero and rescue the operand."""
from concurrent.futures import ProcessPoolExecutor

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl19_recursive_witness import FIRST, LATE, Witness, fanout
from asm_core.experiments.nl22_nl19_joint_causality import (
    ADDRESS, BIRTH, END, PREFIX, READ, ROOT, UID,
)

CASES = (("22222", None), ("22222", 0), ("11011", None), ("11011", 1),
         ("11211", None), ("11211", 1))


def replay(case):
    assignment, replacement = case
    pool = Witness(operand=(READ, replacement) if replacement is not None else None)
    for tick in range(END):
        pool.step(tick)
        if tick == BIRTH:
            assert any(e[:4] == ("BIRTH", BIRTH, 10, UID) for e in pool.events)
            node = pool.nodes[UID]
            assert tuple(node.mem[a] for a in FIRST) == (2,) * 5
            for address, value in zip(FIRST, assignment):
                node.mem[address] = int(value)
        if tick == READ:
            operand = pool.operands[READ][ADDRESS]
            source = pool.reg_source[UID]
            assert (source["tick"], source["pc"], source["op"], source["ptr"]) == (READ, 6, 1, ADDRESS)
            effective = source["value"]
    birth, writes = fanout(pool, LATE)
    return dict(run_id=f"replay_{assignment}_{replacement}", tick=READ, uid=UID,
                assignment=assignment, read_before_override=operand,
                read_override=replacement, executed_value=effective,
                seal=birth[1] if birth else None, retained_fanout=len(writes),
                nonidentity_fanout=sum(a != ADDRESS for a in writes),
                retained_addresses="|".join(map(str, sorted(writes))),
                tape_sha=pool.input_tape_sha256, observed_through=END - 1)


def main():
    with ProcessPoolExecutor(max_workers=6) as executor:
        rows = list(executor.map(replay, CASES))
    assert [(r["executed_value"], r["seal"], r["retained_fanout"]) for r in rows[::2]] == [
        (1, 125246, 17), (0, 124625, 1), (0, None, 0)]
    write_bundle(ROOT, dict(
        runs=[dict(run_id=r["run_id"], tape_sha=r["tape_sha"], observed_through=END - 1,
                   birth_material_edit=r["assignment"] != "22222",
                   operand_edit=r["read_override"] is not None) for r in rows],
        tables={"results": dict(columns=list(rows[0]), rows=rows)}), prefix=PREFIX + "rescue_")


if __name__ == "__main__":
    main()
