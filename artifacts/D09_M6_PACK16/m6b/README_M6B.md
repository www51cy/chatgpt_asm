# ASM M6-B fixed-boundary packed authority candidate
Input M6-A complete CORE (SHA256 d793e2b777f97b7983af8463b0639214edcc4e3a9b834dfccb132cf4796cdbc6) is included as a necessary frozen dependency, not a new experiment. Extract it and its nested M5 CORE. The extracted M5 CORE directory contains `run/`, `engineering/`, `design/` etc.; call this directory REPO. The extracted M6-A group directory contains `catalog.json` and eight `group-*.pack`; call it PACKS. Use a Linux local filesystem supporting read leases, Node and Python (assertions enabled), and >=12 GiB free disk. M5 and PACKS remain read-only source inputs.

Run from this package's extracted directory, using new destinations:
```
python packed_authority.py install "$REPO/run" "$PACKS" ./live none
python packed_authority.py verify "$REPO" "$REPO/run" ./live full
python crash_install.py ./crash "$REPO" "$PACKS"
mkdir fault
python test_faults.py ./fault "$REPO" "$PACKS"
python -O packed_authority.py  # must refuse
```
The `*_attempt1` files preserve the initial interface guard counterexample; do not use them as the accepted candidate. The verified fixed state is 2176/2176/4480, no new machine advance or authority write. `verify_final.json`, `crash_final.json`, `faults_final2.json` and `summary_final.json` are actual execution outputs; durations/PIDs/absolute paths depend on host. `timeout_inventory.json` identifies an interrupted diagnostic copy, including exact partial replacement bytes retained under `timeout_original/`; other files match the included M6-A and M5 input originals. It is not a machine history interruption. `counterexample.log` preserves the direct stage constructor result. Scope: fixed already-archived read-only endpoint and candidate directory installation only. Online group publication, mutable active-tail handling, reclaim and any additional natural machine advance remain OPEN; no D acceptance yet. The candidate requires a trusted local namespace; process kill is not a power-loss or adversarial directory-rename proof. The old full-history index remains linear. Verify all listed files with `sha256sum -c SHA256SUMS`.
