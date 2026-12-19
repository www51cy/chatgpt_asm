# G14-J CSV checkpoint prototype (E3/E4)

This implementation is scoped to the frozen G14-J `DriftProbe` class and `historical-bootstrap-path-b` source profile. It is not a generic checkpoint API for every U1/L567 variant.

## Files
- `checkpoint.py`: typed CSV checkpoint save/restore.
- `test_checkpoint.py`: five fixed-cut uninterrupted-vs-restored continuation test.
- `E3_E4_REPORT.md`: observed results, evidence limits and reproducibility record.
- `ARTIFACTS.sha256`: historical package-volume checksums (delivery record only).
- `artifacts/E3E4/RAW_ARTIFACTS.sha256`: raw uncompressed file inventory.
- `artifacts/E3E4/raw/`: raw CSV files currently mirrored individually.

## Frozen dependency

The exact G14-J runtime source tree is not yet mirrored file-by-file in this repository. The former ZIP was only a local transfer container, not a required remote format. E4-I remains open until the frozen source files and remaining state-bearing CSV/JSON files are committed and a clean-clone test succeeds.

## Reproduce

The test harness is committed, but a clean clone is not yet self-contained. After the remaining raw files and frozen source are mirrored, run the five-cut test from a clean checkout.

## Scope and limitations
- Same frozen class, same T3 input, same Python runtime and source profile.
- Five completed-tick cuts: 0, 1, 24,260, 24,271, 40,001.
- The run crosses first birth at tick 24,270 and reclaim/allocation at tick 40,715.
- This run has no TTL removal; TTL-expiry restore is not evidenced.
- No mid-tick restore, cross-Python-version restore, arbitrary scheduler coverage, or arbitrary shared-object alias proof.
- This is a full-history snapshot, not a minimal effective-state proof.
