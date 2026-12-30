# UH2 R12：MUSC-1 零原生原型语义与四臂配对验证合同

- 日期：2026-12-30
- 角色：B（原型候选元法则、状态闭包与判据；C 实现/结果见 `science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r12_musc1_prototype.py` / `..._result.json`）
- 输入提交：`2a6ce33cda8130d1d9e9e43b81a258bfe4b34cdd`（A R12 授权）
- 性质：研究者显式定义的候选元法则原型；**不是 A/D 验证通过的自然候选，不预装词→目标映射，不改变冻结出生守卫，无自然运行**

## 1. 完整状态与 token 闭包

完整状态 `Q` 仍为冻结 `World/HistoryWorld` 状态
\[
Q=(rows,history,tick,tape,cursor,credit,profile)
\]
（`rows` 三槽 ×102 字段，`history` 同形）。**不新增持久字段、不建立外部 token 侧表**。每步在冻结 physical 之后的 `pre_rel` 材料状态 `X` 上，由确定性函数 `build_tokens(X,H,arm)` 重算所有 token 关系；token 不跨拍存储。每步输出仍通过冻结 `World` + `HistoryWorld` 严格合法域校验。因此任意时刻恢复只需 `Q`，不存在不可恢复 token 状态。

## 2. 三个 token 层与四臂

### 2.1 CPR 条件前缀层

对每个分配态子体槽 `u`（`S=1`）扫描 92 个材料格，令
\[
f(u)=\min\{b\in[0,91]: X[u][M+b]=3\}
\]
（无孔时约定 92）。CPR 生成单个关系 `CPR_CONDITION`：
- reads：全部 guard 检查路径键 `(u,M+b), b=0..f(u)`（含首孔若存在；`f=92` 时全 92 键），加上写目标旧值 `(u,R0)`；实际 GET 读取这些键的当前值；
- writes：`(u,R0)=\min(f(u),3)`（只取占位/前缀长度，不使用值哈希、不使用未来结果）；
- kind=`CPR_CONDITION`，actor=`u`，address=`M`，word 为合法 4-trit 占位（前四格若含孔则全 0）。

性质：三个不同填充值 `0/1/2` 在相同首孔路径下产生**相同写值与相同检查路径**（值不敏感）；不同首孔/占位改变 `f(u)` 时写值与 reads 集合改变。

### 2.2 CWR 完整词层

对每个 `S=1` 子体槽，扫描全部 4 格对齐窗口 `b=0,4,...,88`；若窗口四格无孔（`word∈{0,1,2}^4`），按冻结解码
\[
op=3w_0+w_1,\qquad arg=3w_2+w_3.
\]
本原型只实现**同槽非生命周期合法所有者接口**（无跨槽读写、绝不改写 S/E/PARENT/CHILD/epoch）：

- `op=1 READ`：读 P0 与自身材料单元，写 `(u,R0)=material[P0]`；
- `op=6 LOAD`：读 `P0` 或 `arg` 材料单元，写 `(u,R0)=material[p]`；
- `op=2 WRITE`：仅奇数 `arg` 的自写，`R0≠3` 时写自身材料 `(u,M+P0)=R0`；
- `op=3`：冻结 `NEXT0/SET0/ZERO0` 自身 `P0` 更新；
- `op=0 ALLOC / op=4 SEAL / op=5 HALT / 不支持 op`：**本原型不执行**（不降低出生/SEAL、不改变生命周期），仅报告 skipped。

关系 reads 包含完整窗口 4 格、相关控制/材料单元，写值均合法；kind 前缀 `CWR_`，address=`M+b`。不回写跨槽，不预装特定词与目标功能映射。

### 2.3 MUSC-1 组合与四臂

- `frozen`：仅冻结 relations.derive 基础 offered；
- `CPR`：基础 offered + CPR 条件关系；
- `CWR`：基础 offered + 所有窗口完整词 CWR 关系；
- `MUSC1`：基础 offered + CPR 条件关系 + 仅满足 `b+4 ≤ f(u)`（词完整位于 guard 检查前缀内）的 CWR 关系。

每臂在**同一合法起点、同一固定夹具**上执行；每步以冻结 composition（材料三态表、非材料冲突全拒）组合基础关系与 token 关系，`compare_cost` 对所有 offered（含 token）计费，另计显式 `token_work_cost=Σ_token(4+2|writes|)`；预算拒绝遵循冻结语义。输出严格 `World/HistoryWorld`。

## 3. 验收与因果判据

1. **结构/安全**：四臂均严格合法输出、不修改冻结守卫；不建立 token 侧表；任何新词新语义标为研究者元法则而非历史内生规则。
2. **四臂同夹具**：18 个合法起点（9 夹具 × 冻结/候选分支起点）×6 步×4 臂；报告 token 生成/接受/真实 GET、控制/材料写、complete window 变化、与 frozen 行/历史差、token-disable 干预与后继 frozen 一步处理差。
3. **状态/回归**：60 个历史首填固定快照上四臂分别执行组合层回归，60/60 局部目标值须保持；验证 CPR 值不敏感/占位敏感对照、CWR 词支持/不支持/孔/历史不变对照。
4. **失败条件**：若 token 仅产生控制/R0/P0 写入、无方向性材料/加工/后继生产或再次生产，不得宣称有效加工或 MUSC-1 超越单独臂；若出现无法恢复的额外状态、非法输出、破坏 60 格局部回归或依赖外部预选映射，则该原型在测试范围内失败，应修正或淘汰。

本数学合同固定语义与验收边界；实际数值与是否产生机制证据由 C 结果 JSON 与独立 D 审计决定。
