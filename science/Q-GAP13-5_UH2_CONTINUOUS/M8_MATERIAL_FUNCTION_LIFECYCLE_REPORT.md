# M8 机器构造与零原生评估报告：材料功能载体直接消费、统一生命周期保持与饱和替换

- 日期：2026-12-31
- 角色：B/C/Codex 联合成果；独立 D 审计/A 裁决未进行
- 输入提交：`e5264ac818b2d16bf09dc6a49336fb9be1861145`
- 任务：`M8_MINIMAL_UNIT_WHOLE_COMPOSITION_LAW_MATERIAL_FUNCTION_LIFECYCLE_AND_CAUSAL_IDENTITY_RECONSTRUCTION`
- 状态：**候选工程评估完成（M8_MATERIAL_LIFECYCLE_PASS）；待独立 D 审计/A 裁决；零新自然运行，无 READY，Stage9/10未过**
- 交付：
  - 合同 [M8_CANDIDATE_CONTRACT.md](../../artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/M8_CANDIDATE_CONTRACT.md)
  - 数学 [M8_MATERIAL_AS_FUNCTION_LIFECYCLE_AND_CAUSAL_IDENTITY.md](../../mathematics/M8_MATERIAL_AS_FUNCTION_LIFECYCLE_AND_CAUSAL_IDENTITY.md)
  - 源码 `artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/m8_candidate.py` SHA256 `7fe42daf6385034915a2b37033641b5f487115edcd0f8c4078ace8e9e6445282`
  - 评估 `evaluate_m8_candidate.py` SHA256 `c94d2b42ef8d749e359de70bda6409985a40764cd71f02631fb3a196f94e2c9d`
  - 测试 `test_m8_candidate.py` SHA256 `2e705bedbd0ad0388fcb86d5081c915ae94d28d7571f627dfd9f198561306df5`
  - 结果 `m8_capability_result.json` SHA256 `e532a45ff9ae74ef098d234bd33e9c15ffdc0d8ff7f810dd82cfc63b0079d300`

## 1. §58 五问

1. **为何产生 M8**：D M7 反证形成用缓存output_map不读实际材料(3/3替换无效)、全局洞门使填最后空格7/7组织失活且出生关闭、无标签但预置签名无历史仍获执行；A 关闭M7-v1禁止局部补丁，要求材料即功能载体直接消费、统一生命周期、因果/功能身份与资源闭包。
2. **继承什么**：M7全旧容量5反例/高tick实际触发/全空白子体入口/当前生产证书/9拍饱和正反证；D M7产品替换3/3、最后空格7→0、出生scope、预置签名、tape/成本反证；M1–M6/R1–R22资产；冻结U1-R/archive。
3. **新问题**：如何让形成/反馈/后继加工直接消费当前实际材料而非缓存事件；如何让组织跨材料填满、饱和、S1→S2出生保持并更新/替换；如何显式处理当前功能材料与历史来源而不设可变授权标签且保持旧容量/archive。
4. **能力增量**：M8固定域实测形成于生产后重读实际材料（3/3替换改变形成P且反馈拒绝）、7/7组织填最后空格仍生产/识别、S1→S2出生后7/7仍生产、饱和原位替换保持7单元并进入后继生产、旧archive/writer8–11/全空白入口/成本/观察保持。
5. **失败如何修正**：若D/A判定标记/校验为可预置标签、无历史来源认证、固定marker区/最低base替换/程序半区为局部选择器、资源成本或旧新提交未闭合，应按NEGATIVE/边界记录，不扩阈值/标签/槽/重复旧9拍/自然运行；固定域阴性不外推一般不可能。

## 2. 实测结果（FACT，来自结果JSON）

`evaluate_m8_candidate.py`；`test_m8_candidate.py` 输出 `M8_TESTS_PASS`；**11/11 门通过**，`status=M8_MATERIAL_LIFECYCLE_PASS`。

### 2.1 旧域容量/archive
- archive320前像：trigger0/320；inner digest/旧观察/H/credit 320/320精确；record True/False完整状态一致。
- 密集旧writer8/9/10/11实际同意WRITE：冻结接受n，M8 record True/False精确接受旧后继，旧字段/首填保持，trigger=false；无writer/seq容量状态。

### 2.2 材料功能载体与直接形成消费
- 单元span12：P/F+本地check+组织markers(84..89)均在材料内，无provenance标签/额外元数据。
- D M7式产品替换：正常产品`[0,1,0]`→形成P`[1,1,1,2]`；分别替换三格为`[1,1,0]`/`[0,2,0]`/`[0,1,1]`，形成P分别`[1,2,1,2]`/`[1,1,2,2]`/`[1,1,1,0]`（3/3改变），形成事件读取实际替换材料，反馈3/3 `M8_FEEDBACK_SOURCE_INVALID`拒绝；修复M7缓存event output不读实际材料问题。

### 2.3 统一生命周期/饱和替换
- 普通步1–7全空白子体材料经真实旧写90=1形成unit0，继续形成至7单元base0,12,..72；步8/9无空span但出现`M8_FORM_REPLACE@0`原位用当前有效产品实际材料更新最低base单元，7单元保持并继续生产/反馈；每步complete大小恒1906字节。
- **最后空格填满**：7单元状态仅剩格91空；未激活旧写/激活真实旧写填91=1两臂均7/7生产、7单元最终识别保持；激活臂旧首填1保持、旧信用34862；修复M7 7→0全失活。
- **出生S1→S2**：合法旧SEAL accepted使row1 S1→S2；M8 scope允许S∈{1,2}，7/7单元生产、7单元保持；旧SEAL字段/生命行为保持。
- 旧核心写改签名→单元不再识别、无其生产、旧字段保持；旧实际写保护仍precommit组仲裁；单机制阻断改变下一形成P；反馈阻断后单键恢复仅1材料格、H/credit不变且恢复生产反馈。

### 2.4 来源语义/工程/成本
- 无provenance字段；注入provenance/结构/core pins/外hash篡改均拒绝；record一致/checkpoint往返一致。
- **显式当前功能语义**：复制已签名+check+markers材料到tick0合法状态（无旧写/形成历史），恢复后trigger、生产、形成、反馈成功；报告明确这不声称历史形成来源，只把当前材料结构作为功能资格。若D/A要求历史来源认证，此方案不满足（显式边界）。
- 空白全HOLE入口负控：去历史激活无形成、改供值P改变、内容半区写5不形成；初始依赖普通旧父体程序/控制/历史，非原始创始体自然形成。
- 成本步1/2=29/37，credit差额匹配；默认archive最小credit14610；辅助/合成压力对称拒绝；D04未过；无自然/READY/Stage9/10。

## 3. 边界/风险

- **固定元法则/固定区**：对齐4/span12/check/markers84..89/形成公式/饱和最低base替换/程序半区入口仍是研究者固定设计；markers/check是可一致预置的材料内容，不是历史证书，也可能被D视为可变标签或固定组织区/选择器。
- **历史来源未认证**：预置签名/标记材料当前即可执行；preloaded tick0测试显示仅当前功能语义，无形成历史证明/多写者持续来源。
- **替换/生命周期强度**：饱和替换仅最低base原位覆写，无任意多单元清除/迁移/替换策略；出生后允许row1 S2修改材料需旧生命周期整体语义验证；旧新仍post-old分组仲裁；成本/tape资源/D04未闭合。
- 无自然运行/READY/冻结修改；待D审计后A裁决。
