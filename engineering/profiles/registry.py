"""Explicit machine-profile registry; no silent physics fallback."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Profile:
    name: str
    status: str
    runner: str | None
    matrix_width: int
    content_width: int
    program_width: int
    checkpoint: bool

PROFILES = {
    "L567/D222/G1-C4": Profile("L567/D222/G1-C4", "run", "bases/L567/D222/G1-C4/run_l567.py", 92, 48, 44, True),
    "U1/G14-J/historical-bootstrap-path-b": Profile(
        "U1/G14-J/historical-bootstrap-path-b", "run",
        "engineering/adapters/u1_g14j.py", 92, 48, 44, True),
}

def resolve_profile(name: str, *, operation: str = "run") -> Profile:
    if not isinstance(name, str) or name not in PROFILES:
        raise ValueError(f"unsupported machine profile: {name!r}; no fallback is permitted")
    profile = PROFILES[name]
    if operation == "run" and profile.status != "run":
        raise RuntimeError(f"profile {name} has no standalone run adapter")
    if operation == "checkpoint" and not profile.checkpoint:
        raise RuntimeError(f"profile {name} has no accepted checkpoint/restore adapter")
    if operation not in ("run", "verify", "checkpoint"):
        raise ValueError(f"unsupported operation: {operation}")
    return profile
