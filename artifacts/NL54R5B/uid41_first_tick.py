"""Check D's corrected widened table with the restored native DriftProbe."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re

from uid41_stream import INPUT_SHA, R, START, T52, start_pool, state_sha, snapshot_state
from asm_core._bootstrap.state import flat, unpack
from asm_core.state import candidate_step as widened_step

ANCHOR = "220bff7871775c23e00dbbf4a0f6d1f7719015b1"
AUDIT = R.parents[1] / "science/NL54R5B/AUDIT.md"
NATURAL = (2, 0)
STOP = 620113


def preflight():
    audit = AUDIT.read_text()
    expected = {(int(a), int(b)): value for a, b, value in re.findall(
        r"^\|([012])\|([012])\|[012]\|[012]\|[^|]+\|([012]{48})\|$", audit, re.M)}
    combinations = list(itertools.product(range(3), repeat=2))
    assert set(expected) == set(combinations), expected
    source = start_pool()
    assert source.input_law == "widened" and source.step_fn is widened_step
    char = T52[START]
    assert char == "往"
    rows = []
    for a, b in combinations:
        pool = start_pool()
        node = pool.nodes[41]
        assert node.mem[28] == 2 and node.mem[35] == 0
        node.mem[28], node.mem[35] = a, b
        inputs = node.mem[:48]
        value = tuple(flat(pool.step_fn(unpack(inputs), char)))
        observed = []
        native = pool._update_states

        def observe(tick):
            native(tick)
            observed.append(tuple(pool.nodes[41].mem[:48]))

        pool._update_states = observe
        pool.step(START)
        assert observed == [value], (a, b, observed, value)
        actual = "".join(map(str, value))
        differences = [i for i, (x, y) in enumerate(zip(actual, expected[NATURAL])) if x != y]
        row = dict(input=[a, b], complete_input=inputs, actual=actual, expected=expected[a, b],
                   differences=differences, cells=[value[28], value[35]])
        print(json.dumps(row), flush=True)
        assert actual == expected[a, b], row
        rows.append(row)
    assert all(len(cls.__name__) for cls in type(source).__mro__)
    return dict(anchor=ANCHOR, step_fn=f"{source.step_fn.__module__}:{source.step_fn.__qualname__}",
                source_manifest_sha256=hashlib.sha256((R / "dependency/SOURCE_SUBSET.sha256").read_bytes()).hexdigest(),
                checkpoint_sha256=hashlib.sha256((R / "UID41_checkpoint.json").read_bytes()).hexdigest(),
                checkpoint_projection_sha256=state_sha(snapshot_state(source)),
                input_sha256=INPUT_SHA, bounds=[START, STOP - 1], input_utf8=char.encode().hex(),
                mro=[f"{cls.__module__}:{cls.__qualname__}" for cls in type(source).__mro__], rows=rows)


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(preflight(), indent=2, sort_keys=True) + "\n")
