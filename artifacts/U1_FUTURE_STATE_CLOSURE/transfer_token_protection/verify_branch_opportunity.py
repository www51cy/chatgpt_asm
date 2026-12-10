"""Screen a same-token BRANCH consumer against the sealed §95 event stream."""

from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys


EVENT_SHA256 = "dfc8e3750da6c8ccb2ad219e6baab738e8727a6fc5c24c6a10102fb28ec1ecc8"


def main(path):
    raw = gzip.decompress(path.read_bytes())
    if hashlib.sha256(raw).hexdigest() != EVENT_SHA256:
        raise ValueError("input is not the sealed §95 candidate event stream")
    events = json.loads(raw)
    tokens_by_tick = defaultdict(list)
    branches_by_tick = defaultdict(list)
    for event in events["address_events"]:
        tokens_by_tick[event["tick"]].append(event)
    for tick, uid, _hit, _argument in events["branches"]:
        branches_by_tick[tick].append(uid)

    active = set()
    possible = []
    total = 0
    for tick in sorted(tokens_by_tick.keys() | branches_by_tick.keys()):
        changes = tokens_by_tick.get(tick, ())
        # Overapproximate opportunity: count both carried tokens and any
        # same-tick capture, regardless of within-tick release or instruction order.
        possible_pairs = active | {
            tuple(event["pair"]) for event in changes if event["kind"] == "capture"
        }
        for uid in branches_by_tick.get(tick, ()):
            total += 1
            # Counting any pair of this parent is an additional upper bound.
            if any(pair[0] == uid for pair in possible_pairs):
                possible.append([tick, uid])
        for event in changes:
            pair = tuple(event["pair"])
            if event["kind"] == "capture":
                active.add(pair)
            else:
                active.discard(pair)

    print(json.dumps({
        "branch_slots": total,
        "possible_shared_token_branch_slots": possible,
        "actual_token_consumes": sum(e["kind"] == "consume" for e in events["address_events"]),
        "machine_steps": 0,
    }, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
