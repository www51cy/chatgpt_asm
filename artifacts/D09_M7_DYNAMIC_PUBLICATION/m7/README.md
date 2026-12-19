# M7 dynamic publication pre-integration fixture (A)
Input HEAD 578c5d139554d646bf7f7fcf00958e90e4730627; M6 D limited acceptance. No machine advance or original authority write. This is not the production runtime or a new natural history. The working name M7 is A's proposed next engineering candidate.

## Reproduction (Linux, Python 3)
From extracted package root:
```
sha256sum -c SHA256SUMS
unzip -q dependency/ASM_M6_PACK16_complete_CORE.zip -d m6a
(cd m6a && sha256sum -c SHA256SUMS)
unzip -q m6a/dependency/ASM_M5_ORIGIN128_complete_CORE.zip -d m5
(cd m5 && sha256sum -c PACKAGE_SHA256SUMS)
python m7/test_dynamic.py > reproduced.json
cmp m7/result.json reproduced.json
python m7/test_watermark.py > reproduced_watermark.json
cmp m7/watermark.json reproduced_watermark.json
(cd m5 && sha256sum -c PACKAGE_SHA256SUMS)
```
`result_initial.json` was produced before generalizing group and historical watermark; final JSON differs only in key ordering (u/a). Final canonical commitment hashes unchanged. Both tests use verified historical bytes as fixtures; temporary copies only. The five SIGKILLs are actual process kills. The later-watermark fixture transplants already-confirmed M4→M5 rows into a copied ledger, not actual online machine advancement. The original sources are unchanged. The implementation assumes an exclusive trusted local namespace/ledger, does not implement M3 leases, actual worker, external anti-rollback, mixed active-tail read/write or production resource qualification. It is a bounded pre-integration test. No claim of arbitrary crash, concurrent or power-loss safety. M5 authoritative runtime remains unchanged; D independent audit of M7 not yet performed; do not run new machine units until integration and a separately frozen run protocol.
