"""Rank post-fill input characters using the frozen update and gate formulas."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core._bootstrap.isa import decode_code
from asm_core._bootstrap.state import flat, unpack
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid1_joint_seal_successor import Probe
from asm_core.experiments.uid3_beta_fanout_overlap import PULSES
from asm_core.tests.reproduce_d12 import build_tape, coverage

START, SEAL, END = 52002, 52006, 52606
ALPHABET = tuple(chr(c) for lo, hi in ((32, 127), (0x370, 0x400), (0x4e00, 0x5e00))
                 for c in range(lo, hi))
LIMIT = 16


def predictions(pool, tick):
    node = pool.nodes[3]
    state = unpack(node.mem[:48])
    groups = {}
    for char in ALPHABET:
        if char == pool.input_tape[tick]:
            continue
        updated = flat(pool.step_fn(state, char))
        digest = sha256(bytes(updated)).digest()
        if int.from_bytes(digest[:8], "big") % 27:
            continue
        address = int.from_bytes(digest[8:16], "big") % 92
        value = int.from_bytes(digest[16:24], "big") % 3
        if address < 48 or node.mem[address] == value:
            continue
        slot, index = divmod(address - 48, 4)
        if not node.pc <= slot <= 6:
            continue
        begin = 48 + 4 * slot
        raw = node.mem[begin:begin + 4]
        new = raw.copy()
        new[index] = value
        op, arg = decode_code(raw)
        new_op, new_arg = decode_code(new)
        if op == new_op and (op, arg % 3) == (3, new_arg % 3):
            continue
        if slot != 6 and new_op not in (2, 3, 7, 8):
            continue
        key = (address, value)
        if key not in groups:
            rank = (0 if slot == 6 and new_op in (3, 7, 8) else
                    1 if slot == 6 and new_op not in (4, 5) else
                    2 if slot != 6 else 3)
            groups[key] = dict(tick=tick, uid=3, slot=slot, address=address, value=value,
                               char=char, matching_characters=0, rank=rank,
                               prior_word="".join(map(str, raw)), candidate_word="".join(map(str, new)),
                               new_op=new_op)
        groups[key]["matching_characters"] += 1
    return list(groups.values())


def run_chunk(prefix, tape, candidates):
    outcomes = []
    for p in candidates:
        tick, char = p["tick"], p["char"]
        arm = f"pulse{tick}_u{ord(char):04x}"
        pool = deepcopy(prefix)
        pool._input_tape = tape[:tick] + char + tape[tick + 1:]
        pool.__dict__.pop("input_tape_sha256", None)
        first_gate = len(pool.generic_writes)
        birth = None
        for at in range(START, END + 1):
            event_index = len(pool.events)
            pool.step(at)
            birth = next((e for e in pool.events[event_index:]
                          if e[0] == "BIRTH" and e[2:4] == (3, 4)), None)
            if birth:
                break
        matches = [g for g in pool.generic_writes[first_gate:] if g["uid"] == 3 and g["tick"] == tick
                   and g["address"] == p["address"] and g["new"] == p["value"] and g["changed"]]
        assert len(matches) == 1
        writes = [w for w in pool.writes if w["uid"] == 4 and w["address"] < 48 and w["tick"] >= START]
        latest = {w["address"]: w for w in pool.writes if w["uid"] == 4 and w["address"] < 48}
        groups = Counter(w["source_tick"] for w in latest.values() if w["source_op"] in (1, 6))
        late_groups = Counter(w["source_tick"] for w in {w["address"]: w for w in writes}.values()
                              if w["source_op"] in (1, 6))
        score = coverage(pool, 4, 3, birth[1], birth[-1]) if birth else None
        outcomes.append(dict(run_id=arm, tape_sha=pool.input_tape_sha256, pulse=tick,
                             replacement=char, target_slot=p["slot"], target_address=p["address"],
                             changed_word=p["candidate_word"], gate_confirmed=True,
                             observed_through=at, seal=birth[1] if birth else None, coverage=score,
                             post_fill_content_writes=len(writes),
                             post_fill_content_addresses="|".join(map(str, sorted({w["address"] for w in writes}))),
                             post_fill_groups=sum(n >= 2 for n in late_groups.values()),
                             groups_in_final_observed_writes=sum(n >= 2 for n in groups.values()),
                             joint_seal=bool(score == 44 and any(n >= 2 for n in groups.values()))))
    return outcomes


def main():
    text = list(build_tape())
    for at in PULSES:
        text[at] = "β"
    tape = "".join(text)
    prefix = Probe(tape)
    for tick in range(START):
        prefix.step(tick)
    assert all(v is not None for v in prefix.nodes[4].mem)
    original = deepcopy(prefix)
    groups = []
    for tick in range(START, SEAL + 1):
        groups.extend(predictions(original, tick))
        original.step(tick)
    birth = next(e for e in original.events if e[0] == "BIRTH" and e[2:4] == (3, 4))
    assert birth[1] == SEAL and coverage(original, 4, 3, SEAL, birth[-1]) == 44
    groups.sort(key=lambda p: (p["rank"], p["tick"], p["slot"], p["address"], p["value"]))
    chosen = []
    used = set()
    for item in groups:
        key = item["slot"], item["candidate_word"]
        if key not in used and len(chosen) < LIMIT:
            chosen.append(item)
            used.add(key)
    assert chosen
    names = {id(p): f"pulse{p['tick']}_u{ord(p['char']):04x}" for p in chosen}
    with ProcessPoolExecutor(max_workers=4) as workers:
        chunks = [chosen[i::4] for i in range(4)]
        outcomes = list(workers.map(run_chunk, [prefix] * 4, [tape] * 4, chunks))
    runs = [dict(run_id="control", tape_sha=original.input_tape_sha256, pulse=None, replacement=None,
                 target_slot=None, target_address=None, changed_word=None, gate_confirmed=None,
                 observed_through=SEAL,
                 seal=SEAL, coverage=44, post_fill_content_writes=0,
                 post_fill_content_addresses="", post_fill_groups=0,
                 groups_in_final_observed_writes=0, joint_seal=False)]
    runs.extend(r for chunk in outcomes for r in chunk)
    candidates = [dict(run_id=names.get(id(p), "control"), selected=id(p) in names, **p) for p in groups]
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={
        "predictions": dict(columns=list(candidates[0]), rows=candidates)}),
                 prefix="uid3_terminal_formula_screen_")


if __name__ == "__main__":
    main()
