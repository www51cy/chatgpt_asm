# §227 reproducibility (zero new machine steps)
Run from extracted core root:

```
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD/engineering/interfaces:$PWD/bases/U1/G14J/source"
python artifacts/U1_FUTURE_STATE_CLOSURE/resource_dependency_closure/closure227.py
sha256sum -c SHA256SUMS
```

The five derived files are deterministic; the root manifest includes them. Original §200, §224 and §226 run manifests and §225 both arm entries are verified as logical uncompressed bytes. Other §225 arms are not direct dependencies and are omitted. Checkpoint hash validation decodes recorded state and does not step or restore a machine. Original raw files are not regenerated. The analysis enumerates all anonymous release-to-allocation assignments and relaxed static 1+2 resident partitions. Results are not measurements of a newly partitioned physical machine. No permission to rerun prior experiments.
