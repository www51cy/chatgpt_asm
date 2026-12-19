# Reproduce M7-R (Linux, Python 3, Node.js)
Verify the outer SHA256SUMS. Extract dependency/ASM_M7_INTEGRATED_PUBLICATION_complete_CORE.zip, verify its SHA256SUMS, and extract its nested M7 fixture, M6-A and M5 dependencies according to their READMEs. Place m7recovery/, m7integration/, m7/, m6a/, m5/ as siblings. Verify the nested manifests (M5 PACKAGE_SHA256SUMS). Linux read leases, FD>=512, >=12 GiB disk. Run each case in a separate command to avoid host timeouts:

```
python m7recovery/test_recovery.py /absolute/new/work stage
python m7recovery/test_recovery.py /absolute/new/work rename
python m7recovery/test_recovery.py /absolute/new/work before_commit
python m7recovery/test_recovery.py /absolute/new/work after_commit
python m7recovery/test_recovery.py /absolute/new/work half
python m7recovery/test_recovery.py /absolute/new/work bad_stage
python m7recovery/test_recovery.py /absolute/new/work bad_duplicate
```

Compare the generated five per-cut JSON and two negative JSON with the stored counterparts. All cut children must exit -9. Results contain real worker head and original authority counts. The aggregate result.json is derived from these actual per-case JSON. test_interrupted.py and test_interrupted2.py were the two whole-suite runners interrupted by host timeout. Their logs and interruptions.json retain partial-run inventories. Interrupted ledger files are provided gzip-compressed; restore named original DBs, recreate the inventory using hash-matching files from m5 and m6a plus the listed empty directories. No raw machine advance, source hashes unchanged. Intentional cuts occur after worker stop; stale active directory and arbitrary host interruption remain outside the passed envelope.
