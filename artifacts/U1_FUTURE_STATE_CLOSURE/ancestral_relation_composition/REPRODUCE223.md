# Reproduce §223 sealed prefix without new dynamics
From repository root (or independent unpacked archive):

```sh
export PYTHONPATH="$PWD:$PWD/bases/U1/G14J/source:$PWD/engineering/interfaces"
T=artifacts/U1_FUTURE_STATE_CLOSURE/ancestral_relation_composition
python "$T/run223.py" preflight
python "$T/test223.py"
python "$T/verify223.py"
```

Preflight checks §200 original logical SHA files, §205 six projections, §220/221/222 CSV, exact opening restore and matrix noninterference. `verify223.py` revalidates the seven committed segments, states and event suffixes, outputs seven derived CSV/JSON files, with no machine steps. Segment07 literal incomplete raw bytes are retained and explicitly excluded. Do not call `prepare` or numerical run indices on this interrupted budget. `run223.py` is the frozen actual execution program, not authorization to repeat. The original control archive is included because it is directly required for comparisons. Earlier assets are reused at their exact Git paths, not reuploaded to Git. The local package includes the frozen source, actual candidate, original control, direct prior projection/CSV dependencies, runner/audit/tests and all committed and partial run bytes. Independent D not completed.
