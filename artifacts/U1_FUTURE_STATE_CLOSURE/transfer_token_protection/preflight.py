"""Verify the frozen §90 comparison inputs without stepping any machine."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASELINE = HERE.parent / "address_composition"
EXPECTED_MANIFEST = "6690eb56bce335715f80aaa06ba84cc65b0fb973"
CANDIDATE_SHA256 = "0028e6a652ad9cf6b9c78a442d12966ced29ca05492bc1e64317b187affc17db"


def check_file(path, expected, problems):
    if not path.is_file():
        problems.append(f"MISSING {path.relative_to(ROOT)}")
    else:
        with path.open("rb") as source:
            actual = hashlib.file_digest(source, "sha256").hexdigest()
        if actual != expected:
            problems.append(f"HASH MISMATCH {path.relative_to(ROOT)}")


def main():
    problems = []
    candidate = ROOT / "engineering/candidates/u1_transfer_token_protection.py"
    check_file(candidate, CANDIDATE_SHA256, problems)
    protocol_path = BASELINE / "protocol90.json"
    if protocol_path.is_file():
        protocol = json.loads(protocol_path.read_text())
        tape = protocol["inputs"]["original"]
        check_file(ROOT / tape["path"], tape["sha256"], problems)
    else:
        problems.append(f"MISSING {protocol_path.relative_to(ROOT)}")

    manifest = BASELINE / "original/SHA256SUMS"
    if manifest.is_file():
        raw = manifest.read_bytes()
        blob = f"blob {len(raw)}\0".encode() + raw
        if hashlib.sha1(blob).hexdigest() != EXPECTED_MANIFEST:
            problems.append(f"HASH MISMATCH {manifest.relative_to(ROOT)}")
        else:
            for row in raw.decode().splitlines():
                digest, filename = row.split()
                check_file(manifest.parent / filename, digest, problems)
    else:
        problems.append(f"MISSING {manifest.relative_to(ROOT)}")

    if problems:
        print("\n".join(problems))
        return 1
    print("Candidate, input and sealed comparator matched. Zero machine steps.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
