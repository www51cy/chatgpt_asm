# E2-D L567 exact-profile checkpoint/restore report
Date 2026-12-07. Profile L567/D222/G1-C4; Python 3.13.5; stdlib only; frozen VM unchanged.

## Format
Local standalone adapter checkpoint_l567.py writes a SHA256-protected JSON envelope binding exact profile, frozen source manifest hash, Pool class/full MRO, step-function identity, exact input tape hash, next-tick cursor, every serializable pool instance attribute except separately encoded nodes/RNG/step function, all 12 Node slots, and random.Random state. Restore constructs a fresh pool with exact profile and same tape, rejects source/profile/input/class/MRO/step mismatch, then restores all state. Mid-tick/post-run capture rejected.

## Experiment
D220-E0-04 first natural births at ticks 282, 564, 566, 1126; first TTL removal at tick 567. Checkpoint cursors 281, 282, 566, 567, 568 (before first birth, after first birth, before first TTL removal, after first TTL removal, immediately after). Every restored branch matched uninterrupted execution at checkpoint and every subsequent tick using canonical full state: all pool attributes, all node slots and memory, event/provenance/write/removal ledgers, counters and RNG. All five reached same natural terminal cursor 1745, 4 births, 9 removals. 8/8 tests passed (4 profile tests, 4 checkpoint tests). Separate 2000-char TTL-only probe also passed at cursors 1/566/567/568.

## Boundaries
Exact L567/D222/G1-C4 only, same source and tape. Not a migration format, other L567 variants or U1. No shared dual-base CLI, no L567 remote CI, and full L567 source/fixture mirror remains pending. Completed-tick checkpoints only. No scientific stage promotion.

Local package ASM_E2D_L567_checkpoint_restore_partial_v1.zip SHA256 512af97177641946665c9fd025be12c0f7c8febe37683745efee24a79ca9d999; 297 KiB; ZIP test PASS.
