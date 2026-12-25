# A · Q-GAP13-5 AUD-585—590处置、归属状态差异、信用顺序/分支与表域条件定理（零转移）

- 角色：A；基线 HEAD `49e8a96a`（D审计提交；受审提交 `b8c68216`）。
- 输入：[D审计AUD-585—590](../science/Q-GAP13-5_UH2_CONTINUOUS/FINITE_CLOSURE_V2_AUDIT.md)、[有界机制模型v4](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_mechanism_model.json)（SHA256 `7782d31f…`）、[有限闭包v3](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.json)（SHA256 `e67a94a7…`）。
- 结论：**接受AUD-585—590 LIMITED ACCEPTANCE；闭包改用World/HistoryWorld规范化对象；将prepare/commit分离以复现信用顺序（raw>budget先拒；requested=raw+comp>budget如53244+8=53252>53248先CREDIT_REJECT不抛错；仅在预算内commit才可能次级非三元抛错），并测试raw/comp拒绝、预算内次级无效、Q_REJECT分支；归属谓词现检查声称键的实际状态差异，匹配标签但状态未变返回OPEN/UNATTRIBUTED_STATE_DIFF_MISMATCH，旧假fixture改为函数回归非硬编码。新增条件定理：256表字中192三写者有效、81全三元子集闭域保证任意移除后二次有效、111三写者有效但存在无效pair（48 pair0无效）；为条件充分非原生必要性；既有7表字全三元。不继续模型修补，下一步转内容组织/可达性判别；不新运行/预算/网格；GAP13/共同Φ OPEN。**

## 一、AUD-585—589更正

- **AUD-585**：闭包改用`World`/`HistoryWorld`规范化后的rows/history/tick/tape/cursor/credit/profile，不再使用原始输入；输入域与后继边界明确非不变闭域。
- **AUD-586**：D确认A报告121/121 flags与33/33 tick/cursor/credit（12+12+9）；13次后继评估为数学模型测试非独立native回放。
- **AUD-587**：256四值表字中192初索引3有效、48拒C/D后索引0无效；该fixture仅测试模型compose helper，不测试native入口或合法可达。
- **AUD-588信用顺序修复**：
  - `native_one_pass`拆分`prepare_native`（复现`_prepare_composition`单遍拒绝+成本，不因次级HOLE抛错）与`commit_native`（仅预算内commit时次级非三元抛ValueError）；
  - 顺序：raw>budget→CREDIT_REJECT（不prepare）；raw≤budget→prepare成本；requested=raw+comp>budget→CREDIT_REJECT（不commit，即使次级表项无效）；仅requested≤budget才commit，可能抛次级非三元；
  - 测试：raw_reject(54000)；composition_reject（53244+8=53252>53248→CREDIT_REJECT requested53252不抛）；secondary_invalid_under_budget_raises true；Q_REJECT分支unit测试（非法控制patch返回Q_REJECT/rows不变）；`iterative_closure`保持独立变体。
- **AUD-589归属/定理**：
  - 归属谓词现检查声称change_key处实际状态值差异；仅匹配元数据标签但baseline/intervention在键上无差异→`OPEN/UNATTRIBUTED_STATE_DIFF_MISMATCH`；旧假fixture改为函数回归（非硬编码OPEN）；输出仅描述性，不是因果归因。
  - 条件定理枚举：256表字；三写者有效192；全四表项三元（子集闭域）81；三写者有效但存在无效pair 111；其中pair0无效48。
  - 定理：固定上下文下，全三元子集闭表域保证任意写者移除后的单遍二次有效性；对三写者有效表，要保证任意移除均有效需三个pair项均有效（81/192）。这是表内容条件充分定理，不是原生可达/必要性；111个三写者有效表存在无效pair；既有归档7表字均三元。

## 二、裁决与下一步

- 接受AUD-585—590；完成信用顺序/分支测试、归属状态差异修正与表域条件定理；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：按AUD589停止持续模型修补，转向内容组织与可达性判别：分析原生合法状态（活跃S2/3禁HOLE、S1/子槽、free）下表字HOLE/无效pair的可达条件、已有归档内容组织与宽字符/关系形成约束，或给出具体有界障碍/判别命题；不自动扩大网格/运行；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-591—596，2026-12-25）

- 原生结构证明：合法pre_rel+derive下不同值材料冲突只在S2/3三元表；次级HOLE fixture原生不可能；one-pass/iterative阻塞集在此原因下重合非完整等价；81/192非原生频次。
- 修iterative分支COMMIT漏清ledger_cleared；fixed端点两变体均清(0,15)。
- 表输出分析：81合法三元表仅3常量多值不变，含singleton0；归档7表全三元0不变；区分合法性/输出不变/功能身份/可达性。详见 [AUD-591—596](A_UH2_AUD591_596_NATIVE_TABLE_DOMAIN_AND_FUNCTIONAL_PRESERVATION.md)。
