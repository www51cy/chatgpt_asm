# M6 dynamic group identity: manager-side actual counterexample
Input HEAD 131dbf69e90e05b6c2335772edaf9c980916ea6e. No new machine steps, no authority writes. Reuse the audited M5 history and pinned M6-A packs. Modify only the gzip MTIME byte in memory, with no modifications to original files. Verify all 2176 observations against obs/issued/units, 128 manifests against archives, 2176 canonical rows against units and Segment chain; calculate original and alternate group hashes. Not a claim that the fixed M6-C reader accepts the alternate bytes. This is a storage-identity non-uniqueness counterexample, not a physical change or independent D audit.

## Reproduce
Unzip this archive; unzip dependency/ASM_M6_PACK16_complete_CORE.zip into m6a; verify m6a/SHA256SUMS from that directory. Unzip m6a/dependency/ASM_M5_ORIGIN128_complete_CORE.zip into m5 and verify its SHA256SUMS. Then:

```
python check_identity.py m5/run/integrated m6a/packs m5/design > recomputed.json
cmp result.json recomputed.json
```

The M5 DB is opened immutable/read-only. All changed archive and pack bytes exist only in process memory. Dynamic pack commitment and advancing active tail remain unimplemented; formal D review of M6-A/B/C is required before the next construction is authorized. Frozen physical rules and existing M5 authority retained.
