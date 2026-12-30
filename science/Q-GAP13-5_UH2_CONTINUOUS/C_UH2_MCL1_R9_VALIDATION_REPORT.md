# C · UH2-MCL1 R9 零原生接口修复、全路径成本与 6+7 功能因果验证

- 日期：2026-12-30
- 角色：C（执行与证据；数学定义/界见 `mathematics/UH2_MCL1_R9_FULL_PATH_WORK_AND_STATE_BOUNDS.md`）
- 任务：按 A 对 D `e8ed4e94` R8 审计的 R9 裁决，完成严格合法状态接口、预算拒绝测试、完整优化路径工作计数/界，以及 6 个新增子体填实格 + 7 个已填格值偏离的功能因果固定夹具验证。
- 输入提交：`02e35c46d4245a7210f6d4aef7bfa01a0fcffb70`
- 状态：**R9_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**；不是 READY_TO_RUN，不是自然运行授权。
- 未修改冻结 `bases/U1-R`、原始证据、生产原件、CURRENT 或 HANDOFF；所有运行均为固定夹具零原生模型，`native_calls=[]`。

## 1. 交付文件与 SHA256

- 数学：`mathematics/UH2_MCL1_R9_FULL_PATH_WORK_AND_STATE_BOUNDS.md`
  - `42c7a6ea0d6a52b546825ef484a855eea93b84829e2d3b0f3d58135e1151f5f0`
- 严格核心库：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_core.py`
  - `5a3d5124d8aec030f51e4e53f751b0809e22e0b51ee820a51228245073ab9e29`
- 接口/成本程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_interface_cost.py`
  - `1238c4aff35396e965c632398208a3f75e76e46bc8f56d9e737e5af9b98d9ba5`
- 接口/成本结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_interface_cost_result.json`
  - `99e47106f1ec419275ea6ce3965997515abdb5d3ca58ad45917cbbdc00f2b014`
- 功能因果程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_functional_causal.py`
  - `c1de98ff32362b8b9ff3d0b37e1aa84f60505db6d96e1b68538fbd741514754b`
- 功能因果结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_functional_causal_result.json`
  - `189e607a84f3ba487e0f0b59ffaff737d3ca277ab176905ce620aecadb26c553`

复算命令（显式零原生模型）：

```bash
python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_interface_cost.py \
  --out science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_interface_cost_result.json
python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_functional_causal.py \
  --out science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r9_functional_causal_result.json
```

## 2. 接口修复与全部负控（已通过）

`strict_validate_state` 委托冻结 `World` + `HistoryWorld` 构造验证，而不是自定义宽松形状检查；`model_step` 从完整状态内部派生 offered/eligible，不接受调用方传入 eligible，并对输出再构造下一 `World/HistoryWorld`。结果：

- 13/13 负控在接口层拒绝，包含 D R8 审计的全部实证缺陷：
  - `H[0][M]=99` → `ValueError: illegal G1 history domain`
  - 非法历史 epoch → `ValueError: history epoch incompatible with boundary`
  - surrogate token `0xd800`、negative token `-1` → `ValueError: illegal input tape`（在物理调用前拒绝）
  - `grant_override=106496` → `ValueError: grant_override must be 0..frozen GRANT`
  - 未标记 `test_mode` 的 grant 覆盖 → 拒绝
  - `cursor==len(tape)`：合法存储 EOF 状态 `is_legal_state=True`，但不是可执行输入 `is_executable_state=False`，`model_step` 抛 `EOFError`；合法状态与可执行域已区分。
  - 其余 `bad_profile / bad_rows_shape / bad_history_shape / negative_credit / over_grant_credit / nonlegal_rows` 全部接口层拒绝。
- 15 个固定夹具的冻结/候选起点共 30 个完整状态全部通过严格 `World/HistoryWorld` 验证；脚本内 runtime native guard 记录 `native_calls=[]`。
- 预算拒绝 4/4 边界通过（固定夹具 `692→693`，raw=30,142，候选组合/仲裁成本=33，requested=30,175，base+fixed+latent=29,912）：
  - grant=30,141（raw 超预算）、30,174（组合/仲裁超预算）、30,142（raw 精确边界）均为 `CREDIT_REJECT`：`rows_out=X`、`cleared=[]`、`compare_charged=false`、`comp_charged=0`、charged=29,912、credit_out=229/262/230、tick/cursor+1、tape 保留；输出经冻结状态域验证。
  - grant=30,175（精确请求边界）为 `COMMIT`，charged=requested=30,175，credit_out=0，rows/H/cleared 与正常 MCL1 一步一致。
  - step99 固定快照拒绝历史更新仍对 `HALT→LIVE` 槽执行 `_latent_history(H,X,Δ,∅)` 整行重置，确认“关系提交原子拒绝 ≠ 整拍回滚”。
- 夹具选择不再有 catch-all `pass`；固定事件读取/哈希失败直接抛出 fail-closed 错误。核心脚本、接口/成本脚本和功能脚本均为 `native_calls=[]`。

## 3. 全路径工作量精化（修订实现 + 显式计数）

新实现（`compose_optimized_full`）对每个 offered 关系只调用一次 `effective_reads`，同时建立 `Δ` 位掩码；比较成本、eligible 过滤、仲裁评分、清除解码与历史更新复用该结果，不再重复扫描 accepted/recompute 清除。191 个冲突事件上与旧 C 候选及 D choices 191/191 选择、行、清除、组合成本完全一致；naive 精确复算仍为关系访问 5,330 / 有效读键访问 55,288（与 D 一致）。

全路径实测（191 事件合计；完整分类见结果 JSON）：

| 类别 | 实测 |
|---|---:|
| derive window calls / offered relations | 4,393 / 3,013 |
| effective_reads calls（每 offered 一次） | 3,013（旧 R8 实现/ D 插桩为 8,822） |
| 返回有效读基数 / delta key checks | 30,464（旧 D 插桩基数 88,864） |
| mask bit-set ops / eligible relations | 8,770 / 2,397 |
| 单事件最大 `N*D` mask bits | 912 |
| frozen `_prepare_composition` 调用 / 输入关系 / 读条目 / 写条目 | 191 / 2,397 / 20,153 / 2,601 |
| 单遍 conflict group/mask 扫描关系 / 写条目 | 2,397 / 2,601 |
| base mask OR / value mask OR / winner gather | 1,378 / 1,019 / 636 |
| 元组枚举 / support add / mask OR / popcount / 评分比较 | 570 / 822 / 822 / 570 / 379 |
| 接受关系排序 calls / 元素 / 比较上界 | 191 / 2,014 / 7,817 |
| pvalues 关系访问 / 写条目 / set 分配 | 2,014 / 2,218 / 951 |
| frozen `_compose_ub1` 调用 / 输入关系 / pvalue 条目 / 材料查找 | 191 / 2,014 / 951 / 0 |
| 清除解码键次 / cleared cards | 3,601 / 3,601 |
| dict / list / frozenset 显式分配 | 1,435 / 240 / 191 |
| latent history calls / delta keys / cleared / retained | 191 / 7,925 / 3,601 / 1,652 |

已给出覆盖共享 offered 路径 + 仲裁全路径的显式公式与最坏界（见数学文档）：`O(O(AW+O+E_off)+N+R_in+W_in+CK + A_c log A_c + Wp + Mp + Lm + D)`，并给出位图工作存储 `O(N·D)` 位/`O(N·⌈D/w⌉)` 字及组掩码上界；排序比较上界、helper 接口输入条目、显式容器分配与清除解码全部计入。**边界**：这是修订实现的工作量模型与合法上界，不是 Python CPU 指令计数、墙钟时间或 D04 信用单位换算；抽象 `control_cost` 保持原公式/数值以维持已审夹具兼容，D04 完整成本验收仍未通过。

## 4. 6+7 固定目标功能因果验证（固定窗 H=6）

方法：使用严格合法 `mcl1_optimized`（与冻结分支 `frozen`）从 15 个认证配对起点运行固定 6 步（D endpoint step3 目标值逐一核对完全一致；step4–6 仅用于后续读取/干预观察）。对每个目标记录写者/供值实际 GET、每个后续实际 GET 消费者（区分 offered/eligible/accepted、是否重写目标、值来自先前写步），并在首个 F/C 目标值差异后像做单细胞配对干预（合法 `World/HistoryWorld` 验证；比较相对未干预分支的非目标 rows/H、关系 Actor-Address/细节、排除目标格的 production metrics）。

汇总（13 个目标）：

- `execution_or_production_effect_detected_in_fixed_horizon`: **1**
- `relation_detail_read_effect_no_production_change_in_horizon`: **3**
- `consumed_after_prior_write_no_intervention_effect_in_horizon`: **1**
- `no_observed_consumption_of_post_write_value_in_horizon`: **8**
- 目标中有先前写步值后续实际 GET 消费者：冻结分支 3 个，候选分支 2 个。

### 4.1 逐目标结果（endpoint step3 固定值）

| fixture | cell（slot1, raw field） | kind | step3 F→C | 主要证据与分类 |
|---:|---|---|---|---|
| 692 | f36 | new fill | 3→0 | 候选 2 写者、无后续读；干预无影响；无观测后续消费 |
| 5448 | f11 | new fill | 3→1 | 候选 3 写者/1 后续 GET；干预仅改变关系细节 [0,76]（reads/word），无接受/生产变化；detail-reset 类 |
| 5448 | f62 | new fill | 3→2 | 候选 2 写者、无后续读；干预无影响；无观测后续消费 |
| 6392 | f66 | new fill | 3→0 | 候选 1 写者、无后续读；干预无影响；无观测后续消费 |
| 28309 | f41 | new fill | 3→0 | 候选 2 写者、无后续读；干预无影响；无观测后续消费 |
| 36592 | f38 | new fill | 3→0 | 候选 3 写者/2 后续 GET（值1被 step36594 写者读取后覆写0）；干预仅改变关系细节 [0,40],[0,64]，无接受/生产变化；detail-reset 类 |
| 1294 | f9 | replaced | 1→2 | 候选 1 写者、无后续读；干预无影响；无观测后续消费 |
| 5448 | f10 | replaced | 2→0 | 冻结 4 写者/2 后续 GET，候选 0 写者；干预窗内无执行/生产差；已消费但无干预效应 |
| 6599 | f13 | replaced | 0→1 | 冻结/候选各 1 写者，无后续读；干预无影响；无观测后续消费 |
| 24402 | f9 | replaced | 2→1 | 冻结 4 写者/3 后续 GET，候选 3 写者/0 后续 GET；**冻结分支干预 2→1 在 step24404 新增 accepted [0,60],[0,80]，accepted_child_rel +2、材料写对 +2、材料实际 GET +8**（候选分支反向干预无效应）；唯一执行/生产效应检测；无净非目标终点行变化 |
| 24402 | f10 | replaced | 2→1 | 候选 3 写者、无后续读；干预无影响；无观测后续消费 |
| 36592 | f9 | replaced | 2→0 | 冻结 2 写者/1 后续 GET，候选 0 写者；冻结分支干预仅改变关系细节 [0,64]，无接受/生产变化；detail-reset 类 |
| 37016 | f9 | replaced | 0→2 | 冻结/候选各 4 写者、无后续读；干预无影响；无观测后续消费 |

### 4.2 解释与边界

- **无观测后续消费（8/13）**：目标 endpoint 值在固定 6 步窗内未出现后续实际 GET 或细胞干预不改变执行/生产；表明这些新填/偏离至少在该固定窗内是“库存材料态”，不能据填孔/写入计数升级为有效功能或功能积累。
- **实际 GET 仅进入关系细节（3/13）**：5448 f11、36592 f38、36592 f9 的配对干预改变关系 reads/word 细节，说明值确实进入关系派生读取，但未改变 accepted Actor-Address 集合、接受数或排除目标格的 production metrics；不足以声称功能形成或损失，仅证明存在读取参与。
- **已消费但无干预效应（1/13）**：5448 f10 冻结分支存在先前写值的后续实际 GET，但将值在固定窗内改回候选值不改变执行/生产结果。
- **执行/生产敏感性（1/13）**：24402 f9 在冻结分支干预 2→1 增加了两条 accepted 子体关系及材料实际 GET；但该结果仅说明冻结分支对 target 值敏感，不证明候选把值改为1具有功能优势/损失，也不证明长期生产。需要更完整后继/功能目标与独立 D 审计。
- 全部证据为固定配对反事实模型；不是自然历史，不拼接原档案下一拍；无后继自然运行或 READY_TO_RUN。

## 5. 待独立 D 审计

1. 严格合法状态接口委托 `World/HistoryWorld`、13 负控、EOF 合法/可执行区分、输出验证与 grant 上限；是否存在其他未覆盖接口边界；
2. 预算拒绝四分支与 step99 重置语义是否与冻结一致；不将拒绝误写为整拍回滚；
3. 全路径工作计数公式/上界是否覆盖实际优化实现；`effective_reads` 一次/offered、helper 输入条目、分配/排序/清除解码/历史是否准确；仍不宣称 D04；
4. 6+7 固定目标提取、endpoint 对应、写者/供值/实际 GET 消费者、细胞干预合法性及四类功能分类是否公平；不把库存/细节/单分支敏感性误读为功能积累或已证收益；
5. 后续是否需要新的固定夹具或修订候选；任何 READY_TO_RUN/自然运行需另行授权；Stage 9/10 未通过。
