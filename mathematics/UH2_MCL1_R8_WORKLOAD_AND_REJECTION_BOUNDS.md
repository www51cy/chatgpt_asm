# UH2-MCL1 R8：最小组合律工作量精化、最坏界与冻结预算拒绝语义

- 日期：2026-12-30
- 角色：B（数学定义与有限界；C 实现/夹具见 `science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r8_validation.py` 与结果 JSON）
- 输入提交：`9bc639469bac34e308a091ce75a6115d24304450`
- 适用：MCL1 固定单键非材料 `P0/R0` 冲突值组仲裁（零原生固定夹具与成本/接口分析；不是新自然运行或普遍物理定理）

## 1. 记号

对单事件，令 `K` 为非材料可仲裁冲突字段集，`V_k` 为字段 `k` 的候选值集，`W_k(v)` 为选择值 `v` 的写者集，`n_k(v)=|W_k(v)|`，`C=∏_{k∈K}|V_k|` 为值元组数。令 `B` 为冻结 `_prepare_composition` 的基础参与关系集（不含冲突写者），`R=B∪⋃_{k,v}W_k(v)` 为候选参与扫描域，`eff(r)` 为冻结有效读集，`Δ` 为当前 `Δ(X,H)`。记：

\[
E_B=\sum_{r\in B}|eff(r)|,\qquad E_{k,v}=\sum_{r\in W_k(v)}|eff(r)|,\qquad E_R=E_B+\sum_{k,v}E_{k,v}.
\]

对值元组 `c∈∏V_k`，候选接受集 `A(c)=B∪⋃_kW_k(c_k)`。

## 2. 逐元组参考算法（naive）的精确计数

参考实现对每个 `c` 重新扫描 `B` 与全部选中值组，并对 `eff(r)∩Δ` 求并集。其精确操作数为

\[
\begin{aligned}
\operatorname{RelNaive} &= C\,|B|+\sum_{k\in K}\frac{C}{|V_k|}\sum_{v\in V_k}|W_k(v)|,\\
\operatorname{KeyNaive} &= C\,E_B+\sum_{k\in K}\frac{C}{|V_k|}\sum_{v\in V_k}E_{k,v}.
\end{aligned}
\]

因此对任意事件有上界

\[
\operatorname{RelNaive}\le C\,|R|,\qquad \operatorname{KeyNaive}\le C\,E_R.
\]

在 D 认证的 191 个固定冲突事件上，公式与逐元组穷举一致，合计为 `RelNaive=5,330`、`KeyNaive=55,288`，与 D 审计模型完全一致。观察到的单事件最大值为 `C=9`、`K=2`、`RelNaive=84`、`KeyNaive=887`、`E_R=278`、`|R|=19`。

## 3. 优化位掩码仲裁（MCL1 optimized）与等价性

将 `Δ` 中键排序编号，对每个关系 `r` 定义位掩码 `mask(r)=∨_{key∈eff(r)∩Δ} 2^{idx(key)}`。预计算：

- `base_mask = OR_{r∈B} mask(r)`；
- 对每个 `k,v`，`value_mask[k,v] = OR_{r∈W_k(v)} mask(r)`，`n_k(v)=|W_k(v)|`。

每个元组 `c` 的历史覆盖数由

\[
hist(c)=\bigl|\Delta\cap\bigcup_{r\in A(c)}eff(r)\bigr|
=\operatorname{popcount}\bigl(base\_mask\vee\bigvee_k value\_mask[k,c_k]\bigr)
\]

精确给出；因此按有序三元组 `(support(c), hist(c), -lex(c))` 选择与 MCL1 相同，无需在每个元组重新扫描基础关系或重新分配读集合并集。191/191 事件选择、接受集、行、清除与冻结原候选实现逐项一致。

### 3.1 精确计数与最坏界

优化算法每个事件一次预扫描 `R`，再对 `C` 个元组做 `K` 次位或、1 次 popcount、1 次元组求值和 `K` 次字典序比较：

\[
\begin{aligned}
\operatorname{RelOpt} &= |R|,\qquad
\operatorname{KeyOpt} = E_R,\\
\operatorname{MaskOps} &= C K,\quad
\operatorname{Popcounts}=C,\quad
\operatorname{TupleEvals}=C,\quad
\operatorname{LexCompares}=CK.
\end{aligned}
\]

因为 `C≥1` 且每字段值组恰好覆盖其写者，`RelOpt≤RelNaive`、`KeyOpt≤KeyNaive`；在 191 事件上合计：

| 项目 | naive | optimized |
|---|---:|---:|
| 关系访问 | 5,330 | 2,397 |
| 有效读键访问 | 55,288 | 23,801 |
| 元组位或 / 比较 | — | 822 |
| popcount / 元组求值 | — | 570 |

内存位图规模为每位图 `|Δ|` 位，至多 `|R|` 个关系掩码与各值组掩码；仍按实际实现分配计费，不把 Python 对象分配或真实墙钟时间隐去。此最坏界是给定 `B,K,V_k,W_k(v),E_R` 的确定上界；若只知道 `C,K,|R|,E_R`，则为 `O(|R|+E_R+CK)` 位操作与 `C` 次 popcount/求值。该内容是**工作量模型证据**，不自动完成 GRANT/D04 的单位换算或性能证明；候选抽象 `control_cost` 公式保持不变以维持已审夹具兼容。

## 4. 冻结预算拒绝语义（不是整拍回滚）

对冻结 UH2，令 `raw = base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_RETENTION_COST`，候选组合/仲裁成本 `Ccomp`，总请求 `requested=raw+Ccomp`。

1. 若 `raw>grant`：`status=CREDIT_REJECT`，`requested=raw`，`charged=base_cost+FIXED_HISTORY_COST+LATENT_RETENTION_COST`，`compare_charged=False`，`comp_charged=0`；
2. 否则若 `raw+Ccomp>grant`：`status=CREDIT_REJECT`，`requested=raw+Ccomp`，`charged=base_cost+FIXED_HISTORY_COST+LATENT_RETENTION_COST`，`compare_charged=False`，`comp_charged=0`；
3. 若 `requested≤grant`：正常提交/冲突处理，`charged=requested`，`compare_charged=True`，`comp_charged=Ccomp`；
4. 所有拒绝分支的关系写与清除集为空：`rows_out=X`（保留已执行的 INPUT/AGE/GATE 的 `pre_rel` 变化），`cleared=∅`；历史仍执行冻结 `_latent_history(H,X,Δ,∅)`，因此状态/epoch 变化引起的整行历史重置仍可发生；
5. 下一状态 `tick'=tick+1`、`cursor'=cursor+1`、`tape` 保留、`credit'=grant-charged`。

因此“关系提交原子拒绝”不等于“整拍退回拍前状态”。候选接口必须实现以上分支；若声明不同语义，必须标为新物理候选变化而非继承冻结规则。在固定夹具 step 692→693（`raw=30142`、`Ccomp=33`、`requested=30175`、`charged_basefixedlatent=29912`）上，`grant=30141/30174/30142/30175` 分别落入 raw 拒绝、组合/仲裁拒绝、raw 精确边界拒绝与精确请求提交，状态/成本/历史语义全部按上述公式闭合；step 99 固定快照验证拒绝分支在 `HALT→LIVE` 槽仍执行整行重置。

## 5. 边界

这些公式与界只对单键、字段分离的 `P0/R0` 控制冲突域有效；不声称对一般多键写者、任意非材料冲突或未来自然轨迹成立；不将抽象 `control_cost`、操作计数或固定夹具差异解释为 D04 完整成本验收、自然生产能力或机器内生组织。
