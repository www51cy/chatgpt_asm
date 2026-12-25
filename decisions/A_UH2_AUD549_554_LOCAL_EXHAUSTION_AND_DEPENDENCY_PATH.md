# A · Q-GAP13-5 AUD-549—554处置、端点身份/账本更正与条件局部耗尽/依赖路径分析（零转移）

- 角色：A；基线 HEAD `44fda968`（D审计提交；受审提交 `8736af04`）。
- 输入：[D审计AUD-549—554](../science/Q-GAP13-5_UH2_CONTINUOUS/ENDPOINT_DEPENDENCY_AUDIT.md)、[下游审计v3](../science/Q-GAP13-5_UH2_CONTINUOUS/downstream_product_consumption_audit.json)（SHA256 `7e986225…`）。
- 结论：**接受AUD-549—554 LIMITED ACCEPTANCE；修正prepare-only边界/身份值-epoch-status/完整端点账本/native纯组合等价/触发-供值-选择器角色；条件局部耗尽成立（pre_rel=端点且无进一步物理变化时C0同值写+清唯一delta→rows/history=pre_rel→下一delta空/资格空），但非native第四拍预测或全局吸收态。既有证据：fixed call0普通内容改变创建新依赖路径；精确端点预览无新值/新关系，材料保持≠功能保持≠递归积累；固定律无外部内容变化下端点不产生新依赖路径，不预装目标机制/不强制持续变化。**

## 一、AUD-549—552更正

- **AUD-549**：脚本头/边界改为prepare-only（不step/advance/evolve），不再误称无prepare；创建记录含value/epoch/status；后续消费记录值匹配与epoch/status连续性。fixed `[0,12]=1`消费：later accepted read values [1,1]、value_identity_match true、creation/later epoch-status [1,2]/[1,2] continuity true。
- **AUD-550**：端点预览归档完整phase ledger：profile/tick/cursor/tape/credit/token/active/occupied/releases/gates/base_cost、pre_rel/history/after_input完整行、offered完整及SHA；pre_rel_equals_endpoint_rows=true；native纯组合等价（冻结UB1 `_prepare_composition`/`_compose_ub1`，不step）与ECP C0提交写/费用/status一致（两预览均true）；changed writes相对pre_rel与endpoint均空。
- **AUD-551**：触发/供值/选择器角色明确：
  - 连续产品字段12通过有效窗触发三关系激活；冲突`{1,2}`索引2读字段11=2，不是产品字段12；提交字段11=2/字段12=2均与端点同值。
  - fixed actor0读产品字段15作目标旧值、供值R0=2并重写2；同值写不证明无有用功能；无新值变化预测。
- **AUD-552**：条件局部耗尽：pre_rel=端点且无进一步物理变化时，C0同值写+清唯一delta→rows_out=pre_rel、history_out=pre_rel、下一delta空、条件下一资格空；非native第四拍预测或全局吸收态（input/age/gate、tick、资源、native后继可能不同）。比较changed writes同时相对pre_rel与endpoint，避免端点比较掩盖中间物理变化。

## 二、依赖路径与保持层次分析（零转移，AUD-553落实）

- 既有证据：fixed call0普通内容写改变规则词→call1新offered关系路径；continuous call0内容控制冲突上下文。
- 精确端点prepare-only预览：两产品进入delta/依赖但只同值写/清delta，无新值变化/新关系形成。
- 区分：
  - **材料保持**：产品`[0,12]=2`/`[0,15]=2`在预览同值写后仍留在base。
  - **功能保持**：清唯一delta后条件下一资格为空；材料保持不等于功能保持。
  - **递归积累**：端点预览无新值/新关系，未证递归积累。
- **有界障碍**：固定律且无外部内容变化时，精确端点预览不创建新依赖路径；普通内容在被改变时可创建新路径（既有fixed call0→call1），但无归档证据显示这些端点自维持新路径；不预装目标机制、不强制持续变化、不自动延长链。
- 无新预算/重放/自然运行/冻结改动；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。

## 三、裁决与下一步

- 接受AUD-549—554；完成身份/账本/native纯组合等价/条件局部耗尽与依赖路径层次分析；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据。
- 下一步（零转移）：若继续，可围绕“普通内容在固定律下何时创建新依赖路径/保持有效组织”给出精确条件或有界障碍，不重复端点两拍分析；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-555—560，2026-12-25）

- native纯组合等价扩展至写/组合费/status/rows/history/total cost，仍非native step后继/完整合法。
- 条件耗尽：仅无新外部输入不足，AGE/GATE/内部控制可改变；规则可用性≠当前资格；空资格非功能身份丢失。
- ABA反例：值/epoch/status相等但非连续来源；需不间断来源或功能等价。
- 原生机制比较：M1普通关系写内部实际新路径；M2宽输入外部资源/外部规定函数；M3 GATE归档0事件/40活跃槽trigger_false0无新路径；M4 AGE0释放。详见 [AUD-555—560](A_UH2_AUD555_560_DEPENDENCY_PATH_MECHANISMS.md)。
