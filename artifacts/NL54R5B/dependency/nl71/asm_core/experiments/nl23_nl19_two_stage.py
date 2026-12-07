"""Complete the early causal link and test the two-word control context of NL19."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from itertools import product

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import select_controls
from asm_core.experiments.nl15_full_state_panel_audit import restore_state, snapshot_state, state_sha
from asm_core.experiments.nl19_recursive_witness import EARLY, FIRST, LATE, Witness, fanout
from asm_core.experiments.nl22_nl19_joint_causality import ROOT

PREFIX = "nl23_nl19_two_stage_"
EARLY_BIRTH, LATE_BIRTH, END = 120351, 123211, 126000
EARLY_PRODUCTS = (0, 1, 2)
TARGETS = ((124069, 68, 1), (124070, 72, 2))
SUFFIX_AT = 124163
TEXTS = ("石桥下水声渐远，山坡上新叶摇动。", "窗外细雨停歇，小路上有人经过。")


def capture():
    pool = Witness()
    for tick in range(END):
        pool.step(tick)
        if tick == EARLY_BIRTH:
            early = deepcopy(snapshot_state(pool))
            material = tuple(pool.nodes[10].mem[:48])
        if tick == LATE_BIRTH:
            late = deepcopy(snapshot_state(pool))
        if tick in (EARLY[0], LATE[0]):
            if tick == EARLY[0]:
                early_sha = state_sha(snapshot_state(pool))
            else:
                late_sha = state_sha(snapshot_state(pool))
    assert pool.operands[EARLY[0]][2] == 2 and pool.operands[LATE[0]][8] == 1
    return pool, early, late, material, early_sha, late_sha


def _initialize(tape, early, late):
    global TAPE, EARLY_STATE, LATE_STATE
    TAPE, EARLY_STATE, LATE_STATE = tape, early, late


def actual_read(pool, link, pc):
    tick, uid, address, _ = link
    source = pool.reg_source.get(uid, {})
    if (source.get("tick"), source.get("pc"), source.get("op"), source.get("ptr")) == (
            tick, pc, 1, address):
        return source["value"]
    return None


def summarize(pool, link):
    birth, writes = fanout(pool, link)
    return dict(seal=birth[1] if birth else None, fanout=len(writes),
                nonidentity=sum(a != link[2] for a in writes),
                changed_nonidentity=sum(a != link[2] and w["old_value"] != w["write_value"]
                                        for a, w in writes.items()),
                destinations="|".join(map(str, sorted(writes))))


def early_case(case):
    name, addresses, values = case
    pool = restore_state(EARLY_STATE, TAPE)
    for address, value in zip(addresses, values):
        pool.nodes[10].mem[address] = value
    for tick in range(EARLY_BIRTH + 1, END):
        pool.step(tick)
        if tick == EARLY[0]:
            value = actual_read(pool, EARLY, 6)
            digest = state_sha(snapshot_state(pool)) if values == (2,) * 3 else None
    return dict(run_id=name, uid=10, tick=EARLY[0], assignment="".join(map(str, values)),
                locations="|".join(map(str, addresses)), operand=value, actual_event=value is not None,
                original_state_sha=digest, **summarize(pool, EARLY))


class InstructionEdits:
    """One-time diagnostic writes made only at the actor's execution boundary."""
    def __init__(self, pool, read, word5, word6):
        self.pool = pool
        self.read = read
        self.edits = {at: (address, value) for flag, (at, address, value) in
                      zip((word5, word6), TARGETS) if flag}
        self.loop = pool._instr_loop
        self.reached = []

    def __call__(self, tick, order):
        if tick not in self.edits and (self.read is None or tick != LATE[0]):
            return self.loop(tick, order)
        for uid in order:
            if uid != 11 or uid not in self.pool.nodes:
                self.loop(tick, [uid])
                continue
            node = self.pool.nodes[uid]
            if tick == LATE[0]:
                old = node.mem[8]
                node.mem[8] = self.read
                self.loop(tick, [uid])
                node.mem[8] = old
                assert actual_read(self.pool, LATE, 6) == self.read
            else:
                address, value = self.edits[tick]
                self.reached.append((tick, address, node.mem[address], value))
                node.mem[address] = value
                self.loop(tick, [uid])


def context_case(case):
    values, operand, word5, word6 = case
    pool = restore_state(LATE_STATE, TAPE)
    for address, value in zip(FIRST, values):
        pool.nodes[11].mem[address] = int(value)
    if values == "22222":
        policy = InstructionEdits(pool, operand, False, False)
        policy.edits = {at: (address, 0) for flag, (at, address, _) in
                        zip((word5, word6), TARGETS) if flag}
    else:
        policy = InstructionEdits(pool, operand, word5, word6)
    pool._instr_loop = policy
    sampled = None
    for tick in range(LATE_BIRTH + 1, END):
        pool.step(tick)
        if tick == LATE[0]:
            sampled = actual_read(pool, LATE, 6)
    assert len(policy.reached) == word5 + word6
    result = summarize(pool, LATE)
    retained_addresses = set(int(a) for a in result["destinations"].split("|") if a)
    common = len(retained_addresses & set(range(8, 41, 2)))
    return dict(run_id=f"context_{values}_{operand}_{word5}_{word6}", tick=LATE[0], uid=11,
                assignment=values, read_edit=operand, word5=word5, word6=word6,
                actual_operand=sampled, edited_words=repr(policy.reached),
                original_destinations=common, **result)


def natural_case(name):
    if name == "continuous":
        period = TEXTS[0]
    else:
        period = "".join((s * 64)[:256] for s in TEXTS)
    replacement = (period * ((END - SUFFIX_AT) // len(period) + 1))[:END - SUFFIX_AT]
    tape = TAPE[:SUFFIX_AT] + replacement + TAPE[END:]
    pool = restore_state(LATE_STATE, tape)
    for tick in range(LATE_BIRTH + 1, END):
        pool.step(tick)
    return dict(run_id=name, tick=SUFFIX_AT, uid=11, tape_sha=pool.input_tape_sha256,
                **summarize(pool, LATE))


def main():
    pool, early, late, material, early_sha, late_sha = capture()
    assert tuple(material[a] for a in EARLY_PRODUCTS) == (2,) * 3
    controls = select_controls(material, EARLY_PRODUCTS, set(EARLY_PRODUCTS))
    early_cases = [(group, addresses, digits) for group, addresses in
                   (("product", EARLY_PRODUCTS), ("matched", controls))
                   for digits in product(range(3), repeat=3)]
    factorial = [(values, operand, w5, w6)
                 for values in ("22222", "11011", "11211")
                 for operand, w5, w6 in product((None, 0 if values == "22222" else 1),
                                                (0, 1), (0, 1))]
    with ProcessPoolExecutor(max_workers=6, initializer=_initialize,
                             initargs=(pool.input_tape, early, late)) as executor:
        reads = list(executor.map(early_case, early_cases))
        contexts = list(executor.map(context_case, factorial))
        suffixes = list(executor.map(natural_case, ("continuous", "alternating")))
    assert all(row["original_state_sha"] == early_sha and row["operand"] == 2
               and row["fanout"] == 11 for row in reads if row["assignment"] == "222")
    baseline = summarize(pool, LATE)
    assert (baseline["seal"], baseline["fanout"]) == (125246, 17)
    assert {key: contexts[0][key] for key in baseline} == baseline
    before = state_sha(late)
    results = [dict(run_id="product", tape_sha=pool.input_tape_sha256, role="birth_edit",
                    checkpoint=state_sha(early)),
               dict(run_id="matched", tape_sha=pool.input_tape_sha256, role="birth_edit",
                    checkpoint=state_sha(early))]
    results.extend(dict(run_id=row["run_id"], tape_sha=pool.input_tape_sha256, role="context_edit",
                        checkpoint=before) for row in contexts)
    results.extend(dict(run_id=row["run_id"], tape_sha=row["tape_sha"], role="designed_suffix",
                        checkpoint=before) for row in suffixes)
    write_bundle(ROOT, dict(runs=results, tables={
        name: dict(columns=list(rows[0]), rows=rows) for name, rows in (
            ("early", reads), ("factorial", contexts), ("suffix", suffixes))
    }), prefix=PREFIX)
    print({group: Counter(row["operand"] for row in reads if row["run_id"] == group)
           for group in ("product", "matched")})
    print("natural READ end", late_sha)


if __name__ == "__main__":
    main()
