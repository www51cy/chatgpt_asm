# C · UH2-MCL1 最小组合律候选与固定夹具验证

- 日期：2026-12-30
- 角色：C（候选实现、零原生固定夹具实测；数学定义见 `mathematics/UH2_MINIMAL_COMPOSITION_LAW_V1.md`）
- 任务：按 A 最新 R1–R7 与 D 冲突历史/成本/范围纠偏，提交 B/C 零原生候选构造供独立 D 审计与 A 裁决。
- 输入提交：`34cf5e4a70a44e1a9f48d96e0d513c1bf9cddcec`
- 生产原件锚：`430d3dad4ca6251c861843ed886789826e62d8ec`（未修改）
- 状态：**SUBMITTED_FOR_INDEPENDENT_D_AUDIT**，不是 READY_TO_RUN，不是自然运行授权。

## 1. 候选律与文件

- 数学定义：`mathematics/UH2_MINIMAL_COMPOSITION_LAW_V1.md`（SHA256 `d3e2a2e87a53916ce95592fe88738737c4dc1a3b28d7fd4e817067229bceb918`）
- 候选实现：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_minimal_composition_law_v1.py`（SHA256 `6b12e9a6f7717c6fafcd6343051b3cc3dd7e86d47fd2efca60ba4b4a99e0b41a`；实现为冻结 `relations.derive` + 冻结 `_prepare_composition/_compose_ub1/_latent_history` 的零原生候选组合核心）
- 实算结果：`science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_minimal_composition_law_v1_result.json`（SHA256 `8e5249fde4bf0a2c1e4b640a2dcaaeed574ce83e58d60e58ed7cd38574bce5aa`）
- 复算命令（无原生调用；脚本内 grep 禁用 `step/advance/evolve/prepare` 原生入口）：

```bash
python3 -I science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_minimal_composition_law_v1.py \
  --out science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_minimal_composition_law_v1_result.json
```

UH2-MCL1 的候选变化仅为非材料 `P0/R0` 单键冲突的值组仲裁：

1. 最大化支持写者数 `support(c)`（等价于在单键分离冲突上最小移除关系）；
2. 在最小移除并列中最大化当前 `Δ(X,H)` 被接受关系有效读覆盖的不同键数 `hist(c)`；
3. 仍并列时按字段顺序取字典序最小元组。
材料三态表组合完全沿用冻结规则；其他非材料冲突 fallback 冻结整写者拒绝。历史更新沿用冻结 `_latent_history`，但接受集按候选仲裁后的集合计算。候选不读取未来孔、目标格或结果标注。

## 2. 独立可复算的固定夹具结果

实算范围是 D 认证的 270 个固定 `pre_rel/history_before` 事件（`a_uh2_origin200_conflict_recomposition_result.json` 的精确事件列表；191 个冲突事件、79 个非冲突事件），固定归档 `/root/uh2_origin200_run_20261228_03/archive` 的 CLOSE/事件哈希逐事件核验。结果：

- **冻结基准复现**：270/270 事件 offered=3,999、eligible=3,171、accepted=2,152、conflict=191；原始 accepted/rows/H/cleared/retained/compare_cost/composition_cost 均逐项一致；`native_calls=[]`。
- **非冲突事件**：79/79 与冻结结果完全一致（rows/H/accepted/cost/status）。
- **候选 primary（191 冲突事件）**：
  - 191/191 选择命中 D sidecar 的 296 个最小仲裁结果；`choice_matches=191`、`outcome_details_match=191`；83 个事件存在并列最小解（与 D 一致）；每事件仅选一个最小解时总移除关系数 **383**，与 D 一致。
  - 行矩阵相对冻结 reject-all 改变 **163** 个事件；P0 改变 **114**，R0 改变 **79**；同拍子体材料改变 **0/191**。
  - `H` 改变 **18** 个事件；其中行矩阵不变但 `H` 改变 **4** 个（step 906、2195、24404、37435 等）；行/历史均不变 **24** 个；清除集改变 **185** 个，新增清除 **1,133** 键次、丢失清除 **0**；新增 accepted 关系 **636** 个，删除 accepted **0**。
  - 2 个消融对照（不作为 primary）：`support_only_low_value` 有 38 个事件选择与 primary 不同；其 H/clear 计数为 18/179/1043，显示 history 次级准则确实改变了并列选择。`history_first` 有 28 个事件使用非最小移除（总移除 433），虽增加清除 1,203 键次但破坏最小移除性；仅作对照，不推荐为 MCL1。
- **材料组合保持夹具**：以 step 1 固定 `pre_rel` 上合成合法三态材料写者（字段 `(0,9)`，值 `{0,2}`，表词 `[0,2,0,1]`，TABLE_INDEX=1→result 2）验证。冻结与候选均为 `COMMIT`、表查找相同、目标格从 0→2、material_cost=8、control_cost=0、行矩阵逐项相同；这是固定夹具，不声称合成写者在自然轨迹可达。
- **材料+控制组合夹具**：step 1 固定 `pre_rel` 的 eligible 集合叠加上述材料写者，候选同拍完成 1 个材料表查找和 P0 控制仲裁，状态 `COMMIT`，表明两机制在固定夹具中可组合。
- **资源闭合**：270 事件中候选 `primary` 冲突事件控制仲裁成本总和 **3,631**（composition cost 仅此新增），`compare_cost` 仍全额支付（冲突/全部事件累计冻结 compare 44,340）；候选最大 requested cost **30,909** ≤ GRANT 53,248，最小剩余 credit **22,339**；未实现任何 compare 成本节省，也未声称 5,950 为已实现节省。
- **历史/未来边界**：候选只评估了固定单拍 `pre_rel → (rows,H,clear,retain)`；未模拟后继拍、未执行自然运行；同拍子体材料不变不作为未来生产证明；Control 变化/H 变化对未来加工的必要性仍需后续独立授权夹具/运行。

## 3. 当前证据边界

1. 本成果是 B/C 零原生候选构造与固定夹具验证，不是 D 审计或 A 科学验收；不得标 READY_TO_RUN。
2. 未修改冻结 `bases/U1-R` 物理/源码、原始 68,488 步证据、生产原件或 `CURRENT.md`/`HANDOFF.md`；没有新自然运行授权；旧 68,488 预算已耗尽且不重跑；Stage 9/10 仍未通过。
3. 仅在 270 个认证快照上验证单拍组合与 D sidecar 一致性；未来功能必要性、后继生产组织和新整机能力均未证明。
4. 候选 `control_arbitration_cost` 是抽象工作量包络，不是 D04 性能证明；5,950 假设差值未实现。

## 4. 待独立 D 审计项

- 对候选定义、191/270 选择规则、83 并列、383 移除、D sidecar 对应和历史/清除/保留复算进行独立检查；
- 复核材料夹具与材料+控制组合夹具的合法性和范围；
- 复核成本闭合与“compare 先行、无 5,950 节省”口径；
- 检查候选是否满足 R1–R7 的零原生与固定夹具边界，并决定是否需要进一步的固定夹具后继验证；任何新自然运行需另行 A/D/委方授权。
