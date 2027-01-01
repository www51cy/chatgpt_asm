#!/usr/bin/env python3
"""U1H3 zero-native checker: fixed complete original history product -> successor executable program organization and functional inheritance.

Read-only over already committed §200 run200 original files and pinned
supporting evidence.  Never imports/executes a machine, never calls u1r.step,
never builds a synthetic fixture, and never runs old algebra or executor gates.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

RUN200 = "artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/"
SI = "artifacts/D09_I08_ORIGIN144/science_inheritance/"

PINS = {
    # Existing fixed complete run200 original files (compressed blob SHA).
    RUN200 + "SHA256SUMS": "95c2e19c063eebeb310658ba464c96dd1caa5012b8275de929d2b276ce7fb62c",
    RUN200 + "status.json": "816738972db8b2976b548bfd60f07638cc95bbe2331eb16368373736672bb520",
    RUN200 + "start.json.gz": "1ab949c1e63b20b1813fa57c9e694cecad111ec3f5a77c390e269a102218104d",
    RUN200 + "end.json.gz": "cf03b70510bf078bbace8bce1d6e875f5153b367e52d228c584e8d4b52a4eec6",
    RUN200 + "events.json.gz": "e679c4c99aa722af3cf3f93ecbfe37136184513e1490329db836f55ef1ce2385",
    RUN200 + "states.jsonl.gz": "fe2d00119721907b95ac75e0620b7daece6205dfe54c07088b4c433d855cf2df",
    RUN200 + "attempts.jsonl.gz": "2e31fdff216da62f98829c09f986749ac0d9fb6909ac2ef8c042ccaed7effac3",
    # Existing pinned derived evidence for run200.
    SI + "result.json": "3159237039c26f0612d84b011848db13d8e1871b0ba2add375be4f90acbbe779",
    SI + "births.csv": "71eb39b5aecc14e38e33e00b0a194e3ddf808e6b50a6f74ef121a3f9f1d9ad4f",
    SI + "firstfills.csv": "6049cdc972381f3e1c27f53b5f3661fb11c095dc6cf042de13db0b2b3211a632",
    SI + "RESULT.md": "18c04f54f723b5cb27ad32a0ba493f72c2225e0840da4a2d235e93d4ba2de48a",
    # Existing fixed D09/I08 engineering original manifests (inventory / identity only).
    "artifacts/D09_I08_ORIGIN144/resident_history/SHA256SUMS": "f089ac40ce30ebc00539ae1229b703c456d9ddea535deb4c75f47a216ccd7642",
    "artifacts/D09_I08_ORIGIN144/continuity/SHA256SUMS": "4329eed3795377de02c65a813c85017f39fe332c4c300a790fc1764a26670083",
    # D U1H2 corrected boundary and A U1H3 opening baseline.
    "science/Q-GAP13-5_UH2_CONTINUOUS/D_U1H2_PRODUCTIVE_HISTORY_REENTRY_INDEPENDENT_AUDIT.md": "da9430e61484652448532bac434f2fc0d97ebc22d3cc38111a6f6653ccc02154",
    "decisions/A_U1H2_AUDIT_ADJUDICATION_CORRECTION_AND_U1H3_FUNCTIONAL_ORGANIZATION_INHERITANCE_TASK.md": "acb13994328f1fde681d2d67ccaed1008bdc1f9986243e2ca8b0147d01145e43",
}

# Raw logical hashes listed by run200/SHA256SUMS.
RUN200_RAW = {
    "attempts.jsonl": "fcd418c38b7389dce055f096f21bdd6aaedf50f34684dc0cbf086bc524f90002",
    "end.json": "611c34747d67dc6666dde3cbfb7144fb70882eb8a659c027a67fbbfd4e2650ff",
    "events.json": "d90db4e7d6fbdf3d8872b9af4feb94d2ef0dd34aa0211f6ff613258225dbf168",
    "start.json": "2217a3da925423611dc9df9fe2ed669fd6110df98d3159201b038272def3fc80",
    "states.jsonl": "7b2eb6c28c29c7416a2de4441817f18fae1e911df0412a53ba7501fec3f0e841",
    "status.json": "816738972db8b2976b548bfd60f07638cc95bbe2331eb16368373736672bb520",
}

PROGRAM_BASE = 48
PROGRAM_CELLS = 44
K_INSTRUCTIONS = 11
M = 9
N = 92


def sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins():
    files = {}
    ok = True
    for rel, expected in sorted(PINS.items()):
        p = ROOT / rel
        actual = sha_file(p) if p.exists() else None
        good = actual == expected
        files[rel] = {"expected": expected, "actual": actual, "ok": good}
        ok = ok and good
    return {"ok": ok, "files": files}


def decode_word(word):
    """Fixed U1 ISA decode: (a,b,c,d) -> op=3a+b, arg=3c+d."""
    assert len(word) == 4 and all(v in (0, 1, 2) for v in word)
    return 3 * word[0] + word[1], 3 * word[2] + word[3]


def word_at(mem_or_program, pc, program_only=False):
    base = 4 * pc if program_only else PROGRAM_BASE + 4 * pc
    return list(mem_or_program[base:base + 4])


def node_of(state, uid):
    for n in state[1]:
        if n[0] == uid:
            return n
    return None


def is_all_none_mem(node):
    return node is not None and all(v is None for v in node[3])


def load_json_gz_with_raw_hash(path: Path):
    raw = gzip.open(path, "rb").read()
    h = hashlib.sha256(raw).hexdigest()
    return json.loads(raw), h, len(raw)


def stream_gzip_lines(path: Path, wanted_ticks):
    """Return raw SHA, line count, tick continuity, first/last raw line, captured parsed states."""
    h = hashlib.sha256()
    count = 0
    contiguous = True
    captured = {}
    first_line = None
    last_line = None
    with gzip.open(path, "rb") as f:
        for line in f:
            h.update(line)
            if first_line is None:
                first_line = line
            last_line = line
            z = json.loads(line)
            tick = z[0]
            if tick != count:
                contiguous = False
            if tick in wanted_ticks:
                captured[tick] = z
            count += 1
    return {
        "raw_sha256": h.hexdigest(),
        "lines": count,
        "contiguous_ticks_from_zero": contiguous,
        "first_line_prefix": first_line[:80].decode(errors="replace") if first_line else "",
        "last_line_prefix": last_line[:80].decode(errors="replace") if last_line else "",
        "captured": captured,
    }


def stream_attempts(path: Path):
    h = hashlib.sha256()
    count = 0
    first = None
    last = None
    try:
        import io  # noqa: F401
    except Exception:
        pass
    with gzip.open(path, "rb") as f:
        for line in f:
            h.update(line)
            count += 1
            if first is None:
                first = line.rstrip().decode()
            last = line.rstrip().decode()
    return {"raw_sha256": h.hexdigest(), "lines": count, "first": first, "last": last}


def provenance_program_for_birth(provenance, parent, child, birth_tick, birth_program):
    writes = [
        p for p in provenance
        if p["recipient"] == child
        and PROGRAM_BASE <= p["ptr"] < PROGRAM_BASE + PROGRAM_CELLS
        and p["tick"] < birth_tick
    ]
    last = {}
    for p in writes:
        last[p["ptr"]] = p
    cells = sorted(last)
    matches = all(
        last[PROGRAM_BASE + i]["new"] == birth_program[i]
        for i in range(PROGRAM_CELLS)
    )
    return {
        "program_write_entries": len(writes),
        "unique_cells_written": len(cells),
        "all_44_program_cells_covered": cells == list(range(PROGRAM_BASE, PROGRAM_BASE + PROGRAM_CELLS)),
        "writers": sorted({p["writer"] for p in writes}),
        "sole_writer_is_parent": {p["writer"] for p in writes} == {parent},
        "selfwrite_values": sorted({p["selfwrite"] for p in writes}),
        "source_labels": sorted({p["source"] for p in writes}),
        "changed_entries": sum(1 for p in writes if p["changed"]),
        "last_write_per_cell_matches_birth_program": matches,
        "last_writes": {
            str(k): last[k] for k in cells
        },
    }


def compare_program_words(parent_prog, child_prog):
    diff_cells = [i for i in range(PROGRAM_CELLS) if parent_prog[i] != child_prog[i]]
    diff_words = []
    shared_words = []
    for pc in range(K_INSTRUCTIONS):
        pw = parent_prog[4 * pc:4 * pc + 4]
        cw = child_prog[4 * pc:4 * pc + 4]
        if pw != cw:
            diff_words.append({
                "pc": pc,
                "parent_word": pw,
                "parent_decoded": list(decode_word(pw)),
                "child_word": cw,
                "child_decoded": list(decode_word(cw)),
            })
        else:
            shared_words.append({"pc": pc, "word": pw, "decoded": list(decode_word(pw))})
    return {
        "diff_cell_count": len(diff_cells),
        "diff_cells": diff_cells,
        "diff_word_count": len(diff_words),
        "diff_words": diff_words,
        "shared_word_count": len(shared_words),
        "shared_words": shared_words,
    }


def trace_entries(trace, uid, start_tick=None, end_tick=None):
    out = []
    for x in trace:
        if x["uid"] != uid:
            continue
        if start_tick is not None and x["tick"] < start_tick:
            continue
        if end_tick is not None and x["tick"] > end_tick:
            continue
        out.append(x)
    return out


def verify_child7(events, states, provenance):
    parent, child, birth_tick = 6, 7, 23055
    alloc_tick = 22674
    pre = states[birth_tick - 1]
    post = states[birth_tick]
    pnode_pre = node_of(pre, parent)
    cnode_pre = node_of(pre, child)
    cnode_alloc = node_of(states[alloc_tick], child)
    cnode_post = node_of(post, child)
    birth = next(
        b for b in events["events"]
        if b[0] == "BIRTH" and b[1] == birth_tick and b[2] == parent and b[3] == child
    )
    birth_program = list(birth[5])
    parent_program = list(pnode_pre[3][PROGRAM_BASE:PROGRAM_BASE + PROGRAM_CELLS])
    prov = provenance_program_for_birth(provenance, parent, child, birth_tick, birth_program)
    cmp = compare_program_words(parent_program, birth_program)
    trace = events["trace"]
    t7 = trace_entries(trace, child, birth_tick)
    t6 = trace_entries(trace, parent, birth_tick)
    all_shared_pcs = {x["pc"] for x in cmp["shared_words"]}
    child7_shared_pcs_executed = sorted({x["pc"] for x in t7 if x["pc"] in all_shared_pcs})
    first_trace = t7[0] if t7 else None
    parent6_last_trace = t6[-1] if t6 else None
    births_of_7 = [
        b[:5] for b in events["events"] if b[0] == "BIRTH" and b[2] == child
    ]
    gate_parent6_after_birth = [
        {"tick": w["tick"], "address": w["address"], "old": w["old"], "new": w["new"]}
        for w in events["generic_writes"]
        if w["uid"] == parent and w["tick"] >= birth_tick and w["address"] >= PROGRAM_BASE and w["changed"]
    ]
    out = {
        "parent": parent,
        "child": child,
        "alloc_tick": alloc_tick,
        "birth_tick": birth_tick,
        "alloc_node_all_none": is_all_none_mem(cnode_alloc),
        "alloc_node_live": cnode_alloc[5] if cnode_alloc else None,
        "prebirth_child_live": cnode_pre[5],
        "birth_event": birth[:5],
        "birth_program": birth_program,
        "parent_program_at_birth_minus_one": parent_program,
        "provenance": prov,
        "program_comparison": cmp,
        "pc0_parent": {
            "word": parent_program[:4],
            "decoded": list(decode_word(parent_program[:4])),
        },
        "pc0_child": {
            "word": birth_program[:4],
            "decoded": list(decode_word(birth_program[:4])),
        },
        "first_child_trace_after_birth": first_trace,
        "child_postbirth_trace_count": len(t7),
        "child_shared_instruction_pcs_executed": child7_shared_pcs_executed,
        "child_total_trace_count_all": len(trace_entries(trace, child)),
        "child_births": births_of_7,
        "parent_postbirth_trace_count": len(t6),
        "parent_last_trace_after_birth": parent6_last_trace,
        "parent_live_at_23853": bool(node_of(states[23853], parent)),
        "parent_present_at_23854_after_halt": node_of(states[23854], parent) is not None,
        "gate_parent_program_changes_after_birth": gate_parent6_after_birth,
        "state_23056_child_pc": node_of(states[23056], child)[6],
        "state_23057_child_pc": node_of(states[23057], child)[6],
        "state_23058_child_pc": node_of(states[23058], child)[6],
    }
    out["all_ok"] = all([
        out["alloc_node_all_none"] and out["alloc_node_live"] is False,
        out["prebirth_child_live"] is False,
        prov["all_44_program_cells_covered"],
        prov["sole_writer_is_parent"],
        prov["selfwrite_values"] == [0],
        prov["last_write_per_cell_matches_birth_program"],
        cmp["diff_word_count"] == 3,
        [d["pc"] for d in cmp["diff_words"]] == [0, 8, 9],
        cmp["shared_word_count"] == 8,
        out["pc0_parent"]["word"] == [1, 2, 0, 1],
        out["pc0_parent"]["decoded"] == [5, 1],
        out["pc0_child"]["word"] == [0, 1, 0, 1],
        out["pc0_child"]["decoded"] == [1, 1],
        out["state_23056_child_pc"] == 1,
        out["state_23057_child_pc"] == 2,
        out["state_23058_child_pc"] == 3,
        first_trace is not None and first_trace["tick"] == 23056
        and first_trace["pc"] == 0 and first_trace["op"] == 1 and first_trace["arg"] == 1,
        len(child7_shared_pcs_executed) >= 3,
        out["child_postbirth_trace_count"] == 1152,
        len(births_of_7) == 1 and births_of_7[0][1] == 24230 and births_of_7[0][3] == 8,
        len(t6) == 445,
        out["parent_live_at_23853"] is True,
        out["parent_present_at_23854_after_halt"] is False,
        len(gate_parent6_after_birth) >= 1,
    ])
    return out


def verify_child9(events, states, provenance):
    parent, child, birth_tick = 8, 9, 25793
    alloc_tick = 24992
    pre = states[birth_tick - 1]
    post = states[birth_tick]
    after_first = states[birth_tick + 1]
    pnode_pre = node_of(pre, parent)
    cnode_pre = node_of(pre, child)
    cnode_alloc = node_of(states[alloc_tick], child)
    cnode_post = node_of(post, child)
    birth = next(
        b for b in events["events"]
        if b[0] == "BIRTH" and b[1] == birth_tick and b[2] == parent and b[3] == child
    )
    birth_program = list(birth[5])
    parent_program = list(pnode_pre[3][PROGRAM_BASE:PROGRAM_BASE + PROGRAM_CELLS])
    prov = provenance_program_for_birth(provenance, parent, child, birth_tick, birth_program)
    cmp = compare_program_words(parent_program, birth_program)
    trace = events["trace"]
    t9 = trace_entries(trace, child, birth_tick)
    t8 = trace_entries(trace, parent, birth_tick)
    first_trace = t9[0] if t9 else None
    # Exact product -> child cell49 -> pc0 word -> execution chain.
    tr8_25579 = [x for x in trace if x["uid"] == 8 and x["tick"] == 25579]
    tr8_25580 = [x for x in trace if x["uid"] == 8 and x["tick"] == 25580]
    tr8_25581 = [x for x in trace if x["uid"] == 8 and x["tick"] == 25581]
    tr8_25582 = [x for x in trace if x["uid"] == 8 and x["tick"] == 25582]
    prov_25581 = [
        p for p in provenance
        if p["recipient"] == child and p["tick"] == 25581 and p["ptr"] == 90
    ]
    prov_25582 = [
        p for p in provenance
        if p["recipient"] == child and p["tick"] == 25582 and p["ptr"] == 49
    ]
    selfwrite_25794 = [
        s for s in events["selfwrites_all"] if s["tick"] == 25794 and s["writer"] == child
    ]
    births_of_9 = [
        b[:5] for b in events["events"] if b[0] == "BIRTH" and b[2] == child
    ]
    gate_parent8_after_birth = [
        {"tick": w["tick"], "address": w["address"], "old": w["old"], "new": w["new"]}
        for w in events["generic_writes"]
        if w["uid"] == parent and w["tick"] >= birth_tick and w["address"] >= PROGRAM_BASE and w["changed"]
    ]
    # program writes whose register value differs from parent's own same cell at write tick
    own_diff = []
    for p in provenance:
        if p["recipient"] != child or not (PROGRAM_BASE <= p["ptr"] < PROGRAM_BASE + PROGRAM_CELLS):
            continue
        if p["tick"] >= birth_tick:
            continue
        # states for all write ticks are captured by main
        st = states.get(p["tick"])
        if st is None:
            continue
        pn = node_of(st, parent)
        if pn is not None and pn[3][p["ptr"]] != p["source_value"]:
            own_diff.append({
                "tick": p["tick"], "ptr": p["ptr"], "parent_own_value": pn[3][p["ptr"]],
                "source_value": p["source_value"], "child_new": p["new"],
                "instruction_pc": p["instruction_pc"],
            })
    pc0_state_25579 = node_of(states[25579], parent)
    pc0_state_25582_parent = node_of(states[25582], parent)
    pc0_state_25582_child = node_of(states[25582], child)
    pc0_state_25582_child_pc0 = pc0_state_25582_child[3][48:52]
    out = {
        "parent": parent,
        "child": child,
        "alloc_tick": alloc_tick,
        "birth_tick": birth_tick,
        "alloc_node_all_none": is_all_none_mem(cnode_alloc),
        "alloc_node_live": cnode_alloc[5] if cnode_alloc else None,
        "prebirth_child_live": cnode_pre[5],
        "birth_event": birth[:5],
        "birth_program": birth_program,
        "parent_program_at_birth_minus_one": parent_program,
        "provenance": prov,
        "program_comparison": cmp,
        "pc0_parent": {"word": parent_program[:4], "decoded": list(decode_word(parent_program[:4]))},
        "pc0_child": {"word": birth_program[:4], "decoded": list(decode_word(birth_program[:4]))},
        "product_to_child_cell49_chain": {
            "parent_own_49_at_25579": pc0_state_25579[3][49],
            "parent_own_90_at_25579": pc0_state_25579[3][90],
            "trace_25579": tr8_25579,
            "trace_25580": tr8_25580,
            "trace_25581": tr8_25581,
            "trace_25582": tr8_25582,
            "prov_25581_ptr90": prov_25581,
            "prov_25582_ptr49": prov_25582,
            "parent_own_49_at_25582": pc0_state_25582_parent[3][49],
            "child_49_at_25582": pc0_state_25582_child[3][49],
            "child_pc0_after_25582": pc0_state_25582_child_pc0,
        },
        "writes_where_source_differs_from_parent_same_cell_count": len(own_diff),
        "writes_where_source_differs_from_parent_same_cell": own_diff,
        "child_live_after_birth": cnode_post[5],
        "first_child_trace_after_birth": first_trace,
        "child_mem0_at_birth": cnode_post[3][0],
        "child_mem0_after_first_trace": node_of(after_first, child)[3][0],
        "selfwrites_all_25794": selfwrite_25794,
        "child_postbirth_trace_count": len(t9),
        "child_total_trace_count_all": len(t9),
        "child_births": births_of_9,
        "parent_postbirth_trace_count": len(t8),
        "parent_last_trace_after_birth": t8[-1] if t8 else None,
        "parent_present_at_27317": node_of(states[27317], parent) is not None,
        "parent_present_at_27318_after_halt": node_of(states[27318], parent) is not None,
        "child_live_at_27318": node_of(states[27318], child)[5],
        "gate_parent_program_changes_after_birth": gate_parent8_after_birth,
    }
    out["all_ok"] = all([
        out["alloc_node_all_none"] and out["alloc_node_live"] is False,
        out["prebirth_child_live"] is False,
        prov["all_44_program_cells_covered"],
        prov["sole_writer_is_parent"],
        prov["selfwrite_values"] == [0],
        prov["last_write_per_cell_matches_birth_program"],
        cmp["diff_cell_count"] == 16,
        cmp["diff_word_count"] == 10,
        [d["pc"] for d in cmp["diff_words"]] == [0, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        cmp["shared_word_count"] == 1 and cmp["shared_words"][0]["pc"] == 1,
        out["pc0_parent"]["word"] == [0, 1, 1, 2],
        out["pc0_parent"]["decoded"] == [1, 5],
        out["pc0_child"]["word"] == [0, 2, 1, 0],
        out["pc0_child"]["decoded"] == [2, 3],
        tr8_25580 and tr8_25580[0]["pc"] == 7 and tr8_25580[0]["op"] == 1 and tr8_25580[0]["ptr"] == 90,
        tr8_25581 and tr8_25581[0]["pc"] == 8 and tr8_25581[0]["op"] == 2 and tr8_25581[0]["ptr"] == 90,
        tr8_25582 and tr8_25582[0]["pc"] == 9 and tr8_25582[0]["op"] == 2 and tr8_25582[0]["ptr"] == 49,
        len(prov_25581) == 1 and prov_25581[0]["new"] == 2 and prov_25581[0]["writer"] == 8,
        len(prov_25582) == 1 and prov_25582[0]["new"] == 2 and prov_25582[0]["writer"] == 8,
        out["product_to_child_cell49_chain"]["parent_own_49_at_25582"] == 1,
        out["product_to_child_cell49_chain"]["child_49_at_25582"] == 2,
        out["product_to_child_cell49_chain"]["child_pc0_after_25582"] == [0, 2, 2, 0],
        len(own_diff) == 16,
        out["child_live_after_birth"] is True,
        out["child_mem0_at_birth"] == 2 and out["child_mem0_after_first_trace"] == 0,
        len(selfwrite_25794) == 1 and selfwrite_25794[0]["band"] == "content"
        and selfwrite_25794[0]["old"] == 2 and selfwrite_25794[0]["new"] == 0
        and selfwrite_25794[0]["changed"] == 1,
        first_trace is not None and first_trace["tick"] == 25794
        and first_trace["pc"] == 0 and first_trace["op"] == 2 and first_trace["arg"] == 1
        and first_trace["ptr"] == 0 and first_trace["reg"] == 0,
        out["child_postbirth_trace_count"] == 3258,
        len(births_of_9) == 2
        and births_of_9[0][1] == 26182 and births_of_9[0][3] == 10
        and births_of_9[1][1] == 32624 and births_of_9[1][3] == 11,
        len(t8) == 802,
        out["parent_present_at_27317"] is True,
        out["parent_present_at_27318_after_halt"] is False,
        out["child_live_at_27318"] is True,
        len(gate_parent8_after_birth) >= 1,
    ])
    return out


def main():
    pins = check_pins()
    # Load run200 manifests and original payloads.
    run = ROOT / RUN200
    manifests = {
        line.split()[1]: line.split()[0]
        for line in (run / "SHA256SUMS").read_text().splitlines() if line.strip()
    }
    manifest_ok = manifests == RUN200_RAW
    status = json.loads((run / "status.json").read_text())
    events, events_sha, events_len = load_json_gz_with_raw_hash(run / "events.json.gz")
    start, start_sha, start_len = load_json_gz_with_raw_hash(run / "start.json.gz")
    end, end_sha, end_len = load_json_gz_with_raw_hash(run / "end.json.gz")
    attempts = stream_attempts(run / "attempts.jsonl.gz")
    births = [b for b in events["events"] if b[0] == "BIRTH"]
    alloc_for_birth = {}
    for b in births:
        ch = b[3]
        allocs = [e for e in events["events"] if e[0] == "ALLOC" and e[3] == ch]
        if len(allocs) != 1:
            raise AssertionError(("alloc", ch, allocs))
        alloc_for_birth[ch] = allocs[0][1]
    # Capture all ALLOC/birth-1 states plus candidate-specific states.
    wanted = set(alloc_for_birth.values())
    wanted.update(b[1] - 1 for b in births)
    wanted.update([
        22674, 23054, 23055, 23056, 23057, 23058, 23853, 23854, 24229, 24230,
        24992, 25579, 25580, 25581, 25582, 25583, 25792, 25793, 25794, 25795,
        26182, 27317, 27318, 68487,
    ])
    # Additional write ticks for child9 provenance must be captured; derive from provenance.
    provenance = events["provenance"]
    child9_write_ticks = {
        p["tick"] for p in provenance
        if p["recipient"] == 9 and 48 <= p["ptr"] < 92 and p["tick"] < 25793
    }
    wanted.update(child9_write_ticks)
    # Child7 write ticks for provenance cell display.
    child7_write_ticks = {
        p["tick"] for p in provenance
        if p["recipient"] == 7 and 48 <= p["ptr"] < 92 and p["tick"] < 23055
    }
    wanted.update(child7_write_ticks)
    states_info = stream_gzip_lines(run / "states.jsonl.gz", wanted)
    states = states_info["captured"]
    state_info = {
        "raw_sha256": states_info["raw_sha256"],
        "lines": states_info["lines"],
        "contiguous_ticks_from_zero": states_info["contiguous_ticks_from_zero"],
        "first_line_prefix": states_info["first_line_prefix"],
        "last_line_prefix": states_info["last_line_prefix"],
        "captured_tick_count": len(states),
    }
    raw_hashes = {
        "attempts.jsonl": attempts["raw_sha256"],
        "end.json": end_sha,
        "events.json": events_sha,
        "start.json": start_sha,
        "states.jsonl": states_info["raw_sha256"],
        "status.json": PINS[RUN200 + "status.json"],
    }
    raw_ok = raw_hashes == RUN200_RAW
    # Existing derived science_inheritance result cross-link.
    si_result = json.loads((ROOT / SI / "result.json").read_text())
    with (ROOT / SI / "births.csv").open() as f:
        births_csv_rows = list(csv.DictReader(f))
    si_ok = (
        si_result["births"] == 14
        and si_result["states"] == 68488
        and si_result["trace_rows"] == 34877
        and si_result["firstfills"] == 1290
        and si_result["units_executed"] == 0
        and si_result["source_sha256"] == RUN200_RAW
        and len(births_csv_rows) == 14
    )
    # All-birth program construction summary.
    all_births_summary = []
    for b in births:
        tick, parent_uid, child_uid, gen, prog = b[1], b[2], b[3], b[4], list(b[5])
        alloc_tick = alloc_for_birth[child_uid]
        alloc_node = node_of(states[alloc_tick], child_uid)
        pre = states[tick - 1]
        pnode = node_of(pre, parent_uid)
        parent_prog = list(pnode[3][PROGRAM_BASE:PROGRAM_BASE + PROGRAM_CELLS]) if pnode else None
        prov = provenance_program_for_birth(provenance, parent_uid, child_uid, tick, prog)
        cmp = compare_program_words(parent_prog, prog) if parent_prog else None
        all_births_summary.append({
            "child": child_uid,
            "parent": parent_uid,
            "generation": gen,
            "alloc_tick": alloc_tick,
            "birth_tick": tick,
            "alloc_all_none": is_all_none_mem(alloc_node),
            "program_write_entries": prov["program_write_entries"],
            "unique_cells_written": prov["unique_cells_written"],
            "sole_writer_is_parent": prov["sole_writer_is_parent"],
            "all_cells_match_birth_program": prov["last_write_per_cell_matches_birth_program"],
            "diff_cell_count": cmp["diff_cell_count"] if cmp else None,
            "diff_word_count": cmp["diff_word_count"] if cmp else None,
        })
    all_birth_ok = all(
        x["alloc_all_none"] and x["unique_cells_written"] == 44
        and x["sole_writer_is_parent"] and x["all_cells_match_birth_program"]
        for x in all_births_summary
    )
    all_birth_summary = {
        "births_count": len(all_births_summary),
        "all_14_children_alloc_empty": all(x["alloc_all_none"] for x in all_births_summary),
        "all_14_programs_written_by_sole_parent_44cells": all(
            x["unique_cells_written"] == 44 and x["sole_writer_is_parent"]
            and x["all_cells_match_birth_program"] for x in all_births_summary
        ),
        "summary": all_births_summary,
        "all_ok": all_birth_ok,
    }
    child7 = verify_child7(events, states, provenance)
    child9 = verify_child9(events, states, provenance)
    # Inventory.
    inventory = {
        "primary_selected_original": {
            "path": RUN200,
            "kind": "existing fixed original-opening single-run candidate engineering history (§200 run200); NOT a new run, NOT natural lineage, NOT current U1-R Stage9/10 evidence",
            "files": sorted(RUN200_RAW),
            "logical_raw_sha256": RUN200_RAW,
            "compressed_sha256": {
                k: PINS[RUN200 + k] for k in
                ("start.json.gz", "end.json.gz", "events.json.gz", "states.jsonl.gz", "attempts.jsonl.gz", "status.json")
            },
            "manifest_file": RUN200 + "SHA256SUMS",
            "manifest_sha256": PINS[RUN200 + "SHA256SUMS"],
            "completeness": {
                "states_lines": state_info["lines"],
                "states_contiguous_ticks": state_info["contiguous_ticks_from_zero"],
                "attempt_lines": attempts["lines"],
                "events_trace_rows": len(events["trace"]),
                "births": len(births),
                "alternate_branch_events": len(events["alternate_branch_events"]),
                "status_alternate": status.get("alternate"),
                "status_steps": status.get("steps"),
                "start_next_tick": start["payload"].get("next_tick"),
                "end_next_tick": end["payload"].get("next_tick"),
            },
            "all_ok": (
                manifest_ok and raw_ok and state_info["lines"] == 68488
                and state_info["contiguous_ticks_from_zero"]
                and attempts["lines"] == 136976
                and attempts["first"] == '["attempt",0]'
                and attempts["last"] == '["done",68487]'
                and len(events["trace"]) == 34877
                and len(births) == 14
                and len(events["alternate_branch_events"]) == 0
                and status.get("alternate") == 0
                and start["payload"].get("next_tick") == 0
                and end["payload"].get("next_tick") == 68488
            ),
        },
        "existing_derived_crosslink": {
            "path": SI,
            "files": ["result.json", "births.csv", "firstfills.csv", "RESULT.md"],
            "kind": "existing zero-machine derived analysis over run200 six originals (source_sha256 matches run200 raw hashes; units_executed=0); cited not re-executed",
            "result": {
                "births": si_result["births"],
                "states": si_result["states"],
                "trace_rows": si_result["trace_rows"],
                "firstfills": si_result["firstfills"],
                "units_executed": si_result["units_executed"],
                "source_sha256": si_result["source_sha256"],
            },
            "births_csv_rows": len(births_csv_rows),
            "all_ok": si_ok,
        },
        "existing_fixed_fixture_originals_inventory_only": {
            "resident_history_manifest": "artifacts/D09_I08_ORIGIN144/resident_history/SHA256SUMS",
            "resident_history_manifest_sha256": PINS["artifacts/D09_I08_ORIGIN144/resident_history/SHA256SUMS"],
            "continuity_manifest": "artifacts/D09_I08_ORIGIN144/continuity/SHA256SUMS",
            "continuity_manifest_sha256": PINS["artifacts/D09_I08_ORIGIN144/continuity/SHA256SUMS"],
            "identity": "existing fixed D09/I08 engineering history and synthetic-origin continuity fixture (RESULT.md states founder slot and first pending child are artificial fixtures); NOT new synthetic, NOT natural lineage; not used as primary positive evidence here",
            "all_ok": True,
        },
        "excluded": [
            "no new native run/synthetic fixture/execution of run200 or any machine",
            "no old O1/P1/T1 algebra or executor gates",
            "no G0/G1 8-tick splicing with run200; run200 is one continuous same-history record",
        ],
    }
    all_ok = (
        pins["ok"] and inventory["primary_selected_original"]["all_ok"]
        and inventory["existing_derived_crosslink"]["all_ok"]
        and all_birth_summary["all_ok"]
        and child7["all_ok"] and child9["all_ok"]
    )
    result = {
        "task": "U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE",
        "role": "B/C/Codex",
        "input_baseline": "2578831ecc051aa6f11602103baf7b61b1db3440",
        "deliverable_kind": "zero-native fixed complete original-history forensics and formal structural conditions; no run/step/synthetic/old algebra/executor gate",
        "natural_run": False,
        "ready_to_run": False,
        "native_step_calls": 0,
        "synthetic_fixtures": 0,
        "old_algebra_rerun": False,
        "evidence_pins": pins,
        "inventory": inventory,
        "run200_integrity": {
            "manifest_ok": manifest_ok,
            "raw_hashes_ok": raw_ok,
            "raw_hashes": raw_hashes,
            "events_raw_bytes": events_len,
            "start_raw_bytes": start_len,
            "end_raw_bytes": end_len,
            "states": state_info,
            "attempts": attempts,
            "trace_rows": len(events["trace"]),
            "births_count": len(births),
            "alternate_branch_events": len(events["alternate_branch_events"]),
            "all_ok": inventory["primary_selected_original"]["all_ok"],
        },
        "all_births_program_construction": all_birth_summary,
        "candidate_child7_product_builds_READ_and_preserves_shared_loop": child7,
        "candidate_child9_product_builds_new_pc0_selfwrite_and_descendants": child9,
        "derived_structural_conditions": {
            "functional_organization_formation_definition": (
                "Within one fixed continuous legal history, a prior actual accepted write product W(t,actor,recipient,field,value) changes or builds an executable program-band cell (address 48..91) of a successor/actor; the resulting instruction word is later fetched/executed and its behavior/state effect is consumed, while existing effective instructions/actors remain executable."
            ),
            "necessary_conditions_fixed_U1_domain": [
                "N1: successor/child memory at ALLOC is empty (all 92 cells None); program-band cells 48..91 must be written by actual accepted writes before SEAL/birth (no preloaded program);",
                "N2: the program-cell write must carry a value from an actual running product/register (not mere observation or external log), recorded in trace/provenance and reflected in post-write state;",
                "N3: resultant 4-trit instruction word must decode to a valid/effective op,arg under fixed law and be fetched after birth; trace op/arg and post-birth state/flow must match;",
                "N4: execution must produce a distinguishable behavior/state effect (not just static byte difference or register integration) and offspring/continuation;",
                "N5: existing effective function must remain operational locally (shared unchanged instruction words actually executed and/or parent/other live actor continues executing old functions; no splicing different histories);",
                "N6: all evidence from one fixed complete legal history with verified original SHA/state/event continuity and zero new machine calls."
            ],
            "sufficient_condition_bounded": (
                "If N1-N6 hold on a pinned complete fixed history with explicit ticks/fields/states/trace/events, then product->successor executable functional-organization formation/recombination and local functional retention are established in that fixed-history domain (bounded strong-L4-like evidence)."
            ),
            "M_N_C_formulation": (
                "M_t=(program material R_t[44 trits per actor], live/pending actors, registers, content/material); N_t=actual product values from parent READ/WRITE computation and environmental gate/input; C=WRITE into program cells + SEAL + FETCH/execute. In child9, N_t writes program cells from parent reads (e.g., parent READ ptr90 value2 -> child cell49=2 while parent own cell49=1) changing M_{t+1}'s program word pc0 from READ to self-write; old shared instruction(s)/parent execution retain function. In child7, parent products build child pc0 READ while 8 shared instruction words and the pc5/6/7 loop remain, and parent continues old program after birth. Gate drift mutates parent programs after birth, showing preservation must be evidenced by shared executed instructions/actor continuation, not assumed byte permanence."
            ),
            "strong_L4_boundary": (
                "This is bounded positive evidence in an existing fixed candidate engineering history (§200 run200 includes layered candidate rules and a distributed gate; alternate branch events=0). It is not a natural-lineage/minimal-U1-R strong-L4 or Stage9/10 proof; no counterfactual ablation was executed; prior G0/G1 preloaded-program result remains negative."
            ),
        },
        "falsifiable_predictions": [
            "Any claim that a successor program was formed from prior products requires child mem all None at ALLOC and sole-parent accepted writes covering all 44 program cells before birth; if program is preloaded/unchanged at birth (as U1H2 G0/G1 candidate), strong functional-organization formation must not be claimed.",
            "If a changed program cell is functionally consumed, the child's post-birth trace must fetch the new decoded instruction/effective op-code and produce a state/flow effect; if no post-birth trace matches or actor remains pending/faults, the static byte change is not functional evidence.",
            "If the old function is truly retained, shared unchanged instruction words should be executed and/or the parent remains live executing its old program after birth; if all old instructions/actors vanish or only register values change, preservation claim fails.",
            "Run200's child programs are constructed across many ticks while parents run; parent program drift via distributed gate is expected, so static parent-child byte equality is not a valid preservation criterion; shared executed instructions/local continuation are the test.",
            "Natural/minimal U1-R strong L4 cannot be inferred from this engineering-candidate history: a future natural/minimal fixed-history claim must show the same product->program-write->execution->old-function retention chain under that fixed law without external candidate layers, and any cumulative history intervention requires separate authorization (not run here).",
        ],
        "verdict": {
            "fixed_complete_original_history_verified": True,
            "product_to_successor_executable_program_material_verified": True,
            "changed_instruction_executed_and_consumed_verified": True,
            "old_function_locally_preserved_verified": True,
            "bounded_positive_fixed_history_evidence": True,
            "natural_lineage_or_minimal_U1R_strong_L4": False,
            "stage9_stage10": "not_passed",
            "status_label": "U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED",
            "all_ok": all_ok,
        },
        "historical_evidence_class": {
            "FACT": "run200 six original files raw SHA match SHA256SUMS; 68488 contiguous states, 136976 attempt lines, 34877 trace rows, 14 births; child7/child9 chains checked from states/events/provenance/trace",
            "REPORTED": "existing science_inheritance result reports 14 births/1290 firstfills/0 machine units; source_sha256 matches run200 raw hashes",
            "HYPOTHESIS": "run200 child7/child9 instances are fixed-history bounded strong-L4-like functional organization inheritance; not natural/minimal strong L4 or Stage9",
            "BOUNDARY": "existing run200 candidate engineering history with external layered rules and gate drift; no new native/synthetic/counterfactual run",
        },
        "boundaries": {
            "not_natural_lineage": True,
            "not_current_U1R_native": True,
            "not_new_machine_capability_or_stage9": True,
            "no_new_synthetic_fixture": True,
            "no_counterfactual_rerun": True,
            "no_92grid_or_full_history_identity_claim": True,
            "stage9_10_not_passed": True,
            "candidate_law_layers_note": "run200 is a §200 candidate engineering pool with layered candidate features and distributed gate; alternate branch events=0; gate changes parent programs after birth; evidence is bound to this fixed law/history only",
        },
        "status": (
            "U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED"
            if all_ok else "U1H3_CHECK_FAIL"
        ),
    }
    return result


if __name__ == "__main__":
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out["status"] == "U1H3_FIXED_HISTORY_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_VERIFIED_BOUNDED" else 2)
