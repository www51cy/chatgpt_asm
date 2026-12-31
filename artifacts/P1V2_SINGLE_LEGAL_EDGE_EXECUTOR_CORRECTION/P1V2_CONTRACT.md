# P1-v2 一次性执行器与 accepted-production 消费者纠偏：契约与交付

- 任务：`P1V2_SINGLE_LEGAL_EDGE_ONE_SHOT_EXECUTOR_AND_ACCEPTED_PRODUCTION_CONSUMER_CORRECTION`
- 角色：B 数学 + C/Codex 零原生纠偏（`artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/`）
- 输入基线：`main` `cacd05bb07339fd4bca994a5f207406b2b9f6848`（P1-v2 开启 `70c2e9747ae4ea0e7f0adfccd81b5d792c0012bd`）
- 固定输入：冻结 `bases/U1-R/src/u1r/`、固定 M8 源码、固定 P1 前态 `p1_prestate_checkpoint.json`、既有 P1/D P1/O1/D O1/N1/L1/K1/D K1/M1–M8 原件/归档；84 项 pin manifest 与 4 项 P1-v2 文件共 88 pins 精确核验。
- 运行边界：`natural_run=false`、`ready_to_run=false`、`native_step_calls=0`、`real_u1r_step_forbidden_calls=0`、`physics_execution=false`。未调用真实 `u1r.step`；控制流测试仅隔离非物理 stub/mock，全部标 `MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY`，非物理执行/能力证据。未修改冻结基座/旧证据/A 专属文件；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

## 交付文件

- `p1v2_executor_core.py`：Stage1 qualified accepted production 实际材料写入+ledger/readback；Stage2 读取 Stage1 实际产品材料（ledger mismatch 拒绝），显式声明**新产品型关系 `V = X_actual + 2*Y_actual`**（不再冒充旧 O1 系数型 `W=P+2Q`）；原子保护格冲突检查；完整 post checkpoint/restore/recognized/row scope/旧accepted/保护格/archived match/q 敏感完成门；显式 credit 扣减（33 assignments，28 unique cells，GRANT 检查）。
- `p1v2_executor.py`：生产入口固定使用实时 live claim root 与真实 `u1r.step`，但无有效 A/user sentinel/授权时不会执行；内部 `execute_edge_with_step` 先持久 claim/receipt/sentinel 改写为 CONSUMED 后再校验 pin/prestate、调用一次 step；单次已校验字节 buffer 验证 manifest/prestate（无二次按路径重读）；异常/失败/STOP 也消耗并写证据；完整 pre/legacy-after/post checkpoint bytes、legacy_obs、ledgers 写入 claim root evidence。
- `p1v2_test_harness.py`：仅测试用隔离非物理 stub/mock（不调用真实 u1r.step）；调用内部 mock 模式。
- `p1v2_pin_manifest.json`（84 entries，SHA `ed648324...`）；`p1v2_claim_sentinel_template.json`（SHA `1a03a6f5...`，UNCONSUMED模板，未放入 live root）；固定 P1 前态 SHA `7bc61ec7...` 复用。
- `p1v2_correction_checker.py`、`test_p1v2_correction.py`、`p1v2_result.json`。
- 测试：`python3 -I .../test_p1v2_correction.py` → `P1V2_TESTS_PASS`；`tools/check_repository.py` 全 PASS；`tools/test_root_contracts.py` 5 tests OK。

## 核心纠偏结果

1. **D-P1-01 一次性消费**：`execute_edge_with_step` 在 pin/prestate/step 前检查 sentinel 并原子创建 `receipt_a.json`（O_EXCL+fsync）与 `receipt_b.jsonl`（O_EXCL+fsync），随后原子改写 sentinel 为 CONSUMED；任何 missing/corrupt/forged/already consumed/receipt pre-existing 均在 step 前 fail-closed。隔离 mock 验证：同一 root 第一次 `P1V2_COMPLETED`、第二次 `P1V2_ALREADY_CONSUMED` 且 stub 调用仍1；删除 receipt_a 后返回 ALREADY_CONSUMED；删除/损坏 sentinel 返回 `P1V2_SENTINEL_INVALID_OR_MISSING`；伪造 receipt 返回 `P1V2_CLAIM_FAIL_CLOSED`、stub0；异常 stub 后 `STOP_LEGACY_EXCEPTION` 已消耗、二次 ALREADY；保护格冲突 mock `STOP_PROTECTED_CONFLICT_ATOMIC` 冲突格[84]已消耗、二次 ALREADY。生产入口 wrong token -> PermissionError；mock 模式传真实 `u1r.step` -> PermissionError；checker 全程 monkeypatch 真实 u1r.step 为 forbidden，调用数0；live sentinel 未创建。
2. **D-P1-02 真实生产消费**：Stage1 仅对当前合法 ready oldP/q 单元执行 qualified production，实际写 product 三格（readback校验）并记录 accepted-production ledger（base/source/rule/R/read window/product cells/readback/writes/digest）；随后 Stage1 feedback 以实际规则材料/R 独立 expected 对比实际 readback 后写 token/ack。Stage2 从材料实际 product 格读取 X,Y 并验证与 Stage1 ledger readback 一致（不一致 `stage2_material_ledger_mismatch` 拒绝），据此计算显式产品型关系 `V=X_actual+2*Y_actual`（声明为新关系，不是 O1 coefficient W=P+2Q），再写 signed consumer unit、markers、consumer product+feedback并记录 read/consumer ledger。负控：block_q -> `P1V2_STOP_MISSING_Q_ACCEPTED_PRODUCTION`；材料与 ledger 不一致 -> `P1V2_STOP_STAGE2_READ_OR_LEDGER`；q 去除敏感必须为真。
3. **D-P1-03 完成/证据/成本**：positive mock `P1V2_COMPLETED` 满足 legal/post checkpoint restore/old accepted fields preserved/post row scope/protected material preserved/recognized [0,12,24]/q sensitive/archived match applicable；完整 prestate/legacy_after/post checkpoint bytes、legacy_obs、stage ledgers/result 写入 evidence 目录并可从 bytes restore；`mock_evidence_export_example` 内嵌完整 checkpoint b64/ledgers 供审计（明确 mock 非物理）。完成门对 `q_changes_consumer_product=False` 强制返回 `P1V2_STOP_NEGATIVE_COMPLETION_GATE_FAIL`，不能 COMPLETED。成本：显式33 assignments、28 unique cells、每 assignment 1 credit，mock legacy credit 53248 -> 53215；GRANT 检查/insufficient credit STOP；D04 未闭合不称 D04。
4. **归档单 buffer**：`strict_archive_load_single_buffer` 单次读取 bytes，验证 gzip/logical SHA 后仅从同一 logical bytes 解析320 rows/unique keys；missing/empty/unrelated/first-row 结构化 FAIL；实际主入口通过。
5. **纠正后的待授权预注册包**：固定前态/84 manifest/executor/core/template 哈希；`native_run_authorized=false`、`live_sentinel_prepared=false`、`ready_to_run=false`；仍需 D 独立准入复审再另请 A/用户对精确版本一次原生授权；live sentinel 仅在授权后按模板复制一次到固定 live_claim_root，未创建。若授权运行：只能1次原生 legacy step +1候选 overlay；无重试/无第二边/不重置 prestate/不重用旧预算；失败/异常/STOP 也消耗；D04 未闭前不声称整机/Stage。
