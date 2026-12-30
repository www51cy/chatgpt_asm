# C · UH2-MCL1 R8 零原生配对后继、成本精化与接口验证

- 日期：2026-12-30
- 角色：C（执行验证与接口实现；数学工作量证明见 `mathematics/UH2_MCL1_R8_WORKLOAD_AND_REJECTION_BOUNDS.md`）
- 任务：按 R8 零原生任务授权，提交配对冻结/候选后继固定夹具、全成本/工作量精化或算法修订、认证前像来源校验、冻结预算拒绝分支及完整状态接口测试；等待独立 D 审计与 A 裁决。
- 输入提交：`9bc639469bac34e308a091ce75a6115d24304450`（继承 D `a923865b` R8 入口审计；未修改冻结物理、原始证据、生产原件、CURRENT 或 HANDOFF）
- 状态：**R8_ZERO_NATIVE_VALIDATION_SUBMITTED_FOR_INDEPENDENT_D_AUDIT**，不是 READY_TO_RUN，不是自然运行授权。

## 1. 交付文件

- 数学工作量/拒绝语义：`mathematics/UH2_MCL1_R8_WORKLOAD_AND_REJECTION_BOUNDS.md`
  - SHA256 `8f7825db5c21c2ed86b58e95a9669efdad8100b3a4c8b27012cb0b970a51936e`
- C 候选验证/接口程序：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r8_validation.py`
  - SHA256 `a65e24b7aa1f172947aa402a5d19159d630d0fe4751f51f2d0e88ed10cff3e62`
- 实算结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r8_validation_result.json`
  - SHA256 `ef3a12a678d9cf7d363d6c8be0f854a635e3f3797dd304adc9cf92cf55e391d6`
- 输入绑定：固定归档事件逐事件核验 CLOSE/CLOSE hash；C 候选脚本 SHA 固定为已审 `6b12e9a6…`；D MCL sidecar/ R8 result SHA 固定校验；`native_calls=[]`。

复算入口（零原生；不调用 native step/advance/evolve/prepare）：

```bash
python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r8_validation.py \
  --out science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_mcl1_r8_validation_result.json
```

## 2. 配对冻结/候选后继固定夹具

### 2.1 固定夹具集合（不使用候选结果选择）

从已认证的 270 个固定事件中，选取**所有**满足以下固定条件的冲突事件：`event t` 是 191 个冲突事件之一，且冻结归档 `event t+1` 的 accepted 数大于 0。该条件只依赖冻结归档，不依赖候选输出；得到 15 个固定夹具：

`692, 905, 1089, 1294, 2548, 5448, 6392, 6599, 11499, 15225, 24402, 28309, 36089, 36592, 37016`

最早时间见证为 `t=692`。每个夹具固定运行 3 个后继步（共 45 步），使用零原生纯闭包模型：冻结 `physics.input_one/age_one/gate_one`、冻结 `relations.derive`（带真实 GET audit）、冻结 `_prepare_composition/_compose_ub1/_latent_history` 与完整成本/信用规则，不调用 `transition.prepare`、`step_uh2` 或任何原生入口。

- 起点：冻结分支 = 归档 `event t` 的真实 post-state；候选分支 = 同一 `event t` 的冻结 `pre_rel/history_before` 经 MCL1 组合后的 post-state（同 `tick/tape/cursor`，候选 credit 按新增仲裁成本重算）。
- 冻结分支 45/45 后续状态与归档 `event t+1..t+3` 的 rows/history/credit/tick/cursor 逐项一致，验证模型对冻结后继语义忠实。
- 所有 45 步 frozen 与 MCL1 分支均为 `COMMIT`，无负信用/预算超限，`native_calls=[]`。
- 这是**固定配对反事实夹具**：不把候选写回拼接到原档案下一拍前像，不宣称连续自然历史或未来自然可达性。

### 2.2 后继加工/生产指标汇总

固定指标定义：accepted 关系数、写入子体材料的关系数、accepted 材料写字段对、材料格改变数、子体材料格改变数、`HOLE=3→{0,1,2}` 填充格数、真实 GET 不同键/材料键数、总改变字段数。

| 指标（15 fixtures × 3 successor steps 合计） | 冻结分支 | MCL1 分支 | MCL1−冻结 |
|---|---:|---:|---:|
| accepted relations | 101 | 190 | +89 |
| accepted child-material relations | 25 | 29 | +4 |
| accepted material write pairs | 49 | 63 | +14 |
| material cells changed | 12 | 27 | +15 |
| child material cells changed | 4 | 14 | +10 |
| filled cells (`HOLE 3→ternary`) | 1 | 7 | +6 |
| actual GET distinct keys | 580 | 960 | +380 |
| actual GET material keys | 438 | 809 | +371 |
| total changed fields | 37 | 74 | +37 |
| accepted control write pairs（信息项，不计入生产损失判据） | 28 | 101 | +73 |

逐夹具检查：在预设的**生产指标**（`accepted`、`accepted_child_rel`、`accepted_material_write_pairs`、`material_cells_changed`、`child_material_cells_changed`、`filled_cells`、`actual_get_distinct_keys`、`actual_get_material_keys`、`total_changed_fields`）上，15/15 夹具的候选减冻结差均非负；总生产指标均严格增加。唯一负向差为夹具 `36592` 的 `accepted_control_write_pairs` 差 −1（信息项：控制写数量，不是材料/子体生产指标；该夹具的 accepted、材料改变、子体改变、填充与真实 GET 均非负/增加）。

**结论范围**：在该固定配对夹具中，MCL1 未损失冻结后继生产指标，并增加实际 accepted 关系、真实材料 GET 与子体材料改变/填充格。该结果是有限固定夹具的后继功能对应证据，不是自然生产或普遍功能最优证明；候选规则仍为研究者预注册元法则，不因此变成机器内生组织。

## 3. 来源校验、完整状态接口与冻结预算拒绝分支

### 3.1 完整状态接口

`model_step(state, rule, grant)` 只接受完整合法状态 `(rows, history, tick, tape, cursor, credit, profile)`，内部完成：状态形状/合法性/类型校验、冻结物理辅助阶段、内部重派生 offered 与 eligible（**不接受调用方传入 eligible**）、实际 GET audit、冻结/MCL1/optimized 组合、冻结成本/信用、冻结 `_latent_history` 与完整 successor state 输出。

- 7 个负控全部拒绝：非法 profile、错误 rows 形状、错误 history 形状、cursor 越界、负 credit、credit 超 GRANT、非合法 rows。
- 31 个固定夹具候选/冻结状态全部通过合法状态检查；冻结模型 45/45 步与归档一致。
- 该接口是零原生固定夹具模型，不注册为生产入口，不修改冻结 `bases/U1-R`；`native_calls=[]`。

### 3.2 预算拒绝实测（对冻结规则，不宣称整拍回滚）

固定夹具 `event 692 → 693` 的 MCL1 正常成本：`raw=30,142`、`composition/arbitration cost=33`、`requested=30,175`、`base+fixed+latent=29,912`、GRANT=53,248。以自定义固定 grant 测试冻结边界：

| 分支 | grant | 实测结果 |
|---|---:|---|
| raw 超预算 | 30,141 | `CREDIT_REJECT`，charged=29,912，compare_charged=false，comp=0，rows_out=X，cleared=[]，credit_out=229，cursor/tick+1，tape 保留 |
| 组合/仲裁超预算 | 30,174 | 同上；credit_out=262，`raw≤grant<requested` |
| raw 精确边界 | 30,142 | `CREDIT_REJECT`（requested=30,175>grant），charged=29,912，credit_out=230 |
| 精确请求边界 | 30,175 | `COMMIT`，charged=requested=30,175，credit_out=0，rows/H/cleared 与正常 MCL1 一步一致 |

另以归档固定快照 step 99（`H[S]=3, X[S]=2` 的 `HALT→LIVE` 槽）验证拒绝分支的直接历史更新：`H_new=_latent_history(H,X,Δ,∅)` 对状态变化槽仍执行整行重置为 X，`reset_row_equals_X=true`。这确认了：**关系提交原子拒绝 ≠ 整拍回滚**；INPUT/AGE/GATE 后的 `pre_rel` 变化保留，生命周期重置仍可发生；若未来候选修改此语义，必须标为新物理候选变化。

## 4. 全成本/工作量精化与算法修订

- 对 191 个冲突事件独立重算 naive 逐元组参考模型，精确匹配 D 模型：关系访问合计 **5,330**，有效读键访问 **55,288**；逐事件精确公式 `C*|B| + Σ_k (C/|V_k|)Σ_v|W_k(v)|` 与 `C*E_B + Σ_k(C/|V_k|)Σ_v E_{k,v}` 均与穷举一致。
- 提交优化位掩码仲裁算法：将 `Δ` 键映射成位图，预计算基础掩码与每个值组掩码，元组评分用 `popcount(base_mask ∨ ∨_k value_mask[k,c_k])` 替代每元组重新扫描接受关系并求集合；191/191 与 naive/原 C 候选选择、行、清除与成本一致。
- 优化后实测合计：关系访问 **2,397**、有效读键访问 **23,801**、元组位或 **822**、popcount **570**、元组求值 **570**、字典序比较 **822**；观察最大值 `C=9, K=2, |eligible|=19, E_R=278`，最坏界为 `O(|eligible|+E_R+C*K)` 位操作与 `C` 次 popcount/比较（详见数学文档）。
- 候选抽象 `control_cost` 公式/值保持不变以保持已审固定夹具兼容；工作量计数是实际算法工作量精化证据，不是 D04 GRANT 单位换算或墙钟性能证明，不能据此声称完整资源成本已通过 D04。

## 5. 明确边界与待独立 D 审计

1. 本成果是 B/C 零原生 R8 任务提交，不是独立 D 审计或 A 最终验收，不签发 `READY_TO_RUN`。
2. 后继验证仅限 15 个固定配对夹具 × 3 步的反事实模型；不是连续自然历史、不是自然运行、不证明全 60 格长期生产保持或新整机自然演化能力；候选规则不是机器内生组织。Stage 9/10 未通过，旧 68,488 预算不重用。
3. 材料组合的低层合成夹具边界仍保留；本脚本未把合成材料写者用于后继自然可达性证明。
4. 待独立 D 审计：模型是否忠实冻结后继语义（45/45 归档对照）、固定夹具选择规则是否无候选偏置、生产指标/逐夹具差值、预算拒绝四分支与 step99 重置语义、位掩码等价与工作量公式/最坏界、全状态接口与负控；若 D 发现错误或不足，修正/淘汰候选，任何新自然运行需另行授权。
