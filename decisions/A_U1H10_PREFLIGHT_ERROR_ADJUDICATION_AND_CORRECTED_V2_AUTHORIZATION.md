# A · U1H10 预检元数据错误裁决与更正后 V2 单次执行授权

- 日期：2027-01-01
- 角色：A（科研经理）；依据委方/用户明确授权（2027-01-01：“接受 U1H10 预检错误证据 ae422e0d（零机器转移）…允许以更正后的 G1 idx44 opening 元数据重新单独提交新的 U1H10 预注册/runner/pins；其余候选规则、判据、矩阵、边界保持不变。新预注册提交并推送后，仅执行一次该固定矩阵…结果/ledger/测试/报告原样提交；冻结基座、旧证据、A 文件不改，不重跑旧矩阵，不触碰未跟踪目录”）。
- 远端同步：`main` = `ae422e0d259551b08588dec5ceab83e851697ae9`；原 U1H10 开启/绑定 `9d126e76` / `4edd21c5`；原预注册 `31255a75ccbc2e6ebefcd3515f716d7565659ab1`；错误证据 `u1h10_error_result.json`（SHA256 `5913eccb9a5de7161260dbbe94a7c4359dd0d9a9e2b81a55985b088767f8066e`）。
- A 接受预检错误事实：runner 在 `pins`/预注册提交核验后、任何 `run_arm`/World 转移之前因 opening descriptor 的 segment 笔误触发 `AssertionError: opening mismatch`；`transitions_executed=0`，无 `result`/`ledger` 生成。G1 记录 idx44 实际元数据：tick40965、profile unified、image base tick40966、cursor5、tape 长8、segment `store/writer/segments/000000696321-000000696592.jsonl.gz`。原预注册/runner/pins/候选及错误报告保持原样，不覆盖、不改写历史提交。

## 授权范围（唯一、有限、可审计）

1. **仅元数据更正**：允许 B/C/Codex 在**新的单独预注册文件**（不得修改 `31255a75` 下旧契约/runner/pins/候选）中更正 opening idx44 segment 为实际值 `store/writer/segments/000000696321-000000696592.jsonl.gz`；新文件固定为：
   - `artifacts/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION/U1H10_PREREGISTRATION_V2.md`
   - `.../u1h10_runner_v2.py`
   - `.../u1h10_pins_v2.json`
   候选 `candidate/candidate_pci1.py` 不修改（沿用原 SHA256 `bc94df27a6e6956c7fa225d4dce15f3c10ec9f61a25df77c75077607f38eacae`）。
2. **其余全部不变**：候选规则、判据 C1a/C1/C2/C3/C4/C5、正阳性合取、opening idx44（3步 ticks40966–40968）、4臂（baseline/actual/oldword_control/actual_record_false）、3步×4臂=12调用、预算/成本公式/退出/边界/禁止事项均与原 U1H10 契约完全一致；不得顺便修正候选/判据/矩阵或扩窗。
3. **顺序与一次执行**：B/C/Codex 必须先单独提交并推送 V2 预注册三文件（独立 commit；旧预注册文件不动），随后以 `U1H10_PREREG_COMMIT=<V2预注册提交SHA>` 运行 `u1h10_runner_v2.py` **一次**；runner 仍须在运行前 fail-closed 核验 pins（含 V2 契约/候选/runner/固定输入期望哈希及相对预注册提交无差异）。执行后禁止改 V2 契约/runner/pins/候选、判据、参数或隐藏重跑；错误/负结果按原样提交停回 A。
4. **交付**：V2 结果/ledger 写入 `u1h10_v2_result.json`、`u1h10_v2_events.jsonl.gz`；测试 `test_u1h10.py`、数学说明 `mathematics/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION.md`、报告 `science/Q-GAP13-5_UH2_CONTINUOUS/U1H10_CONTINUOUS_INPUT_FUNCTION_PERSISTENCE_REGENERATION_AND_STAGED_OLD_NEW_PRODUCTION_INHERITANCE_CONSTRUCTION_V2_REPORT.md`，在 V2 预注册提交之后的独立提交中提交；旧错误报告与预注册原件保留。
5. **边界不放宽**：不改冻结 `bases/U1-R/`/旧证据/A文件；不重跑 U1H6/U1H7 旧矩阵、不把 U1H8 旧扫描/U1H5邻接/U1H9结果当新阳性、不扩旧样本、不重复 MAV-1/MLC-1 固定矩阵、不修执行器门禁/不抽象旧代数/不合成/不自然；无自然原始开局/自然/云/无界搜索/预算/READY/M9/H2/Stage9/10/D04；未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/` 排除。

本裁决不改变 U1H10 原科学目标、判据或边界，仅受理预检元数据错误并授权一次更正后的严格预注册复算；其结果仍待 D 独立审计与 A 最终裁决。
