# M8-C 候选合同：材料即功能载体、直接材料消费与统一生命周期/饱和替换原型

- 日期：2026-12-31
- 角色：Codex/C；B 数学见 [M8_MATERIAL_AS_FUNCTION_LIFECYCLE_AND_CAUSAL_IDENTITY.md](../../mathematics/M8_MATERIAL_AS_FUNCTION_LIFECYCLE_AND_CAUSAL_IDENTITY.md)；科学报告见 [M8_MATERIAL_FUNCTION_LIFECYCLE_REPORT.md](../../science/Q-GAP13-5_UH2_CONTINUOUS/M8_MATERIAL_FUNCTION_LIFECYCLE_REPORT.md)
- 输入提交：`e5264ac818b2d16bf09dc6a49336fb9be1861145`
- 状态：M8 第一版零新自然运行工程候选；待独立 D 审计/A 裁决；无自然运行/READY/Stage9/10
- 实现：`artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/m8_candidate.py` SHA256 `7fe42daf6385034915a2b37033641b5f487115edcd0f8c4078ace8e9e6445282`
- 评估：`evaluate_m8_candidate.py` SHA256 `c94d2b42ef8d749e359de70bda6409985a40764cd71f02631fb3a196f94e2c9d`
- 测试：`test_m8_candidate.py` SHA256 `2e705bedbd0ad0388fcb86d5081c915ae94d28d7571f627dfd9f198561306df5`
- 结果：`m8_capability_result.json` SHA256 `e532a45ff9ae74ef098d234bd33e9c15ffdc0d8ff7f810dd82cfc63b0079d300`

## 1. 共同状态与材料功能载体

- 完整状态仍仅冻结 `HistoryWorld`；无 provenance 标签/写者数组/累计序号/外部侧表。功能规则与组织身份编码在材料内容本身：
  - 单元 span12：`b..b+3`=P(token p0+系数p1..3)、`b+4..b+7`=F(`f0=1,f1=ack,f2=sig_a,f3=sig_b`)、`b+8..b+10`=产品三格、`b+11`=本地规则校验 trit；
  - 组织标记 `ORG_MARKER_CELLS=84..89` 6格根据所有识别单元稳定P/F/base计算全局材料校验，作为材料功能结构的一部分；非历史授权标签，不声称编码形成历史。
- 识别：无全局HOLE门；扫描对齐位置0,4,..80非重叠span12；P/F签名+本地check+全局marker全部一致才识别。因此可跨材料填满/出生保持，同时保持旧 archive（校验不匹配）trigger0 exact。
- 材料直接消费：阶段2在形成时**从实际当前材料重新读取**当前有效产品三格（`actual_material`），不以生产事件缓存output_map替代；形成P按实际材料值计算；反馈仍以实际材料==期望输出验证。产品被合法反事实改值后形成规则改变、反馈拒绝。

## 2. 统一生命周期与形成/保持/使用/出生/替换

- Post-old 主体作用域允许 row1 S∈{1,2}（分配/活出生主体），不再因 S1→S2出生关闭组织；冻结旧SEAL/旧写/首填保持。
- 空白原始材料入口：row1 92/92全HOLE、无预置规则字；真实旧父程序WRITE到程序半区格90=1后，以实际旧写为原料在空span base0合成完整P/F+check+markers组织；移除历史激活/改值/内容半区对照均精确阻断或改变形成。
- 保持/使用：普通步1–7形成 units base0,12,...72 共7单元；步2起形成单元进入后继实际生产/反馈。
- 饱和更新/替换：无空span且有当前有效产品时，候选以同一统一公式从当前有效产品实际材料计算新规则，**原位替换**最低base单元span（P/F+check+markers），保持7单元有限状态；新规则下一拍继续实际生产/反馈。
- 跨填满/出生：D M7式7单元合法状态只剩空白格91；旧写填91=1或未激活两臂均7/7生产、7/7最终识别保持；旧首填保持、旧信用34862。旧SEAL使S1→S2后候选scope仍有效，7/7生产且7单元保持。
- 旧核心写/SEAL等当前快照语义保留：旧核心写改签名使单元不再识别/无其生产；旧SEAL旧字段/生命保持；保护旧实际写足迹组预提交拒绝。

## 3. 当前生产证书、因果/来源语义与边界

- 形成/反馈要求本拍 `accepted_production` 当前转移事件；无当拍生产不形成/反馈；混合库存/旧写保护通道完整但不归因；单键反馈阻断后恢复仅改1材料格、H/credit不变。
- **历史语义显式取舍**：M8 不保存/不声明历史形成来源标签；资格是当前材料功能结构的确定性谓词。预置已签名+校验+markers 的 tick0 合法状态被明确定义为当前功能材料（测试其生产/形成/反馈），不伪称曾有机器形成历史；注入 provenance 字段/额外字段仍 schema 拒绝。若D/A要求历史来源认证，此无历史谓词方案不满足，属显式边界。
- 产生产物来源/旧多写者仅当前转移观察，不持久化；无历史来源证书；标记/校验可被一致预置的当前合法材料复制，不证明来源历史。
- 资源：状态仅冻结HistoryWorld，无累计寿命上限/写者容量；高tick/tape资源大小边界、成本抽象D04未过保留。

## 4. 成本/工程/边界

- 显式成本项同M7 scan21/producer4/formation4/feedback2/arbitration/conflict/oldfootprint/commit；步1/2成本29/37；credit差额匹配；默认archive最小credit14610；辅助边界/合成FORMATION_COST压力对称拒绝；非触发档案成本0。
- record True/False inner/complete/credit/H/checkpoint一致；单键X-only仅1材料格、H/credit不变；checkpoint绑定候选/结构/源码/冻结pins/inner；注入provenance/结构/core/外hash篡改拒绝。
- 320 archive inner/obs/H/credit 320/320精确 trigger0；writer容量8/9/10/11密集旧转移精确接受旧后继，无MAX_WRITERS/MAX_SEQ。
- **明确边界**：固定对齐/span12/check/marker/形成公式/饱和最低base替换仍是研究者固定元法则；无历史形成认证；架构标记细胞占用材料84..89为固定结构区，可能被D视为固定组织区/选择器；饱和替换仅最低base原位覆写，无任意多单元清除/替换策略；旧新仍post-old分组仲裁；D04/Stage9/10未过；无自然/READY。
