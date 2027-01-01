# U1H7 材料可执行映射、生产-消费因果闭包与跨拍旧功能保持：零机器转移形式与固定证据分析

- 任务：`U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION`
- 角色：B 形式/结构 + C/Codex 静态源码与固定证据分析（零 U1H7 机器转移；待 D 独立审计、A 裁决）
- 输入基座：`596ed3ecafe9d31c05401da02cb0532ee7daa56d`
- 分析结果：`artifacts/U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION/u1h7_analysis_result.json`（SHA256 `3cdbf89c57caec9ed16e674e8efc19fb58318506a5fab4ff5e6ee1b3773a7288`）
- 分析脚本：`.../analyze_u1h7.py`（SHA256 `e3ffcb664b7b63309097991fa5c0ab943d3f4729b895d4f1dcb3d28654ac29c4`）
- 静态测试：`.../test_u1h7.py`（SHA256 `c5518acbfb7ebf31dd245ab703d271d58018e40eb9a27571d4b728898e0a0d00`；7 项通过）
- 固定输入：U1H6 已提交 ledger/result/contract/candidate/runner（SHA256 见结果 `inputs`）、冻结 U1-R 7 个源文件、固定 G1 原档；均只读，不执行 `u1r.step`、不生成新世界/tape/历史。

## 1. 三性质的形式定义

设固定合法前像 `X_t`、第一轮冻结关系集合 `A_1`、最终接受集合 `A`，关系 `r` 的读取集合 `reads(r)`（字段 `f=(j,k)` 与值 `v`）、写入集合 `writes(r)`；最终后态行 `R` 由合法提交得到。定义：

**RC（Rule=Content 可执行材料映射）**：一个加工映射/目标/可执行词的选择必须由机器实际可读材料组织的原生内容（关系窗口材料字 `cell(j,k..k+3)`、`SET0` 的 `addr(j,0,92)`、`LOAD/READ/WRITE` 的操作数/`P0/R0`，或明确声明的最小通用物理扩展）被真实 `derive` 读者消费并决定；若映射值 `s` 仅由候选外部公式设置到临时 `P0`/源字段视图并在 `rel.derive` 后把源字段补入 `reads`，而冻结 derive 的 `audit.consumed` 不含源字段、最终提交状态也不保留选值/地址选择，则不满足 RC（视图干预不是已提交机器材料组织）。

**CC（生产-消费因果闭包）**：对最终 accepted 的每条关系 `r∈A` 的每个读取 `(f,v)∈reads(r)`，必须满足 `v = X_t[f]`（合法既有前像）或存在 `p∈A` 使 `(f,v)∈writes(p)`（同一原子提交的最终已接受生产者）。任何非既有读取值若其生产者被冲突/Q/资格剔除，则依赖消费者不得保留在 `A`。仅检查写冲突与 `legal(R)` 不蕴含 CC。

**CR（跨拍旧功能保持）**：对固定窗口内基线旧功能签名集合 `F_t^old`（由关系动作/actor/address/kind/word 与实际写入后果定义），候选实际历史在声明窗口各后继拍必须保留这些旧有效生产后果；`accepted` 名单或材料值保留但消费者功能消失不满足；新功能也不得以杀死旧功能冒充联合生产。严格保留失败时须给出精确冲突字段/竞争集。

## 2. 冻结 U1-R 的原生边界（FACT，源码）

- `word=tuple(cell(j,i) for i in range(k,k+4))`：关系词本来就是 actor 材料窗口的 4 个三值材料格；`op/arg` 由材料解码。
- `SET0`（op3 arg%3=2）使用 `addr(j,0,92)`，由 actor 材料偏移 `0..4` 计算 `P0`；`LOAD` arg=8 使用 `P0`，否则用材料操作数；`READ/WRITE` 使用 `p=get(j,P0)` 与 `reg=R0`。
- `derive` 只对传入的 `rows` 快照读取（`v=rows[a][b]`），原生 `U1-R` 没有 `rows1` 第二轮，也没有把任意源产物材料值直接解释为 `P0` 的原生映射；原生 RC 只能通过实际材料词/操作数/`SET0` 偏移 `0..4` 等既有表达，若需要同拍产物驱动的映射必须明确设计最小通用变化，不能把视图注入冒充原生。

## 3. U1H6 MAV-1 的 RC/CC/CR 检查（FACT/固定证据）

零 U1H7 转移；直接读取已提交 U1H6 ledger/result，并纯静态重建 12 条映射关系（`rel.derive` 纯派生带 audit，不调用 transition/runner/candidate 演化）：

1. **RC 不成立（对 MAV-1）**：12/12 映射关系冻结 `rel.derive` 的 `audit.consumed` 均不含源材料字段（`source_in_native_consumed=false`）；样本 actual step0 READ@64 的原生消费字段含 `[1,11]=0`（目标材料）但不含源 `[1,27]`；源由包装层从 `rows1` 读取并用外部公式 `selected = actual_value if actual else (actual_value+1)%3` 设定临时视图 `source/P0`，derive 后由包装层 `reads[src]=view[...]` 补入。12/12 最终提交行的 actor `P0` 不等于选值（两臂 `P0=18` vs 选值2/0）；12/12 最终源材料 `[1,27]=2`；variant 的 6/12 条目最终源2≠选值0。`native_derived_equals_ledger_word=true` 12/12。故 MAV-1 是固定视图值映射，不是机器自身材料组织的可执行映射；不证明一般不可能，只反驳此候选/宣称。
2. **CC 在严格定义下已有已提交事件违反，且构造负控显示仲裁规则缺口**：
   - 严格检查固定 U1H6 全部12事件 accepted reads：baseline 全闭合；actual step0/step3 各3条、variant step0 3条、variant step3 6条，共 **15** 条非既有读取值无最终 accepted 生产者。例：actual step0 映射 READ@64 读 `(1,2)=2`（`P0` 视图选值；pre_rel=18，无最终 accepted 写者）；variant step3 读 `(1,56)=0`（pre_rel=1，最终首轮 accepted 写者写2）。这是临时视图注入值导致的已实现来源闭包缺口（不是拒绝生产者悬空；该专门情形见下）。
   - 构造负控（明确非真实历史）：取实际 U1H6 step0 合法前像 `X_0`，令 P 写 `(1,27)=2` 与 `(0,4)=0`，Q 写 `(0,4)=1`，C 读 `(1,27)=2` 写 `(1,4)=0`。U1H6 对称整写者冲突规则因 `(0,4)` 冲突拒绝 P、Q；C 无写冲突且 `patch(X,{(1,4):0})` 合法，故 C 被接受为 `COMMIT`；但 C 读值 `(1,27)=2` 在 `X_0` 为0且无最终 accepted 生产者——CC 违反。该负控证明当前只查写冲突/legal 的规则不保证 CC；未在12事件中作为具体 P/Q/C 配置触发，但严格来源检查已发现15个实际视图来源违规。
3. **CR 在固定 U1H6 历史失败**：固定 ledger 基线 vs actual 跨4拍旧功能签名（actor/address/kind/word/writes）丢失数为 `[0,1,1,0]`：
   - tick4450（step0）丢失0（基线3旧全部保留，actual 另加3映射 READ）。
   - tick4451（step1）丢失1：旧 `LOAD@76`（`actor=1,address=76,word=[2,0,0,1],writes [[1,4]=1]`）baseline 接受；actual `LOAD@76` 未接受。actual 激活的 `[1,4]` 写入者为 READ@64/68/72 写0、LOAD@76 写1、LOAD@84 写0；`conflict` 含 `[1,4]`，对称整写者冲突拒绝全部五条。旧 LOAD 功能真实丧失（同拍 accepted 保留不能替代跨拍保持）。
   - tick4452（step2）丢失1：baseline `WRITE@56` 写 `[1,56]=1`，actual 同 actor/address/kind/word 写 `[1,56]=0`；旧材料生产后果不同，非旧功能保持。
   - tick4453（step3）丢失0（旧4条保留，新增3 mapping READ；末步不能代表持续保持）。
4. **冲突引理**：在整写者对称冲突规则下，若旧功能 O 与新功能 N 对同一字段 f 分别提议不同合法值 `v_O≠v_N`，则该拍全部写者（至少 O、N）被拒绝；若改为固定旧优先则仅 O 存活（外加优先规则、非通用兼容），固定新优先则仅 N 存活。故跨拍/O与新同时保持不可能通过事后判据或隐藏优先实现，只能通过不重叠字段写入、明确版本化/多值材料语义、或显式通用仲裁/改变组合物理解决；若只保留一个必须报告精确冲突与功能损失。

## 4. 最小通用改变要求（设计约束，非已实现阳性）

- RC：任何同拍材料→映射依赖必须由原生材料组织/字/操作数或明确声明的最小通用操作实现，并把实际消费源字段记入真实关系 reads/来源；不得把外部公式/临时视图或包装层补读作为内生规则。
- CC：在冲突/Q 过滤后对 accepted 集合做来源闭包检查，并将生产者拒绝传播到消费者（迭代固定点或等价 provenance 拒绝）；必须提供“生产者被拒而消费者本应被拒”的负控。
- CR：固定窗口逐拍基线旧功能签名保持检查（消费者/生产后果，不只是 accepted 数量）；若同一字段不同值冲突，报告精确竞争集合并使用不重叠字段/版本化或通用仲裁的显式改变，禁止固定旧优先/事后改判据。

## 5. 结论与边界

- 固定证据结论：U1H6 MAV-1 不满足 RC；严格 CC 在 committed 12事件有15来源违规且构造悬空消费者负控成立；固定历史 CR 在4451/4452失败（4451旧 LOAD@76 丧失）。本任务零 U1H7 机器转移，未构造新的同历史阳性；输出为**结构缺口/负证据分析**，不是一般不可能定理。
- 保留 native U1-R 材料字/SET0/LOAD 规则=内容机制、U1H6 固定视图值映射/后继材料差及旧功能损失反证、U1H5/U1H4/U1H3/U1H2 资产。无自然原始开局/自然/云/无界搜索/预算/READY/M9/H2/Stage9/10/D04；不改冻结基座、旧证据或 A 文件；待 D 独立审计与 A 裁决。
