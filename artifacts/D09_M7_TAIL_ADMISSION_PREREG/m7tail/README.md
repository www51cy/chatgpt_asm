# M7-T bounded active-tail qualification and preregistration
Status WAIT_D, zero new advances. Read PROTOCOL.md first. Linux, Python 3 (assertions enabled), Node.js, read leases, FD soft 512, free disk >=12 GiB. The CORE contains the complete M7-R dependency (nested M7-I, M7 fixture, M6-A and M5 archives). Use the nested READMEs and manifests to extract m7recovery/, m7integration/, m7/, m6a/, m5/ as siblings of m7tail/. Verify every nested manifest; do not overlay a live directory. The original full M5 source, reference prefix and all raw evidence are in the nested M5 package. For D's independent zero-advance run, no private interrupted-copy DB is required:

```
python m7tail/qualify.py /absolute/new/work/integrated > qualification_reproduced.json
```

Create the parent work directory before calling the command. Compare logical fields with qualification.json; free bytes and process FD count may differ. This rebuilds the audited committed M5 prefix, holds 313 simultaneous actual read leases on inherited material (historical resource fixture), then recovers the true worker to READY and verifies 2176 exact original units, seven tables and old pack hashes. To reproduce the isolated stale directory case, the M7-R package includes interruptions.json and interrupted2_ledger.db.gz:

```
python m7tail/preflight.py /absolute/new/isolation > reproduced.json
```

Compare result.json except PID/elapsed. This is recovery on a reconstructed copy, not arbitrary live host recovery. The zero-advance result and resource qualification were recorded before freezing PROTOCOL.md and tightening the live runner. tail.py, qualify.py, preflight.py and worker are unchanged from the zero-advance tests. No new live-authorized invocation has occurred. To check no approval, run `python m7tail/run_extension.py /absolute/new/work /nonexistent/approval.json`; must reject without writing. Do not synthesize a valid approval. Only after D READY and A's separate bound authorization, prepare the exact approved work directory using the qualification reconstruction above; copy `m5/run/plain/` into `work/plain/` (no new units) and verify the old prefix and all frozen source/dependency identities. The live runner is one tick per invocation in that same work directory, at most 16 invocations, with no retry or restart after incomplete marker. Its acceptance criteria and evidence duties are in PROTOCOL.md. This is a proposed live test, not completed online computation.
