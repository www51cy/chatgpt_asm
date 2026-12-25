# A · Q-GAP13-5 AUD-645—650模型字段修正、条件递推与既有生产链对比（零转移）

- 角色：A；基线 HEAD `28741171`（D审计；受审提交 `625ae8db`）。
- 输入：[D可执行因果闭包审计](../science/Q-GAP13-5_UH2_CONTINUOUS/EXECUTABLE_CAUSAL_CLOSURE_AUDIT.md)、[产品使能v4](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `d453687d…`）。
- 结论：**接受AUD-645—650 LIMITED ACCEPTANCE；落实AUD-648模型/比较/源绑定修正，独立复算AUD-647条件递推并与实际端点、物理阶段边界及既有生产链对比。零机器转移；不新运行/预算/网格/候选/冻结修改；递推为条件纯关系阶段数学，不预装循环，不证递归累积/全局吸收/下游复用；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-645—648模型与证据绑定修正

- **输入合法性强制执行**：`relation_stage_model`在`st.legal`检查失败时抛出错误；输出`inputs_legality_enforced=true`，不再仅计算不执行。
- **信用/Q顺序与费用区分**：`q_legal`初值改为None，仅在raw<=GRANT且requested<=GRANT后执行提交并检查`st.legal`时记录bool与`q_legal_checked=true`；raw拒绝或requested拒绝时`q_legal_checked=false`。分别记录`requested_cost`、`charged_cost`、`compare_charged`、`composition_cost_requested`、`composition_cost_charged`；信用拒绝时charged=base+history_fixed+latent且compare_charged=false、comp_charged=0。
- **支持计算时点**：support/eligible仅在raw<=GRANT后计算，记录`support_computed`；raw拒绝时为空且不声称支持。
- **实现模块源绑定**：结果新增`implementation_module_sources`，对运行时实际加载的8个u1r模块（`u1r`、`state`、`relations`、`resources`、`physics`、`transition`、`observe`、`combination_v1`）绑定相对路径与SHA256；归档`FILES`新增`continuous_prereg`并全部绑定哈希。
- **归档比较补全**：四个固定/连续归档调用新增完整`rows_out_full_equal`（对比归档`image.world.base.rows`）与`accepted_identities_equal`（模型独立eligible关系字典对比归档accepted完整关系）；保留delta/support/offered/committed_writes/relation_changes/完整history_after/lookups/requested/charged/compare/status检查。四个调用全部通过。
- **范围边界**：不将当前纯阶段夹具推广为一般闭包接受；不建重复通用转移平台，继续复用既有纯函数与已验证夹具；六例COMMIT夹具不受拒绝路径修正影响。

## 二、条件关系阶段递推（AUD-647落实）

- **构造域**：源自连续归档call1关系阶段六例变体；每阶段以上一阶段`rows_out`/`history_after`作为下一纯关系阶段pre_rel边界，显式保持物理input/age/gate阶段不变、同一native offered结构、unified/tick/token ABSENT/活动槽固定；每阶段条件于合法关系阶段与充足信用。非归档原生调用。
- **d=1递推结果**：
  - stage1后剩余delta：v0 `{11}`、v1 `{11,12}`、v2 `{12}`，均在target window 9..12内。
  - stage2三例均3 eligible，selected table index2结果=2，committed writes含`11=2,12=2`。
  - v0与v1在stage2产生新target12改变（0→2 / 1→2）；v2 stage2为同值写入无改变。
  - stage2后delta：v0/v1保留新`{12}`，v2空。v0/v1执行stage3同值写入并清除delta12；三例最终收敛到rows fields11=2,12=2且history同处相等、post-delta空。
  - d=0三例stage1已0 eligible无写无delta，局部不活跃，不递推。
  - 所有阶段offered结构身份与stage1/归档一致；无新读者、无新offered写目标形成；仅上下文/激活/历史清除与固定点收敛。
  - 每阶段独立费用raw40709/requested40717；d1累积requested 81434（v2两阶段）或122151（v0/v1三阶段）超过单一GRANT 53248，故明确依赖“充足信用”条件，不声称实际预算内运行。
- **实际端点与物理阶段边界对比**：
  - 实际归档连续call1等于v2,d1 stage1：after rows fields11,12=[2,2]、history=[2,0]、post-step delta `{12}`，模型全匹配归档rows/history。
  - 归档planned_steps=2已耗尽、candidate calls=2、cursor=2、tape长度3、tick=2、credit=12531；stage2 raw成本40709>剩余credit12531，故信用不足；归档无input/gate/age改变。
  - 因此归档stage1之后的递推需要额外充足信用与越过planned_steps的新物理/原生调用；未归档、未授权；实际端点不能用作原生递推证据。

## 三、与既有生产链比较（AUD-649落实）

- **fixed8 `S_uh2_rule_chain`**：call1新增结构offered关系`actor0 addr0 WRITE [0,15]=2`且新增offered写目标field15→**新结构读者+新offered供给目标**。
- **US1 `S_recombine_both`**：同样新增`actor0 addr0 WRITE [0,15]=2`及新offered目标15→新结构读者+新offered供给目标；onlyB/onlyC无新读者/目标/材料改变。
- **连续`S_endogenous_cond_chain`**：offered结构身份不变、无新offered写目标；既有offered目标12由上下文/表项激活变为accepted（新accepted目标12非新offered供给路径）→**上下文/资格改变，无新读者或新offered供给目标**。
- **连续`S_endogenous_no_table_write`**：call1无accepted、无relation change→无新读者/目标/材料改变（不活跃）。
- **条件递推六例**：无新结构读者/新offered目标，仅上下文与同目标写入，收敛固定点；不把观察到的补依赖当作预装递推。
- **widechar**：单拍外部token源，非内部产品链；跨拍补依赖未观察非不可能。

## 四、裁决、边界与下一步

- 接受AUD-645—650；完成模型语义修正、模块源绑定、完整rows/identities归档比对、条件递推和既有链对比；全部为零转移只读归档/纯函数派生。
- 未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用或自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可继续利用既有纯关系阶段与归档链，对比fixed/US1新读者形成条件与连续上下文补依赖条件，区分为何形成新读/供给路径与仅固定点收敛；不机械重复六例、不建重复通用转移模型、不把条件递推变为预装循环；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 重要更正（AUD-651—656，2026-12-25）

- 本裁决中“累积费用超过单一GRANT → stage2需要额外信用/充足信用假设”的解释**错误**。原生`unified_history_v2.py`每拍比较raw_total/requested与GRANT并存`GRANT-charged`，不扣先前剩余信用；归档call0/call1剩余12539/12531且call1 charged40717>12539仍提交。stage2 requested40717<=GRANT，准入会通过；归档stage1之后缺的是新授权调用（planned_steps2耗尽，cursor2/tape3非EOF），不是信用。详见 [AUD-651—656](A_UH2_AUD651_656_CREDIT_RULE_READER_SUPPLY_SEPARATION_AND_ORGANIZATION.md)。
