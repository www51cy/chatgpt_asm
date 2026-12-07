"""Replay a fixed tape that diverts stale-value writes away from verified code cells."""
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_create_read_opportunity import FollowProbe, advance, make_tape
from asm_core.experiments.uid7_han_routed_multi_source import CHECKPOINTS, KEEP
from asm_core.experiments.uid7_han_terminal_constraints import ROOT, replace

PREFIX_EDITS = ((89390, "9"), (89394, "二"), (89395, "!"))
# At each listed tick, the ordinary NEXT result would overwrite an inherited
# verified address with a value read from a different source address.
ROUTES = (
    (89432, "<", 57, 48, 78), (89466, "U", 59, 48, 36),
    (89479, "ま", 54, 53, 34), (89487, "z", 49, 51, 53),
    (89529, "ほ", 82, 60, 30), (89558, "#", 89, 48, 44),
    (89695, "-", 59, 48, 32), (89713, "(", 69, 53, 17),
    (89808, '"', 49, 58, 21), (89919, "z", 75, 51, 32),
    (90000, "0", 71, 56, 10),
)
END = 92530


def fixed_tape():
    tape = list(make_tape())
    tape[89380], tape[89384], tape[89385] = "!", "凩", "ΐ"
    for tick, char in PREFIX_EDITS + tuple((t, c) for t, c, *_ in ROUTES):
        tape[tick] = char
    return "".join(tape)


def replay(tape, run_id):
    pool, active = FollowProbe(tape), set()
    writes, losses, births = [], [], []
    for tick in range(END + 1):
        checks_at = len(pool.copy_checks)
        writes_at = len(pool.writes)
        birth = advance(pool, tick, active)
        verified = {(c["tick"], c["ptr"]) for c in pool.copy_checks[checks_at:]
                    if c["writer"] == 7 and c["recipient"] == 9 and c["actual_read"]}
        for w in pool.writes[writes_at:]:
            if w["uid"] != 9 or w["address"] < 48:
                continue
            row = dict(run_id=run_id, tick=tick, uid=9, address=w["address"],
                       source_tick=w.get("source_tick"), source_address=w.get("source_address"),
                       write_pc=w.get("pc"), same_address_verified=(tick, w["address"]) in verified)
            writes.append(row)
            if (tick > max(CHECKPOINTS) and w["address"] in KEEP
                    and not row["same_address_verified"]):
                losses.append(row)
        if birth:
            births.append(birth)
            break
        if tick == max(CHECKPOINTS):
            assert active == KEEP
    child_birth = next((e for e in births if e[2:4] == (7, 9)), None)
    row = dict(run_id=run_id, tape_sha=pool.input_tape_sha256,
               seal=child_birth[1] if child_birth else None, observed_through=tick,
               inherited_verified=len(KEEP), retained_verified=len(KEEP & active),
               final_verified=len(active), lost="|".join(map(str, sorted(KEEP - active))),
               added="|".join(map(str, sorted(active - KEEP))),
               accepted=bool(child_birth and KEEP <= active and len(active - KEEP) >= 1),
               verified_program_writes=len(writes), unverified_overwrites_of_inherited=len(losses),
               births_from_uid7=len(births))
    return row, writes, losses


def main():
    tape = fixed_tape()
    observed, writes, losses = replay(tape, "fixed_replay")
    assert observed["seal"] == 90132
    assert observed["retained_verified"] == len(KEEP)
    assert observed["final_verified"] == len(KEEP) + 1
    assert not observed["lost"] and observed["added"] == "52"
    # A second full replay verifies that the tabulated result is reproducible.
    reproduced, _, _ = replay(tape, "replay_check")
    assert observed == {**reproduced, "run_id": observed["run_id"]}
    edit_rows = [dict(run_id="fixed_replay", tick=t, uid=7, character=c,
                      stage="construct_18_sources", avoided_address="", selected_address="",
                      stale_source_address="")
                 for t, c in ((89380, "!"), (89384, "凩"), (89385, "ΐ"))]
    edit_rows += [dict(run_id="fixed_replay", tick=t, uid=7, character=c,
                       stage="acquire_source_52", avoided_address="", selected_address="",
                       stale_source_address="") for t, c in PREFIX_EDITS]
    edit_rows += [dict(run_id="fixed_replay", tick=t, uid=7, character=c,
                       stage="avoid_unverified_overwrite", avoided_address=a,
                       selected_address=d, stale_source_address=s)
                  for t, c, a, d, s in ROUTES]
    write_bundle(ROOT, dict(runs=[observed], tables={
        "edits": dict(columns=list(edit_rows[0]), rows=edit_rows),
        "verified_writes": dict(columns=list(writes[0]), rows=writes),
        "losses": dict(columns=list(losses[0]) if losses else
                       ["run_id", "tick", "uid", "address", "source_tick", "source_address", "write_pc",
                        "same_address_verified"], rows=losses),
    }), prefix="uid7_han_write_avoidance_")


if __name__ == "__main__":
    main()
