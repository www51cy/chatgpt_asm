# A · Q-GAP13-5 AUD-537—542处置、内容控制口径更正与下游产品消费审计（零转移）

- 角色：A；基线 HEAD `140ab204`（D审计提交；受审提交 `d0ac24f8`）。
- 输入：[D审计AUD-537—542](../science/Q-GAP13-5_UH2_CONTINUOUS/NATIVE_CONTENT_CONTEXT_AUDIT.md)、[内容控制v2](../science/Q-GAP13-5_UH2_CONTINUOUS/native_content_formed_context_control.json)（SHA256 `1d95b1f6…`）、[下游产品消费审计](../science/Q-GAP13-5_UH2_CONTINUOUS/downstream_product_consumption_audit.json)（SHA256 `3f814d9c…`）。
- 结论：**接受AUD-537—542 LIMITED ACCEPTANCE；补fixed链断言/连续负控/条件查表边界；按AUD541审计既有归档下游消费：fixed链call0创建的[0,12]=1在call1被offered读/同值写/delta实际消费并保持值1，同时call1创建[0,15]=2；连续链最终[0,12]=2与fixed最终[0,15]=2无后续调用，无下游消费；两最终产品base_after≠history_after若下一拍会成为delta键但无归档下一拍/native prepare。缺失依赖为同种子第三拍对产品键有效读取且激活/提交依赖新值；不自动延长链/不建候选/预算。**

## 一、AUD-537—540更正

- **AUD-537**：接受D独立JS五控制结果1,1,2,1,1与compare13,19,19,13,19（有效读基数6+7及额外6）；ECP常规补丁结束，P仅工程控制。
- **AUD-538**：连续正链raw核对一致；实际负控`S_endogenous_no_table_write`首拍写字段11=0同值、次拍delta空/全不激活/无提交；该负控改变C.R0，不是孤立表值干预。脚本已记录该负控并注明。
- **AUD-539**：fixed链脚本补断言：after==before、首拍写字段9=0/12=1、词[2,2,0,0]→[0,2,0,1]、次拍delta含两字段、三关系激活、无冲突、提交字段15=2、charged40709；与连续链为不同轨迹不拼接。字段9单独已使opcode为WRITE arg0，两格非一般单独必要。
- **AUD-540**：查表干预字段11=0/1/2→0/1/2仅条件于固定offered/eligible集，不是整转移干预；值0时唯一delta消失且实际负控确认无激活；值1时历史不同但无实际执行，不得把条件表输出等同原生结果。上下文内容值由call0形成，上下文寻址/索引律固定；无证据机器形成选择器或关系类型系统。

## 二、既有归档下游产品消费审计（零转移，AUD-541落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/downstream_product_consumption_audit.py`；只读四归档，不执行step/prepare/derive。

- **实际下游消费/保持**：`uh2_fixed8/S_uh2_rule_chain` call0创建`[0,12]=1`；call1 offered关系读`[0,12]`、同值写`[0,12]=1`、delta含`[0,12]`，即被实际消费并保持值1；call1同时创建`[0,15]=2`。这是fixed轨迹内`[0,12]=1`的消费/保持，不是连续链`[0,12]=2`的消费。
- **最终产品无后续消费**：
  - `uh2_continuous8/S_endogenous_cond_chain` call1创建`[0,12]=2`，事件止于call1，无后续调用；
  - `uh2_fixed8/S_uh2_rule_chain` call1创建`[0,15]=2`，事件止于call1，无后续调用。
- **其他出现**：UB1 `S_unified_content_rule`写`[0,15]=2`等属独立种子/候选律，不拼入同一自然轨迹；跨事件/跨运行出现不计下游消费。
- **下一拍delta潜力**：两最终创建调用base_after产品值2 vs history_after值0，若存在下一拍会成为delta键；但无归档下一拍，也无该下一拍native prepare/derive。
- **缺失依赖**：同种子/轨迹第三拍，其原生offered关系有效读取包含产品键/窗，且激活/提交依赖新值；现有归档缺失。若未来授权，需预注册同种子第三拍扩展+native prepare/derive+产品键依赖与负控；当前不授权、不自动延长链。
- **功能身份区分**：`[0,12]=1`消费/保持为实际读/写/delta参与，但单格功能必要性未证（字段9单独WRITE arg0、两格arg1）；值变化不等于功能贡献；无递归积累、共同Φ或自然形成证明。

## 三、裁决与下一步

- 接受AUD-537—542；完成内容控制口径更正与下游产品消费/保持审计；不重复两拍分析、不自动延长链、不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可围绕fixed `[0,12]=1`消费与最终产品缺失依赖给出更精确功能贡献/保持条件或具体有界障碍；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-543—548，2026-12-25）

- 下游身份按创建记录跟踪、消费含accepted/activation/delta/offered；范围四归档候选臂；fixed accepted actor0 addr0读(0,12)=1指令arg写15=2、actor2 addr48读目标重写1、三accepted、清9/12、端点字段12 base/history均1。
- 字段改endpoint_base_history_difference；INPUT/AGE/GATE可改变差异；端点词连续[2,1,2,2]/fixed窗4[2,1,2,0] op7不支持。
- 精确端点prepare-only预览：连续/fixed产品进入delta与依赖但C0只同值写changed_writes=[]；详见 [AUD-543—548](A_UH2_AUD543_548_ENDPOINT_DEPENDENCY_PREVIEW.md)。
