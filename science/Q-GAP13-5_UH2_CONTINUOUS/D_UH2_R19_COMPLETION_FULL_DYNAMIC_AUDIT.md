# D — R19 completion full dynamic audit

- Exact reviewed main: `072c08d8ed22d949b1cb18e7aa263dd621a34618`.
- A input: `585471874056fd4da2fb03f06e20fb5436e1352c`; original C R19 `e7ec22fef3d679be41bde4097e7a5fde7ab8c599`; previous D `061ad371edccec3e88ced0dc3bc63cf3f014e525`.
- D role, zero native, no candidate construction, no A authority. Task R19_COMPLETION_FULL_DYNAMIC_REPLAY_AND_384_OLD_DOMAIN. R20 remains gated until A explicitly opens it.

## 1. Identity and authorization

Main is 2 commits ahead / 0 behind previous D, seven changed files: A adjudication and its CURRENT/HANDOFF/requirements updates, then C three additions only. The A-to-C diff contains exactly the three new C files, with no modification of earlier C/D evidence, frozen bases, raw production, A governance or original natural run. Read current root governance/charter and relevant CURRENT/HANDOFF/requirements. A accepted prior limited D findings and authorized only the completion; C did not start R20. Machine-readable requirement comparison retains all prior 19 requirements exactly and adds one gated R20 requirement (20 total); all existing validation_protocol entries unchanged. The consumer gate explicitly requires independently verified completion AND A opening; no authorization is inferred from the new D evidence.

C files fetched by immutable HEAD, exact Git blob hashes reproduced locally, SHA256:
- completion script `8fb83678a5e892535c7b1fbcbf84c226d6e4c0231fbcd0181873cff6f87bd698`
- completion result `1ab97f88a3b58bedfc575e6641a9f9a12b29dafec475ec15fdef0560ae2920d5`
- report `e9a688c3fc1de8bb4cd2161ed1b957d55b2b3d48f3b2927478f1ccfb13c8e84e`

Original R19 source/result, R18, R12, R9 core, D R9 result, and prior D independent checker all 7/7 exact remote Git blobs. Reused previously authenticated production archive and frozen source, with trusted root/head and nine start-event authentication as in previous D; not a fresh independent 40,001-event retrieval.

## 2. Prior independent dynamic work now completed

At the previous D submission the two zero-native processes were still running. Their final files are now recovered in the same independent audit workspace:
- Full unmodified R19 original script with explicit archive and 8 workers (not C completion wrapper) produced `reproduced.json`, 1,239,149 bytes, exact SHA256 `faa92e90782a386a1f95b800a66b6a119181cf717a7645c6e20498d19ade2b67`. Direct byte equality to the Git-verified original result was tested, not just the C replay receipt. Original 72-step, 192-config, all causal and 60 first-fill regression records reproduced. D observed native_calls=[] in the reproduced result. Full original C result itself is already preserved by Git at e7ec22fe, no duplicate uploaded.
- Previously committed independent D program `verify_r19_independent.py` generated full `d_r19_independent_result.json`, logical SHA256 `f077c7cb4c437868a06c5584301487bc344b9f83042c75006343d58eda259a96`; included here without alteration as single-file gzip. 72 fixed model steps (186 offer/75 accept, generic label equality 72/72), 10 edges, 8 writers/5 readers, joint witness, alternative old grid 192/192 valid, 124 strong. Every writer removal eliminates exact reader (192/192), exactly one matrix key differs (192/192), restoring only that key rescues exact reader and original target (192/192), removed target differs 124/192, outputs legal 192/192. This is stronger than copying all rows for X-only. Evidence inherited from prior audit execution, not claimed as new computation today.

## 3. Independent per-case reconciliation

`verify_r19_completion.py` re-enumerates word predicates and all structural tuples independently, verifies actual byte equality from section 2; asserts set equality 384/384 with submitted rows, no duplicates, disjoint 192 old-rank0 + 192 rank1, validates old values/rank/formulas/target/key, compares 192 rank0 baseline and causal records **all common fields exactly** after normalizing two count key names and excluding legacy extra baseline reader/target/config fields; 192 rank1 matches prior D dynamic actual accepted changed-material baseline, writer removal, single-cell X rescue and target effects. Reaggregates raw scalar values and exact identity rather than trusting C summaries. Every rank's output and control legality flags checked; all 1152 replacements report exact reader absent, not merely changed kind, and all report legal output. 192 matched structural pairs have identical pre/post target, strong status and causal output values (writer and reader removal, H-only, all substitutions). No global old-value invariance or all-state coverage claimed.

| Metric | First old | Alternate old | Combined |
|---|---:|---:|---:|
| Valid/legal baseline |192|192|384|
| Changed downstream target |124|124|248|
| Writer removal exact reader absent |192|192|384|
| X single-key rescue |first-old C full X, independently replayed; not independently single-key checked on all first-old|192|not pooled as single-key|
| X-only full row restore (C definition) |192|192|384|
| H-only exact reader restored |0|0|0|
| Reader removal target change |124|124|248|
| Output alternatives, exact version absent |576|576|1152|
| Output alternatives target changed |372|372|744|
| Hole block exact reader absent |192|192|384|

The extra missing alternate H-only, reader removal, and three value/block probes are independently executed by the D checker (same candidate model and strict world, no new metarule): exit 0, 192/192 contexts and 576/576 alternatives independently matched per case, including exact reader identity, actual declared GET of the committed changed material value, actor epoch continuity, H-only 0/192, reader removal changes target 124/192, alternatives exact reader absent 576/576, changed target 372/576, legal output 576/576, hole absence 192/192; native guard clear. Logical JSONL SHA256 `79750c46770601231d6802fd9ddcdbf16d2d11f7d0197298039b1a0cf4066767`. See `d_r19_completion_extra_dynamic.jsonl.gz` and `d_r19_completion_extra_dynamic_summary.json`.

## 4. Code cautions / scopes

C's `summarize` compares list-valued `write_key` to scalar tA in one disjunct; this is a type mismatch, but all 1152 observed exact baseline reader versions are absent and agreement is confirmed from raw identity/target fields, so this does not affect these results. Harmless dead condition `if any(not (0 < cfg['old'] < 3) ...): pass` provides no validation, and zero is a legitimate old value; domain assertions and independent enumeration are sufficient for this evidence. C replay wrapper does not forbid aliasing --replay-out/--out to an input path and should not be used as a production or general runner; the actual recorded command used a distinct temporary path and Git identity confirms no old artifact changed. Exit/SHA receipt in C JSON is a recorded claim, now independently cross-validated by D's own replay (not proof of another host's process identity). Cost closure and source admission remain unproved, no READY_TO_RUN.

Strong downstream result 248/384 reflects isolated engineered templates, not natural independent mechanisms. The 136 same-value cases are not productive target change. 1152 exact reader-version changes are not 1152 downstream functions; 744 target changes. R19 historical regression: 60/60 target, base accepted and base committed output retained, 26/60 other material differences (63 occurrences), 26/60 H changes; not full equivalence. In authenticated fixed-history paired fixtures the 10 edges are 8 writers and 5 readers, 2 strong edges are ONE A@29 output at 36592-C; joint necessary inputs only, next snapshot no accepted declared reader. Generic kind erasure 72/72, not merging distinct temporal operations. Researcher-selected classes are not endogenous formation. Complete replay fixes evidence closure, not a scientific stage increase.

## 5. Disposition

**LIMITED_ACCEPTANCE_R19_FULL_DYNAMIC_COMPLETION_WITH_LOCAL_CAUSAL_SCOPE**. R19 completion obligations close: independent byte-identical original replay (including 60 local production regressions), full 384 structural domain via 192 independently replayed original and 192 independently verified alternate-old dynamic configurations, complete remaining causal comparisons, all without native transitions. No obstructing discrepancy in submitted evidence. Scientific acceptance is strictly bounded to fixed engineered local material exchange, not candidate admission, natural formation or recursive accumulation.

No original production change, no native step, no new natural run, no reuse of consumed 68,488 budget, no D04 source/cost acceptance or Stage 9/10. D recommends A close R19 completion and retain ICR as bounded local witness, no tuning/additional grids. A alone may decide to explicitly open zero-native R20 under its already registered falsifiable contract (independent endogenous version origin, accepted real successor read, causal different productive output, perturbation/reformation and recursive reproduction; negative stop). Do not issue READY_TO_RUN or start R20 based on D evidence alone.

## 6. Reproduction and evidence

Workspace layout as previous D `verify_r19_independent.py`: directory audit_r20 contains authenticated replay repo, original byte-identical reproduced.json, and the uncompressed independent result. Restore the original code and verified historical archive (audit_r9) with previous trusted seal/manifest objects. Directory audit_r21 contains completion result fetched from reviewed Git, and `verify_r19_completion.py`. Run from workspace root `python audit_r21/verify_r19_completion.py --dynamic`. The record-only invocation is explicitly distinct from dynamics. Gzip sidecars are byte-lossless; logical hashes are listed in this report and SHA256SUMS. No general source qualification is inferred from local workspace reconstruction.
