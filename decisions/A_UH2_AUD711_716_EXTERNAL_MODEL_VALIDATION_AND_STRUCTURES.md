# A · Q-GAP13-5 AUD-711—716映射修正、外部依赖模型验证与组合结构比较（零转移）

- 角色：A；基线 HEAD `8640f93a`（D审计；受审提交 `89cb0220`）。
- 输入：[D统一组织依赖审计](../science/Q-GAP13-5_UH2_CONTINUOUS/UNIFIED_ORGANIZATION_DEPENDENCY_AUDIT.md)、[产品使能v15](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `22e43989…`）。
- 结论：**接受AUD-711—716 LIMITED ACCEPTANCE；修正AUD-713映射与标签、AUD-714可证伪性表述；按AUD-715构造由实际maps出发的可执行外部依赖映射，验证7个held-out现有归档调用，派生SC-1..SC-5结构反例并比较两种显式组合结构A/B。零机器转移；无新原生调用/预算/网格/候选/冻结修改；不扩展P0、不预装依赖评估器；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-711—714确认与修正

- **711/712**：六层与五案例30/30条目保留；fixed8成本40696/40709、union fields9=0,12=1→+15=2；continuous成本40709/40717、union11=2→11=2,12=2匹配；provenance分离。
- **AUD713映射缺陷修正**：
  - `widechar_external_tokens.productive_output.token65_material_control`改为直接引用`counterfactual_token_cases` token65：material changed writes `[0,11],[0,12]`（2项）、control changed `[2,4]`（1项）；不再误用token49数据。
  - `token49_actual_history_credit`改名`token49_counterfactual_history_credit_not_native_commit`，明确条件反事实非原生commit。
  - US1 competition改为实际归档`S_recombine_both` call1 offered/accepted身份、accepted writes、write targets disjoint记录；activation-law comparison单列。
- **AUD714可证伪性修正**：
  - fixed exact word claim：预测P9&P12产生exact word`[0,2,0,1]`，干预恢复field9或12单独即失配；范围限于exact word formation claim，非普遍功能形成必要性。
  - continuous context claim：预测target12 exact output2 iff delta11且selected value2；干预d0→0、v0/1→0/1。
  - token49 redirected production：预测当前P0=4固定其他支持时条件后继含field13=1；delta15必要性仅限normalized P0=4 history且固定其他支持（baseline P0=4支持{2,15}，单独移除15不必然禁用；P0=3/history4产生field12=1）。删除“P0 not4 or delta15 absent”一般失败表述。
  - future consumption：不以未来观察本身为反证；需指定预测输出与干预（如P0=3恢复field12读，或授权未来token产生不同输出）；当前EOF/tick UNAVAILABLE/UNOBSERVED非否定功能证明。
  - external input/GATE claims：以source/provenance mismatch或ROM/GATE不匹配干预证伪；不拼接widechar/E5历史。

## 二、AUD-715可执行外部依赖映射、held-out验证、反例与结构比较

- **可执行外部依赖映射**：由实际归档`pre_rel`/`history_before`与derive maps生成value maps、activation support/delta、competition blocked/lookups/union、consumption cleared/retained/history_after、provenance；非动态预装评估器、无P0扩展、无原生调用。
- **held-out现有归档验证**：7个调用全部匹配：fixed8 `S_uh2_latent_retain` call0、`S_uh2_table_history_trigger` call0；continuous8 `S_endogenous_no_table_write` call0/1；widechar6 `S_wide_absent_control`/`S_wide_ascii_A`/`S_wide_unicode_ming` call0（widechar外部token已在pre_rel应用，未原生调用）。
- **结构反例SC-1..SC-5**：
  - SC-1：declared-only支持不足；normalized P0=4 WRITE48 declared `{2}`→decision false，effective `{15}`→decision true，遗漏field13写。
  - SC-2：union target/value匹配非因果；移除新LOAD同union；移除对立LOAD改R0=2；移除两值2提供者改R0=1。
  - SC-3：新reader locus/target非必要/充分；continuous productive target12=2无新locus/target；fixed新locus/target但无归档未来读者。
  - SC-4：support包含非必要性；fixed/US1新读者D9 OR D12；9个empty-write ALLOC offered永不eligible。
  - SC-5：protocol accepted身份≠实际participant/因果贡献；token49 eligible13/participants4/blocked9。
- **显式组合结构A/B（共同capability/resource contracts）**：
  - A = 冻结effective target-window activation；B = declared-read-only activation（其余state/derive/table/conflict/history/resource公式相同；仅effective read domain不同）。
  - 判别见证：fixed activation counts A 0/3/3/3 vs B 0/2/2/3；normalized P0=4 WRITE48 A support`{15}`且union含field13=1 vs B support空且union不含field13。
  - 资源：successor compare costs A 256/256/255/255 vs B 247/247/246/246；B declared-only eligible 11/8/8/11；两者均满足当前GRANT费用界（B按declared compare计算）；共同资源公式，无cell-count比较。
  - 可证伪可达性：A匹配冻结源码`_effective_reads`；B为结构替代非当前法；判别预测为normalized P0=4 WRITE48 eligibility/field13写。
  - 不预装评估器、不扩展P0、不原生运行。

## 三、裁决与边界

- 接受AUD-711—716；全部零机器转移/只读归档/纯函数；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：可在A/B结构比较与held-out映射上继续细化可证伪预测或验证其他既有归档，但不扩展P0、不预装依赖评估器、不拼接外部历史；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-717—722，2026-12-25）

- 复用归档验证非盲held-out（7调用复用relation_stage_model，raw committed7/7，eligible0/2/1/0/0/3/2，union sizes0/1/1/0/0/104/104，210 pairs）。B契约明确激活排除epoch/compare与history含epoch，epoch-only A13/B0/B+E13；B四例union/req40911/40911/40910/40910/legal/credit全；七快照B committed6/7、history5/7、Qcredit7/7、capability losses2；SC1-3修正；结构C min-value material conflict连续target12表2 vs C1被归档证伪；token49 successor无target12冲突。详见 [AUD-717—722](A_UH2_AUD717_722_B_FULL_EPOCH_AND_STRUCTURE_C.md)。
