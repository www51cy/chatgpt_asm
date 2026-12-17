# M7-T-F2 reconstruction result on d282-run: BLOCKED at A-candidate byte comparison (2026-12-17)

**Outcome: BLOCKED. The reconstructed candidate was built and verified from STABLE_HOST_CORRECTION.md, but its actual SHA256 does not equal A's declared local-candidate SHA256. Under §10 of STABLE_HOST_CORRECTION.md no live approval was generated and no slice 0..5 was executed.**

## A-candidate SHA comparison

A's local incremental ZIP `ASM_M7_TF2_STABLE_HOST_CANDIDATE_DELTA.zip` (12137 B, SHA256 `05ce1e44a8d9aa2d0b5f8dd715b28401e69e24a057583eba3136d37d6e6eb04a`) is not present in the repository, Git objects, or this host, so its bytes cannot be compared or read. Only the declared hashes were available.

| file | A declared SHA256 | actual reconstructed SHA256 | equal |
|---|---|---|---|
| `slice132.py` | `f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6` | `9c7af0bbc9313b0e3239deade29de8c751e78bcdb3d98ec8dea5e0b6196fa155` | no |
| `PROTOCOL.md` | `6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465` | `865f36b86f7448f661f07b1b2ed2b68d828314fc4584adeb35264e181d95db49` | no |
| `verify_candidate.py` | `d764aeb447336c1a86f75e79579a7d66cc937734e7fbe7ac5645f88c96905d32` | `e9bae9451e1bbb9c95f3b6396d5da7498b4efcc820cd781c61dc28ed305cc624` | no |
| `result.json` | `b30635bf0c304b90b8d5fd546bde957c576cf9d02d23b1701f9f2a6d69dead04` | `6fec9957cb09113f26ca1fd6670dc08fb504c0874f89ec7057a1e80f42ccbeb5` | no |

Because the A local bytes are unavailable, the actual textual difference against A's local candidate cannot be enumerated here. Per STABLE_HOST_CORRECTION.md this must be returned to A for separate ruling; this reconstruction does not claim identity with A's local candidate.

## What was reconstructed from the written minimal specification

Independent `m7tf2/` directory; frozen `m7tf/` source and protocol were not modified (`slice132.py` `be34ce12…`, `PROTOCOL.md` `27208c5a…` rechecked). Changes from `m7tf/slice132.py`:

1. New decision name `A_SLICE132_TF2_AFTER_D_READY`.
2. Bind failure commit `03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119`, `authorized_host=d282-run`, and `host_environment_git_blob=32d4e14a7613ba2d030e756c88d06411d5752ecf` in the approval gate.
3. Explicit `work.parent.is_dir()` guard (`work parent missing`) before `source_check`.
4. `host_check()` comparing actual hostname/machine-id/boot-id with committed `external_host_preflight_20261217/environment.json` (`hostname=d282-run`, `machine_id=e801c4db80a644fda3962a0280812f08`, `boot_id=9afa5472-9280-40fc-a5e6-5f1911aebac8`); no other credentials read.
5. Removed the 12-second start-reserve rejection; `elapsed_s` internal timing retained in the cut record.
6. Removed the 20-second finish-wall rejection; external timing/RSS remain operator-measured.

All six cuts/operations, `plan()` output, `source_check`, original-file/physics/reference/observation/archive functions and all other guards are unchanged. `plan` output is byte-identical to `m7tf/plan.json` (and local `plan.json`).

## Actual verification run (read-only, no positive path)

Command and output saved in `verify.time` / `result.json`:

    python3 -B verify_candidate.py /tmp/d09_m7te_audit /tmp/asm_ext_host_20261217/restored_scene /tmp/asm_ext_host_20261217/rebuilt_evidence > result.json

- exit 0, elapsed 3.44 s, max RSS 50844 KiB.
- `source_check` passed on exact 2359-file/11-dir source, DB `eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53`, reference `6ed7b9bd…`; existing reference-only suffix 2241..2244 re-derived; source and old `m7tf` originals unchanged.
- Two actual negative approvals rejected before work/lock creation: `missing` and old `live132_sliced/logs/approval.json` → exit 1, `NO_NEW_AUTHORIZATION`.
- Four isolated guard categories passed with mocked gate and poisoned `source_check` (never entered): non-existent work parent; wrong hostname / wrong machine-id / wrong boot-id; slice `-1`; slice `6`.
- `positive_path_executed: false`; no machine advance, no authority transaction, no new reference; old failure scene/work untouched.

## Boundary

A-candidate identity condition in STABLE_HOST_CORRECTION.md §10 is not satisfied; no new approval was created, no live slices 0..5 were launched, and actual token remains U2240/A2227/v4610. This is a BLOCKED return to A, not a rejection of the stable-host design by execution. D independent audit / new READY for the exact A candidate and A separate ruling remain outstanding. M5 remains sole formal authority; 9a bounded, 9b/10 and I1/I2 not passed; frozen physics unchanged; CI/deployment paused.
