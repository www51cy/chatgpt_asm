"""Supplement: actual packed projections through the inherited 92-cell interface."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engineering" / "interfaces"))
import state_matrix as sm
from checkpoint import NODE_FIELDS

def check():
    data = json.loads(subprocess.check_output(
        ["node", str(ROOT / "design" / "verify_d04_control.js"), "--snapshots"],
        text=True))
    index = {item["id"]: item["rows"] for item in data}
    assert len(index) == len(data) == 36
    rows = holes = 0
    with TemporaryDirectory() as directory:
        path = Path(directory) / "memory.csv"
        for item in data[:32]:
            expected = sorted(item["rows"], key=lambda r: r["uid"])
            table = []
            for record in expected:
                row = dict(run_id="D04-fixture-"+item["id"][:3], tick=item["tick"],
                           phase="post_tick", uid=record["uid"])
                row.update(zip(sm.MEMORY_COLUMNS,
                               (sm.NULL if v is None else v for v in record["memory"])))
                table.append(row)
                holes += record["memory"].count(None)
            sm.write_table(path, table, sm.MEMORY_FIELDS)
            uids, matrix = sm.read_memory_csv(path)
            assert list(uids) == [r["uid"] for r in expected]
            assert [list(r) for r in matrix] == [r["memory"] for r in expected]
            rows += len(table)
    for b in [0, 1]:
        for missing in [0, 1]:
            child = index[f"{b}-{missing}-7"][-1]
            assert child["memory"][68] == 2 and child["memory"][63] == 1-b
            assert (child["memory"][91] is None) == bool(missing)
    def actor(which, p):
        return index[f"{which}-{p}"][0]
    left, right = (actor("pre", p) for p in [42, 43])
    assert {k:v for k,v in left.items() if k!="p1"} == {k:v for k,v in right.items() if k!="p1"}
    diff = [i for i,(x,y) in enumerate(zip(actor("post",42)["memory"],
                                           actor("post",43)["memory"])) if x!=y]
    assert diff == [42,43]
    assert "ptr" in NODE_FIELDS and "p1" not in NODE_FIELDS
    return dict(snapshots=32, rows=rows, cells=92*rows, holes=holes,
                legacy_node_fields=NODE_FIELDS, pre_equal_memory=True,
                different_p1=[42,43], post_changed_columns=diff)

if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
