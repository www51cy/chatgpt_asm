# E5 full T3 gate/TTL boundary validation

## Run identity

- Frozen profile: G14-J `historical-bootstrap-path-b`
- Input: T3, 160,000 Unicode scalars
- Input SHA256: `f11e5d7bfdc9a4b1f38419e68f322347df997530c2adc1bb036f0cdf4d806bf3`
- Runtime: Python 3.13.5
- No base source file or machine rule changed.

## Full-run phase observation

One `ObservedDriftProbe` instance completed 160,000 ticks. The sink received 800,000 callbacks, five per tick, and verified the exact order for every callback.

The first changed gate write occurred at tick 106:
- UID 0, address 76, old value 0, new value 1.
- The write changed the program band.
- At post_ttl, UID 0 had PC=11 and fault=1.
- At post_gate, UID 0 had PC=0 and fault=0.
- At post_ISA/post_tick, UID 0 had advanced to PC=1.

This is a direct phase-level witness that the distributed gate write occurs before ISA and can revive a dormant node in the same tick under the inspected G14-J configuration.

The first TTL removal occurred at tick 64,270:
- UID 1 was recorded in the removal ledger.
- UID 1 was already absent from the post_ttl execution snapshot, before gate and ISA.
- The complete T3 run had three TTL removals at 64,270, 78,387 and 80,715.

## Independent baseline agreement

The observed 160k run matched the frozen T3 baseline fingerprints exactly:
- events SHA256: `be176676b8e818932c146d12b36fef6b4cee19b04975b32dfef19d5d614d58f4`
- copy_writes SHA256: `5a414745dff69c764912af01c8f1c3eac0af31ff99b628d6c8394f25d7d8551a`
- removed SHA256: `feff4b7455c71c746be22306fbbd46cba6fc8321844ba6e1a85eab3ab3d4b037`
- generic_writes: 3,767
- births: 24,270; 31,720; 38,387

The reference hashes are derived from the archived T3 baseline result and are embedded in the integration test. The raw gate/TTL snapshots are committed individually under `artifacts/E5/raw/gate_ttl/`; their remote SHA256 values were recomputed from GitHub readback and all 18/18 match.

## Test coverage

- E5 24,271-tick paired control/observer integration: 1/1 PASS; 121,355 callbacks; per-tick Node slots and selected dynamic relations equal; terminal complete Pool fields/RNG/events equal.
- E5 160,000-tick real gate/TTL integration: 1/1 PASS; 800,000 callbacks; event/copy-write/removal fingerprints exact.
- Combined E1–E5 unit/integration suites: 28/28 PASS.
- E4 CSV five-cut continuation: 5/5 PASS, 2,112 suffix ticks.

## Limits

The evidence is limited to the exact G14-J class/MRO, T3 input, capacity/TTL configuration and Python 3.13.5. The full-run observer test compares event/copy-write/removal baseline fingerprints, not every final Pool field to a paired 160k control instance. The paired per-tick observer comparison is separately established for the first 24,271 ticks. This is not a universal U1/L567 observer proof and is not a new scientific stage-9 result.

## Decision

E5 phase-hook placement and noninterference: PASS for the tested G14-J T3 path, including a changed gate write and TTL removal boundary. E5 as a whole remains open for continuous stream output, bounded incremental checkpointing, and broader profile/MRO coverage. E4-I remains open until the frozen source dependency is available from a clean GitHub clone.
