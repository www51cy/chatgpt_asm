"""Reuse §90's single-arm recorder with an explicit, pinned approval."""

import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

from preflight import BASELINE, HERE, ROOT, main as preflight


BASE_RUNNER_SHA256 = "881397694f78a40ca5d4f8f5a00fc3cb96e9f6f1702d69b7f145535811c0181e"


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def observed_pool_class():
    from engineering.candidates.u1_transfer_token_protection import TransferTokenProtectionPool

    class ObservedTransferTokenProtectionPool(TransferTokenProtectionPool):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.token_vetoes = []

        def _veto_gate(self, ordinal, tick, uid, pc, address, old, new,
                       state_sha256, would_commit):
            decision = super()._veto_gate(
                ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit
            )
            if decision:
                pair = self.active_key(self.nodes[uid])
                self.token_vetoes.append(dict(
                    ordinal=ordinal, tick=tick, pair=pair,
                    token=self.address_token.get(pair), address=address,
                    old=old, new=new, digest=state_sha256,
                ))
            return decision
    return ObservedTransferTokenProtectionPool


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approval", type=Path, help="A's committed execution approval")
    args = parser.parse_args()
    if args.approval is None:
        return preflight()

    try:
        approval_path = args.approval.resolve().relative_to(ROOT)
        committed = subprocess.check_output(
            ["git", "show", f"HEAD:{approval_path.as_posix()}"], cwd=ROOT
        )
    except (ValueError, subprocess.CalledProcessError):
        parser.error("approval must exist in the checked-out Git commit")
    if args.approval.read_bytes() != committed:
        parser.error("approval differs from the checked-out Git commit")
    approval = json.loads(committed)
    if approval != {
        "status": "APPROVED",
        "task": "transfer-token-protection",
        "runner_sha256": sha256(Path(__file__)),
        "candidate_attempts": 68488,
        "baseline_attempts": 0,
    }:
        parser.error("approval does not bind this runner and fixed budget")
    if preflight():
        return 1

    inherited_path = BASELINE / "run90.py"
    if sha256(inherited_path) != BASE_RUNNER_SHA256:
        parser.error("inherited recorder hash mismatch")
    spec = importlib.util.spec_from_file_location("transfer_token_address90", inherited_path)
    recorder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recorder)
    recorder.HERE = HERE
    recorder.AddressCompositionPool = observed_pool_class()
    recorder.PROFILE = "U1/G14-J/transfer-token-protection-v1"
    return recorder.main()


if __name__ == "__main__":
    raise SystemExit(main())
