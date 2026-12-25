# A · Q-GAP13-5 AUD-573—578处置、假因果谓词拒绝与有界有限状态闭包模型（零转移）

- 角色：A；基线 HEAD `612f9970`（D审计提交；受审提交 `4a9d1fe0`）。
- 输入：[D审计AUD-573—578](../science/Q-GAP13-5_UH2_CONTINUOUS/BOUNDED_MECHANISM_MODEL_AUDIT.md)、[有界机制模型v2](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_mechanism_model.json)（SHA256 `c5969569…`）、[有界有限闭包模型](../science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.json)（SHA256 `bfd3f517…`）。
- 结论：**接受AUD-573—578 LIMITED ACCEPTANCE；拒绝旧productive_contribution假YES（change_key(0,12)不在delta，rel激活经上下文(0,15)，change_value未用、无commit比较），改为OPEN/NOT_ESTABLISHED且不证无供值贡献；补provenance需完整phase ledger/身份连续、signature非完整功能身份边界。按AUD577实现有界有限状态闭包：delta由base/history导出、关系由内容derive、纯physics INPUT/AGE/GATE、resources费用、迭代拒绝闭包、合法commit/history后继/tick-cursor-credit；在归档fixed/continuous/widechar种子11次候选调用测试全部一致；对fixed端点做指定观测配对干预（delta(0,15)去除→合格1→0、提交/清除消失，词可用性保持）。不新运行/不扩网格/不安装评测为机器目标；GAP13/共同Φ OPEN。**

## 一、AUD-573—576更正

- **AUD-573**：provenance实际检查中间改变写与消费调用物理阶段已存在；仍需完整phase ledger与身份连续，不能仅由“未记录事件/记录为空”证明无物理变化；本模型测试为有限归档范围。
- **AUD-574**：关系signature(actor,address,kind,writes)不含read依赖、含write值，仅新边/激活比较身份，不是完整关系或功能身份；维持此边界。
- **AUD-575**：旧有界机制模型仅谓词骨架，初始fixtures供关系与delta独立于word/base/history，无形成推导/状态不变量，credit未用、无资源/历史/输入/GATE/AGE/后继实现，见证映射硬编码；不作为统一可执行机制模型；已由本闭包模型扩展，旧脚本修正假谓词。
- **AUD-576假因果谓词拒绝**：旧`productive_contribution`在fixture change_key(0,12)、delta(0,15)、rel_fixed reads(0,9),(0,12)、ctx(0,13..16)返回YES，但(0,12)不在delta；激活通过ctx(0,15)已成立，去除(0,12)仍激活；change_value未用、无commit/结果比较。已拒绝该YES，改标OPEN/NOT_ESTABLISHED；这是拒绝错误证明，不是证明供值贡献不可能。无下一关系时OPEN仅对指定下游问题；同值保持也可能有生产性贡献。新谓词要求指定配对干预与指定观测差异。

## 二、有界有限状态闭包模型（零转移，AUD-577落实）

脚本：`science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.py`；结果：`bounded_finite_closure.json`；不调用`step_uh2`/`advance`/`evolve`。

### 2.1 模型语义
- 有限受限域：profile=unified、固定长度3 tape、测试tick≤2、state.legal合法rows/history；不是完整World全域。
- 完整闭包一步：
  1. 纯physics INPUT→AGE→GATE阶段与active/occupied/releases/gates；
  2. 由X内容经`relations.derive`导出offered关系（不再外供关系）；
  3. delta由history与X直接导出；
  4. 有效读取=原生reads∪actor E∪材料写目标对齐4窗；激活=有写且Eff∩delta；
  5. 迭代确定性拒绝闭包（非材料/非三元/非法表项阻塞键）；材料冲突C0窗表查找；
  6. compare/composition费用、base_cost resources、CREDIT_REJECT/Q_REJECT/COMMIT分支、credit更新；
  7. committed清除、`_latent_history`历史后继、tick/cursor后继。

### 2.2 归档证据作为测试（非硬编码输出）
- 在既有归档fixed8、continuous8、widechar6种子/候选调用上运行模型：
  - fixed：S_uh2_latent_retain1、S_uh2_rule_chain2、S_uh2_table_history_trigger1；
  - continuous：S_endogenous_cond_chain2、no_table_write2；
  - widechar：ABSENT1、A1、明1。
- 总计**11次候选调用**逐项一致：status、activation support键/旧新值/决策、committed_writes、cleared、retained、charged_cost、rows_out、history_out全部吻合（`all_archived_tests_match=true`）。这验证模型与既有归档UH2行为对应，不执行新机器拍、不重跑预算。

### 2.3 指定观测配对干预
- 对象：fixed `S_uh2_rule_chain`端点（rows/history_after/tick2/tape/cursor/credit）。
- 指定观测：eligible_count、activation support、committed_writes、cleared、compare/composition/charged。
- 基线（delta(0,15)存在）：eligible_count=1（actor0 addr0），提交`[0,15]=2`同值、清`[0,15]`、compare45/comp0/charged40709。
- 干预（history=base，去除delta）：eligible_count=0、无提交、无清除、compare45/comp0/charged40709；规则词`[0,2,0,1]`仍编码可用。
- 结论：区分**条件可用性**（词可解码）与**可达激活**（需delta）；该干预证明delta是此有限状态下激活/提交/清除的必要条件；不证明供值贡献、一般必要性或冗余联合贡献；同调用贡献与后续复用仍分离。

## 三、裁决与下一步

- 接受AUD-573—578；修复假因果谓词，完成有界有限状态闭包与归档证据测试/配对干预；不将评测谓词安装为机器目标；不建UH-3/新候选源码、不申请或消耗预算、不重跑、不改冻结/旧入口/GRANT/旧证据；GAP-13/U10/共同Φ OPEN；MAP无节点边变化，9b/10未通过。
- 下一步（零转移）：可在该闭包模型上做有限有界判别命题（如必要/冗余联合贡献、same-call vs later reuse、reachable availability 条件）或有界障碍；不自动扩大网格/延长机器拍；任何实际候选/实验须新预注册+独立D准入+用户明确授权。


## 更正（AUD-579—584，2026-12-25）

- productive谓词需显式改变声称key/value；任意干预OPEN/UNATTRIBUTED；旧负fixture人工OPEN非函数回归。
- 闭包补World/HistoryWorld/域校验、tick/cursor/credit检查、native_one_pass默认精确语义与iterative变体；四写者fixture native抛ValueError vs iterative空union COMMIT。
- 配对干预同material输出，仅激活/提交/清除差异；13次模型后继评估非新自然运行。详见 [AUD-579—584](A_UH2_AUD579_584_FINITE_CLOSURE_DIVERGENCE_AND_ATTRIBUTION.md)。
