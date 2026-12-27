# A · Q-GAP13-5 第二轮语义相位切换的结构反证：新规则自写与旧必要贡献互斥

- 角色 A 亲自完成纯冻结 helper 十阶段计算；继承 main `48781d4e2009f21237dde12300215f20abd86488`（[第二轮材料反馈裁决](A_UH2_AUD1051_1056_SECOND_ROUND_MATERIAL_FEEDBACK.md)）。无其他代理，无新原生转移/step/fetch/恢复/预算或授权；独立 D 复核前无原生准入。
- 裁决：**NEGATIVE STRUCTURAL BOUNDARY — ADDING STATIC ROW2.FIELD55=1 ACHIEVES SECOND-ROUND SEMANTIC TARGET SWITCH AT STAGE9 (WRITE44 WORD ARG ODD: CHILD→SELF) BUT MAKES THE OLD STAGE9 ACTOR0 WRITE MAP INDIVIDUALLY UNNECESSARY (BASELINE 11→10 NECESSARY OLD MAPS); REJECTED AS JOINT CANDIDATE**。
- 程序：[jcc1b_parity_target_switch_necessity_analysis.py](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_parity_target_switch_necessity_analysis.py)，SHA256 `f4a34944e31b762934d8192ea659df7185e27965ddef9cb4fb2180e2b54818aa`。
- 结果：[jcc1b_parity_target_switch_necessity_result.json](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_parity_target_switch_necessity_result.json)，SHA256 `c00c23e3a26cb1840ab4fbc7b62be69d696387e15a86fc9f974c6ea2990d52d9`；双 `PYTHONHASHSEED` 逐字节一致。

## 一、测试动机与前像

上一提交 `48781d4e` 的第二轮候选保持基线11必要旧 map，其 `row0.field55` 是 w2，写入2/0不改变 op2 arg奇偶性；本轮按“让第二轮材料改变规则操作语义”的下一步，仅在原12格构造上追加一个静态 material 格：

- `row2.field55=1`（13格总：12材料格+1 child控制），其余 H/X 原差异与构造不变。
- 十阶段全部合法 `COMMIT`、成本≤`GRANT`、`Q_REJECT=0`、原生入口0、独立组合交叉核验150；双 seed 逐字节一致。
- `row0.field55` 终值由上一候选的0变为 **1**；阶段8 actor2 写 `field55 2→1`。

## 二、实际阶段9语义切换

- 阶段7：row0.field55 `0→2`，addr44 字 `(0,2,0,0)→(0,2,2,0)`，仍 child WRITE（arg=6 偶）。
- 阶段8：actor2 写 row0.field55 `2→1`，addr44 字成为 `(0,2,1,0)`（arg=3 奇）。
- 阶段9：新的 WRITE44 表达式 `(0,44,WRITE,(0,2,1,0))`（不在归档派生前缀）以奇 arg 改为 **self-write**，写 `row0.field9=2`，不再是 child row2 写。
- 旧 field9 五相位仍 `[2,0,2,0,2]`，旧地图也都存在；但见下。

## 三、关键反证：旧必要贡献被新自写替代

| 切除（阶段9） | field9 五相位 | 说明 |
|---|---|---|
| 只切旧 actor0 `(0,0,WRITE,(0,2,0,1),field9=2)` | `[2,0,2,0,2]` | 仍由新 WRITE44 自写 field9=2；旧 map 不再必要 |
| 只切新 WRITE44 `(0,44,WRITE,(0,2,1,0),field9=2)` | `[2,0,2,0,2]` | 仍由旧 actor0 写 field9=2；新 map 单独也不必要 |
| 同切旧 actor0 与新 WRITE44 | `[2,0,2,0,0]` | 阶段9 field9 失2；两者只构成同值组，不是独立贡献 |

- 基线11个必要旧 map 在变体中都仍被提交，但候选内逐一必要数降为 **10**；唯一丢失的是阶段9 `(0,0,WRITE,(0,2,0,1),field9=2)`。
- 结构原因：阶段9旧 actor0 与新 WRITE44 同时读取 row0 P0=0 与 row0 R0=2，二者都写同一 `(row0,field9)=2`。只要新规则在旧正向相位切换为 self-write，它就与旧 writer 形成同值同目标组，旧 writer 的单体必要贡献立刻消失；反之若新规则保持 child 写，旧 writer 仍为必要。这个互斥来自固定共享 P0/R0 与同一目标坐标，而非偶然参数。
- 因此该变体虽然实现“第二轮材料改变规则 arg 奇偶及写目标”的语义切换，也把 row0.field55 终值从0改为1，但**违反旧11必要贡献逐一保持**，不能升格为联合保持候选；仅保留为结构反证。

## 四、与上一提交的关系

- `48781d4e` 原第二轮候选（row0.field55 终值0、旧11必要保持、row2.field55未改）仍保留为有限构造正证，不因本变体被撤回；其限制仍是 field55 不改 op/parity、child外构、非同步输入起源、无递归。
- 本变体说明“让第二轮改变语义”与“保持旧必要贡献”在现有 addr44 self-write路径上直接冲突；下一步若继续归档分支，必须把新规则的语义改变安排在旧 writer 不参与的相位/不同目标/P0/R0，或引入可区分的新目标坐标，而不能继续磨同一 row0.field9 同值组。
- 同步输入后像分支仍未解决，继续保持独立谱系，不与本分支拼成自然演化。
- 无新原生运行、预算、D准入或用户授权；GAP13/U10/共同Φ仍 OPEN，Stage 9b/10未通过。
