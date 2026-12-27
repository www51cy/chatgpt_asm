# A · Q-GAP13-5 新材料值进入规则字并形成后继 READ：旧必需图保持与部分反证

- 角色 A 亲自完成纯冻结 helper 十阶段计算；继承 main `1c3c3459eb5d63280c273f6d2ea7326b3d8a0d48`（[上一裁决](A_UH2_ENDOGENOUS_LOAD_FORMATION.md)）。无其他代理，无新原生转移/step/fetch/恢复/预算或授权；独立 D 复核前无原生准入。
- 裁决：**LIMITED POSITIVE — NEW MATERIAL FIELD30 IS PRODUCED, CONSUMED AS A RULE WORD OPERAND, AND CHANGES R0/OLD FIELD17 OUTPUT AND FORMS A SECOND NEW READ EXPRESSION; ALL CAUSALLY NECESSARY OLD FIELD9 MAPS REMAIN EXACT / NEGATIVE — ALL OLD MAP IDENTITIES ARE NOT PRESERVED, READ8 IS A POST-BIRTH DUPLICATE, NO SECOND NEW MATERIAL SUCCESSOR OR RECURSIVE ACCUMULATION**。
- 程序：[jcc1b_material_rule_consumption_analysis.py](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_material_rule_consumption_analysis.py)，SHA256 `021a42cb3673afd89d1ebff4e2d99240f2e9389441cf87669e92a2fc0cdcb6f7`。
- 结果：[jcc1b_material_rule_consumption_analysis_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_material_rule_consumption_analysis_result.json)，SHA256 `53ed39d1f197c152a92039ff4fcd90dac3fb1fefc7a6e807921e09abb4177297`；两 hash seed 复算逐字节一致。

## 一、输入、构造与严格边界

冻结输入仍为原生 `boundary_00`、原始十拍 `ABSENT` 及原始 H/X 初始差异 `[[1,2,1,0],[2,2,2,3]]`。只做七格静态材料改写，并同时施加于 X 与 H，**不增加初始 H→X Δ**：

1. row2 field12 `0→1`、field13 `2→1`，使 row2 自身材料 field9–13 = `(2,1,0,1,1)`；
2. row2 addr12 四格字 `(2,1,0,0)→(1,0,0,1)`，即 `op=3,arg=1` 的 SET0；
3. row0 addr20 四格字 `(2,1,0,0)→(0,0,0,0)`（实际只改 field29 `2→0`、field30 `1→0`；field31/32 原已 0）。

候选十阶段全部合法 `COMMIT`、请求成本≤`GRANT`、`Q_REJECT=0`、原生入口 0，独立组合交叉核验 340。候选是研究者外构初始材料，不是自然起源、合法输入自主启动或整机验收。

## 二、实际因果链

| 阶段 | 实际事件 | 结果 |
|---:|---|---|
| 0 | 原归档 actor1 写 row0 field9=0；原 actor2 写 field12=1；row2 addr12 SET0 写 row2 P0 3→21 | 旧启动与 row2 指针重定位同拍合法共存 |
| 1 | 原 actor0 写 field15=2；row2 SET0 保持 P0=21；重定位后 actor2 WRITE 写 row0 **field30=1** | 旧材料字段集合 `{9,12,15,16,17}` 外的新材料坐标首次改变 |
| 2 | addr20 字已由 `(0,0,0,0)` 变为 `(0,1,0,0)` => 新 READ20；READ20 在 P0=6 GET field15=2，写 R0=2；旧 NEXT0 使 P0 6→7 | 新表达式不在归档派生前缀中 |
| 3 | READ20 在 P0=7 GET field16=0，写 R0=0；旧 actor0 写 field16=2，NEXT0 P0→8 | R0 被新 READ 变为0 |
| 4 | 旧 actor0 以 R0=0 写 **field17 2→0**；READ20 GET field17=2 写回 R0=2；ZERO0 P0→0 | 旧 staging 产物值改变，同时 addr8 字由 `(2,1,0,0)` 变为 `(0,1,0,0)` => 第二新 READ8 |
| 5–9 | 旧 actor0/actor1 保持 field9 `[2,0,2,0,2]`；READ20 与 READ8 每拍 READ P0=0 的 field9 并写 R0 | 旧五相位完全保持，新 READ 组继续活动 |

新材料 field30 是 row2 actor2 旧词重定位后的产物；READ20 的实际 GET 明确包含 `(0,30)=1`，field30=1 使 addr20 的第二 trit 由0变1，把原本无写产出的 `(0,0,0,0)` ALLOC 字变成 `(0,1,0,0)` READ。新表达式：

- SET0 `(2,12,(1,0,0,1))`：阶段0、1提交；
- READ20 `(0,20,(0,1,0,0))`：阶段2–9提交；
- READ8 `(0,8,(0,1,0,0))`：阶段5–9提交。

三者均不在归档11边界派生前缀（前缀共6条唯一表达式）。

## 三、旧功能保持的严格口径与反证

以原归档基线逐阶段单 map 切除判定：在基线中单切会破坏 field9 五相位 `[2,0,2,0,2]` 的旧 map 共 **11** 个；单切不影响五相位的旧冗余 map 共 **12** 个。候选：

- field9 五相位仍精确为 `[0,0,0,0,0,2,0,2,0,2]`，阶段5–9 `[2,0,2,0,2]`；
- 11/11 基线因果必需 old map **全部原样保留**；
- 23个旧提交 map 中保留17个；缺失6个全部是基线冗余 map（actor2 阶段1/6/7/8/9 的 field12 同值写，以及 actor0 阶段4 的 field17 同值写）；
- 因此满足“旧 field9 实际必需贡献保持”，但**不满足“全部旧 map 身份原样保留”**。后者与唯一可复用指针 row2 重定位到新目标在固定三行结构内直接冲突；本轮不再冒称全部旧 map 保持。

注：阶段4冻结 SHA48 gate 因候选材料内容变化，在 row0 field60 写入 `0→1`（gate 事件 `[0,51,0,1]`，对应 `M+51=60`）。这是既有输入门 microprogram 的背景产物，不是关系产物；没有活动关系读取 field60，不能计作新材料能力或新规则。

## 四、外部诊断切除

以下均为同一前像的纯模型诊断切除，不是机器内部门：

- **全程抑制 SET0**：row2 P0 保持3，actor2 只写旧 field12=1；field30/R20/R8 均不出现，field17保持2，旧 field9 五相位及11个因果必需旧 map 全在。新分支不是旧功能所必需。
- **全程抑制 field30 生产者**：SET0 仍把 row2 P0 设21，但 field30 保持0，addr20 字保持 `(0,0,0,0)`，R20/R8 都不形成，field17保持2，旧五相位与11必需旧 map 全在。证明 field30 产物是 R20/R8 及 field17 改变的必要上游。
- **切 READ20 阶段3**：R0不再被置0；阶段4旧 writer恢复写 field17=2；addr8字不再变 READ，R8不形成；旧五相位仍保持。证明 R20 阶段3输出确实改变旧 staging 产物并形成 R8。
- **切 READ20 阶段4**：阶段4不能把 R0 恢复为2；阶段5旧 writer失 field9=2，整个旧五相位退化为全0。证明 R20 同时是旧恢复相位前置控制贡献。
- **切 READ20 全程**：R8不形成，field17保持2，R0保持2，旧五相位保持；仅剩 field30 生产及旧冗余 map 重定位。
- **切 READ8 全程**：最终 row0 材料/控制逐坐标与候选相同，仅 latent H 状态不同；R8出生真实但出生后其输出与 READ20 同值重复，不是独立持续贡献。
- **阶段6同时切 READ20 与 READ8**：R0 停在0，阶段7旧 writer失 field9=2，序列变为 `[0,0,0,0,0,2,0,0,0,0]`；单切 READ20 或单切 READ8 均无最终材料/控制损失。证明二者在阶段5–9是**联合必要、单体冗余**的备份组，不是两个独立机制贡献。

## 五、科学增量与严格阴性

**有限正证（构造/阶段2–8因果）**：

1. 在固定冻结物理、原始历史前像和同一合法十拍构造中，首次出现归档关系材料字段之外的新材料坐标 **field30**，它由重定位的旧 actor2 WRITE 产生，并被另一个新关系 READ20 作为规则字的第二 trit 实际 GET。
2. field30 `0→1` 改变 addr20 派生结果（ALLOC→READ）；READ20 的 R0 输出进一步改变旧 stage4 产物 field17 `2→0`，并在 addr8 形成第二个新 READ 表达式。旧 field9 五相位及全部11个基线因果必需旧 map 同时保持。
3. 新产物不只是被读取或同值存储：field30 的取值直接决定新关系是否成立，切除生产者则 R20/R8 均消失；READ20 阶段3单切会使 R8与 field17变化消失，阶段4单切使旧正向恢复失败。

**严格阴性/不升级**：

- 未保留全部旧 map 身份：6个基线冗余 map 被重定位/替换；这是固定三行材料中重定位 row2 指针的结构代价。
- 新关系仍只写既有控制 R0，材料变化落在旧字段 field17；没有旧字段意外的第二新材料坐标或新 WRITE 后继。
- READ8 在出生后与 READ20 重复（单切任一不影响最终材料/控制），阶段5–9 两者只是联合备份组；不构成两个独立功能。
- 新 LOAD/READ 不是新冻结原语；无新增元法则、无调度器/相位门、无自然起源、无递归自主积累。
- 未运行原生；无 D 准入/用户预算；GAP13/U10/共同Φ仍 OPEN，Stage 9b/10 未通过。

## 六、下一步

下一步唯一科学义务是：在上述因果链中让已经由 field30 READ20 形成的新关系/控制结果进一步产生**独立于旧 field17 的新材料输出或新 WRITE 关系**，其存活/贡献不能只靠复制 READ20；必须用单源、单读者、组切与全程删除证明至少一份新贡献在删除时使**新**材料/后继状态丢失，同时维持11个因果必需旧 map。不得以增加重复 READ、改同值目标、加调度器、预装相位条件或扩大窗口替代。

独立 D 复核本程序、结果、构造与边界后方可进入下一构造比较；A 不冒称独立审计。
