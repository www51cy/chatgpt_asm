#!/usr/bin/env python3
"""M1R reference executable kernel (design-phase whole-machine candidate).

This is a deterministic reference model constructed from the historical
assets §163 (material-directed routing), §171 (continuous production /
consumption / reformation), §195 (descendant self-product comparison) and
§230 (old/new whole-inheritance failure).  It is NOT a natural run and makes
no Stage/natural claim.  Core design differences vs frozen U1-R:
- rule=content: executable relation words are ordinary material cells, never a
  separate preloaded code field;
- versioned material retention: every write creates a new version; old
  versions remain readable with explicit provenance and retention cost, so
  input overwrite cannot erase a function before its reader;
- structured production order: a reader may consume a prior version and
  publish a unique successor version; independent same-generation competing
  writes on one cell are explicit conflicts (never silently resolved by
  old/new priority);
- no fixed 92-cell or 3-slot ceiling in this reference kernel; addresses are
  material cells in a linear address space and readers are ordinary relations.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

@dataclass(frozen=True)
class Version:
    cell: int
    ver: int
    value: int
    producer: str
    sources: Tuple[Tuple[int, int], ...]  # (cell, version) consumed

class MaterialStore:
    def __init__(self, values: List[int]):
        self.next_ver = 1
        self.latest: Dict[int, int] = {}
        self.versions: Dict[Tuple[int, int], Version] = {}
        self.cells = len(values)
        for i, v in enumerate(values):
            self.write(i, v, producer="init")
    def read(self, cell: int, ver: Optional[int] = None) -> Tuple[int, int]:
        if not (0 <= cell < self.cells):
            raise IndexError("cell")
        v = self.latest[cell] if ver is None else ver
        rec = self.versions[(cell, v)]
        return rec.value, v
    def write(self, cell: int, value: int, producer: str,
              sources: Tuple[Tuple[int, int], ...] = ()) -> int:
        if not (0 <= cell < self.cells) or value not in (0, 1, 2):
            raise ValueError("cell/value")
        ver = self.next_ver; self.next_ver += 1
        self.versions[(cell, ver)] = Version(cell, ver, value, producer, tuple(sources))
        self.latest[cell] = ver
        return ver
    def read_version(self, cell: int, ver: int) -> int:
        return self.versions[(cell, ver)].value
    def retention_cost(self) -> int:
        return len(self.versions)

@dataclass(frozen=True)
class Relation:
    rid: str
    word: Tuple[int, int, int, int]   # material-encoded rule (op,arg)
    target_rule: str
    reads: Tuple[Tuple[int, int], ...]  # (cell, version) actually consumed
    write_cell: int
    write_value: int

class ProductionEngine:
    """Structured causal production with explicit version provenance."""
    def __init__(self, store: MaterialStore):
        self.store = store
        self.committed: List[Relation] = []
        self.conflicts: List[dict] = []
    def submit_generation(self, proposed: List[Relation]) -> dict:
        # Check independent competing writes: same target cell different values
        # in the same generation are explicit unresolved conflicts.
        by_cell: Dict[int, set] = {}
        for r in proposed:
            by_cell.setdefault(r.write_cell, set()).add(r.write_value)
        bad = {c: vs for c, vs in by_cell.items() if len(vs) > 1}
        if bad:
            self.conflicts.append({"fields": sorted(bad), "values": {str(c): sorted(v) for c, v in bad.items()}})
            return {"committed": 0, "conflict_fields": sorted(bad)}
        # Ordered chain on the same cell is permitted when a later writer
        # consumes an earlier writer's version from this same generation.
        produced_by: Dict[Tuple[int, int], str] = {}
        accepted = []
        pending = list(proposed)
        while pending:
            progressed = False
            for r in list(pending):
                # any read pointing to a version produced in this generation must already be accepted
                same_gen = [(c, v) for c, v in r.reads if (c, v) in produced_by]
                if same_gen and not all(produced_by.get(k) in {a.rid for a in accepted} for k in same_gen):
                    continue
                est = self.store.write(r.write_cell, r.write_value, r.rid, r.reads)
                produced_by[(r.write_cell, est)] = r.rid
                accepted.append(r); pending.remove(r); progressed = True
            if not progressed:
                # unrooted cyclic dependency
                self.conflicts.append({"cyclic": [r.rid for r in pending]})
                return {"committed": len(accepted), "conflict_fields": ["cyclic"]}
        self.committed.extend(accepted)
        return {"committed": len(accepted), "conflict_fields": []}

def route_by_material(rule_cell_values: List[int], addresses: List[int]) -> int:
    """§163-style material-directed route: rule material (independent trits)
    selects the destination index; changing rule changes destination without
    hidden code."""
    code = 0
    for i, v in enumerate(rule_cell_values):
        code += v * (3 ** i)
    return addresses[code % len(addresses)]
