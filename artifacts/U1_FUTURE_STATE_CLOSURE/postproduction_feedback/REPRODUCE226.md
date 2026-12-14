# §226 reproduce (zero new machine steps)
From extracted core root:

```
sha256sum -c SHA256SUMS
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/postproduction_feedback
python "$T/test226.py"
python "$T/verify226.py"
sha256sum -c SHA256SUMS
```

The verifier checks frozen runner/candidate and test/preflight identity, §200 six original logical files, the real §191 start, exact state migration, all six new sealed segment SHA/attempt/state/offset records, start and final restore and matrix observation, actual post-birth joint source/consumer and control comparison. Ten derived CSV/JSON outputs are deterministic. Original runner `prepare` and segment numbers specify the one closed preregistered run, not authorization to repeat. `run226/SHA256SUMS` records logical uncompressed names. Only direct old raw dependencies included, not all prior histories. Candidate added after real archived common cut; no original-opening acceptance claimed.
