# Reproduce §218 offline (Python standard library; zero machine steps)

From the package root:

```
sha256sum -c SHA256SUMS
python analysis/evolution218.py inputs/events/artifacts/U1_FUTURE_STATE_CLOSURE /tmp/asm218_recheck
python analysis/csv_synthesis218.py inputs/csv /tmp/asm218_recheck
python analysis/check_outputs218.py /tmp/asm218_recheck analysis
sha256sum -c SHA256SUMS
```

Inputs are the exact scoped exports, extracted (not re-running original simulations), including the full CSV snapshot and the 81 selected event files and their available neighboring metadata. The frozen U1 source tree from the verified §217 dependency is retained under `bases/`; it is not executed. `RESULT218.md` defines all scopes and decision boundaries. The large derived tables may be compressed individually in Git; compare logical CSV bytes after gzip decompression. No new raw machine data produced in §218. The old 7 event-file entries without matching retrieved manifests are indexed but not used in the main event math. No full independent D audit is implied.
