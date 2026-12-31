# P1-v2 报告：一次性执行权、实际生产消费与证据/资源闭合的零原生纠偏

- 任务：`P1V2_SINGLE_LEGAL_EDGE_ONE_SHOT_EXECUTOR_AND_ACCEPTED_PRODUCTION_CONSUMER_CORRECTION`
- 角色：C 机器/实验分析（B 数学文档同轮；Codex 工件）
- 输入提交：`main` `cacd05bb07339fd4bca994a5f207406b2b9f6848`（开启 `70c2e9747ae4ea0e7f0adfccd81b5d792c0012bd`）
- 交付目录：`artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/`
  - `p1v2_executor_core.py` SHA256 `2c99a114e92eb6875bdd92cdc8264ec50b89d919d865c48751fc6130eaab50d2`
  - `p1v2_executor.py` SHA256 `8d585dfb9bed9ab288275969af49f223e36c81aa4c1fa6f714c181f892215286`
  - `p1v2_test_harness.py` SHA256 `147b54784839624740ca0303396c82624fcc1a8a92f6480e1a423c93f2184fb1`
  - `p1v2_pin_manifest.json` SHA256 `ed6483244d24c5a69997a1c0b6a072e8870e37a3680ee3f981ed8c2bc88daacc`（84 entries）
  - `p1v2_claim_sentinel_template.json` SHA256 `1a03a6f524c0423d9aed443686bded8ef7ea7739e7def60d6b01caadf3546136`
  - `p1v2_correction_checker.py` SHA256 `074db00f4707e5139d9e8895a9dda497d5337f1cd1f11c3f07f3d6a228cea805`
  - `p1v2_result.json` SHA256 `316cdb786ab4e10bb9b244333eb852bc93c684cb9591cb0e0a0000d12a79b84d`
  - `test_p1v2_correction.py` SHA256 `918c42f02e53ba5f0d2e6d6fa2169b925bc6adf0f78f919df37d961e37eef942`
  - `P1V2_CONTRACT.md`
- 数学文档：`mathematics/P1V2_ONE_SHOT_EXECUTOR_AND_PRODUCTION_CONSUMER_CORRECTION.md`
- 状态：`P1V2_EXECUTOR_CORRECTION_AND_MOCK_CONTROL_FLOW_DELIVERED`（零原生纠偏与隔离 mock 控制流交付；非原生/非物理证据，非 READY）。

## 1. 执行边界与工程门禁

实际执行：
1. `python3 -I artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/test_p1v2_correction.py` → `P1V2_TESTS_PASS`；
2. `python3 -I .../p1v2_correction_checker.py` 生成 `p1v2_result.json`（两次运行字节一致）；
3. `tools/check_repository.py` 全 PASS，`tools/test_root_contracts.py` 5 tests OK。

`natural_run=false`、`ready_to_run=false`、`native_step_calls=0`、`real_u1r_step_forbidden_calls=0`、`physics_execution=false`。未调用真实 `u1r.step`；控制流测试仅隔离非物理 stub/mock，明确标 `MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY`。未修改冻结基座/旧证据/A 专属文件；未触碰 `uh2_i08_v8_target_fixture_g8zr8pk8/`。

**88 pins通过**（84 manifest entries含既有 P1/D P1/O1/N1/L1/K1/M1–M8等 + manifest/executor/harness/template）；`strict_archive_load_single_buffer` 单次读 bytes 验证 gzip/logical SHA 后从同一 bytes 解析320行/unique keys；missing/empty/first-row/unrelated 结构化 FAIL；继承严格状态/冻结控制。

## 2. D-P1-01 一次性消费修复

- 生产入口 `execute_one_shot(auth_token)` 固定 live claim root + 真实 `u1r.step`；无授权令牌 fail；有效 sentinel 缺失/损坏/伪造/已消耗/双 receipt 存在均 step 前 fail-closed。
- `execute_edge_with_step` 在 pin/prestate验证和任何 step 之前：原子 `O_CREAT|O_EXCL` + fsync 写 `receipt_a.json`、`receipt_b.jsonl`，随后原子替换 sentinel 为 CONSUMED（fsync 文件/目录）；之后才校验84 manifest pins、单次读取 prestate bytes（同 bytes SHA 校验+restore，无二次路径重读）、调用一次 step；异常/STOP/失败/成功均保留 consumed；重复调用 ALREADY_CONSUMED 不再次 step。
- Mock 实测（stub非物理）：第一调用 COMPLETED、第二 ALREADY_CONSUMED，stub调用1；删除 receipt_a 后 ALREADY_CONSUMED；删除 sentinel→SENTINEL_INVALID_OR_MISSING(sentinel_missing)；损坏 sentinel→INVALID；伪造 receipt→CLAIM_FAIL_CLOSED stub0；篡改 sentinel候选hash→INVALID stub0；错误授权/mock传真实step→PermissionError stub0；异常 stub→STOP_LEGACY_EXCEPTION 已消耗，二次 ALREADY；保护格冲突 stub→STOP_PROTECTED_CONFLICT_ATOMIC conflict[84] 已消耗，二次 ALREADY。真实 u1r.step 被 checker monkeypatch forbidden，调用0。

## 3. D-P1-02 实际生产消费修复

显式声明**新关系改为产品型**：`V = X_actual + 2*Y_actual`（不是原 O1 系数型 `W=P+2Q`）。
- Stage1：oldP(base0)、q(base12) ready/规则仍 P/Q；生产实际写 product 三格（readback校验）+token0；以实际规则材料/R独立 expected 对比 readback 的 feedback 写 token1/ack；记录 accepted-production ledger（base/source/rule/R/read window/product cells/readback/writes/digest）。
- Stage2：从材料实际 product 格读取 X,Y，先核对与 Stage1 ledger readback 一致（不一致 `stage2_material_ledger_mismatch` 拒绝）；依据实际读取 X,Y 计算 V，写 signed consumer unit p/f/check+全部6 markers，再对 consumer 执行实际材料生产/feedback并记录 read/consumer ledger；q去除对照 `V_q0=X` 必须使 consumer product 不同。
- Mock 实测：Stage1 ledger 2条 accepted；Stage2 reads实际 product cells；X=102、Y=202、V=200、consumer=100、q_removed=011、q敏感True（R=(2,0,2) mock）；block_q→STOP_MISSING_Q_ACCEPTED_PRODUCTION；篡改实际q材料→STOP_STAGE2_READ_OR_LEDGER/ledger_mismatch；完成门遇 q_changes=False→STOP_NEGATIVE_COMPLETION_GATE_FAIL 不 COMPLETED。
- 旧P单元X保持旧规则输出；若实际R属于归档{211,222,210}，检查X=102/202/202、Y=001/121/022；不改H/tick重建补偿。

## 4. D-P1-03 完整证据、完成门、资源

- COMPLETED 全过：state_legal、post_checkpoint_restore、old_accepted_fields_preserved、post_row_scope_ok、protected_material_preserved、recognized_final[0,12,24]、q_changes_consumer_product、archived match适用时、credit>=0。
- 完整证据导出：prestate/legacy_after/poststate checkpoint 完整bytes（非仅digest）、legacy_obs、stage1/stage2 ledgers、result 写入 claim evidence目录；异常/STOP亦导出可得文件并追加 receipt_b final record；mock示例内嵌完整 checkpoints base64 且可 `HistoryWorld.restore`。
- 资源：33显式赋值、28唯一材料格，每赋值1 credit；mock legacy 53248→53215；GRANT/credit>=0检查，insufficient credit STOP；D04未闭合，不将抽象33 credit称D04/物理全成本。
- 归档loader单buffer修复TOCTOU。

## 5. 纠正后预注册包与边界

- 固定同一 P1 前态 SHA `7bc61ec7...`/digest `a2524ffd...`；manifest/executor/core/harness/template已哈希并pin；`native_run_authorized=false`、`live_sentinel_prepared=false`、`ready_to_run=false`；live sentinel 模板仅放artifact，不创建 live root。
- 仍需 D 独立准入复审；之后须 A/用户对精确版本单独一次原生授权，A/用户按模板复制一次 sentinel 到固定 live_claim_root 后才可能执行；授权执行仅1次真实 legacy step +1候选overlay，无重试/无第二边/不重置前态/不重用旧68488预算；实际 legacy accepted/protected/actual R/实际资源成本只有授权运行才可观测。
- 信任边界：正常存储语义下删除/损坏/伪造 receipt/sentinel fail-closed不执行；拥有底层存储写权限者整体回滚模板/替换字节不受本零原生代码防护，须外部授权/收据保管约束（预注册声明）。无自然/M9/H2/READY/Stage9/10/D04；mock非物理证据；本任务未新增合成夹具/未重复O1数学/未开通用门禁平台。

待 D 独立准入复审、A 最终裁决；本报告不代替审计/验收。
