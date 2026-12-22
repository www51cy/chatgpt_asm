"""brw — BR-W minimal memory component (engineering-only).

Standalone package; not tied to any parent namespace.

Public API:
  primary_witness()         canonical W_ms* witness
  campaign()                full B-box enumeration
  br_w_witnesses(succ)      Stage-1 graph witnesses
  hms3(tt, succ, brw_list)  Stage-3 witness
  boundary_demo_n2()        density-relaxed n=2 boundary
  MODES / phi               history update rules
"""

from .history import (
    MODES,
    biessential_tables,
    counter_step,
    phi,
)
from .substrate import (
    S_BAR,
    all_graphs,
    density_ok,
    legal_substrates,
    no_isolate,
    successors,
)
from .witness import (
    boundary_demo_n2,
    br_w_witnesses,
    campaign,
    hms3,
    primary_witness,
)
from . import cell, kernel
from .runtime import Cell
from .channel import PairChannel, strong_rules, words as channel_words

__all__ = [
    "cell",
    "kernel",
    "Cell",
    "PairChannel",
    "channel_words",
    "strong_rules",
    "MODES",
    "S_BAR",
    "all_graphs",
    "biessential_tables",
    "boundary_demo_n2",
    "br_w_witnesses",
    "campaign",
    "counter_step",
    "density_ok",
    "hms3",
    "legal_substrates",
    "no_isolate",
    "phi",
    "primary_witness",
    "successors",
]
