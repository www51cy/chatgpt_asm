# M7-T-F2 stable-host reconstruction (BLOCKED at A-candidate SHA comparison)

This directory contains an independent reconstruction of the M7-T-F2 minimal revision specified by `../STABLE_HOST_CORRECTION.md`. Frozen `../m7tf/` is untouched. The reconstruction verifies functionally (plan byte-identical, read-only source check, two negative approval rejections, four isolated guards), but its source/protocol/verifier/result SHA256 values differ from the A local candidate hashes stated in STABLE_HOST_CORRECTION.md; the A local ZIP is absent from this repo/host. Per §10 no new approval was generated and no positive slice was run.

Files: `slice132.py` (reconstructed script), `PROTOCOL.md`, `verify_candidate.py`, `plan.json` (byte-identical copy of `m7tf/plan.json`), `result.json` (actual verifier output), `verify.time` (GNU time), `RESULT.md`. `SHA256SUMS` lists file hashes. See `RESULT.md` for comparison table and boundaries.
