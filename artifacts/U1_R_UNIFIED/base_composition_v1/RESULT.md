# U1-R-CB-1 v2 · 材料格限定 Z3 异值组合候选（源码构造，零转移）

- 角色：A；输入 AUD-210—215 HOLD；性质：在现有 U1-R 包内修订版本化候选源码与预注册，**不新增CB-2、不改冻结核心/旧入口、未执行任何转移**。
- 源码：`bases/U1-R/src/u1r/base_composition_v1.py`（SHA256 `503220041493ab00390e8d87dbc369cb51f3b17a4d0874bcc5106d978d1253ba`）；检查点 `U1-R-G1-CB1/v2`。
- 文件：[construct_candidate.py](construct_candidate.py)、[candidate_prereg.json](candidate_prereg.json)、[SHA256SUMS](SHA256SUMS)。

## 1. v2 修正（针对 AUD-210—215）

1. **AUD-212 物理域阻断修复**：Z3 组合只作用于 `M..BORN-1` 的92个三态材料字段。控制/指针/寄存器/状态/所有权/时间字段保持冻结冲突拒绝；任何写入冲突非材料字段的关系整条被拒，避免指针等字段被模3合成。文档不再声称所有字段可组合。
2. **AUD-213 语义分账**：事件不再用旧 `accepted` 含混表示，显式区分 `participating`（参与关系）、原始 writes、`composed_conflicts_attempted/committed`、`committed_writes`、`raw_write_realization`（每条关系原值是否实现）、`necessary_contributors`（每个冲突字段中移除后改变结果的唯一非0值贡献者）；Q_REJECT时attempted保留而committed清空。
3. **AUD-214 成本/账本**：组合成本公式 `composition_cost = sum(4 + 2*|V|)`/材料冲突字段；event显式分 `requested_cost`、`charged_cost`、`compare_cost_charged`、`composition_cost_requested/charged`、`uncharged_requested_cost`；CREDIT_REJECT只扣base+fixed、compare/composition不扣；仍标抽象包络非D04证明。合成尝试与提交分列。
4. **AUD-210 代数边界**：documented `C` 在distinct集合上交换/幂等但**不结合**；`(1⋆1)⋆2=0 ≠ 1⋆(1⋆2)=1`；仅做同快照一步集合函数，不宣称可随意分组/递归重组。
5. **AUD-211 互补判据**：保留 {0,2}→2 作为冲突处理改变测试但不作互补证明；新增 `C({1,2})=0` 种子及 onlyA/onlyB 负控：
   - both：A写1/B写2→组合0，base A.cell0 2→0；necessary两值均True；cost24545/credit28703；legacy冲突拒绝保持2/24537/28711。
   - onlyA：结果1（2→1），cost24525/credit28723；onlyB：结果2无变化，cost24528/credit28720。任一单臂都得不到0。
6. **AUD-215 预注册扩展**：6个CB1World合法种子+静态预期（冲突{0,2}、无冲突、互补both/onlyA/onlyB、非材料冲突负控）；非材料冲突种子READ写R0=2与LOAD写R0=0应被CB1整组拒绝（conflict[[0,4]]/participating0/无组合/cost17877/credit35371），与legacy一致。旧F保持和下游消费仍需独立测试/准入，不宣称通过。

## 2. 保留 / 修改 / 边界

- 保留冻结 U1-R 3槽×102/92格、物理/ROM、derive、reads∩delta激活、H'=X历史、GRANT、观察/检查点行；无新字段/格/opcode/目标D/K/模板。
- 仅材料字段异值集合 sum(V) mod 3；单值幂等；非材料冲突依冻结拒绝；独立CB1World/checkpoint；候选/旧/自然转移0。
- 仍未证明：向量/指针组合语义、递归重组或任意分组、旧F保持、完整成本精化、实际机器ONP能力、自然；需独立D审查和用户授权后再固定有限执行器/预算。

## 3. 有限三元组合代数审计（零机器转移）

[analyze_composition_algebra.py](analyze_composition_algebra.py)穷举81个三态集合组合律，输出 [composition_algebra_result.json](composition_algebra_result.json) 与 [composition_laws.csv](composition_laws.csv)：
- Z3 sum 律非结合（见证 `(1⋆1)⋆2=0 ≠ 1⋆(1⋆2)=1`）；
- 二元交换/幂等/结合律27个；完整n元集合一致后仅9个：6个全序半格（无novel pair）与3个V半格（选定一个bottom，top pair合成bottom，存在novel pair）；
- 因此结合性与二元novel互补要求选定bottom而破坏值对称；Z3求和并非由3值域唯一推导，只作为待检验一步集合假设。CB-1 v2维持HOLD，不增CB-2、不执行转移。
