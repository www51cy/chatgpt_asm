"""Run the authorized fixed-tape full-coverage candidate once."""

import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = HERE.parent / "verified_rule_carry"
RECORDER = HERE.parent / "address_composition"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    approval = json.loads((HERE / "approval.json").read_text())
    assert sha(Path(__file__)) == approval["runner_sha256"]
    assert approval["candidate_attempts"] == 68488 and approval["baseline_attempts"] == 0
    for file, expected in approval["sources"].items():
        assert sha(ROOT / file) == expected, file
    for row in (BASE / "original/SHA256SUMS").read_text().splitlines():
        expected, name = row.split()
        assert sha(BASE / "original" / name) == expected, name
    with gzip.open(BASE / "original/states.jsonl.gz", "rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == approval["baseline_state_sha256"]
    inherited = importlib.util.spec_from_file_location("sealed_address90_recorder", RECORDER / "run90.py")
    recorder = importlib.util.module_from_spec(inherited)
    inherited.loader.exec_module(recorder)
    from engineering.candidates.u1_full_coverage_cursor import FullCoverageCursorPool

    assert recorder.P["budget_per_arm"] == approval["candidate_attempts"]
    recorder.HERE = HERE
    recorder.AddressCompositionPool = FullCoverageCursorPool
    recorder.PROFILE = "U1/G14-J/full-coverage-cursor-v1"
    return recorder.main()


if __name__ == "__main__":
    assert sys.flags.optimize == 0
    raise SystemExit(main())
