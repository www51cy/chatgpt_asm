# Independent recompute — D-UH2-CONTINUOUS-ZERO-VERIFY-01

- Role/authorization: D-authorized zero-transition independent verification (user-supplied authorization D-UH2-CONTINUOUS-ZERO-VERIFY-01).
- Audited commit: `d986bb4f5b49f23fd67fc2936dd91746f7e742a1`.
- Existing D audit commit inherited: `283bbff638c66054fb5462a9bf4d7c6c338fa37a`; existing `science/Q-GAP13-5_UH2_CONTINUOUS/AUDIT.md` was not modified.
- Method: extracted audited commit with `git archive` into an isolated directory outside the repository; ran `construct_continuous.py` there with `python3 -B` (constructor uses pure preview helpers; AST check found no `step_uh2`/`advance_uh2`/other machine transition calls); compared all hashes, regenerated prereg bytes, seed diffs, 8 static predictions, resource/credit balances, runner binding constants and claim/result absence. No actual machine transition was executed.
- Result: **PASS_INDEPENDENT_ZERO_TRANSITION_RECOMPUTE**.
  - 17/17 identities match; regenerated `continuous_prereg.json` byte-identical with SHA256 `8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef`.
  - Seed diff exactly `rows[2][4]` and `history_rows[2][4]` main=2/control=0 (single logical variable C.R0, two synchronized storage positions).
  - 8/8 predictions COMMIT; cost+credit=53,248 for all 8; budget 8.
  - No claim file, result file or continuous D/user admission files created/present in isolated or audited tree.
- Boundaries: no `ADMIT_UH2_CONTINUOUS_8` credential issued; no user authorization inferred; final admission remains D+user task. Zero transitions; no wide-character input; local internal-cell causal test only, not common Φ/natural formation/9b/10.
- Files: `recompute.py`, `run.log`, `result.json`, `SHA256SUMS`.
