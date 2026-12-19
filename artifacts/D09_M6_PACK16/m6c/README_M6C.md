# M6-C — fixed confirmed group publication/reclaim qualification (A)
Input authorization: 7e291457a46dded759b202fb13e89f1953fadbf9. This is a retrospective storage transition at the exact already-confirmed M5 terminal boundary, not a new natural run. Zero machine advances, zero authority transactions. M6-A's pinned group 07 is the expected byte-identical target. The source M5 inventory of 4614 files and the eight M6-A packs were checked after execution against the original manifests. All source files remained unchanged.

## Reproduce
Unpack the included M6-B CORE, then its nested M6-A CORE and M5 CORE. Set REPO to the extracted M5 directory (contains `engineering`, `design`, `run`), PACKS to the M6-A packs directory, and put the M6-B `packed_authority.py` and M6-A `pack16.py` beside `reclaim_boundary.py`. Linux local filesystem with working read leases, Python assertions enabled, Node, >=12 GiB free, trusted exclusive namespace. Use new directories and a host execution allowance sufficient for full authentication; don't replay old natural advances.
```
python reclaim_boundary.py prepare "$REPO" "$PACKS" ./normal
python reclaim_boundary.py recover "$REPO" ./normal
python reclaim_boundary.py publish "$REPO" ./normal
python reclaim_boundary.py final "$REPO" ./normal
# Each command is a distinct invocation; preserve every log.
python test_cuts.py "$REPO" "$PACKS" ./cuts stage prepare
python test_cuts.py "$REPO" "$PACKS" ./cuts stage cut-stage
python test_cuts.py "$REPO" "$PACKS" ./cuts stage recover
python test_cuts.py "$REPO" "$PACKS" ./cuts stage cut-commit
python test_cuts.py "$REPO" "$PACKS" ./cuts stage negative
python test_cuts.py "$REPO" "$PACKS" ./cuts stage cut-half
python reclaim_boundary.py recover "$REPO" ./cuts/stage > stage_half_recover.json
python test_cuts.py "$REPO" "$PACKS" ./cuts stage publish
python test_cuts.py "$REPO" "$PACKS" ./cuts stage final
python test_cuts.py "$REPO" "$PACKS" ./cuts pack prepare
python test_cuts.py "$REPO" "$PACKS" ./cuts pack cut-pack
python test_cuts.py "$REPO" "$PACKS" ./cuts pack recover
python test_cuts.py "$REPO" "$PACKS" ./cuts pack cut-commit
python test_cuts.py "$REPO" "$PACKS" ./cuts pack publish
python test_cuts.py "$REPO" "$PACKS" ./cuts pack final
python test_cuts.py "$REPO" "$PACKS" ./cuts missing prepare
```
For the missing-original negative case, on the disposable `cuts/missing` directory move `writer/obs/000000001905.unit` outside the writer directory and run `recover`; it must refuse `loose coverage`. Restore the retained original after the test. Never manipulate the source run. The first normal publication process exceeded the host execution limit after reclamation, before completion of final full authentication. `normal_publish.json` is the actual empty stdout. Its empty worker temporary directory was preserved outside the candidate under the exclusive authority lock, after checking the ledger SHA, group SHA, commit marker, no inflight/spool/loose files, and empty non-symlink directory. `timeout_normal.json` identifies the preserved residue. No machine step was repeated. The separate final read was successful. A repeated diagnostic output name was refused (`log_collision.txt`); the new record was saved as `stage_half_recover.json`. The stage and pack arms each reach a fully packed final state.

## Evidence boundary
The two new files `last-index.json`, `group-07.commit` are retained; the new group bytes in each arm equal the preexisting M6-A group-07 byte for byte (SHA256 `10c490ba7438a3d315c8ef30e6343023c4a6304154b512236b7a7a8a03a62bf0`). The full group copies and loose duplicates are deterministic copies of existing original data, not new machine history; preserve exact hashes and original M6-A/M5 dependency, do not upload these large duplicates. The commit marker is fixed to this input catalog and known target. It is not a new mutable trusted root protocol or protection against arbitrary administrative rollback of the complete directory. SIGKILL tests do not prove actual power loss. The worker is stopped at publication/reclaim boundaries and reauthenticated; not yet a live active-tail advancing implementation. No D signature, no authority write, no new physical or natural claim. The next gate must cover general new-group identity, active-tail continuation and actual new machine progress under a fixed authorized experiment, not another retrospective test.
