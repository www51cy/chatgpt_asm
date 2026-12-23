# A · Q-GAP13-5 从 RM-1 转向 U1R-CLR-1 实际基础组合候选与审计处置

- 角色：A（科研经理）；基线 HEAD：`cd0507ffce727c81505c574247bc2354badbef2e`。
- 输入：最新外部独立审计（AUD-147—153，RM-1 v2 限定接受/静态 66 项核验、完整原则复审、下一步判词）；[RM-1 v2 结果](../artifacts/U1_R_UNIFIED/u1r_relation_material_candidate/RESULT.md)；[CLR-1 结果](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/RESULT.md)；候选源码 `bases/U1-R/src/u1r/combination_v1.py`；[预注册](../artifacts/U1_R_UNIFIED/latent_history_combination_v1/candidate_prereg.json)；[完整原则](../design/U1_NEXT_ITERATION_PRINCIPLES.md)。
- 边界：**实际源码构造**（新增同包版本化候选模块，未改冻结核心 7 文件/入口/ROM/GRANT/旧证据），**零候选转移、零 U1-R 转移、零自然运行**；DD 准入前不执行；不宣称旧 F 保持、新能力、递归、自然或阶段 9b/10。

## 一、§58 五问

1. **为什么产生这一步**：连续多轮 BR-W/MC/SC/CF/UC 数学与 RM-1 准入修订未回答“现有 92 格组合方式为何限制发展、最小单元之间应采用什么基础组合规律、如何让加工结果成为持续可复用的后继条件”。最新审计确认 RM-1 v2 静态预期正确、原则大部分恢复，但 AUD-147—153 指出原则仍有遗漏、RM-1 执行/证据边界未闭合、且实际基础组合构造仍缺失；继续 RM-1 v3/v4 会继续偏离初衷。因此停止 RM-1 局部完善，直接实现同谱系 U1-R 基础组合规律候选。
2. **继承什么**：冻结 U1-R 源码（state/physics/relations/resources/transition/observe/`__init__.py`）与固定 ROM；`World/HistoryWorld`/U1-R-G1/v1 checklist 完整状态、3 槽×102 字段/92 格、GRANT/有限包络；`derive` 关系、`reads∩delta` 激活、冲突/并集/Q；F3 同 union 擦除 accepted 身份结论；UC-1 的材料/关系统一思想与“结果进入后继条件再被消费”要求；BR-W/MC/SC/CF/UC 的有限资产；AUD-94—98 的 A/B/C 方向（本候选属 B：不增格/状态字段，只版本化组合历史律）。不继承 RM-1 预置程序作为新机器，不把模型当整机。
3. **新科学问题**：在同一 U1-R 状态/物理/资源/检查点下，能否只用**可消费潜伏材料历史**律，让未消费的加工差保留为后续可用条件、被 accepted 关系消费后清除，而本拍新写继续生成下一拍新条件，从而把组合从一次性 delta 推进为可持续复用/再生成的基础组合规律？它是否能在不预装目标关系/不新增字段的情况下版本化实现，并给出可反驳的旧 F/合法性/成本/观察边界？
4. **成功增量**：交付实际可导入、可静态检查的候选模块 `u1r.combination_v1`（`U1R-CLR-1`）：保留全部冻结核心结构；历史从 one-tick 差分改为材料格潜伏基线，定义读取消费、controls/status/epoch 重置、合法行约束和固定 276 成本；提供 `step_latent/advance_latent` 候选入口与逐拍 latent 账本；零步构造两个合法 `HistoryWorld` 种子并验证 checkpoint；预注册明确 P1—P5 可检验命题、旧 F 计划与停止条件。成功只建立可独立 D 审查的实际基础组合候选，不是能力证明。
5. **失败/反证与停止**：若 D 审出候选违反固定元法则/合法性/成本/旧 F 要求，或后续授权执行显示 P1—P5 任一反证、观察/恢复不等价、旧 K/Y/D 损失未分账，则停用/淘汰 CLR-1 并保留源码与失败证据，不改阈值、不重跑、不改冻结内核；不因失败退化回 RM-1 工程修补或外围模型。若只得到旧行为等价或无可观察新条件，记录阴性并回到组合律设计，不升格为机器新能力/自然/递归积累。

## 二、审计 AUD-147—153 处置

| 编号 | 处置 |
|---|---|
| AUD-147 | 接受并修复原则文档遗漏：补全 92 格历史结构分解、编码分离≠任意轨迹分离、`ABSENT`/`EOF`/供给耗尽/供给撤回区分、关系层三个未决问题（候选通道/是否正式层/反馈再注入）、固定词表与具体输入替代禁止、完整反向清单。 |
| AUD-148—152 | 接受其作为 RM-1 v2 未闭合边界（失败事件未保存全量、一次性上限未持久化、授权真实性外验、恢复不等价于后继逐拍、宽干预不能隔离单一中介）。**不启动 RM-1 v3/v4 连续修补**；RM-1 v2 保持冻结、静态预期仅作外部静态核验记录，未签发执行准入，不把其作为当前主任务。 |
| AUD-153 | 接受为核心缺口。本轮直接交付同谱系 U1-R 实际基础组合候选源码 `bases/U1-R/src/u1r/combination_v1.py`（不是数学模型/夹具/桥接）及零步预注册；后续重点是候选律审查、旧 F 与有限种子检验，而非 RM 系列修订。 |

## 三、候选规律与工程边界（U1R-CLR-1）

- **固定背景**：冻结 7 源码 SHA、2 ROM SHA，3 槽×102 字段、92=48+44 格、原物理 INPUT/AGE/GATE、原 `derive`、原 `_compose_derived`、原 GRANT/成本组件；完整状态行继承 `HistoryWorld`，候选检查点封装独立为 `U1-R-G1-CLR1/v1`（绑定 `candidate_id=U1-R-CLR-1`、拒绝 legacy/unversioned）；`u1r.step` 原入口不变；候选入口 `u1r.combination_v1.step_latent`，版本由模块 SHA 绑定。
- **唯一规律变化**：`HistoryWorld.history` 解释为潜伏材料基线；`delta=H vs X` 仍按 `reads∩delta` 激活；accepted 关系读取的 delta 键被消费；未被消费的稳定槽材料格差保留旧 H 值；控制/时间字段取当前 X；free/状态或 epoch 改变槽整行重置 X；本拍组合写留在基础行中，因历史基线为 X 在下一拍形成新 delta；每拍新增固定 `LATENT_RETENTION_COST = 3×92 = 276` 抽象成本（超额 `CREDIT_REJECT`）。
- **不新增**：字段、格、指令、opcode、观察器写权限、目标/评分特判；不用外部判别器或预装注意力/关系模板。
- **零步验证**：候选源码 `py_compile` 通过；构造脚本验证冻结核心/ROM/候选 SHA，构造 `free_seed` 与 `active_latent_seed` 合法 `HistoryWorld` 并 checkpoint restore 精确；转移调用数=0；未调用 `step_latent/advance_latent/u1r.step/prepare/derive`。
- **未完成/待 D**：动态执行、P1—P5、旧 F 固定 1040×12 探针域、观察配对后继、恢复后续拍等价、资源/Q/成本细化和原始空白开局均未执行；候选当前不是 D 验收、不是自然新谱系、不是阶段 9b/10。

## 四、下一步

1. 独立 D 首先审查 CLR-1 源码/规律/状态/成本/旧 F 计划与原则 AUD-147 修复；给出是否允许进入“固定有限种子+预算+预期轨迹”的候选执行预注册。未获 D 准入与用户明确授权前不调用候选转移。
2. 若获准，下一步只针对 CLR-1 固定种子做有限预注册与执行，报告 P1—P5、旧 K/Y/D、成本/信用、检查点后续等价与反证；不扩 RM 系列、不造新外围模型。
3. 停止 RM-1 v2 局部修订与外围模型作为主线；冻结 U1/L567/I08、公开入口、GRANT、旧证据保持不变。
