# E5-S4 long-history recovery and effective-state separation

Frozen base: G14-J historical-bootstrap-path-b, DriftProbe, T3, capacity 3, TTL 40000, Python 3.13.5. Base source digest `830efee83826ff4c863e059dc9b9f17825054ea45bb47bb34dc5ba80c2494cd6`; frozen mirror 119/119 SHA256 verified after experiments. No base source changes.

## Actual long-history test
Run 65,000 ticks; record full checkpoint at completed-tick cuts 0, 20,000, 40,000, 60,000 and final delta at 65,000. At 65,000 leave the open suffix uncommitted and flush the stream; manifest still points to 60,000. Replay committed manifest from its last checkpoint, restore a new DriftProbe, step 5,000 ticks, compare full checkpoint payload SHA256. Then close original writer and reconstruct from initial checkpoint through all four delta segments. Both hashes match `755384d40833087699e1938eb1dc75e5e305093311fa3ea7991f2dabf30b4ae9`. Natural birth ticks 24270, 31720, 38387; TTL removal at 64270. This is a simulated uncommitted segment, not an OS-kill/power-loss test. Sampling is at stated cuts, not lossless per-tick observation. The comparison uses serialized payload hashes, not a universal alias-equivalence proof.

Measured cumulative storage 33,136,957; 138,917,727; 287,675,368; 291,537,615 bytes at respective capture boundaries. Final after closing: 291,537,842 bytes. Process peak RSS 1,185,288 KiB, total time 25.676 s; individual captures 1.108, 3.027, 4.541, 2.456 s. These timings include existing host/runtime conditions, not a baseline-subtracted overhead measurement. The writer bounds tick intervals, not total history size or absolute memory. Repeated full-history JSON snapshots dominate storage; the four delta segments have 323 operation rows, some large nested values. Source checkpoint capture invokes profile_record, which caches input_tape_sha256 (73 fields before capture, 74 after); this is metadata side effect, not a demonstrated physical-state difference. Do not describe it as strictly mutation-free.

## Effective-state candidate: four observation histories
AST direct self-attribute inventory on the actual MRO yields 266 records across 73 initially present fields (not a complete alias/call-graph analysis). Candidate `trace`, `uid_before`, `uid_after`, `copy_writes`: direct references in the inspected class methods are initialization, append, or assignment. Two independent paired counterfactual runs cleared only the existing prefixes in the diagnostic pool at completed-tick cuts 24,000 and 60,000, and then continued to 25,000 and 65,000. Compare node slots and selected dynamic relations/cursors/events/removals at every tick; compare all other instance fields, RNG and callable at terminal; compare each candidate's newly produced suffix to control. Both PASS, 6,000 suffix ticks total. The first window crosses a birth and produces 112 new copy_writes; the second crosses TTL removal and produces no new copy_writes. At 60,000, removed prefixes contain 228,725 records (23,147,485 bytes in the script's diagnostic compact JSON encoding). This supports scoped prefix separability, not deletion of archived evidence or global minimality.

Source dependency caution: reg_source is read for provenance; copy_checks suffixes are consumed by checked/pair_checked and feed validated/leases; provenance suffix is read inside TraceCombined.observe; events suffix is read by FollowProbe; generic_writes length is passed to veto hook (default returns False, variants can override). Retain these pending a precise consumed-prefix/offset proof. The previous source observations are not new causality about natural evolution.

## Reproduce
From repository root, Python 3.13.5, use a new absolute output path for each invocation:
```
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=engineering/interfaces:bases/U1/G14J:bases/U1/G14J/source
python tools/e5s4_long_run.py /tmp/e5s4-long-new
python tools/e5s4_history_audit.py /tmp/e5s4-audit-birth-new 24000 25000
python tools/e5s4_history_audit.py /tmp/e5s4-audit-ttl-new 60000 65000
```
The large generated full checkpoints/deltas are not mirrored in GitHub by this commit; their exact hashes are in incremental_manifest.json. Retained local data, reproducible by code and frozen inputs. Source_access.csv contains direct source references, not an exhaustive reachability proof. No scientific stage advance; NL54 not executed. Next: separate append-only archive from restart state using source-proven prefix rules and independently verify recombination/restoration across inputs and production. No base changes authorized.
