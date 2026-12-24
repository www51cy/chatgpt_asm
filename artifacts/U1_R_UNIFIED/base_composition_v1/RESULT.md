# U1-R-CB-1 v4 · 观察身份修正、后继消费链与固定16次执行预注册（零转移）

- 角色：A；输入 AUD-210—224后续与AUD-216—219补处理；**HOLD维持，不执行、不增CB-2、不改冻结U1-R/旧入口**。
- 源码：[base_composition_v1.py](../../bases/U1-R/src/u1r/base_composition_v1.py) SHA256 `6b261bfd4cc1da9262358616925409f864569f9991493649f7c9312c755bf7fa`；检查点 `U1-R-G1-CB1/v4`；预注册 schema v4：[candidate_prereg.json](candidate_prereg.json)；固定执行器 [run_cb1_validation_after_admission.py](run_cb1_validation_after_admission.py)（16次预算，待D+用户授权，未执行）。

## 1. 最新修正（AUD-216—219、222—223）

- **AUD-216 HOLE/非三元**：Z3组合仅接受 `v∈{0,1,2}` 的 distinct 材料冲突集合；HOLE=3 是缺席不是Z3值。任何材料冲突若含非0/1/2值即视为不可组合冲突，所有写该键的关系整条被拒（同非材料冲突）；单值HOLE写保留冻结行为。当前冻结derive下S2/S3活槽无HOLE、WRITE拒绝v=3、ALLOC只能写同值free行，因此正常可达路径不产生含HOLE的异值冲突；防御规则保留并在事件分列 `nonternary_material_conflict`。
- **AUD-217 局部≠全局**：`necessary_contributors`/novel pair仅局部代数性质；不推出下游READ/WRITE、旧F或机器功能必要贡献，仍待实际后继测试。
- **AUD-218 单臂负控隔离**：onlyA/onlyB与both的base/history差异经构造脚本断言仅为单actor窗口48的3个非等值程序格 `(row,57/58/60)`，标注为工程单窗口反事实，不是自然分支。
- **AUD-219 拒绝路径语义**：事件使用 `attempted_participating` vs `committed_participating`、`composed_conflicts_attempted` vs `committed`；`conflict` 分列 `nonmaterial_conflict`/`nonternary_material_conflict`；Q_REJECT保留attempted、committed清空；CREDIT_REJECT只扣base+fixed、不扣compare/compose；`requested_cost/charged_cost`分列。
- **AUD-222 结合性非必要条件**：不把结合律设为基础物理前提，不选择V半格替换CB-1；结合性仅作数学性质。
- **AUD-223 历史压缩边界**：集合幂等组合丢失重复次数/顺序/部分历史；单个结果不能恢复组合历史，不宣称累积。
- AUD-210—215/216—223边界均在 `law_spec`/`audit_boundaries` 保留；AUD220/221复算事实接受，计数口径27二元律/9完整律明确。

## 2. 现有种子与静态预测（未执行）

`construct_candidate.py` 零转移构造6合法CB1World种子并验证checkpoint roundtrip：
- `S_conflict_compose_02`：{0,2}→2（仅冲突改变测试，非互补证明）；cost24545/credit28703 vs legacy24537/28711。
- `S_no_conflict_control`：单写2；双方17869/35379。
- `S_comp_12_both`：{1,2}→0；base cell0 2→0，necessary 1/2均True；cost24545/credit28703；legacy冲突保持2/24537/28711。
- `S_comp_12_onlyA`：→1，cost24525/28723；`S_comp_12_onlyB`：→2 no-change，cost24528/28720；均单窗口工程负控。
- `S_nonmaterial_conflict_control`：R0冲突[[0,4]]整组拒绝，attempted/committed=0，cost17877/35371，与legacy一致。

## 3. 边界与下一步

- 候选/旧/自然转移0；旧F保持、下游实际消费、完整成本、D准入均未验；仍HOLD，不宣称能力/自然。
- 不继续局部代数穷举或CB-2；下一步须把已积累证据转化为统一最小单元基础组合结构的构造约束，任何新机器执行仍需独立D准入+用户授权。


## 4. v4：AUD-225/226 最小修复、后继消费链与固定执行预算

- AUD-225：保留 `offered_all` 原始 offered 关系；`_prepare_composition` 重新赋值 eligible 后不再覆盖事件/轨迹的 offered；事件offered与legacy offered全集对齐。
- AUD-226：候选事件 `before=w.digest()`（CB1World完整身份），`after=after.digest()`；`before_inner=hw.digest()` 仅作旧内部投影附加字段。
- 后继消费链种子 `S_successor_chain`（A/B/C三活跃槽；B/C对A.cell0写{1,2}，A有READ窗口）：
  - step1候选B/C组合写A.cell0 2→0；A READ因历史delta不含其读键而不激活；legacy冲突全拒保持2。
  - step2历史delta含A.cell0(2→0)，候选A READ与B/C均激活：A READ写A.R0 2→0，B/C再次组合0（无材料变化）；legacy无delta停滞。形成“组合→历史条件→后继READ/寄存器WRITE”连续两拍链；完全下游材料功能/旧F仍未证。
  - 预计cost候选31213/credit22035，legacy31205/22043；仅静态预测未执行。
- 固定runner与预算：`run_cb1_validation_after_admission.py` 需D schema `u1r-cb1-d-admission-v4`/decision `ADMIT_CB1_VALIDATION_16`/prereg+executor SHA及用户授权`budget_calls=16`绑定7种子（6单拍×候选/legacy=12 +链2拍×二者=4=16），逐项断言offered parity/before身份/互补结果/非材料拒绝/后继READ-WRITE；无授权拒绝exit1；本轮未执行，旧F/下游完整消费/完整成本仍未验收。
