# E2-D L567 exact-profile checkpoint/restore report

Profile: `L567/D222/G1-C4`; frozen source unchanged; Python 3.13.5; stdlib only.

## Format and compatibility

`checkpoint_l567.py` adds a JSON checkpoint envelope with SHA256. It binds the exact profile, frozen source manifest hash, pool class and full MRO, step function identity, exact input tape SHA256, next-tick cursor, every serializable pool instance attribute except the separately encoded node map/RNG/step function, all 12 Node slots, and `random.Random` state. Restore constructs a fresh pool using the exact same profile and tape, rejects source/profile/input/class/MRO/step-function mismatch, then restores all state. It rejects mid-tick and post-run capture. It does not modify frozen VM source.

## Actual resume experiment

Fixture `D220-E0-04`, first natural births at ticks 282, 564, 566, 1126; first TTL removal at tick 567. Checkpoints were taken at completed-tick cursors 281, 282, 566, 567, 568 (before first birth, after first birth, immediately before TTL removal, after TTL removal, and immediately after). Each restored branch was compared with uninterrupted execution at the checkpoint and after every subsequent tick, over the complete pool attributes, all node slots/memory, event/provenance/write/removal ledgers, counters, and RNG state. All five branches were byte-canonical full-state equal through the same natural terminal at cursor 1745: 4 births, 9 removals. This is stronger than comparing output counts or final matrix only.

Tests: profile registry 4/4; checkpoint 4/4; total 8/8 PASS. Additional 2000-character no-birth TTL probe also matched at cursors 1, 566, 567, 568; principal accepted test is the natural D220-E0-04 birth/TTL fixture.

## Explicit boundaries

- Accepted only for this exact L567/D222/G1-C4 source/profile and same input tape.
- Not a cross-version migration format, not an adapter for other L567 variants, and not a U1 checkpoint format.
- This does not yet provide a common dual-base CLI, remote L567 CI, or remote mirror of all L567 frozen sources/fixtures.
- Checkpoint capture is at completed-tick boundaries only; no mid-tick checkpoint.
- No scientific stage promotion or new natural evolution claim.
