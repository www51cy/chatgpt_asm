# A · Q-GAP13-5 AUD-471—476处置、关系普查计数更正与实际两拍因果链追踪（零转移）

- 角色：A；基线 HEAD `95a7af36`（D审计提交；受审提交 `d463f2f2`）。
- 输入：[D审计AUD-471—476](../science/Q-GAP13-5_UH2_CONTINUOUS/ORDINARY_CONTENT_RELATION_STRUCTURE_AUDIT.md)、[普通内容关系结构v2](../science/Q-GAP13-5_UH2_CONTINUOUS/ordinary_content_relation_structure.json)（SHA256 `1f21f3bb…`）、[实际因果链追踪](../science/Q-GAP13-5_UH2_CONTINUOUS/actual_causal_chain_trace.json)（SHA256 `90ff11c7…`）。
- 结论：**接受AUD-471—476 LIMITED ACCEPTANCE；更正60/63词为opcode类支持而非合法关系、204材料提交中仅15相对pre_rel值变化/189同值、2例offered窗重叠均同值；不再重复普查，基于已有多拍归档追踪实际因果链：UH2 fixed `S_uh2_rule_chain` call0改材料字格→call1新offered规则读改字并提交新写[0,15]；UH2 continuous `S_endogenous_cond_chain` call0写[0,11]→call1历史delta触发激活且表字含改格→冲突提交[0,12]；UB1 update链与UH2 no_table同值负控分别记录；仅两拍有限链、无第三拍下游、不拼跨运行，不证共同Φ/递归/自然。**

## 一、AUD-471—475更正

- **AUD-471/472**：继承前更正与8掩码映射；110条ledger汇总、54表提交、0失配/0错误；ledger是汇总并非完整preview状态证据；无独立Python复跑/SHA重哈希。
- **AUD-473**：40 offered/9词/34 WRITE·3 LOAD·2 ALLOC·1 READ零失配保持；81三元词中opcode类支持63（op0—6）不等于合法offered关系，须经状态/守卫/控制决定合法性；JSON/裁决措辞已更正。
- **AUD-474**：实际相对`pre_rel`值变化仅15条、同值189条；分档UB1 8/9、连续2/4、固定4/6、宽字符1/185；材料记录204覆盖98（槽，字段）/92相对位置。两个offered词窗重叠均为同值写（fixed `S_uh2_rule_chain` 字段9 0→0、字段12 1→1），不改变当前词。不得把204记录称改写或92位置称已改变；同值写不等一般无未来效应，见连续负控仅限即时两拍。
- **AUD-475落实**：关系普查只证共享材料载体与固定解码，不是内生新组合律；本轮直接追踪实际因果链而非再普查。

## 二、实际两拍因果链追踪（零转移）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/actual_causal_chain_trace.py`；只读四归档候选`pre_rel`/offered/committed/delta/activation，不执行step/preview/derive。

### 2.1 归档总计与多拍事件
- 候选调用材料提交记录204：值变化15、同值189；offered关系40。多调用事件4个，共4个相邻两拍链对：UB1 `S_table_update_chain`、UH2 fixed `S_uh2_rule_chain`、UH2 continuous `S_endogenous_cond_chain`、`S_endogenous_no_table_write`。
- 四链对两拍`input_changes`均为0；宽字符/输入变化位于单拍事件，未混入关系写因果链；无跨运行历史拼接。

### 2.2 四条实际链
1. **UH2 fixed `S_uh2_rule_chain`：规则词内容改变→新offered关系→新写（rule-word chain）**
   - call0提交改变材料字段`[0,9]` 2→0、`[0,12]` 0→1（两字段落在材料窗0/字段9..12）。
   - call1新增offered关系`(0,0)`，其材料词窗字段9..12包含上述改变格；归档reads含`[0,9]=0`、`[0,12]=1`，writes `[0,15]=2`。
   - call1实际提交`[0,15]` 0→2；call1 delta/激活真键也含这两字段。
   - 这是归档实际两拍链：普通内容写改变规则词窗→下一拍原生derive形成新offered关系→提交新内容变化。
2. **UH2 continuous `S_endogenous_cond_chain`：机器产条件delta→冲突组合→新写**
   - call0提交`[0,11]` 0→2；call1历史相对delta键含`[0,11]`，三条offered关系激活真键均含`[0,11]`。
   - call1冲突字段`[0,12]`值集{1,2}，表窗`[0,0]`覆盖字段9..12（含改变的字段11），表字`[2,1,2,0]`，索引2结果2，提交`[0,12]` 0→2。
   - 改字段既进入下一拍delta/激活，也落在冲突表窗内参与查表；为实际有限两拍条件链。
3. **UB1 `S_table_update_chain`：表内容写→下一拍delta/激活→冲突组合新值（独立UB1候选律）**
   - call0组合写改变`[0,9]`1→2、`[0,10]`0→1；call1 delta/激活真键含两字段；call1冲突字段`[0,10]`值{0,1}表字`[2,1,0,0]`结果2，提交`[0,10]`1→2。
   - 仅作独立UB1候选律的归档链，不与UH2连成同一自然谱系。
4. **UH2 continuous `S_endogenous_no_table_write`：同值写即时两拍负控**
   - call0提交`[0,11]` 0→0（同值）；call1 delta为空、无激活、无提交改变。
   - 仅证明该同值写的紧邻下一拍未产生delta/激活/新写；不推断同值写一般无未来效应。

### 2.3 有界结论与障碍
- 实际可用因果链均限于现有归档的两拍；新写入字段`[0,15]`/`[0,12]`/`[0,10]`无归档第三拍消费记录；不能证明递归积累、功能必要/贡献、共同Φ或自然形成。
- 没有新候选、预算、重跑或冻结改动；下一步零转移方向可形式化“改变规则词→新关系→后续贡献”的闭合条件或给出具体有界障碍；任何进一步实验须新预注册+独立D准入+用户明确授权。
- GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。

## 三、裁决

- 接受AUD-471—476；更正计数/措辞并归档实际因果链；不将普查/两拍链晋升为统一律或自然能力；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据。


## 更正（AUD-477—482，2026-12-25）

- 链索引：`table_window`相对起点应为`tw[1]`并校验槽/对齐；归档均[0,0]旧值未变。
- 增完整offered关系签名（同地址reads/kind/writes变化记录）、显式选中表项字段（UB1场9、continuous场11=改变字段）、严格schema/阶段断言（after==next before、ABSENT token、空age/gate/input_changes）。
- 修正单格必要性口径：field9-only WRITE arg0、field12-only UNSUPPORTED、both WRITE arg1；静态解码非干预。
- 端点组合备选/障碍见 [AUD-477—482端点备选](A_UH2_AUD477_482_ENDPOINT_COMBINATION_ALTERNATIVES.md)：W1写者规则词上下文0/7，C0 7/7；规则词坐标装配实际链；依赖/清除/费用闭合核对。
