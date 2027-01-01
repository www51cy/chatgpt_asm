# P1-v3 精确冻结物理/受审版本身份与异常/最终回执 fail-closed 窄范围纠偏契约

- 任务：`P1V3_EXACT_FROZEN_PHYSICAL_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE`
- 角色：B 数学 + C/Codex 零原生窄范围纠偏（用户明确授权）
- 输入基线：`main` `bafe1f36cf3eaf232ac9e7afa9f429ab3613f0fb`（A 绑定 P1-v3 授权；开启 `98cd8276c9cdde8b917abc95673549787ce4f0be`）；用户授权原文见 A 裁决。
- 授权范围仅 D-P1V2-01 精确冻结物理/受审版本身份绑定与 D-P1V2-02 异常证据/最终回执 fail-closed；不授权原生 u1r.step/自然运行/真实 sentinel 或 claim 创建/预算消费；不新增合成夹具、不重复 O1/P1 数学或归档扫描、不建通用门禁平台。
- 运行边界：`natural_run=false`、`ready_to_run=false`、`native_step_calls=0`、`real_u1r_step_forbidden_calls=0`、`physics_execution=false`。仅隔离非物理 stub/mock 故障注入；无真实 live sentinel/claim；旧 P1/P1-v2/冻结物理/证据未改；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 交付文件

- `p1v3_executor.py`（SHA256 `9bd6e35aeb1fbc9dd3cfe34ad41b25a4bcb6535a6a8b9a9d08c9c906f41a3b65`）：P1-v3 窄范围纠偏执行器；使用已 pin 的 P1-v2 core（未改）；单次已校验字节 manifest/prestate；强制冻结 U1-R loaded core pins 与外部 expected 一致；sentinel 绑定 approved_reviewed_commit/approved_host/approved_authority；step attempted/completed 计数；异常保留边界 bytes、legacy checkpoint 导出错误不吞、final receipt 追加失败 fail-closed。
- `p1v3_frozen_core_expected.json`（SHA256 `a90954b7cd3f06838200e73f04a6753ca4c70d981d69209f008d46ea4758ed86`）：9 个 `u1r._LOADED_CORE_PINS` labels/哈希 + 全部20个冻结 U1-R 源/微程序文件预期哈希。
- `p1v3_pin_manifest.json`（SHA256 `14b968f73d2ce5c7580953d7464eca707f51bc8753a79d4ff79ad7a9c258c2a3`）：106 entries = P1-v2 84 runtime pins + P1-v2 manifest + frozen expected + 20 frozen U1-R source/microprogram files。
- `p1v3_claim_sentinel_template.json`（SHA256 `4946afd10c39b266ef5a420288d48cf5d3ad6a4127efc593ec3179ffa18ddcc4`）：占位模板，approved commit/host/authority 均为 `PENDING_...`，明确拒绝其直接使用；未创建 live root/sentinel。
- `p1v3_test_harness.py`（SHA256 `b1f5a46a47212f09e7803471a4c3fab42ada1f44678081ae944f0a67ea18cf27`）：隔离非物理 stub/mock 与故障注入 harness。
- `p1v3_correction_checker.py`、`test_p1v3_correction.py`、`p1v3_result.json`（SHA256 `b11cd3cb6410a6bd651001b3e82d03c3cd654fdeb582fc687abf8a71993898ae`）。
- 测试：`python3 -I .../test_p1v3_correction.py` → `P1V3_TESTS_PASS`；checker 两次运行字节一致；`tools/check_repository.py` PASS；`tools/test_root_contracts.py` 5 tests OK。

## 核心结果

1. **D-P1V2-01 精确身份绑定**：
   - 110 pins全部通过（manifest106 + manifest/frozen expected/executor/template/harness）；manifest含冻结 `bases/U1-R/src/u1r/*.py` **18路径** + D04 microprogram/SHA48 **2路径** =20 frozen files；expected labels9；`u1r._LOADED_CORE_PINS` 与外部 expected **完全相等**；单次字节验证 prestate/digest通过。
   - 隔离 mock 负控：sentinel approved_commit 错/placeholder、approved_host 错、approved_authority placeholder、frozen expected SHA 错均 `P1V3_SENTINEL_INVALID_OR_MISSING` 且 stub0；进程内篡改 `u1r._LOADED_CORE_PINS` 导致 `P1V3_STOP_PIN_OR_PRESTATE_FAIL`/`u1r_loaded_core_pins_external_expected_mismatch`，stub0，claim consumed，二次 ALREADY；模板占位字段被 `read_sentinel` 拒绝，live sentinel 不存在。
2. **D-P1V2-02 异常/最终回执 fail-closed**：
   - 正常 mock：首次 `P1V3_COMPLETED`，二次 `P1V3_ALREADY_CONSUMED`；attempts=1/completions=1；stub仅1；五件完整 evidence（pre/legacy_after/post checkpoint bytes、legacy_obs、result）可恢复；Stage1 ledger2；unique cells28/assignments33/credit 53248→53215（抽象非D04）；所有完成门通过。
   - step异常：`P1V3_STOP_LEGACY_EXCEPTION`，attempts=1、completions=0；证据 prestate+result；final receipt持久；二次 ALREADY；stub1。
   - post-step overlay异常：`P1V3_STOP_UNEXPECTED_EXCEPTION`，attempts=1/completions=1；保留并导出 prestate/legacy_after/legacy_obs/result；二次 ALREADY；stub1。
   - legacy checkpoint导出异常：`P1V3_STOP_EVIDENCE_EXPORT_FAIL`，`evidence_export_errors.legacy_after.checkpoint` 记录；不 COMPLETED；final receipt持久；poststate/pre/obs/result保留；二次 ALREADY。
   - final receipt_b追加失败：`P1V3_STOP_FINAL_RECEIPT_FAIL`，`final_receipt_persisted=false`、错误记录；receipt_b仅1初始claim行；结果/边界证据写出；二次 ALREADY；绝无 COMPLETED 假象；stub1。
   - 回归控制：protected conflict [84] `STOP_PROTECTED_CONFLICT_ATOMIC` 已消耗；blocked_q/mismatch/insensitive completion gate保持 P1-v2 拒绝；mock模式真实 u1r.step 被拒 PermissionError；真实 step forbidden计数0。
3. **边界**：mock故障注入非物理/非原生证据；无自然/预算/真实sentinel/READY/M9/H2/Stage9/10/D04；纠偏后必须交 D 独立准入复审，且只有用户再次明确授权后，A/用户按模板填 approved_reviewed_commit=受审精确HEAD、approved_host、approved_authority并一次性复制到固定live_claim_root后才可申请一次有界原生测试；不自动执行/重置/重试；本地可信存储边界仍声明（有权者整体回滚模板/存储不在代码防线内）。
