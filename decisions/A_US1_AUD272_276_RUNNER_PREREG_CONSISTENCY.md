# A · Q-GAP13-5 US-1 AUD-272—276：关系类型修复与执行器-预注册一致性预检

- 角色：A（科研经理）；基线 HEAD `db50c1dae7e5df9bdd5467eed20f1ac812ddebef`。
- 输入：用户提供的最新独立审计 AUD-272—276（LIMITED ACCEPTANCE，暂不签发14次准入）；[预注册](../artifacts/U1_R_UNIFIED/unified_substrate_v1/candidate_prereg.json)、[修正执行器](../artifacts/U1_R_UNIFIED/unified_substrate_v1/run_us1_validation_after_admission.py)、[一致性预检脚本](../artifacts/U1_R_UNIFIED/unified_substrate_v1/verify_runner_prereg_consistency.py)、[一致性结果](../artifacts/U1_R_UNIFIED/unified_substrate_v1/runner_prereg_consistency_result.json)。
- 结论：**接受AUD-272—275；修复AUD-273关系类型断言错误；按AUD-276把执行器预期统一改为读取预注册静态预测（单一来源）并完成零转移一致性预检；候选源码/预注册/冻结核心未改；未执行、未获D准入/用户授权。**

## 一、AUD-272—276 处置

| 编号 | 处置 |
|---|---|
| AUD-272 | 接受上一轮接受字段/成本字段/依赖read_keys修复PASS。 |
| AUD-273 | **接受并修复**：冻结derive对WRITE_SELF与WRITE_CHILD输出的关系类型均为`kind='WRITE'`；原执行器错误硬编码`WRITE_CHILD`。现执行器不再人工重复填写期望值，直接按预注册 `offered/accepted` 中的实际关系结构（全部`kind='WRITE'`）比对；新增显式断言 `recombine_both`候选step2 offered为`[(0,0,WRITE),(1,48,WRITE),(2,48,WRITE)]`、legacy为`[(1,48,WRITE),(2,48,WRITE)]`。 |
| AUD-274 | 接受12个静态转移预测有限通过（候选/legacy链与单贡献/无冲突），尚待实际执行确认。 |
| AUD-275 | 确认六项关键原件（US-1源码/预注册/构造脚本/冻结relations/transition/observe）与地图边/GAP保持；候选源码SHA `01d88beb…`、预注册SHA `050314e4…` 均未改。 |
| AUD-276 | **已完成**：执行器重写为从绑定SHA的预注册读取全部期望值，比较status/offered/accepted/conflict/relation_changes/activation/cost/base_cost/history_fixed_cost/compare_cost/credit_after/rows_out/history_next及candidate依赖视图；新增零转移一致性检查脚本与结果。 |

## 二、修复后执行器与零转移一致性预检

- 新执行器：[run_us1_validation_after_admission.py](../artifacts/U1_R_UNIFIED/unified_substrate_v1/run_us1_validation_after_admission.py) SHA256 `f517abab2f65cd70e5be05a51d43eee224fe8c7f4988a050c1b5950cf551f4a3`。
  - 期望值直接读 `candidate_prereg.json` 的 `static_predictions/static_chain_predictions`，删除重复硬编码的关系类型/成本/变化/接受数表；
  - `validate_prereg_sanity` 在运行前校验schema/种子集合/预算14/零执行、所有offered/accepted关系kind为`WRITE`及联合链第二拍结构与变化；
  - `compare_step` 对实际事件与状态逐字段对照预注册，包括成本分量、after rows、history_next与候选dependency视图；
  - 保留无凭证usage refusal exit1（已测试），未触发任何转移。
- 一致性预检：[verify_runner_prereg_consistency.py](../artifacts/U1_R_UNIFIED/unified_substrate_v1/verify_runner_prereg_consistency.py) SHA256 `65fa630145b12794bc7688c79bb321c4fbf461748d829fb0ac3c0c7f440d783f`；结果 [runner_prereg_consistency_result.json](../artifacts/U1_R_UNIFIED/unified_substrate_v1/runner_prereg_consistency_result.json) SHA256 `1e245ed877b42fe17c4aafe9e5223f8f01fd1ba5ceb49d4ce2ff6b2f0cea6bb4`，`status=PASS_RUNNER_PREREG_CONSISTENT`。
  - 零机器转移；检查14个预注册预测步（3个2拍链×2臂×2步 + 1个单拍×2臂 = 14 steps? 实际静态转移步数：3链*2步*2臂=12 + 单拍*2臂=2 =14个预测步；调用预算14次转移同数）；
  - 断言runner无`WRITE_CHILD`/`e["charged_cost"]`/`ev["charged_cost"]`/`committed_participating`等陈旧硬编码；
  - 用预注册形状合成事件逐一通过runner.compare_step，验证比较器字段/类型/结构一致。

## 三、边界与下一步

- 候选源码SHA `01d88beb…`、预注册SHA `050314e4…` 与冻结核心未改；新runner `f517abab…` 为待独立D审查精确绑定版本。
- 本轮审计暂不签发14次准入；A不自转D凭证、未获用户本人授权、未执行、固定14次预算未消耗、无结果事件文件。
- 若后续独立D绑定 `source 01d88beb… / prereg 050314e4… / runner f517abab…` 准入并由用户明确授权，则固定14次仅验证原有unified物理的联合规则形成/重组能力与compat对照，不是新基础物理验收；完成后结束US-1验证支线，将证据用于基础组合结构综合，不建US-2/US-3/UB-2/CB-2，不重跑UB-1/T8、不改冻结基座/旧入口/GRANT/旧证据。
- `PROJECT_MAP`无节点/边变化，保持v0.5 DRAFT、S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
