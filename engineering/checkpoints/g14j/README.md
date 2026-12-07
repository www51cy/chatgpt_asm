# G14-J CSV checkpoint prototype (E3/E4)

This implementation is deliberately scoped to the frozen G14-J `DriftProbe` class and the `historical-bootstrap-path-b` source profile. It is not a generic checkpoint API for every U1/L567 variant.

## Files

- `checkpoint.py`: typed CSV checkpoint save/restore; no pickle or eval.
- `test_checkpoint.py`: five fixed-cut uninterrupted-vs-restored continuation test.
- `E3_E4_REPORT.md`: observed results, exact limits, and reproducibility record.
- `ARTIFACTS.sha256`: hashes of the four experiment archive volumes.
- `ARTIFACT_UPLOAD.md`: exact remote target paths, byte counts and hashes required to close E4-I.

## Frozen dependency required

Place the exact `G14J_FROZEN_CORE_v1.zip` next to this README and extract it into a directory named `base/` in this folder. The archive is included inside the experiment CORE volume `ASM_E3E4_CSV_checkpoint_CORE_v1.zip`. The dependency is not yet mirrored as extracted source files in this Git repository; therefore this PR contains the implementation and verification harness, but is not yet a self-contained source checkout.

The checkpoint's `source_id()` hashes `base/*.py` and `base/source/**/*.py`. It pins the frozen engine dependency used by this test. It does **not** hash the checkpoint/observer implementation itself; the Git commit pins those files. A future schema revision should include converter-code digests in the checkpoint manifest.

## Reproduce (Python 3.13.5)

Run from a clean working copy of this directory:

```bash
unzip -q G14J_FROZEN_CORE_v1.zip -d base
PYTHONPATH=../../interfaces:base/source:base:. python test_checkpoint.py
```

The test creates a new `results/` directory and intentionally fails if it already exists. Run in a clean copy or move prior results aside.

## Scope and limitations

- Same frozen class, same T3 input, same Python runtime and source profile.
- Five completed-tick cuts: 0, 1, 24,260, 24,271, 40,001.
- Checks full instance fields, Node slots, typed histories, RNG state and callable identity at cut/terminal states; compares Node slots and selected dynamic relations on every continuation tick.
- The run crosses first birth at tick 24,270 and reclaim/allocation at tick 40,715.
- This run has no TTL removal; TTL-expiry restore is not evidenced.
- No mid-tick restore, cross-Python-version restore, arbitrary scheduler coverage, or arbitrary shared-object alias proof.
- CSV hashes detect corruption relative to the manifest; they do not authenticate a maliciously replaced manifest.
- This checkpoint is a full-history snapshot, not a minimal effective-state model or a bounded incremental checkpoint.
