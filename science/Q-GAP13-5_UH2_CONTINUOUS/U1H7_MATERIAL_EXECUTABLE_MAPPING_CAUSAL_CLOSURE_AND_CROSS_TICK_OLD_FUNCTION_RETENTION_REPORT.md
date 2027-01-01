# U1H7 材料可执行映射、生产-消费因果闭包与跨拍旧功能保持：执行报告

- 任务：`U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION`
- 角色：B 形式/结构 + C/Codex 源码与固定输入分析（待 D 独立审计、A 最终裁决）
- 输入基座：`596ed3ecafe9d31c05401da02cb0532ee7daa56d`（A 开启/绑定 U1H7 后 HEAD）
- A 裁决：`decisions/A_U1H6_AUDIT_ADJUDICATION_CORRECTION_AND_U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_RETENTION_TASK.md`
- 执行类型：**零 U1H7 机器转移**的形式/源码/固定已提交证据分析；未调用 `u1r.step`、未创建新世界/tape/历史、未重跑 U1H6、未扩 U1H5/U1H6 样本、未运行自然/合成/旧代数/执行器门禁；因零机器转移不涉及 U1H7 预注册执行矩阵。
- 交付：
  - `artifacts/U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION/analyze_u1h7.py`（SHA256 `e3ffcb664b7b63309097991fa5c0ab943d3f4729b895d4f1dcb3d28654ac29c4`）
  - `.../u1h7_analysis_result.json`（SHA256 `3cdbf89c57caec9ed16e674e8efc19fb58318506a5fab4ff5e6ee1b3773a7288`）
  - `.../test_u1h7.py`（SHA256 `c5518acbfb7ebf31dd245ab703d271d58018e40eb9a27571d4b728898e0a0d00`；7/7 静态测试通过）
  - `mathematics/U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION.md`
- 输入固定与只读：
  - U1H6 ledger `e4425b89bc796d44e944d4ce399b7fe651339bd8a4dd44bb27be42c896c841f8`
  - U1H6 result `c96ff40f05ccb9e2c40cfd1cb75f14adbc82ff1e5276b22b72651490092521e6`
  - U1H6 candidate `8f91f1096c69bfdcd1b92bc3ef94a19864f28e3b4f9c9db344dae226383d9cdf`
  - U1H6 contract `cf3dd6f6107304e85895bea5234503ea414c242e208cbd866205eee40f05db3e`
  - U1H6 runner `7f9dbeb41ac2475fcd6c603845754a0b70c0d8d1af463e25b25188c407b479a0`
  - G1 `4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c`
  - 冻结 U1-R 7 源文件 SHA 与 U1H6 pins 一致（结果 JSON `inputs.frozen_sources`）
- 原始状态：`U1H7_ZERO_TRANSITION_ANALYSIS_STRUCTURAL_GAPS_NO_POSITIVE_CHAIN`；`machine_transitions=0`；`natural_run=false`；`ready_to_run=false`。

## 1. 规则=内容（RC）核验：U1H6 MAV-1 是外部公式+临时视图，不是原生可执行材料映射（FACT）

源码与固定账本独立重建（不导入 U1H6 演化路径，只读 ledger/result + 冻结 `relations.derive` 纯派生）：

- 原生 U1-R 机制：`relations.py` 从 actor 材料窗口读取四格 `word=tuple(cell(j,i) for i in range(k,k+4))`；`SET0` 使用 `addr(j,0,92)`（actor 材料偏移0..4）；`LOAD arg=8` 读 `P0`，否则读材料操作数；`READ/WRITE` 使用 `P0/R0`；`derive` 只读传入快照 `rows`，没有 `rows1` 第二轮。原生“规则=内容”限于这些实际材料字/操作数/地址入口。
- U1H6 MAV-1 实际：候选源码含固定外部公式 `selected = actual_value if mode == "actual" else (actual_value + 1) % 3` 与 `_mapped_view`（同时把 source 字段和 actor P0 置 selected）；derive 后包装层 `reads[src] = view[...]` 把源字段补入 reads。
- 12 条映射关系的独立 `derived` audit：**0/12** 冻结 derive 实际消费源材料字段；样本 actual step0 READ@64 消费字段含目标材料 `[1,11]=0` 但不含源 `[1,27]`；12/12 native 派生 word 与 ledger 声明一致。
- 12/12 最终提交行 actor P0 不等于 selected（两臂 P0=18，selected actual=2/variant=0）；12/12 最终提交源材料 `[1,27]=2`；variant 6/12 条目最终源2≠selected0（actual 6条源值2等于selected2，但 P0 仍不选择）。
- 结论：U1H6 有限增量是**视图注入的固定值映射及后继真实材料差**，不是“机器实际形成并执行的材料映射/规则=内容”；不证明一般不可能，只反驳 MAV-1/其外推。原生 U1-R 若要实现 RC，必须由真实材料字/操作数/既有 SET0/LOAD 或明确最小通用改变承担映射，并记录实际消费者来源。

## 2. 生产-消费因果闭包（CC）：严格定义下已观测15条视图来源违规，且有构造悬空消费者负控（FACT / 构造负控）

定义：最终 accepted 关系每个非前像读取值必须有最终 accepted 写者（或来自合法 X）；仅查写冲突/legal 不足。

- 固定 U1H6 12 事件重建：baseline 全闭合；actual/variant 在 step0/3 共 **4事件15条违规**：actual step0 3、actual step3 3、variant step0 3、variant step3 6。
  - actual step0 READ@64/68/72 读取临时视图 P0 值 `(1,2)=2`（pre_rel=18，无最终 accepted 写者），实际源 `[1,27]=2` 则有首轮写者；目标 `[1,11]=0` 来自 pre_rel。
  - variant step3 映射关系读源 `(1,56)=0`（pre_rel=1，首轮最终写者写2）及临时 P0值0（pre_rel=47），均无最终 accepted 来源。
  - 这说明视图注入不仅把选值留在计算视图，还使 accepted 关系的真实 reads 含有无最终提交生产者的值；与“仅未触发悬空消费者风险”相比，严格 CC 下已有已实现违规。
- 构造负控（明确非真实历史事件，仅用实际 U1H6 step0 合法 X 与固定关系字段 schema）：P 写 `(1,27)=2` 和 `(0,4)=0`；Q 写 `(0,4)=1`；C 读 `(1,27)=2` 写 `(1,4)=0`。当前 U1H6 对称整写者规则在 `(0,4)` 冲突拒绝 P/Q，C 无冲突且 `patch(X,{(1,4):0})` legal，故 C 被接受 `COMMIT`；但 `X_0[1,27]=0` 且无 accepted 写者提供 `(1,27)=2`，形成**悬空消费者**。该负控证明现行对称合成/仲裁规则缺来源闭包检查（未在已提交12事件作为该具体配置触发，但严格视图来源检查已见上15违规）。
- 必要改变：冲突/Q 后对 accepted 做来源闭包检查，并将生产者拒绝传播至消费者（迭代固定点/等价 provenance 拒绝）；禁止仅用 runner 标签/accepted 数量。

## 3. 跨拍旧功能保持（CR）：固定历史真实反例（FACT）

按同 arm baseline 旧功能签名（actor/address/kind/word/writes）逐拍比较固定 U1H6 4拍：

| tick | baseline accepted | actual accepted | 丢失旧功能数 | 具体 |
|---|---:|---:|---:|---|
| 4450 | 3 | 6 | 0 | 旧3条保留 + 新3条映射 READ |
| 4451 | 4 | 4 | 1 | 旧 `LOAD@76`（`actor=1,address=76,word=[2,0,0,1],writes=[1,4]=1`）在 actual 被拒；actual 激活5条 `[1,4]` 写者（READ@64/68/72 写0、LOAD@76 写1、LOAD@84 写0），`conflict` 含 `[1,4]`，对称整写者全拒；baseline 仍接受 LOAD@76 |
| 4452 | 8 | 8 | 1 | 旧 `WRITE@56` baseline 写 `[1,56]=1`，actual 写 `[1,56]=0`（同动作产生不同旧材料后果，非旧生产保持）；LOAD@76在此拍恢复不等于连续保持 |
| 4453 | 4 | 7 | 0 | 旧4条保留但已分歧后的末拍，不证明持续兼容 |

- 冲突引理（有限结构）：若旧功能 O 与新功能 N 对同一字段写不同合法值，在整写者对称冲突下两者连同全部写者被拒；固定旧优先仅 O 存活但属外加优先、不是通用兼容；固定新优先仅 N 存活。二者共同保持不可能靠事后判据实现，只能不重叠字段/版本化多值/明确通用仲裁或最小通用物理改变；若不可行必须报告精确冲突与旧功能损失。
- 直接回应 U1H6：同拍4450旧新共同接受不能替代跨拍4451旧 LOAD 损失；U1H6 的旧新功能持续共同生产未成立。

## 4. 结论、能力边界与交接

- 本轮零机器转移，没有新 U1H7 候选阳性链；输出严格结构缺口/固定证据负结果：RC 对 MAV-1 不成立；CC 在严格定义下 committed 事件15违规且构造悬空负控成立；CR 在固定4451/4452失败（旧 LOAD@76 及旧 WRITE@56 后果）。U1H6/U1H5/U1H4/U1H3/U1H2 资产与反证保持；最小通用改变要求（来源闭包仲裁、原生材料组织映射、跨拍旧功能签名与冲突处理）写入数学说明，供 A 决定下一构造；未将任何构造/脚本冒称已执行阳性。
- 边界：仅固定已提交 U1H6 ledger/result、冻结源码与固定 G1 SHA 的零转移分析；构造负控明确标注非真实历史、不是自然/合成替代；不宣称一般不可能或跨92格/跨主体/自然可达；不授权自然原始开局/自然/云/无界搜索/预算/READY/M9/H2/Stage9/10/D04。未修改冻结 `bases/U1-R/`、旧证据、A 文件；未触碰未跟踪 `uh2_i08_v8_target_fixture_g8zr8pk8/`。
- 测试与复算：`python3 -I .../test_u1h7.py` 7/7 通过（独立从 U1H6 原始 ledger/source 核对输入哈希、12条映射/native consumed/最终状态、15条 closure 违规、构造负控、4451/4452 旧功能丢失、输入与原档哈希）；`analyze_u1h7.py` 可只读重算得到同一 `u1h7_analysis_result.json`。待 D 独立审计与 A 最终裁决。
