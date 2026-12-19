# Reproduce §184

From the extracted package root:

```
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
D=artifacts/U1_FUTURE_STATE_CLOSURE/organization_joint_transport
python "$D/audit184.py"
python -m unittest discover -s engineering/interfaces -p test_checkpoint.py
```

Zero-machine-step checks. Verify PACKAGE_SHA256SUMS before regenerating derived files. run184/SHA256SUMS lists logical original filenames; start/end/attempts hashes cover decompressed bytes, events/states cover original gzip bytes, interrupted zero-byte files cover exact stored bytes and are not valid gzip. For separately authorized reproduction only, preserve archived run184 and protocol separately, then `python "$D/run184.py" prepare` and run each segment index 0..8 once in separate invocations. Each successful segment restores its complete predecessor; do not retry an uncertain incomplete segment without separate bounded authorization. The archived §180 input and original trajectory are direct comparison dependencies; §181 run helper is imported, §182/§183 derived evidence gives construction basis, other historical raw omitted. A audit, not independent D. The final audit checks all 569 selection preimages, attempted/completed tick rows, frame endpoints and terminal ledger parity; exact checkpoint restoration and matrix noninterference were tested at successful segment execution, not independently repeated for all nine during final audit.
