# E5-S5: lossless external observation history

Frozen G14-J DriftProbe, T3, 65,000 completed ticks; Python 3.13.5. No frozen engine edits. The adapter drains four candidate observation ledgers every 1,000 completed ticks after writing a typed CSV segment, flushing/fsyncing and renaming it. The control retains its full history. The diagnostic instance clears only these four fields after successful segment writes. All other fields remain in the existing JSON checkpoint.

## Evidence
65,000 paired steps compare all node slots and selected dynamic relations/event ledgers each tick. At 60,000 completed ticks the reduced JSON checkpoint is written to disk, read back, restored into a fresh DriftProbe and hash-checked. Next 5,000 ticks match. At 65,000 the 65 archived CSVs are read with their manifest, checked for hashes, ordinal continuity, tick membership and duplicate map keys; reconstructed values and dictionary insertion orders exactly match the control. Reattaching them yields an identical complete checkpoint SHA256: `ae16d351d0c234ba29cd2ade5025b0f4861fc9b064ec5cf04643e595ea21d33e`. An altered first segment is rejected. Births 24270/31720/38387; removal 64270 UID1.

| completed ticks | full checkpoint bytes | reduced checkpoint bytes | cumulative external CSV bytes |
|---:|---:|---:|---:|
| 20000 | 8229271 | 1114898 | 8513839 |
| 40000 | 25089586 | 3163516 | 26582176 |
| 60000 | 40599116 | 3988493 | 44220507 |
| 65000 | 44126472 | 4094073 | 48339342 |

Peak per-field buffered records: trace 2976, uid_before 3000, uid_after 3000, copy_writes 112. Terminal full counts: 40517, 103649, 103649, 2178 respectively. 22.919s, paired test/reconstruction process peak RSS 832072 KiB; not a single-machine memory benchmark. Frozen mirror SHA256 checked after execution.

## Mathematical boundary
Eight direct self-attribute references in the exact MRO are initializations or writes/appends (source_access.json). This supports a conditional noninterference lemma: if these four fields are write-only during step, with no indirect aliases/reads, and their writes cannot influence control flow or fail, projection deleting them commutes with the step on retained state; fresh log increments depend only on retained state and input. The syntactic scan alone does not prove those premises for all reachable states. External research functions do read these fields; those must consume the archive or reattached logs. Do not externalize reg_source, copy_checks, checked, pair_checked, validated, leases or other active fields on this evidence.

## Reproduce
From the verified engineering checkout (Python 3.13.5):

```sh
PYTHONPATH=engineering/interfaces:bases/U1/G14J:bases/U1/G14J/source python tools/e5s5_archive.py /tmp/e5s5-new
```

Run with assertions enabled, never python -O. Result directory must not exist. The exact generated 65 segments and reduced checkpoint are local full experimental artifacts; remote manifest and generator are sufficient for deterministic regeneration of segment data. Timing/RSS are not expected to reproduce exactly. No crash-atomic multi-file commit, no arbitrary-input proof, no global bounded-memory proof, no new scientific stage-9 positive result. Next: durable commit linking reduced checkpoint and archive manifest, then effective history frontier for copy_checks and provenance, not blind deletion.
