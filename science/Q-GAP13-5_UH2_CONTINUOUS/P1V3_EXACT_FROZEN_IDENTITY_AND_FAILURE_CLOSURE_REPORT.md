# P1-v3 报告：精确冻结物理/受审版本身份绑定与异常/最终回执 fail-closed 零原生纠偏

- 任务：`P1V3_EXACT_FROZEN_PHYSICAL_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE`
- 角色：C 机器/实验分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `bafe1f36cf3eaf232ac9e7afa9f429ab3613f0fb`（A 开启 `98cd8276c9cdde8b917abc95673549787ce4f0be`；用户明确窄范围授权）
- 交付目录：`artifacts/P1V3_EXACT_FROZEN_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE/`
  - `p1v3_executor.py` SHA256 `9bd6e35aeb1fbc9dd3cfe34ad41b25a4bcb6535a6a8b9a9d08c9c906f41a3b65`
  - `p1v3_frozen_core_expected.json` SHA256 `a90954b7cd3f06838200e73f04a6753ca4c70d981d69209f008d46ea4758ed86`
  - `p1v3_pin_manifest.json` SHA256 `14b968f73d2ce5c7580953d7464eca707f51bc8753a79d4ff79ad7a9c258c2a3`
  - `p1v3_claim_sentinel_template.json` SHA256 `4946afd10c39b266ef5a420288d48cf5d3ad6a4127efc593ec3179ffa18ddcc4`
  - `p1v3_test_harness.py` SHA256 `b1f5a46a47212f09e7803471a4c3fab42ada1f44678081ae944f0a67ea18cf27`
  - `p1v3_correction_checker.py` SHA256 `0dd5cc92d2dea8dbe1bd14e1f122487f75744067a7be81deba611969ae351d87`
  - `p1v3_result.json` SHA256 `b11cd3cb6410a6bd651001b3e82d03c3cd654fdeb582fc687abf8a71993898ae`
  - `test_p1v3_correction.py` SHA256 `cdbf6ad30badab9d5d8ee126b07d19b3852a1e48aa2cf42c234e56df3e25045f`
  - `P1V3_CONTRACT.md`
- 数学文档：`mathematics/P1V3_EXACT_FROZEN_IDENTITY_AND_FAILURE_CLOSURE.md`
- 状态：`P1V3_EXACT_IDENTITY_AND_FAILURE_EVIDENCE_CORRECTION_DELIVERED`（仅两个硬缺陷零原生纠偏；无原生执行/READY/能力声明）。

## 1. 边界与工程门禁

执行：
1. `python3 -I artifacts/P1V3_.../test_p1v3_correction.py` → `P1V3_TESTS_PASS`；
2. `python3 -I .../p1v3_correction_checker.py` 生成 `p1v3_result.json`（两次运行字节一致）；
3. `tools/check_repository.py` 全 PASS，`tools/test_root_contracts.py` 5 tests OK。

`natural_run=false`、`ready_to_run=false`、`native_step_calls=0`、`real_u1r_step_forbidden_calls=0`、`physics_execution=false`。仅隔离非物理 stub/mock/故障注入；真实 `u1r.step` monkeypatch forbidden计数0；未创建live sentinel/claim/预算；未新增合成夹具；未重复O1/P1数学/原归档扫描；未建通用门禁平台；旧P1/P1-v2/冻结基座/证据未改；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

**110 pins全部通过**（manifest106 + manifest/frozen expected/executor/template/harness）。Manifest106含P1-v2 84 runtime pins + P1-v2 manifest + frozen expected + 冻结 `bases/U1-R/src/u1r/*.py` **18路径** + D04 microprogram/SHA48 **2路径**（共20 frozen文件）。

## 2. D-P1V2-01 精确身份绑定结果

- `p1v3_frozen_core_expected.json`：`u1r_loaded_core_pins` 9 labels/hashes；`all_frozen_files` 20 files。
- `verify_pins_and_prestate_single_buffer()`：单次读取 manifest 与全部文件 bytes（prestate/expected同buffer）、逐项SHA；要求 expected所有冻结文件在manifest同hash；实际 `u1r._LOADED_CORE_PINS` 与外部 expected **完全相等**；同一prestate bytes restore通过（digest a2524ffd...）。
- Sentinel/模板绑定：candidate executor SHA自校验、pin manifest SHA、frozen expected SHA、prestate SHA、`approved_reviewed_commit`（须等于当前git HEAD）、`approved_host`（须等于当前hostname）、非占位`approved_authority`、sentinel_id/state。模板approved全为`PENDING_*`占位并被`read_sentinel`拒绝；live sentinel未创建。
- 负控：wrong_commit/wrong_host/placeholder_authority/placeholder_commit/wrong_frozen_expected_sha 全 `P1V3_SENTINEL_INVALID_OR_MISSING`、stub0；伪造receipt→`CLAIM_FAIL_CLOSED` stub0；进程内篡改`u1r._LOADED_CORE_PINS`→`P1V3_STOP_PIN_OR_PRESTATE_FAIL`/`u1r_loaded_core_pins_external_expected_mismatch` stub0，二次`P1V3_ALREADY_CONSUMED`；错误授权/mock模式传真实u1r.step→PermissionError。

## 3. D-P1V2-02 异常证据/最终回执结果

- 正常mock：`P1V3_COMPLETED`、attempts1/completions1、stub1、final_receipt_persisted=true、result_evidence_persisted=true；五件evidence完整可恢复；Stage1 ledger2；unique28/assignment33/credit53248→53215；完成门全过；二次`P1V3_ALREADY_CONSUMED`且stub仍1。
- step异常：`P1V3_STOP_LEGACY_EXCEPTION`，attempts1/completions0，evidence `[prestate.checkpoint,result.json]`，final receipt持久，二次ALREADY stub1。
- post-step overlay异常：`P1V3_STOP_UNEXPECTED_EXCEPTION`，attempts1/completions1，evidence含 `prestate.checkpoint`/`legacy_after.checkpoint`/`legacy_obs.json`/`result.json`（不再丢失边界bytes），final receipt持久，二次ALREADY stub1。
- legacy checkpoint导出异常：`P1V3_STOP_EVIDENCE_EXPORT_FAIL`，`evidence_export_errors.legacy_after.checkpoint`记录，poststate/pre/obs/result保留，非COMPLETED，final receipt持久，二次ALREADY stub1。
- final receipt_b追加失败：`P1V3_STOP_FINAL_RECEIPT_FAIL`，final_receipt_persisted=false，receipt_b仅1初始claim行，五件边界/result evidence仍写出，非COMPLETED，二次ALREADY stub1。
- 回归：protected conflict[84]→`STOP_PROTECTED_CONFLICT_ATOMIC`已消耗/二次ALREADY；blocked_q/mismatch/insensitive完成门保持P1-v2拒绝；模板占位拒绝；live sentinel absent。

## 4. 预注册/下一步边界

- 全新P1-v3执行器/清单/模板已固定；`native_run_authorized=false`、`live_sentinel_created=false`、`ready_to_run=false`。
- 仍需 D 独立准入复审该精确提交；通过后用户再次明确授权，A/用户按模板填 `approved_reviewed_commit`（精确受审HEAD）、`approved_host`、`approved_authority`，一次性复制到固定live_claim_root/sentinel.json；才可申请一次有界原生测试（1次legacy step+候选overlay；无重试/重置/旧预算）。
- 故障注入/正常mock仅隔离非物理控制流证据，不是原生/自然/能力证据；D04未闭合；本地存储信任边界（有底层写权限者可整体回滚）不在代码防线内，需外部授权/收据保管。
- 无自然/M9/H2/READY/Stage9/10/D04；不自动第四轮/不扩范围；待 D 独立准入复审、A 最终裁决。
