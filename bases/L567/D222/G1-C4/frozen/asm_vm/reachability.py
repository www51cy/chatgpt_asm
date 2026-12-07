"""Exact tick-4 preimage search over an explicitly supplied finite content class."""
from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from itertools import combinations, product
from random import Random

from .arms import triggers, write_target
from .constants import N
from .forecast import tick4_state
from .pool import STATE_TRITS
from .state import candidate_step, flat, unpack


def gate_preimages(address: int, value: int) -> Iterator[tuple[int, ...]]:
    """Enumerate the default3 post-update ten-trit prefixes for one gate write."""
    if not 0 <= address < N or not 0 <= value < 3:
        raise ValueError("invalid gate address or trit")
    for raw_address in range(address, 3**5, N):
        digits = tuple(raw_address // 3**i % 3 for i in range(5))
        for left in range(3):
            yield digits + (left, (value - left) % 3, 0, 0, 0)


def iter_hamming_shell(content: Sequence[int], distance: int, *,
                       sites: Iterable[int] | None = None):
    """Yield exact-distance content variants and changed coordinates in trit order."""
    base = tuple(content)
    if len(base) != STATE_TRITS or any(type(v) is not int or v not in (0, 1, 2) for v in base):
        raise ValueError("expected 48 content trits")
    coordinates = tuple(range(STATE_TRITS)) if sites is None else tuple(sorted(set(sites)))
    if (type(distance) is not int or not 0 <= distance <= len(coordinates)
            or any(type(i) is not int or not 0 <= i < STATE_TRITS for i in coordinates)):
        raise ValueError("invalid Hamming distance or site")
    for changed in combinations(coordinates, distance):
        domains = [tuple(v for v in range(3) if v != base[i]) for i in changed]
        for values in product(*domains):
            variant = list(base)
            for index, value in zip(changed, values):
                variant[index] = value
            yield tuple(variant), changed


def tick0_gate_target(content: Sequence[int]) -> tuple[int, int] | None:
    """Evaluate the first default3 gate under the archived initial character."""
    state = flat(candidate_step(unpack(tuple(content)), "甲"))
    return write_target(state) if triggers("default3", 0, state) else None


def select_tick0_gate_preimages(targets: dict[tuple[int, int], int], *, seed: int,
                               max_proposals: int, excluded: Iterable[tuple[int, ...]] = ()):
    """Screen deterministic proposals for pre-update founders at specified quotas."""
    if not targets or any(type(count) is not int or count < 1 for count in targets.values()):
        raise ValueError("gate targets must have positive integer quotas")
    if type(max_proposals) is not int or max_proposals < sum(targets.values()):
        raise ValueError("proposal limit is below the total quota")
    for address, value in targets:
        if type(address) is not int or type(value) is not int or not (
                0 <= address < N and 0 <= value < 3):
            raise ValueError("invalid gate address or trit")
    chosen: dict[tuple[int, int], list[tuple[int, ...]]] = {target: [] for target in targets}
    seen = set(excluded)
    remaining = sum(targets.values())
    rng = Random(seed)
    for attempts in range(1, max_proposals + 1):
        candidate = tuple(rng.randrange(3) for _ in range(STATE_TRITS))
        if candidate in seen:
            continue
        target = tick0_gate_target(candidate)
        if target in targets and len(chosen[target]) < targets[target]:
            chosen[target].append(candidate)
            seen.add(candidate)
            remaining -= 1
            if remaining == 0:
                return chosen, attempts
    raise RuntimeError(f"gate preimage quotas not met after {max_proposals} proposals")


def iter_tick4_preimages(program: Sequence[int], allowed_content: Sequence[Iterable[int]],
                         target_state: tuple) -> Iterator[tuple[int, ...]]:
    """Yield every permitted founder whose complete tick-4 snapshot matches.

    Each of the 48 domains supplies the allowed trits for one content position.
    The program and B103 environment are fixed; unlisted initial states are
    outside the search. A negative answer requires exhausting the iterator.
    """
    tape = tuple(program)
    domains = []
    for domain in allowed_content:
        values = tuple(domain)
        if not values or any(type(v) is not int or v not in (0, 1, 2) for v in values):
            raise ValueError("each tested content position needs a nonempty trit domain")
        domains.append(tuple(sorted(set(values))))
    if len(domains) != STATE_TRITS:
        raise ValueError(f"expected {STATE_TRITS} content domains")
    for content in product(*domains):
        if tick4_state((content, tape)) == target_state:
            yield content
