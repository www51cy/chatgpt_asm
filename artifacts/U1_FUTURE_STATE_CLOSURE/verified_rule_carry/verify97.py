"""Check actual event attribution and continuity of prebirth rule carries."""

from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys


def verify(directory):
    for row in (directory / "SHA256SUMS").read_text().splitlines():
        expected, name = row.split()
        with (directory / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, name
    result = json.loads((directory / "result.json").read_text())
    count = result["done"]
    assert result["status"] in ("NO_LIVE", "BUDGET_COMPLETE")
    assert count == result["issued"] and 0 < count <= 68488
    with (directory / "attempts.jsonl").open() as stream:
        for tick in range(count):
            for kind in ("attempt", "done"):
                assert json.loads(next(stream)) == dict(event=kind, n=tick + 1, tick=tick)
        assert json.loads(next(stream)) == dict(event="arm_end", issued=count, done=count, status=result["status"])
        assert not stream.read()
    raw = gzip.decompress((directory / "events.json.gz").read_bytes())
    assert hashlib.sha256(raw).hexdigest() == result["events_hash"]
    logs = json.loads(raw)
    assert {key: len(rows) for key, rows in logs.items()} == result["ledger_sizes"]
    births = [event for event in logs["events"] if event[0] == "BIRTH"]
    assert births == result["births"]
    capture = {
        (e["tick"], tuple(e["pair"]), tuple(e["token"]))
        for e in logs["address_events"] if e["kind"] == "capture"
    }
    verified = {
        (e["tick"], e["writer"], e["recipient"], e["ptr"])
        for e in logs["copy_checks"] if e["actual_read"]
    }
    carry_at = defaultdict(list)
    for tick, pair, token, index, old, new in logs["rule_carries"]:
        assert (tick, tuple(pair), tuple(token)) in capture
        assert (tick, *pair, token[1]) in verified
        assert index == 45 + (token[1] - 48) % 3 and old != new
        carry_at[tick].append((pair[1], index, old, new))
    birth_at = {b[3]: b[1] for b in births}
    active = {}
    retained = []
    tick = -1
    digest = hashlib.sha256()
    with gzip.open(directory / "states.jsonl.gz", "rb") as stream:
        for line in stream:
            digest.update(line)
            time, rows = json.loads(line)
            assert time == tick + 1
            tick = time
            nodes = {n[0]: n for n in rows}
            for uid, index, old, new in carry_at[tick]:
                assert nodes[uid][3][index] == new
                active[uid, index] = (tick, new)
            for (uid, index), (origin, value) in list(active.items()):
                if uid not in nodes or nodes[uid][3][index] != value:
                    del active[uid, index]
                elif birth_at.get(uid) == tick:
                    retained.append(dict(uid=uid, index=index, carry_tick=origin, birth_tick=tick, value=value))
                    del active[uid, index]
    assert tick + 1 == count and digest.hexdigest() == result["states_hash"]
    return dict(done=count, status=result["status"], births=[b[:5] for b in births],
                rule_carries=len(logs["rule_carries"]), retained_at_birth=retained,
                address_conversions=sum(e["kind"] == "consume" for e in logs["address_events"]))


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True))
