# F1 基础任务交付规范：最小单元统一物理组合公理与有限形式检查

- 日期：2026-12-31
- 角色：B 数学（公理/命题/证明/条件不可能性）+ Codex（有限形式检查/反例验证）；C 未新增机器实现
- 输入提交：`36a7bb868d1bcbda39d493559a314cb7b49df1c2`
- 状态：F1 零原生数学/形式化成果；**无机器候选、无自然运行、无 READY、非 Stage9/10**
- 主要交付：
  - 数学：`mathematics/F1_MINIMAL_UNIT_UNIFIED_PHYSICS_COMPOSITION_AXIOMS_AND_OBSTRUCTIONS.md`
  - 形式检查：`artifacts/F1_MINIMAL_UNIT_UNIFIED_PHYSICS_COMPOSITION_FOUNDATION/f1_formal_checker.py`
  - 检查结果：`f1_formal_result.json`
  - 测试：`test_f1_formal_checker.py`（输出 `F1_FORMAL_TESTS_PASS`）
  - 科学报告：`science/Q-GAP13-5_UH2_CONTINUOUS/F1_MINIMAL_UNIT_UNIFIED_PHYSICS_FOUNDATION_REPORT.md`

## 1. 输入与继承
- 继承 D M8 审计有限阳性/反证、M1–M8 全部资产与反证、冻结最小单元/U1-R 实际材料-关系-转移-主体-资源语义、D04/Stage边界。
- F1 不使用/不实现新机器候选，不运行自然轨迹；形式检查调用纯数学枚举并读取 D M8 已归档原始逻辑结果（`d_m8_independent_result.json.gz`）做反证一致性核对；不修改冻结基座/旧证据/A专属文件。

## 2. 形式交付内容
1. 共同物理对象与统一性公理：材料/规则/关系/主体/资源同一对象；外挂组织生成模块/黑箱谓词的判定条件。
2. 资格局部性公理与全局块关断引理：支持外写保持、全局marker/bit关断反例、marker周期3/3类退化。
3. 多源生产性组合非退化：线性仿射组合核/零权/满秩条件，标量权重 i+1 mod3 第3/6零贡献，形成/反馈当前材料/有效贡献证书一致条件。
4. 主体置换等变公理与生命周期统一：槽/行/handle置换等变，固定rows[1]违反，S1→S2/出生/迁移统一条件。
5. 功能多重集与保持/替换/递归判据：完整映射身份、27仿射族单射/秩分布、替换非保持反例、槽数≠功能数。
6. 历史因果/资源闭包：有限状态历史鸽巢界、当前功能语义 vs 历史认证取舍、tape资源下界/成本闭包条件、旧域容量。
7. 统一组合原则必要条件五元组 `(Locality, ProductiveCombine, EquivariantSubject, FunctionMultiset, CausalResourceClosure)` 及未来构造预注册门槛；不实现机器。

## 3. 形式检查结果与边界
- `f1_formal_checker.py` 输出 `F1_FORMAL_CHECKS_PASS`；测试 `F1_FORMAL_TESTS_PASS`。
- 检查覆盖：marker退化为3类/周期3；线性零权；27完整映射/秩分布；D M8 12 marker/30权重/2替换/slot/6入口反证复验；历史鸽巢界；tape资源下界；抽象局部/全局门/槽等变/功能保持模型。
- **边界**：本文/检查是必要性条件与有限形式反例，不是新统一机器存在性/构造实现；五元组可满足性仅在抽象局部模型检查，不证明冻结 U1-R 整机上存在满足所有约束的可实现候选；固定域反证不外推一般开放演化不可能。A/D 评审后才决定下一构造或暂停。
