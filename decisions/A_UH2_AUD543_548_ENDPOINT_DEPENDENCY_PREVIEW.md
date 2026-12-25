# A · Q-GAP13-5 AUD-543—548处置、下游身份/端点历史更正与精确端点原生依赖预览（零转移）

- 角色：A；基线 HEAD `1af3a498`（D审计提交；受审提交 `13fac33d`）。
- 输入：[D审计AUD-543—548](../science/Q-GAP13-5_UH2_CONTINUOUS/DOWNSTREAM_PRODUCT_AUDIT.md)、[下游消费审计v2](../science/Q-GAP13-5_UH2_CONTINUOUS/downstream_product_consumption_audit.json)（SHA256 `9511011d…`）。
- 结论：**接受AUD-543—548 LIMITED ACCEPTANCE；修正下游身份/接受消费/端点历史字段与端点词；按AUD547完成精确端点零转移原生依赖预览：连续端点[0,12]=2与fixed端点[0,15]=2均在下一preview delta且被offered依赖，但C0预览只提交同值写/无新值变化（changed_writes=[]），属目标记账/自改写而非生产性新内容；端点词连续[2,1,2,2]与fixed窗4[2,1,2,0]均op7不支持，产品不自动形成可执行词。不自动延长链/不建候选/预算。**

## 一、AUD-543—547更正

- **AUD-543/544**：前更正/断言确认；D独立JS四归档计数24/24字段一致（UB1 8/2/1/1/0/0、fixed4/4/3/3/1/3、continuous4/8/8/1/0/0、widechar3/0/0/0/1/0）；19候选调用为分离轨迹。
- **AUD-545**：fixed链身份链接真实；call1 accepted actor0 addr0读`(0,12)=1`作指令arg并写`(0,15)=2`；actor2 addr48读同目标并重写1；三关系全accepted，清除`(0,9),(0,12)`，端点字段12 base/history均1。实际消费强于offered-only普查；目标读不必生产性；单格必要性未证。
- **AUD-546**：
  - 字段更名`endpoint_base_history_difference`；物理INPUT/AGE/GATE先于下一pre_rel，可能抹除或改变差异；不保证下一delta或激活。
  - 端点词：连续窗0`[2,1,2,2]` op7不支持；fixed窗4`[2,1,2,0]` op7不支持；fixed窗0`[0,2,0,1]` WRITE arg1。产品不自动形成可执行词；其他关系可能消费。
- **AUD-547**：
  - 普查改为按创建记录列表跟踪，不再被后续改变写覆盖；后续消费记录offered_read/write、accepted_read/write、delta、activation_key；范围限四归档候选臂，非全项目证据；一般复用检测器未建立。
  - 完成**精确端点零转移原生依赖预览**（仅prepare，不step）：

### 1.1 连续端点 `S_endogenous_cond_chain` 产品`[0,12]=2`
- 端点base/history字段12=2/0（差异）；prepare-only下一preview：active(0,1,2)，delta唯一`[0,12]`，offered3条。
- 三关系有效读取均含`[0,12]`，C0预览3合格；冲突`[0,12]`值{1,2}索引2，表字`[2,1,2,2]`，结果2；提交`[0,12]=2`、`[0,11]=2`均与端点同值；`changed_writes_relative_to_endpoint=[]`；清除`[0,12]`；compare45/comp8/charged40717。
- 产品进入delta与依赖，但预览只同值/目标记账，无新值变化。

### 1.2 fixed端点 `S_uh2_rule_chain` 产品`[0,15]=2`
- 端点base/history字段15=2/0（差异）；prepare-only下一preview：active(0,1,2)，delta唯一`[0,15]`，offered3条。
- C0预览仅actor0 addr0合格（读`[0,15]=2`并写`[0,15]=2`同值）；`changed_writes_relative_to_endpoint=[]`；清除`[0,15]`；compare45/comp0/charged40709。
- 产品进入delta/依赖，但仅目标自写同值，无新关系/新值。

### 1.3 边界
- 预览是精确归档端点上的prepare-only零转移依赖检查，不是执行第三拍；产品依赖存在但无生产性新内容/关系形成；不证同一机制保持或新机制形成；第三拍仅一种可能测试非普遍必要标准；若未来测试须新预注册+独立D准入+用户授权，不自动延长链。
- 无新预算/重放/自然运行/冻结改动；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。

## 二、裁决与下一步

- 接受AUD-543—548；完成下游身份/端点历史更正与精确端点原生依赖预览；结论为有界：产品在端点preview有依赖但仅同值/自记账，无生产性新内容；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据。
- 下一步（零转移）：可围绕该端点预览给出更精确的“同值记账 vs 生产性消费”判别条件或具体有界障碍；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-549—554，2026-12-25）

- 边界改prepare-only；身份含value/epoch/status；fixed消费值匹配/epoch连续true。
- 端点预览归档完整phase ledger、native纯组合等价true、changed writes相对pre_rel/endpoint均空；触发/供值/选择器角色区分；条件局部耗尽成立但非第四拍/全局吸收。
- 材料保持≠功能保持≠递归积累；固定律无外部内容变化端点不产生新依赖路径。详见 [AUD-549—554](A_UH2_AUD549_554_LOCAL_EXHAUSTION_AND_DEPENDENCY_PATH.md)。
