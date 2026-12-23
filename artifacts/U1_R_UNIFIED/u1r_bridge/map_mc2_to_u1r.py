#!/usr/bin/env python3
"""Map MC-2 abstract feedback requirements to actual U1-R source primitives.

Read-only synthesis over frozen U1-R source and fixed archive records.
No U1-R transition is executed, no new machine/natural run is performed.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import gzip
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
EXPECTED_SOURCE = {
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
}
ARCHIVES = {
    "G1": ROOT / "artifacts/U1_R_G1/world.jsonl.gz",
    "formation": ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz",
}
EXPECTED_ARCHIVE_SHA = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
}
EXPECTED_MC2_SHA = "7fac302323450332f909070bff6976eeee248124c4c3a6c3c1d545df62d50862"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_line(text, needle):
    for i, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return i
    raise AssertionError(("source needle missing", needle))


def load_events(path):
    raw = gzip.decompress(path.read_bytes())
    out = []
    for line in raw.splitlines():
        x = json.loads(line)
        out.append(x["event"] if "event" in x else x)
    return out


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    source = {}
    for name, expected in EXPECTED_SOURCE.items():
        path = SRC / name
        actual = sha(path)
        if actual != expected:
            raise SystemExit(f"source hash changed: {name}")
        source[name] = {"sha256": actual, "text": path.read_text()}
    lines = {}
    checks = [
        ("relations.py", "def _compose_derived"),
        ("relations.py", "conflict={k for k,v in values.items() if len(v)>1}"),
        ("relations.py", "result=patch(rows,union)"),
        ("relations.py", "if status==3 and p>=48 and old!=v"),
        ("relations.py", "put(i,M+p,v)"),
        ("physics.py", "def input_one"),
        ("physics.py", "n=widened(r[M:M+48],token)"),
        ("physics.py", "def gate_one"),
        ("physics.py", "_digest,(trigger,k,v)=sha48(rows[j][M:M+48])"),
        ("physics.py", "w={(j,M+k):v}"),
        ("physics.py", "if r[S]==3 and k>=48 and r[M+k]!=v"),
        ("transition.py", "keys=reads.intersection(delta)"),
        ("transition.py", "decision=bool(r.writes and keys)"),
        ("transition.py", "after=type(w)(b._successor(rows,GRANT-cost),X)"),
    ]
    for fname, needle in checks:
        lines[f"{fname}:{needle}"] = source_line(source[fname]["text"], needle)
    archive_evidence = {}
    for label, path in ARCHIVES.items():
        prior = sha(path)
        if prior != EXPECTED_ARCHIVE_SHA[label]:
            raise SystemExit(("archive SHA mismatch before read", label))
        events = load_events(path)
        gate_entries = []
        for ev in events:
            for item in ev.get("gate", []):
                if len(item) == 4 and item[2] != item[3]:
                    gate_entries.append({
                        "tick": ev["tick"], "slot": item[0], "column": item[1],
                        "old": item[2], "new": item[3], "status": ev["status"],
                    })
        conflicts = [ev for ev in events if ev.get("conflict")]
        delta_events = [ev for ev in events if ev.get("delta")]
        archive_evidence[label] = {
            "archive_sha256": sha(path), "events": len(events),
            "active_gate_entries_old_ne_new": len(gate_entries),
            "active_gate_examples": gate_entries[:3],
            "conflict_events": len(conflicts),
            "delta_nonempty_events": len(delta_events),
        }
    # MC-2 transition table independent check loaded from its result.
    mc2_path = ROOT / "artifacts/U1_R_UNIFIED/native_feedback_mc2/native_feedback_result.json"
    if sha(mc2_path) != EXPECTED_MC2_SHA:
        raise SystemExit("MC-2 SHA mismatch before read")
    mc2 = json.loads(mc2_path.read_text())
    c1 = tuple(tuple(x) for x in mc2["inputs"]["canonical_c1"])
    c2 = tuple(tuple(x) for x in mc2["inputs"]["canonical_c2"])
    D = tuple(mc2["inputs"]["joint_condition_D"])
    K = {tuple(map(int, k.split(","))): tuple(map(int, v.split(",")))
         for k, v in mc2["inputs"]["coupling_K"].items()}
    states = [(a, b) for a in range(3) for b in range(3)]
    def base(s, u):
        return (c1[u][s[0]], c2[u][s[1]])
    def fb(s, u):
        t = base(s, u)
        return K.get(t, t) if s == D else t
    images = {}
    for u in (0, 1):
        images[str(u)] = {
            "base_image_size": len({base(s, u) for s in states}),
            "feedback_image_size": len({fb(s, u) for s in states}),
        }
    mapping = [
        {"mc2": "two ternary units", "u1r_native": "ternary content cells / control fields in slots; World/HistoryWorld",
         "status": "DOMAIN_COORDINATE_CANDIDATES_EXIST_NO_EMBEDDING_PROOF"},
        {"mc2": "binary input permutation rule", "u1r_native": "input_one -> fixed 1283-op widened microprogram; no arbitrary S3 primitive",
         "status": "NO_ARBITRARY_MAPPING_ESTABLISHED"},
        {"mc2": "internal D joint predicate", "u1r_native": "gate_one SHA48 trigger/condition; derive guards (active/S/child/old/p); _formation_permit; delta",
         "status": "NATIVE_CONDITION_CLASS_EXISTS"},
        {"mc2": "K conditional coupling", "u1r_native": "gate writes; derive conditional writes; _compose_derived conflict/rejection; patch no-op",
         "status": "NATIVE_CONDITIONAL_WRITE_CLASS_EXISTS_NO_ISOMORPHISM"},
        {"mc2": "re-entry feedback", "u1r_native": "evolve_history rows/history=X; next delta; reads∩delta eligibility; accepted writes",
         "status": "NATIVE_CROSS_TICK_PRIMITIVE_EXISTS_NO_INSTANCE"},
        {"mc2": "non-injective merge", "u1r_native": "conflict/no-op/conditional guard writes can merge states",
         "status": "PRESENT_AS_LAW_BEHAVIOR_NOT_OPTIMIZED"},
        {"mc2": "old/new functional ports", "u1r_native": "verify_single_engine + Q-GAP13-2a 1040x12 K/Y/D domain",
         "status": "TEST_DOMAIN_DEFINED_CANDIDATE_NOT_IMPLEMENTED"},
    ]
    result = {
        "schema": "mc2-to-u1r-physical-bridge-v1",
        "inputs": {"mc2_result_sha256": sha(mc2_path),
                   "source_sha256": {k: v["sha256"] for k, v in source.items()},
                   "archives": {k: sha(p) for k, p in ARCHIVES.items()}},
        "source_fact_lines": lines,
        "archive_native_coupling_evidence": archive_evidence,
        "mc2_transition_image_check": images,
        "mapping_status": mapping,
        "boundary": (
            "Read-only source/archive synthesis. It identifies native U1-R primitive classes "
            "with structural analogies to MC-2, but does not prove an embedding, does not "
            "execute U1-R transitions, and does not license modifying U1-R or hardcoding "
            "MC-2 D/K. No new machine or natural run."
        ),
    }
    (out / "bridge_result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: map_mc2_to_u1r.py OUTDIR")
    main(sys.argv[1])
