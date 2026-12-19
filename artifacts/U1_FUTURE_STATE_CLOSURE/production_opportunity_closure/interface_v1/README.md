# U1 §205 CSV / functional matrix interface increment v1

Engineering-only upgrade, no new machine step or physics. Input: §200 original-opening archive, previously inherited by §205 (HEAD eaee48e84a046f0e65a7b0744e20ac3cf927e62e). The existing canonical 92-trit memory, runtime, events and full-checkpoint contract is unchanged. The new projections consume the hashed actual state/attempt/native event archive, not guessed events. Implementation uses existing CsvStreamWriter, checkpoint verifier, decoder; state iteration is streamed and only relevant boundary rows retained. Tested only for the actual CoexistingBranchPool §200 archive profile, not a generic live hook or future candidate validator.

## Six projections

| File | Identity and meaning |
|---|---|
| `opportunity_matrix.csv` | (run, live UID, post_tick interval). Free-capacity windows, active flags, decoded role co-presence, PC at ALLOC, next-tick native fetch record counts and actual native allocation counts. Pending UIDs excluded, post_tick vacancy is not a slot-level grant. |
| `production_matrix.csv` | (run,parent UID,child UID). Actual allocation and birth ordinals, 48+44 endpoint coverage, observed changed parent provenance addresses, native parent fetch record counts during the transaction time interval (not exclusively child-related actions). |
| `production_material.csv` | (run,parent UID,child UID,address). The 15×92 endpoint material matrix as 1,380 long rows; values and last *observed changed parent provenance* reference/value/equality, not necessarily last physical writer or continuous retention. |
| `generator_matrix.csv` | (run, origin ledger ordinal). Actual changed-program selfwrite, prior/next post_tick word, raw and effective operands (WRITE parity / MOVE normalization as in §200), subsequent recorded change boundary and fetch evidence counts. |
| `generator_consumption.csv` | (run,origin_ref,fetch_ref). Candidate and qualified boundary matches, concurrent transaction UIDs. Matching includes unchanged non-edited cells at origin boundary, prior-tick word equality, effective decode, exclusion of recorded same-tick changes; not an exact ISA-slot preimage or independently necessary mechanism. |
| `generator_products.csv` | (run,origin_ref,fetch_ref,provenance_ref). Actual changed child write linked by tick/UID/PC, value, recipient/address, birth-value equality; raw native source label separate from last prior actual READ/LOAD record and pre-fetch register. Prior READ/LOAD is a candidate source, not a universal proof of register provenance. |

Every `ledger:ordinal` reference is zero-based in the manifest-bound native `events.json`. Counts of trace + flow_events are native records, not automatically distinct ISA slots. Event joins within a tick do not reconstruct an ordered slot. Null = `\\N`; word strings retain leading zeros. `manifest.json` binds input hashes, tape, profile/MRO, output hashes and zero machine steps. Archive data is rehashed before/after. Output directory must be fresh and outside the input archive. A new candidate requires independent schema/MRO and actual hook/normalization validation before use. None of these projections is a runtime rule, learning mechanism, or sufficient proof of production reachability or causal accumulation.

## Actual full-history result and regression

68,488 confirmed state rows, 28 UID-specific vacancy intervals, 15 allocations (14 complete births and one 2/92 pending), 1,380 material rows, 30 changed-program selfwrite origins, 1,406 boundary fetch-record matches, 49 same-tick changed child-write links. UID11's 97/5032/1/2 vacancy rows, active+ALLOC=53, PC=ALLOC=0, next fetch records=125, actual allocation=0 reproduce §205. UID9's origin at tick27793 links 29 distinct changed program writes with birth-value equality 29/29; all point to last prior READ/LOAD tick27671 op6 and pre-write register2, even though raw source labels say READ at pointer. This corroborates the existing §204 analysis; it is not a new causal experiment. Do not equate 49 links or 1,406 records with independent mechanisms.

## Reproduction

Run from the root of the standalone package, Python 3.10+:

```sh
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
export ASM_PROJECTION_ARCHIVE="$PWD/artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200"
python -m unittest -v test_production_projection
python engineering/interfaces/production_projection.py "$ASM_PROJECTION_ARCHIVE" /tmp/u1_projection_new
# Compare all seven generated files with artifacts/U1_FUTURE_STATE_CLOSURE/production_opportunity_closure/interface_v1/projection/
```

Four new tests and 27 existing interface regression tests passed (31 total). New tests: deterministic full-history repeat and source-ref/UID11/UID9/coverage regression; manifest tamper rejection; unconfirmed attempt rejection; normalization. The original interface and frozen physical source are unchanged. No new dynamic authorization, no rerun of interrupted §204, no D audit or 9b/10 promotion. Next construction can consume these tables as baseline regression evidence, not as preinstalled functional rules. Candidate comparison must establish matching lineage/initial state and then causal attribution, rather than count matches alone.
