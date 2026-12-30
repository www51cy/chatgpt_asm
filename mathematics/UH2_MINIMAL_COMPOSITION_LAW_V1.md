# UH2-MCL1 最小组合律候选：数学定义与有限性质

- 日期：2026-12-30
- 角色：B（数学定义；提交给 C 实现与独立 D 审计）
- 输入提交：`34cf5e4a70a44e1a9f48d96e0d513c1bf9cddcec`（A 已接受 D 冲突历史/成本纠偏）
- 对应实现/固定夹具：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_minimal_composition_law_v1.py`
- 对应实算结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_minimal_composition_law_v1_result.json`

## 1. 冻结记号

固定一个冻结 UH2 `pre_rel` 行状态 `X` 与历史 `H`（字段域均受冻结 `state` 约束），定义

\[
\Delta(X,H)=\{(j,k): H_{j,k}\ne X_{j,k}\}.
\]

由冻结 `relations.derive` 得到 offered 关系集 `O`；对 `r∈O`，冻结有效读集为 `eff(r)=_effective_reads(r)`（含 `r` 的声明读、材料写对齐 4 格窗口和 actor 的 `E` 字段）。冻结 eligibility 为

\[
R=\{r\in O: W(r)\ne\varnothing \land eff(r)\cap dom(\Delta(X,H))\ne\varnothing\},
\]

其中 `W(r)` 为 `r.writes`。这一层不改变冻结物理与关系派生。

对 `k∈fields`，令 `V_k={v: ∃r∈R, (k,v)∈W(r)}`。冻结 `UB1/_prepare_composition` 把材料域 `9≤k[1]<101` 中三态值冲突按本地四格表组合；非材料域冲突和其他不可组合冲突先进入整写者拒绝。MCL1 只改变非材料控制字段 `P0`、`R0` 的冲突组合方式，其余保持冻结行为。

## 2. 候选规则 UH2-MCL1

设 `N={k: |V_k|>1}` 为冻结分类得到的非材料冲突字段集合。定义可仲裁冲突字段集合

\[
K=\{k\in N: k\in\{(0,P0),(0,R0)\} \land \forall r\in R,\ (k,\cdot)\in W(r)\Rightarrow |W(r)|=1\}.
\]

即只处理目标冲突键 `P0`/`R0`，且每个候选写者只写该单键；否则该冲突字段保持冻结整写者拒绝（fallback）。

对 `k∈K` 与每个值 `v∈V_k`，定义值组写者集和计数

\[
W_k(v)=\{r\in R: (k,v)\in W(r)\},\qquad n_k(v)=|W_k(v)|.
\]

对值组选择元组 `c∈∏_{k∈K} V_k`，候选接受集为

\[
A(c)=A_0\cup\bigcup_{k\in K}W_k(c_k),
\]

其中 `A_0` 是冻结 `_prepare_composition` 中未被冲突阻断的 participating 关系集（含材料表冲突参与者）；被移除非存活值写者集为 `W_k(V_k\{c_k})`。

定义三个局部量：

\[
\begin{aligned}
\operatorname{support}(c)&=\sum_{k\in K} n_k(c_k),\\
\operatorname{hist}(c)&=\left|\Delta(X,H)\cap\bigcup_{r\in A(c)} eff(r)\right|,\\
\operatorname{removed}(c)&=\sum_{k\in K}\left(\sum_{v\in V_k} n_k(v)-n_k(c_k)\right).
\end{aligned}
\]

若 `K=∅`，直接采用冻结参与关系集和冻结组合结果。若 `K≠∅`，MCL1 按下列预注册优先级选择唯一 `c*`：

1. 最大化 `support(c)`；
2. 在前者并列时最大化 `hist(c)`；
3. 在前两者并列时按有序元组 `(c_k)_{k∈K}`（键按 `(slot,field)` 排序）取字典序最小者。

等价地取有序三元组 `(support(c), hist(c), -lex(c))` 的最大值；第三项只是确定性破同，不读取未来状态。接受集为 `A(c*)`，随后调用冻结 `_compose_ub1` 完成材料表组合、合法性检查和最终行状态，调用冻结 `_latent_history` 完成 `H`、清除与保留。

### 2.1 成本定义

保留冻结全部成本项：

\[
\begin{aligned}
\text{raw\_total} &= \text{base\_cost}+\text{history\_fixed\_cost}\\
&\quad+\text{compare\_cost}(\text{all }O)+\text{latent\_retention\_cost},\\
\text{control\_cost} &= \sum_{k\in K}\bigl(4+2|V_k|+\sum_{v\in V_k}n_k(v)\bigr)+\left|\prod_{k\in K}V_k\right|,\\
\text{composition\_cost} &= \text{material\_cost}+\text{control\_cost},\\
\text{requested} &= \text{raw\_total}+\text{composition\_cost}.
\end{aligned}
\]

`compare_cost` 对所有 offered 关系先计费，仲裁不回收 compare 成本；`control_cost` 是候选的抽象工作量包络（字段基价、不同值枚举、候选写者扫描、元组比较），不是 D04 性能证明。若 `requested>GRANT` 按冻结预算边界处理（本固定夹具全部未触发）。历史更新后的清除集合为

\[
\text{cleared}(c)=\Delta(X,H)\cap\bigcup_{r\in A(c)} eff(r),\qquad
\text{retain}=\{k\in\Delta: k\notin\text{cleared}(c), H_k\ne X_k\},
\]

与冻结 `_latent_history` 的合法/重置规则组合使用。

## 3. 有限性质与边界

### 命题 1（最小移除性）

在本数据的所有冲突字段均为单键写者（|W(r)|=1 对冲突写者）且冲突键彼此分离时，任一选择元组 `c` 的移除关系数为冻结该事件总冲突写者数减 `support(c)`。因此

\[
\min_c \operatorname{removed}(c)
=\sum_{k\in K}\left(\sum_{v\in V_k}n_k(v)-\max_{v\in V_k}n_k(v)\right),
\]

所有在每字段选择最大值组的元组达到最小值；MCL1 因首先最大化 `support(c)`，必然属于每个冲突事件的最小移除解集合，第二、三准则只在并列最小解中选择。证明直接由 `removed(c)=Σ_k(total_k−n_k(c_k))` 及逐项最大化 `n_k(c_k)` 得。

**适用范围**：此证明只对单键、字段间写者不重叠的样本成立；不声称对跨字段关联写者、一般非材料冲突或材料三态表成立。D 审计的 191 个真实事件满足该有限条件（由实现逐一断言），但这不是未来机器结构的普遍常数。

### 命题 2（局部、预注册、无未来预选）

MCL1 的选择只依赖当前固定快照的 `(X,H,O,R,Δ)` 和冻结关系派生；不读取未来 tick、孔位、目标格、后继生产结果或任何外部标注。元组上字典序是全序，故规则确定且可复算；`hist` 只在相同 `support` 的最小移除并列中起作用，不把未来收益作为目标函数。由此，候选不能声称“未来功能更优”；若后续要证明未来必要性，必须另行做固定夹具/授权验证。

### 命题 3（材料表组合继承与 scope）

若 `K=∅` 且无其他非材料冲突，MCL1 与冻结 `_prepare_composition`/`_compose_ub1` 在材料冲突上的分类、表查找、结果和 `material_cost` 完全相同；更一般地，MCL1 不修改材料冲突键的 `pvalues`、`material_conflicts` 或 `material_lookups`，并在实现中断言仲裁前后材料冲突集合一致。候选不把非材料 `P0/R0` 全拒规则推广到材料三态表组合，也不声称合成夹具在自然动力学中可达。

### 命题 4（历史与成本闭合的有限实测）

在 D 认证的 270 个冻结事件（191 冲突、79 非冲突）上，实算验证候选固定夹具原始冻结语义、局部 `H`/清除/保留、控制结果和成本闭合；这是有限实测，不是一般定理。候选在冲突事件上会改变控制输出与部分 `H`（结果 JSON 给出逐项计数和 witness），且同拍子体材料改变为 0；这**不**证明后继功能保持或新组织形成，必须由后续独立夹具/运行授权验证。

## 4. 明确反证条件

若后续独立审计发现下列任一情况，MCL1 需修正或淘汰：候选选择依赖未来信息或外部目标；在合法固定快照上破坏材料表查找/成本；在 `K` 外错误扩大仲裁域；声称 `support` 最大即普遍功能最优；把 `control_cost` 抽象包络当作已证明性能改进；或把同拍子体不变/局部历史改变当作未来生产能力的证据。
