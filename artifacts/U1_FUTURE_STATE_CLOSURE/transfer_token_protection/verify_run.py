"""Verify the sealed run and identify bounded veto/NEXT/production witnesses."""

import gzip
import hashlib
import json
from pathlib import Path


def verify(directory):
    for row in (directory / "SHA256SUMS").read_text().splitlines():
        expected, filename = row.split()
        with (directory / filename).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, filename
    result = json.loads((directory / "result.json").read_text())
    assert result["status"] in {"NO_LIVE", "BUDGET_COMPLETE"}
    assert 0 <= result["issued"] == result["done"] <= 68488
    with (directory / "attempts.jsonl").open() as ledger:
        for tick in range(result["done"]):
            for event in ("attempt", "done"):
                assert json.loads(next(ledger)) == dict(event=event, tick=tick, n=tick + 1)
        assert json.loads(next(ledger)) == {
            "event": "arm_end", "status": result["status"],
            "issued": result["issued"], "done": result["done"],
        }
        assert not ledger.read()

    with gzip.open(directory / "states.jsonl.gz", "rb") as stream:
        digest = hashlib.sha256()
        count = 0
        for line in stream:
            tick, _ = json.loads(line)
            assert tick == count
            count += 1
            digest.update(line)
        assert count == result["done"] and digest.hexdigest() == result["states_hash"]
    event_bytes = gzip.decompress((directory / "events.json.gz").read_bytes())
    assert hashlib.sha256(event_bytes).hexdigest() == result["events_hash"]
    logs = json.loads(event_bytes)
    assert result["ledger_sizes"] == {key: len(rows) for key, rows in logs.items()}
    births = [event for event in logs["events"] if event[0] == "BIRTH"]
    assert births == result["births"]

    captures = {
        (tuple(event["pair"]), tuple(event["token"]))
        for event in logs["address_events"] if event["kind"] == "capture"
    }
    consumes = {
        (tuple(event["pair"]), tuple(event["token"])): event
        for event in logs["address_events"] if event["kind"] == "consume"
    }
    witnesses = []
    for veto in logs["token_vetoes"]:
        key = tuple(veto["pair"]), tuple(veto["token"])
        assert key in captures and veto["address"] == key[1][1]
        assert veto["old"] != veto["new"]
        recorded = logs["generic_writes"][veto["ordinal"]]
        assert recorded["tick"] == veto["tick"] and recorded["address"] == veto["address"]
        assert recorded["uid"] == key[0][0] and recorded["state_sha256"] == veto["digest"]
        assert recorded["old"] == veto["old"] and recorded["new"] == veto["new"]
        assert recorded["changed"] == 0
        consumption = consumes.get(key)
        if consumption is None or consumption["tick"] < veto["tick"]:
            continue
        for check in logs["copy_checks"]:
            if (check["actual_read"] and (check["writer"], check["recipient"]) == key[0]
                    and check["ptr"] == consumption["result"]
                    and consumption["tick"] < check["source"]["tick"] <= check["tick"]):
                for birth in births:
                    if tuple(birth[2:4]) == key[0] and birth[1] >= check["tick"]:
                        witnesses.append(dict(veto=veto, consumption=consumption, check=check, birth=birth[:5]))
    return {
        "done": result["done"], "status": result["status"], "births": len(births),
        "vetoes": len(logs["token_vetoes"]), "candidate_witnesses": witnesses,
        "boundary": "Candidate links require a subsequent pointer-continuity check.",
    }


if __name__ == "__main__":
    import sys

    print(json.dumps(verify(Path(sys.argv[1])), ensure_ascii=False, sort_keys=True))
