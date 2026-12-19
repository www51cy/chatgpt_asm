"""asm_vm — production-grade reimplementation of the frozen ASM rule-tape VM.

Scope (phased; see README.md):
  phase 1  arbitrary-character input domain (ENV-U1)  -> input_domain.py
  phase 1  frozen 48-trit local law (candidate + ref)  -> law.py
  phase 2  48-trit state advance (S/Extended)         -> state.py
  phase 2  ISA decode / Node / Pool / FairPool / TTL  -> isa.py, node.py, pool.py, fairpool.py
  phase 2  world runner + regression (end_hash parity)-> world.py
  phase 3  six write-gating arms + B103 whole-machine parity -> arms.py
  later    S3 world expansion (authorization-gated)    -> (pending)

Design rules (production):
  - no imports of any package/audit script; deterministic; no global mutable state;
  - every numeric claim is recomputed here and asserted in the test runner;
  - this is INSTRUMENT code, not scientific evidence. It carries no claim about
    open-ended evolution; layer status of the parent line is SCIENCE-0.
"""
from __future__ import annotations

VERSION = "0.4.0"

__all__ = ["VERSION"]
