# U1R-CLR-1 · U1-R 可消费潜伏材料历史基础组合候选（实际源码构造，零转移）

- 角色：A；基线 HEAD：`cd0507ffce727c81505c574247bc2354badbef2e`。
- 性质：**同一 U1-R 工程谱系内的版本化基础组合规律候选实现**，不是外围数学模型、桥接规范或 RM-1 式预置程序夹具；未替换当前 `u1r.step`，冻结核心源码未改；**零转移执行、零自然运行、零旧回归宣称**。
- 源码：`bases/U1-R/src/u1r/combination_v1.py`（SHA256 由 [candidate_prereg.json](candidate_prereg.json) 绑定）；构造/零步校验脚本：[construct_candidate.py](construct_candidate.py)；预注册：[candidate_prereg.json](candidate_prereg.json)；校验和：[SHA256SUMS](SHA256SUMS)。

## 1. 为什么这是实际基础组合规律的构造

现有 U1-R 的历史基线每拍被直接置为当前物理前像 \(X\)：上一拍构成的变化只在下一拍以 delta 出现一次，之后无论是否被消费者读取都被清除；accepted 关系身份又被 union writes 擦除（F3）。因此现有机器缺少“加工结果作为条件持续存在、直到被真实消费者消费，再生成新条件”的基础组合规律，只靠一次性的历史窗口和预置程序字不能形成持续的复用/重组/递归积累。

候选 **U1R-CLR-1（Consumable Latent Relation history）** 在完全相同状态类型、92 格、3 槽、物理、关系派生、冲突/并集、Q、GRANT 与检查点 schema 上，只版本化改变历史基线的组合/消费律：

1. `prepare(b)` 使用冻结物理、derive、资源与 offered 关系；`X` 为物理准备后、组合前的完整行快照。
2. `delta = {(j,k) : H[j][k] != X[j][k]}`，仍以同样的 `reads ∩ delta` 条件激活有非空写的关系。
3. 关系筛选、冲突拒绝、同值并集写与 Q 合法性沿用冻结 `_compose_derived`。
4. **消费律**：accepted relation 读取的 delta 键及其 actor epoch 键在本拍被消费；被接受关系读到的潜伏差清除，未被消费的稳定槽材料格差保留旧 `H` 值到后续拍。
5. **再生成律**：后继基础行 \(Y\) 包含本拍合法组合写；后继历史 controls 取当前 \(X\)，故被接受关系的材料写相对 \(H'\) 形成下一拍新的 delta，可继续被后续关系消费；这是“加工结果→新条件→再消费”的机器内闭环，不靠外部观察器或专用解释器。
6. **合法性/边界**：free 槽、状态改变槽、epoch 改变槽整行重置到 \(X\)，避免混合出非法历史行；只有 92 材料格保留潜伏材料；控制/时间字段从 \(X\) 取。
7. **成本**：每拍固定计费 `LATENT_RETENTION_COST = C × 92 = 276`（抽象扫描/保留包络，不是 D04 完整成本证明），总成本加在现有 `base_cost + FIXED_HISTORY_COST + compare_cost` 上，超额走 `CREDIT_REJECT`，账本逐拍记录 consumed/retained 键；总资源不超过既有 `GRANT=53248`，不扩容/不延寿。

不新增字段、格、指令、opcode 或宿主语义；`u1r.step` 与冻结核心 7 文件 SHA/两 ROM SHA 不变；底层完整状态行 schema 保持 `U1-R-G1/v1`，候选检查点封装升级为独立的 `U1-R-G1-CLR1/v1`（绑定 `candidate_id=U1-R-CLR-1`，拒绝 legacy/unversioned 检查点，避免与旧律静默互换）。`step_latent` 是候选入口，`advance_latent` 为其无观察路径；二者都不得在独立 D 准入和用户授权前调用。

## 2. 保留 / 修改 / 放弃 / 新增清单

| 类别 | 内容 |
|---|---|
| 保留 | 3 槽×102 字段、92=48内容+44程序三态材料格、冻结 INPUT/AGE/GATE 固定 ROM、`derive` 词窗与守卫、`reads∩delta` 激活、`_compose_derived` 冲突/并集/Q、GRANT/有限资源、完整 HistoryWorld 行语义、只读观察投影 |
| 修改 | 仅 `HistoryWorld.history` 的跨拍更新语义：可消费潜伏材料历史（CLR-1）与固定 276 抽象保留成本 |
| 放弃 | 无（旧入口 `u1r.step` 保持原行为；候选是独立版本入口） |
| 新增 | 无新状态字段/单元/指令；仅新增版本化候选模块、独立 `U1-R-G1-CLR1/v1` 检查点封装与观察事件中的 `latent_consumed/latent_retained/history_after` 记账 |

## 3. 可检验命题与反证（静态定义，尚未执行）

- **P1 保留**：合法槽状态/epoch 稳定的材料差若未被任何 accepted relation 读取，候选后继 \(H'\) 保留旧值，legacy 后继 \(H'=X\) 清除；该差异可继续留在下一拍 delta。反证：实际执行出现未消费 delta 被错误清除或跨槽混合非法。
- **P2 消费**：若 accepted relation 读取 delta 键，该键在候选 \(H'\) 中被清到 \(X\)；反证：已消费键仍保留或同一拍的 accepted 读取未被计入消费集合。
- **P3 再生成**：任何实际改变材料格的组合写，在下一拍因 \(Y\neq X\) 重新进入 delta（且被写键在写关系的 reads 中），可继续激活后续关系；反证：新写未形成下一拍条件或控制字段泄漏为潜伏材料。
- **P4 旧能力**：冻结入口 `u1r.step` 保持不变；候选自身的旧 K/Y/D 保持必须在 D 准入后按固定 Q-GAP13-2a 1040 状态×12 探针域与 legacy 对照，损失/新增分账；本轮未运行，不得宣称旧 F 保持。
- **P5 观察/恢复**：候选 `step_latent` 与 `advance_latent` 成对逐拍比较；保存→恢复→后继必须实际等价；本轮仅静态构造合法种子与 checkpoint roundtrip，不宣称动态恢复验收通过。

## 4. 零步构造与当前边界

`construct_candidate.py` 在任何转移前验证冻结核心/ROM SHA 与候选 SHA 绑定，构造两个合法 `HistoryWorld`：
- `free_seed`（三槽 free(0)，history 相同）；
- `active_latent_seed`（slot1 active E=1,S=2,P0=0,R0=0，92 格全0；history 仅 cell0=1 提供合法潜伏差）。

两者 `legal`、`HistoryWorld` 构造及候选 `checkpoint_clr1/restore_clr1` roundtrip 精确；候选检查点与 legacy `HistoryWorld.checkpoint()` 不同；实际转移调用数为 **0**，自然运行未授权。当前没有预期轨迹执行证据、没有旧 F 保持证据、没有新能力/递归/自然结论；D 可准入审查候选源码/律/状态/成本/旧 F 计划，任何执行前必须另行预注册固定种子与预算并获用户明确授权。

## 5. 停止与下一步

- 停止 RM-1 v3/v4 连续修补（AUD-148—152 记为 RM-1 v2 边界，不自动开启 v3）；停止外围数学模型/桥接作为主线。
- 本候选是实际 U1-R 基础组合构造的第一份版本化源码实现；D 需独立审查其是否为合法同谱系物理候选、CLR-1 律是否满足固定元法则/规则内容/资源/检查点/旧 F 约束，以及是否批准进入有限种子预注册。
- 若 D 否定 CLR-1（例如旧 F 不可接受、成本/合法性不足或未产生实际可区分能力），保留源码作为反证资产并回到候选规律设计，不调阈值/不重跑/不改冻结内核；不新建并行当前机器。
