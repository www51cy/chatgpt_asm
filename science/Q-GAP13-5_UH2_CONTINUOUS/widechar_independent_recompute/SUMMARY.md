# Independent recompute — D-UH2-WIDECHAR-ZERO-VERIFY-01

- Authorization: D-delegated zero-transition independent recompute (AUD-411–415), audited commit `ccb99053d920b09e82506a2ff0d497b6947f90d6`.
- Method: isolated `git archive ccb99053` checkout outside the repository; read required root documents; verified bound hashes; patched `u1r.step`, `transition.evolve_history`, `step_uh2`/`advance_uh2`, `step_latent`, `step_cb1` to raise if called; ran `construct_widechar.py` in-process with `runpy` in the isolated tree; constructor calls only frozen `prepare`/pure preview helpers, no forbidden transition entry was invoked.
- Result: **PASS_INDEPENDENT_ZERO_TRANSITION_WIDECHAR_RECOMPUTE**.
  - 17/17 identities match; regenerated `widechar_prereg.json` byte-identical, SHA256 `8887fc4b9b095d9078340ce065587959acbdc4fdaedb03e2a1f8fcf3d3fb61ad`.
  - All 3 initial rows/history are identical across tokens; tapes differ only first token `[ABSENT, A, 明]`.
  - 6/6 predictions COMMIT; credit balance `53248` for all; candidate/legacy offered/accepted and output rows identical (inherited input-letter compatibility).
  - History diff counts candidate vs legacy: ABSENT 0, `'A'` 16, `'明'` 13; extra costs 276/278/280 respectively; retained coordinates lengths match (`'A'`/`'明'` candidate >0, ABSENT 0).
  - No widechar claim, result, D admission or user authorization files exist in isolated or main tree; zero transitions.
- Scope correction (AUD-413): the bound prereg's survey wording says "20 including ABSENT"; actual list is **20 Unicode scalars + ABSENT = 21**; constructor previews only the selected three seeds (`ABSENT`, `'A'`, `'明'`), not the full 20-scalar survey; no archived full survey results verified. This correction does not modify bound prereg/runner identities. Fixed illustrative selection, not blind random/exhaustive; ABSENT vs non-ABSENT changes input work and all active rows, not single-variable physical intervention; inherited input-law compatibility, not new relation-processing capability/downstream consumption/common Φ/natural/9b/10.
- Files: `recompute.py`, `run.log`, `result.json`, `SUMMARY.md`, `SHA256SUMS`.
