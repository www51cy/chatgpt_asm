"""Mathematical projections derived from observed ASM memory and relation tables.

GF(3) operations here are arithmetic analysis of ternary cells. They do not
assert that the complete ASM transition law is linear over GF(3).
"""
from __future__ import annotations

from typing import Iterable, Sequence

NULL = r"\N"
MEMORY_WIDTH = 92


def _parse_trit(value):
    if value is None or value == "" or value == NULL:
        return None
    if isinstance(value, str):
        try:
            value = int(value)
        except ValueError as exc:
            raise ValueError(f"invalid trit value {value!r}") from exc
    if type(value) is not int or value not in (0, 1, 2):
        raise ValueError(f"trit must be 0, 1, 2 or NULL, got {value!r}")
    return value


def index_memory_rows(rows):
    """Return UID -> 92-cell tuple; reject duplicate UIDs and malformed rows."""
    result = {}
    for row in rows:
        uid = row.get("uid")
        if isinstance(uid, str):
            uid = int(uid)
        if type(uid) is not int:
            raise ValueError(f"invalid UID {uid!r}")
        if uid in result:
            raise ValueError(f"duplicate UID {uid}")
        cells = []
        for address in range(MEMORY_WIDTH):
            key = f"m{address:02d}"
            if key not in row:
                raise ValueError(f"missing memory column {key}")
            cells.append(_parse_trit(row[key]))
        result[uid] = tuple(cells)
    return result


def compare_memory_snapshots(before_rows, after_rows, *, start=0, stop=MEMORY_WIDTH):
    """Separate node births/deaths, structural fill/clear, and ternary value changes."""
    if type(start) is not int or type(stop) is not int or not (0 <= start <= stop <= MEMORY_WIDTH):
        raise ValueError("invalid address interval")
    before = index_memory_rows(before_rows)
    after = index_memory_rows(after_rows)
    before_uids, after_uids = set(before), set(after)
    changes = []
    for uid in sorted(before_uids & after_uids):
        for address in range(start, stop):
            old, new = before[uid][address], after[uid][address]
            if old is None and new is None:
                continue
            if old is None:
                kind, delta = "filled", None
            elif new is None:
                kind, delta = "cleared", None
            elif old != new:
                kind, delta = "changed", (new - old) % 3
            else:
                continue
            changes.append({
                "uid": uid, "address": address, "before": old, "after": new,
                "kind": kind, "delta_mod3": delta,
            })
    return {
        "added_uids": tuple(sorted(after_uids - before_uids)),
        "removed_uids": tuple(sorted(before_uids - after_uids)),
        "changes": tuple(changes),
    }


def trit_delta_matrix(before_rows, after_rows, *, start=0, stop=MEMORY_WIDTH):
    """Build a UID-aligned GF(3) delta projection; structural cells remain None."""
    if type(start) is not int or type(stop) is not int or not (0 <= start <= stop <= MEMORY_WIDTH):
        raise ValueError("invalid address interval")
    before = index_memory_rows(before_rows)
    after = index_memory_rows(after_rows)
    uids = tuple(sorted(set(before) & set(after)))
    matrix = []
    for uid in uids:
        row = []
        for address in range(start, stop):
            old, new = before[uid][address], after[uid][address]
            row.append(None if old is None or new is None else (new - old) % 3)
        matrix.append(tuple(row))
    return {
        "uids": uids,
        "addresses": tuple(range(start, stop)),
        "matrix": tuple(matrix),
        "structural_cells": tuple(
            (uids[i], start + j)
            for i, row in enumerate(matrix) for j, value in enumerate(row)
            if value is None
        ),
    }


def _validated_gf3_matrix(matrix):
    rows = [list(row) for row in matrix]
    if not rows:
        return rows, 0
    width = len(rows[0])
    for i, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"ragged matrix at row {i}")
        for j, value in enumerate(row):
            if type(value) is not int or value not in (0, 1, 2):
                raise ValueError(f"GF(3) entry at ({i},{j}) must be 0, 1 or 2")
    return rows, width


def gf3_rref(matrix):
    """Reduced row-echelon form and pivot columns over the finite field GF(3)."""
    a, width = _validated_gf3_matrix(matrix)
    if not a:
        return tuple(), tuple()
    pivot_row = 0
    pivots = []
    for col in range(width):
        pivot = next((r for r in range(pivot_row, len(a)) if a[r][col] % 3), None)
        if pivot is None:
            continue
        a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
        if a[pivot_row][col] == 2:
            a[pivot_row] = [(2 * x) % 3 for x in a[pivot_row]]
        for r in range(len(a)):
            if r == pivot_row:
                continue
            factor = a[r][col] % 3
            if factor:
                a[r] = [(x - factor * y) % 3 for x, y in zip(a[r], a[pivot_row])]
        pivots.append(col)
        pivot_row += 1
        if pivot_row == len(a):
            break
    return tuple(tuple(x % 3 for x in row) for row in a), tuple(pivots)


def gf3_rank(matrix):
    _, pivots = gf3_rref(matrix)
    return len(pivots)


def gf3_nullspace(matrix):
    """Return a basis for {x : A x = 0} over GF(3), as row vectors."""
    rref, pivots = gf3_rref(matrix)
    if not rref:
        return tuple()
    width = len(rref[0])
    free = [c for c in range(width) if c not in pivots]
    basis = []
    for free_col in free:
        vector = [0] * width
        vector[free_col] = 1
        for row_index, pivot_col in enumerate(pivots):
            vector[pivot_col] = (-rref[row_index][free_col]) % 3
        basis.append(tuple(vector))
    return tuple(basis)


def gf3_matvec(matrix, vector):
    rows, width = _validated_gf3_matrix(matrix)
    if len(vector) != width or any(type(x) is not int or x not in (0, 1, 2) for x in vector):
        raise ValueError("vector must match matrix width and contain only GF(3) values")
    return tuple(sum(a * b for a, b in zip(row, vector)) % 3 for row in rows)


def relation_adjacency(relation_rows, uids, *, relation_type):
    """Create a directed 0/1 adjacency matrix for one selected relation type."""
    uids = tuple(uids)
    if len(set(uids)) != len(uids) or any(type(uid) is not int for uid in uids):
        raise ValueError("uids must be unique integers")
    index = {uid: i for i, uid in enumerate(uids)}
    matrix = [[0] * len(uids) for _ in uids]
    for row in relation_rows:
        if row.get("relation_type") != relation_type:
            continue
        source, target = row.get("source_uid"), row.get("target_uid")
        if isinstance(source, str) and source not in ("", NULL):
            source = int(source)
        if isinstance(target, str) and target not in ("", NULL):
            target = int(target)
        if source not in index or target not in index:
            continue
        matrix[index[source]][index[target]] = 1
    return tuple(tuple(row) for row in matrix)
