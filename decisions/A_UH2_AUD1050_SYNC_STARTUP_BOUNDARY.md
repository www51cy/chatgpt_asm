# A · Q-GAP13-5 AUD-1050 后续：同步历史/既有合法输入启动反证

- 角色 A 亲自完成纯冻结 helper 计算；继承 main `cd169d9be259146aa8981f6b0ecf8fd9f29ff8bd`（[AUD-1045—1050 接受与跨行多规则构造](A_UH2_AUD1045_1050_MULTIRULE_CROSSROW_FEEDBACK.md)）。远端无更新；D AUD-1045—1050 已在上一提交接受、AUD-1049 已追加更正。无其他代理，无新原生转移/step/fetch/预算或授权；独立 D 复核前无原生准入。
- 裁决：**NEGATIVE — THE NINE-CELL CROSS-ROW CANDIDATE DOES NOT START FROM SYNCHRONIZED H=X UNDER EXISTING LEGAL SCALAR TOKENS ABSENT/A(65)/MING(26126); OLD FIVE-PHASE AND NEW CROSS-ROW CHAIN BOTH ABSENT / ARCHIVED-HISTORY CONSTRUCTED POSITIVE RETAINED AS LIMITED EVIDENCE**。
- 程序：[jcc1b_sync_startup_crossrow_test.py](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_sync_startup_crossrow_test.py)，SHA256 `6b6a84234ee57c2b29fa5fa6f5e623aa91388552be79e29add462371135b452b`。
- 结果：[jcc1b_sync_startup_crossrow_test_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_sync_startup_crossrow_test_result.json)，SHA256 `7e9d8b55d7bdeacb5f7901e6d158da6b2aa9c57128aa3d7ee6b6aac995105d8e`；双 `PYTHONHASHSEED` 逐字节一致。

## 一、测试设计

把上一轮九格外构状态作为同步历史初始点 `H=X=Xc`（原始 H→X 差异全部移除），固定只测已有合法宽字符归档中使用的两个标量 `A=65`、`明=26126` 及 `ABSENT`，首拍输入后余九拍 `ABSENT`；不搜索其他 token/不增格/不延拍。三臂各十阶段全部合法 `COMMIT`、成本≤`GRANT`、`Q_REJECT=0`、原生入口0，独立组合交叉核验30；无 gate changes。

## 二、实测结果

| 首输入 | field9 十拍 | 旧五相位 | 旧11必要map出现数 | field46值 | 候选新链材料 |
|---|---|---:|---:|---|---|
| `ABSENT` | `[2,2,2,2,2,2,2,2,2,2]` | 失败 | 0/11 | 全0 | 无 |
| `A=65` | `[0,1,1,1,1,1,1,1,1,1]` | 失败 | 2/11 | 全0 | row2.field15/17全0；无候选事件 |
| `明=26126` | `[0,0,0,0,0,0,0,0,0,0]` | 失败 | 2/11 | 全0 | row2.field15/17全0；无候选事件 |

- 三臂均没有 stage1 actor2 写 row0.field46=2、没有 row2.field15=2@stage2 / field16=2@stage3 / field17=2@stage4、没有 WRITE36/LOAD4/READ36 的候选链；旧 field9 五相位 `[2,0,2,0,2]` 均不成立。
- `A` 与 `明` 阶段0分别有 70/66 个材料单元被合法输入 widen 改写（每行约22/24格）。构造所依赖的四个四格字及 SET0 摘要域均被改写：
  - row0 addr36 word45–48：Ming改动1格；
  - row2 addr4 word13–16：Ming改动1格、A改动2格；
  - row2 addr8 word17–20：A改动2格；
  - row2 addr12 word21–24：Ming改动1格、A改动1格；
  - row2 摘要域9–13：Ming改动3格、A改动4格。
- 某些构造单元在输入输出后碰巧保持原值，但它们所属的四格字/摘要/控制链不等于外构设计；实际派生出的只是少量输入/生命周期规则（A/Ming首拍后很快停止），不是目标链。控制字段 row0.child=517 未被输入直接改写，但缺少相应材料与技术规则仍不能启动新链。
- 因而当前九格跨行候选的启动仍依赖原始归档 H/X 差异及未输入旧周期；**不能声称为同步历史或合法输入自主启动**。本反证不外推其他 token、其他静态构造或输入后状态；但本候选在当前固定输入集下同步启动为阴性。

## 三、科学裁决与边界

- 上一提交 `cd169d9b` 的归档历史构造阳性仍保留为**有限外构构造证据**：旧 field9 五相位与11必要旧 map 保持，新 field46→WRITE36→row2 fields15/16/17→LOAD4→field46值变化→READ36 链存在，整支/单次生产切除反证成立；本轮不撤回也不外推为自然或同步历史起源。
- D AUD-1050 要求的“测试合法输入/同步历史启动”本轮得到明确阴性：直接把同一构造同步化不成立；输入变换覆盖四格字与摘要域，必须重新设计不依赖被覆写材料字或直接从输入后内容生长的候选，不能把原构造标成输入启动。
- 仍需下一独立构造解决：在 H=X + 合法输入分支中从实际输入/历史产物形成新的有效规则，并保持旧因果必要贡献（若旧贡献在该分支无法保持，须如实记为分离谱系而非同一整机能力）；不得搜索新 token/输入、扩格、延拍、预装目标门、加调度器或新增原生预算。
- 是否保留旧11必要map与跨行负反馈链共同成立、以及 READ36 条件自补偿与独立净生产的区分，仍需独立 D 对 `cd169d9b` 新构造复核；本轮同步测试不代替该审计。
- GAP13/U10/共同Φ仍 OPEN；Stage 9b/10未通过；无原生预算、D准入或用户授权。

## 四、下一步

1. 独立 D 优先复核 `cd169d9b` 九格跨行多规则构造及本次同步启动反证。
2. 下一构造研究分两支并明确标注谱系：**(a)** 在归档历史构造上继续把跨行新规则输出变成不可由自身条件补偿抵消的独立净生产；**(b)** 从 H=X + 固定既有合法输入的后像材料/控制出发重新设计可启动规则链，先验证新旧因果并存，再谈扩展；不用同一候选的局部 patch 冒充输入起源。
3. 若不能满足删除/单切归因与合法启动条件，记录具体结构障碍并回 A 裁决，不以更多重复表达式计数为递归积累。
