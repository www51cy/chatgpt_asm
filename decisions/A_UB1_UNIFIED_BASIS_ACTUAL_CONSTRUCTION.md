# A · Q-GAP13-5 统一基础组合实际构造：U1-R-UB-1 材料定义窗口组合 v1（零转移）

- 角色：A（科研经理）；基线 HEAD `f9dfe85e908f15b1f6acdc0b315de73ff38632d9`。
- 输入：用户提供的最新独立审计 AUD-244—248（LIMITED ACCEPTANCE）明确要求“下一轮不再单独提交接受报告，直接进入实际研究与机器构造”；[工作假设裁决](A_CB1_POST_AUDIT_238_243_AND_UNIFIED_SYNTHESIS_START.md)、[CB-1 16次结果](../artifacts/U1_R_UNIFIED/base_composition_v1/validation_16_result.json)、[冻结U1-R源码](../bases/U1-R/src/u1r/)。
- 结论：**新版本化候选源码 `U1-R-UB-1` + 零转移预注册 + 固定16次门控执行器已实际构造入库**；未执行任何候选/旧/自然转移，未自签D准入或用户授权。继承冻结基座与当前 `u1r.step` 未改。

## 一、对 AUD-244—248 的直接落实

| 编号 | 本轮实际处置 |
|---|---|
| AUD-244 | 不宣称单一固定三元运算“绝不可能是整体机器的一部分”，也不宣称一般不可能性；UB-1不使用主机端固定算术组合，改为材料表决定局部结果，并明确其索引/窗口仍是候选测试接口，不是统一基础律证明。 |
| AUD-245 | 将“内容规则支配局部关系/贡献组合”落为可执行假设：普通材料窗口内容作为组合表；`unified` profile下内容窗口本身可经冻结derive形成关系。标为HYPOTHESIS，非已成立规律。 |
| AUD-246 | 无Python公式选择解释器/专用缓存；表是同一状态行中普通可变材料，普通WRITE可修改表；链种子 `S_table_update_chain` 静态预检：C正常写 `A.cell0 1→2` 后，同冲突 `{0,1}` 的结果从1变2。是否实际成立待D+用户授权后执行验证。 |
| AUD-247 | 92/3槽/102字段仍作为当前版本化试验台继承，未宣称最终；候选利用 `unified` 全材料窗口让内容参与关系组织，同时保留接口反演开放。未删除字段/增加格数/提高GRANT。 |
| AUD-248 | 本轮交付实际候选源码、预注册、构造预检与门控执行器，不再是方向/合同报告；尚未执行，须独立D运行前准入+用户明确授权。 |

## 二、实际构造产物

- 源码：[`bases/U1-R/src/u1r/unified_basis_v1.py`](../bases/U1-R/src/u1r/unified_basis_v1.py) SHA256 `6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c`；候选ID `U1-R-UB-1`，规律 `material-defined-window-composition-v1`，检查点 `U1-R-G1-UB1/v1`，入口 `step_ub1`；不改冻结 `state/physics/relations/resources/transition/observe` 与旧 `u1r.step`。
- 规律：继承冻结物理、derive、reads∩delta激活、H'=X、资源/观察/检查点；仅对材料字段异值冲突读取目标对齐四格窗口的普通材料作为局部组合表（表索引为四个非单元素三元子集固定顺序）；非材料/非三元/非三元表值保持整条写者拒绝；单值写幂等；无新字段/指令/目标专属地址/公式选择器。成本抽象 `4+2|V|`/冲突字段，分账requested/charged/compare/composition，非D04成本证明。
- 预注册：[`candidate_prereg.json`](../artifacts/U1_R_UNIFIED/unified_basis_v1/candidate_prereg.json) SHA256 `4842dbab02a4c911b57972fd34cb324fbbd2a3a02ca3b64a5c01fb26a3c18f7e`；构造脚本 [`construct_candidate.py`](../artifacts/U1_R_UNIFIED/unified_basis_v1/construct_candidate.py)；结果说明 [`RESULT.md`](../artifacts/U1_R_UNIFIED/unified_basis_v1/RESULT.md)；门控执行器 [`run_ub1_validation_after_admission.py`](../artifacts/U1_R_UNIFIED/unified_basis_v1/run_ub1_validation_after_admission.py)。
- 种子7个：`S_table_new_value`（表槽0=2解{0,1}→2）、`S_table_control_slot1`（同冲突表槽=1→1）、`S_table_set02_index1`（{0,2}索引1窗口基址4→1）、`S_no_conflict_control`（单写兼容）、`S_nonmaterial_conflict_control`（R0冲突整组拒绝）、`S_unified_content_rule`（unified内容窗口0形成WRITE关系并写A.cell6 0→2）、`S_table_update_chain`（step1普通C写表cell0 1→2并组合结果1，step2表变后结果2；legacy停滞）。
- 零转移：构造仅建种子/合法性/checkpoint roundtrip + 纯只读快照预检（冻结prepare/derive/cost与纯组合辅助）；**未调用** `step_ub1`/`advance_ub1`/`u1r.step`/`evolve_history`/`World._successor`。runner用法拒绝测试通过；未创建D/用户凭证、未产生结果事件文件。`candidate_transition_calls_executed=0`。

## 三、边界与下一步（停止静态循环）

- UB-1只是对“材料内容决定局部组合并改变后继条件”的具体可反驳候选，不是统一基础组合律、不是旧F保持、不是自然形成/递归积累证明；表索引映射、窗口对齐、92格/3槽等仍是待反演接口（AUD-247开放）。
- **下一步必须由独立D对UB-1源码/预注册/执行器进行运行前准入**（独立身份，A不自转D凭证）；D准入后用户明确授权，才允许执行固定16次（6单种子×2臂+链2拍×2臂）。若D发现缺陷，按具体问题修正候选/测试，不将有限失败写成“统一规律不存在”；若实际失败，保留事件与边界。
- 不重跑CB-1/T8，不建CB-2，不修改冻结U1-R/旧入口/GRANT/旧证据。`PROJECT_MAP`保持DRAFT、无节点/边变化；S01 IN_PROGRESS、GAP-13/U10 OPEN，阶段9b/10未通过。
