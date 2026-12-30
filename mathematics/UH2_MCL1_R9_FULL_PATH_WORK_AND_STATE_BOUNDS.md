# UH2-MCL1 R9：严格状态域、全路径工作量界与功能反证判据

- 日期：2026-12-30
- 角色：B（数学定义、工作量界与判据；C 实现/结果见 `science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_*.py/json`）
- 输入提交：`02e35c46d4245a7210f6d4aef7bfa01a0fcffb70`（A 对 D `e8ed4e94` R8 审计的 R9 裁决）
- 性质：零原生固定夹具验证，不是新物理、自然运行或 D04 信用证明

## 1. 严格合法状态与可执行域

对固定状态 `s=(profile,rows,history,tick,tape,cursor,credit)`，R9 接口不自行放宽冻结状态谓词，而是直接构造并委托：

\[
W=\mathrm{World}(profile, rows, tick, tape, cursor, credit),\qquad
HW=\mathrm{HistoryWorld}(W, history).
\]

因此合法输入必须同时满足：

1. `profile ∈ {compat, unified}`，`World` 对 `rows` 调用冻结 `legal(rows,tick)`（包括槽状态、epoch、控制值域、材料值域、引用和 HOLE 规则）；
2. `tape` 为 tuple，且每个元素通过冻结 `valid_token`（Unicode scalar 或 `ABSENT`，拒绝 surrogate 与负数）；
3. `0 ≤ cursor ≤ len(tape)`，`0 ≤ credit ≤ GRANT=53248`；
4. `HistoryWorld` 对 `history` 调用冻结 `legal(history,tick)` 并检查每槽 epoch 差 `rows[E]-history[E] ∈ {0,1}`。

**合法存储状态**允许 `cursor==len(tape)`（冻结 World 可保存的 EOF 边界）；**可执行状态**额外要求 `cursor<len(tape)`。`model_step` 对所有输出再构造下一 `World` 与 `HistoryWorld`，从而强制 `rows_out` 合法、`tick+1`、`cursor+1`、`tape` 保留、`credit_out≤GRANT`、`H_out` 合法且 epoch 兼容。任何调用方不得覆盖生产 GRANT；`grant_override` 仅可在 `test_mode=True` 且 `0≤override≤GRANT` 的隔离预算测试中传入。`grant=106496`、非法 `H`、非法 token 等在接口入口即被拒绝，而不是留到后续物理或输出阶段。

## 2. 修订后的全路径工作量模型

令每个固定事件：

- `O` 为 offered 关系数，`E_off=Σ_{r∈O}|eff(r)|` 为 offered 有效读集合基数总和，`A` 为活动槽数，窗口数 `W=23`；
- `N` 为 eligible 关系数，`D=|Δ(X,H)|`，`K` 为可仲裁非材料冲突字段数，`C=∏_{k∈K}|V_k|`；
- `A_c` 为候选接受关系数，`Wp` 为这些关系的写条目总数，`Mp` 为 `pvalues` 键数，`Lm` 为材料表查找数。

### 2.1 共享 offered 路径

修订实现每个 offered 关系只调用一次 `effective_reads`，同时建立其 `Δ` 位掩码；之后比较成本、eligible 判定、位掩码仲裁、清除解码和历史更新均复用该缓存，不重复调用有效读：

\[
\begin{aligned}
\text{derive calls} &= A W,\\
\text{effective\_reads calls} &= O,\\
\text{returned key cardinality / delta key checks} &= E_{off},\\
\text{mask bit-set ops} &\le E_{off},\\
\text{stored eligible mask bits} &\le N D,\\
\text{latent history calls} &= 1.
\end{aligned}
\]

在 191 个固定冲突事件上实测共享 offered 路径合计：derive window calls=4,393，offered=3,013，effective_reads calls=3,013，返回基数及 delta key checks=30,464，mask bit-set ops=8,770，eligible 合计=2,397，single-event max `N*D` mask bits=912，latent_history calls=191。旧 R8 实现因重复扫描产生 8,822 次 `eff` 调用/88,864 返回基数；新实现的 3,013 次调用是每 offered 关系一次，且不再在组合评分、清除重建、统计中重调 `eff`。

### 2.2 候选仲裁路径

`compose_optimized_full` 的单事件步骤：

1. 冻结 `_prepare_composition` 调用一次：输入 `N` 关系、读条目 `R_in`、写条目 `W_in`；输出冲突/材料分类；
2. 对 eligible 单遍扫描建立冲突值组与单键写者校验：`N` 关系、`W_in` 写条目；
3. 对 `base_part` 及每个值组建立位掩码：`base` OR 次数 `|base_part|`，值组 OR 次数为总冲突写者数；字典/列表分配按组计；
4. 枚举 `C` 个值组元组（按排序值序列的字典序）：每元组 `K` 次 support 加法、`K` 次位 OR、1 次 popcount、1 次评分比较；因为按字典序遍历且只在严格更优时替换，并列时自然保留字典序最小元组，无需再作元组字典比较；
5. 收集 `A_c` 个接受关系并排序；建立 `pvalues`（`A_c` 关系、`Wp` 写条目、`Mp` 键集合）；冻结 `_compose_ub1` 调用一次（输入 `A_c` 关系、`Mp` pvalue 条目、`Wp` 写条目、`Lm` 材料查找）；
6. 清除掩码逐位解码至多 `D` 次（实际为清除键数），构造 `frozenset`；`latent_history` 调用一次并输出 retained。

在 191 事件实测合计（`interface_cost_result.json`）：冻结 prepare 调用 191、输入关系 2,397/读条目 20,153/写条目 2,601；扫描关系 2,397；值组 OR 1,019；base OR 1,378；元组 570、support 加法 822、mask OR 822、popcount 570、评分比较 379；winner gather 636；接受排序 191 次/2,014 元素（比较上界 7,817）；pvalues 访问 2,014 关系/2,218 写条目/951 集合；冻结 compose 调用 191、输入关系 2,014/pvalue 条目 951/写条目 2,218；清除解码 3,601 键次；dict/list/frozenset 分配 1,435/240/191。全部 helper 输入规模都进入计数，不存在“只计核心预扫描”遗漏。

### 2.3 最坏界与存储

对任意单事件，在上述变量定义下总工作量为

\[
\begin{aligned}
T_{\text{work}} &= O(AW + O + E_{off}) \quad\text{(shared offered path)}\\
&\quad + O(N + R_{in} + W_{in} + C K + A_c \log A_c + Wp + Mp + L_m + D)\quad\text{(arbitration)}\\
&\quad + O(\text{clusters/groups allocations})\quad\text{(explicitly counted, not hidden)},
\end{aligned}
\]

其中冻结 helper 内部不重新调用 `eff`，其接口输入条目已计入；排序比较采用 `A_c⌈log₂A_c⌉` 上界而非声称 CPU 指令数；位图工作存储界为 `O(N · bits(D))` 位（每事件峰值），若按字长 `w` 以 bitset 实现则为 `O(N·⌈D/w⌉)` 字，另加每组值掩码的 `O((Σ|V_k|)·⌈D/w⌉)` 字。单事件观测最大值 `D=55, N=19, C=9, A_c≤17`，`N·D` mask bits 峰值 912。上述是抽象工作模型和上界，不是 Python 解释器 CPU 指令计数、墙钟时间或 D04 信用单位换算；D04 验收仍未完成。

## 3. 冻结预算拒绝语义（精确公式）

令 `raw=base+fixed_history+compare+latent_retention`，`Ccomp=material_cost+control_cost`。模型：

- 若 `raw>grant`：`CREDIT_REJECT`，charged=`base+fixed+latent`，`compare_charged=false`，`comp_charged=0`，`rows_out=X`，`cleared=∅`；
- 否则若 `raw+Ccomp>grant`：同上但 `requested=raw+Ccomp`；
- 否则正常提交/拒绝组合；提交时 `charged=requested=raw+Ccomp`，`compare_charged=true`，`comp_charged=Ccomp`；
- 所有拒绝分支仍执行 `H_new=_latent_history(H,X,Δ,∅)`（状态/epoch 重置仍生效），tape 保留，tick/cursor +1，credit=`grant-charged`；
- 输出自动经下一 `World/HistoryWorld` 合法性检查。

固定夹具 692→693（raw=30,142，Ccomp=33，requested=30,175，charged_basefixedlatent=29,912）上，grant=30,141/30,174/30,142 三个分支与 30,175 提交边界全部按上式验证；step99 固定快照验证拒绝分支仍对 `HALT→LIVE` 槽行重置。

## 4. 固定夹具功能反证判据

15 个配对固定夹具从 certified events 构建，后继固定观察窗 `H=6`（D 的 6 个新增填实格和 7 个已填值偏离集合固定取自 D endpoint t+3；step4–6 仅作后续读取/干预观察，不改变目标定义）。对每个目标 cell `(slot=1,field)`：

1. **写者与供值版本**：记录每个 accepted 写者关系 ID/kind/written value/pre value/realized、声明的读与实际 consumed GET，以及实际 GET 中值等于写入值的供值来源；
2. **真实消费者**：记录每一步所有 offered 关系实际 consumed GET 含目标键者，区分 accepted/eligible/offered、是否同时重写目标，以及读到的值来自先前写步（`origin_step>0`）；
3. **配对细胞干预**：在第一个状态差异拍 `s`（F/C 后像目标值不同），分别把 C 分支目标值改回 F 值、F 分支目标值改为 C 值，严格 `World/HistoryWorld` 验证合法性，继续以同规则运行至 `H=6`；比较相对未干预分支的逐拍非目标行/历史差异、offered/accepted 关系 Actor-Address 集合及关系细节（reads/writes/word）差异、排除目标格的 production metrics、eligible/cleared 差异；
4. **分类（固定判据）**：
   - `execution_or_production_effect_detected_in_fixed_horizon`：干预引起非目标行/历史、production metrics（排除目标）、offered/accepted 计数或 Actor-Address 集合改变；
   - `relation_detail_read_effect_no_production_change_in_horizon`：仅关系细节（如读取值改变导致关系 word/reads 变化）改变，未改变接受集合/生产指标；
   - `consumed_after_prior_write_no_intervention_effect_in_horizon`：存在后续实际 GET 消费者，但细胞干预在窗内未改变执行/生产；
   - `no_observed_consumption_of_post_write_value_in_horizon`：窗内没有观测到对写入值的后续消费或干预效果。

这些类别是 **固定合法夹具内的观察/反证边界**，不把“未观测到消费”外推为所有未来的功能不存在；也不把任何写值变化自动归为功能形成、保持或损失。若候选破坏已有功能或无法形成有效后继加工，应按反证修正/淘汰。
