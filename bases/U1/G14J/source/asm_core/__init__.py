"""asm_core — the original four-character blank-origin engine (path-b) with an
optional widened input law.

One engine only:

  ``BootstrapPool`` / ``run_bootstrap`` restore the original path-b mechanisms
  (distributed SHA gate, mutation revival, local control flow, protection/release)
  with an initially zero 44-trit program and, by default, the historical 乙丙丁甲
  input law. ``input_law="widened"`` runs the SAME engine on the widened law that
  reads the UTF-8 integer ``n`` across three base-3 windows instead of the
  sigma-collapsing historical law. Birth outcomes still depend on the seed and tape.

The former path-a (``World`` / ``Runtime`` / ``P1Profile`` widened-input P1
mirror) has been removed: it could describe per-character dynamics but could not
originate a copier from a blank program, so it is not part of this package.

STATUS: DERIVED / CANDIDATE / UNAUDITED. Not frozen, no independent audit, NOT
switched into production (``asm_vm`` untouched, remains authoritative).
"""
from __future__ import annotations

from .bootstrap import BootstrapPool, run_bootstrap

__all__ = ["BootstrapPool", "run_bootstrap"]
