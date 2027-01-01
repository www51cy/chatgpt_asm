#!/usr/bin/env python3
"""Targeted read-only U1 historical routing attribution. No engine imports or steps."""
import ast
import gzip
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
raw = root / "artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
source_pins = {
    "engineering/candidates/u1_mature_coverage.py": "4a186771277e4f6346206c71277620c4d714bdcb",
    "engineering/candidates/u1_verified_coverage_cursor.py": "15707e3fc6874141477cb2d7840159cae6a8de78",
    "bases/U1-R/src/u1r/relations.py": "49349f527482ba79a147f80f96313c25a035428e",
    "bases/U1-R/src/u1r/transition.py": "a5180d7f0dbe0d6d4473a313d5ff80c44f94d15a",
}
for name, expected in source_pins.items():
    b = (root / name).read_bytes()
    assert hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest() == expected
pins = {"states.jsonl.gz": "fe2d00119721907b95ac75e0620b7daece6205dfe54c07088b4c433d855cf2df",
        "events.json.gz": "e679c4c99aa722af3cf3f93ecbfe37136184513e1490329db836f55ef1ce2385"}
for name, expected in pins.items():
    assert hashlib.sha256((raw / name).read_bytes()).hexdigest() == expected

states = {}
with gzip.open(raw / "states.jsonl.gz", "rt") as f:
    for line in f:
        tick, rows = json.loads(line)
        if tick in (25579, 25580, 25581, 25582):
            states[tick] = {x[0]: x for x in rows}
        if tick == 25582:
            break
e = json.load(gzip.open(raw / "events.json.gz", "rt"))
route, = [x for x in e["coverage_events"] if x["tick"] == 25581 and x["pair"] == [8,9] and x["kind"] == "advance"]
check, = [x for x in e["copy_checks"] if x["tick"] == 25581 and x["writer"] == 8 and x["recipient"] == 9 and x["ptr"] == 90]
assert check["actual_read"] and check["source"] == {"op":1,"pc":7,"ptr":90,"tick":25580,"value":2}
trace = [x for x in e["trace"] if x["uid"]==8 and 25580<=x["tick"]<=25582]
assert [(x["tick"],x["op"],x["ptr"],x["reg"]) for x in trace] == [(25580,1,90,2),(25581,2,90,2),(25582,2,49,2)]
parent, child = states[25581][8],states[25581][9]
holes = [i for i in range(48,92) if child[3][i] is None]
assert holes == [49] and child[3][90]==2 and states[25582][9][3][49]==2
assert route == {"address":90,"kind":"advance","pair":[8,9],"target":49,"tick":25581}
assert parent[7] == 49 and states[25580][8][7] == 90
# Extract only the pinned pure function: no candidate module import or machine entry.
tree = ast.parse((root / "engineering/candidates/u1_verified_coverage_cursor.py").read_text())
fn, = [n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name == "next_empty"]
assert not fn.decorator_list
ns = {}
exec(compile(ast.Module(body=[fn],type_ignores=[]),"<pinned pure next_empty>","exec"),{"__builtins__":{"range":range}},ns)
selector = parent[3][45+90%3]
outcomes = [{"rule":r,"stride":s,"target":ns["next_empty"](child[3],90,r)} for r,s in enumerate((1,3,5))]
assert selector==1 and all(x["target"]==49 for x in outcomes)
print(json.dumps({"subject":"ba3df53506c0a46547e1581cdc2a5c777022d1ac","native_steps":0,"raw_sha256":pins,"source_git_blob":source_pins,"trace":trace,"actual_read_copy_check":check,"recorded_coverage_advance":route,"child_program_holes_after_write":holes,"parent_rule_cell":45,"parent_rule_value_at_tick_end":selector,"pure_function_only_variants":outcomes,"boundary":"Fixed postwrite snapshot; rule variants are pure function comparisons, not full matched machine counterfactuals. No proof of absence of other material effects or all histories."},sort_keys=True,indent=2))
