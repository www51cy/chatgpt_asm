# A · Q-GAP13-5 AUD-925—930 PRC-1补充审计纠偏与联合轨迹约束（零转移）

- 角色：A；基线 HEAD `38839c9e`（D主审计 PRC1 + 补充反例审计；主受审提交 `486347a0`）。
- 输入：[D PRC主审计](../science/Q-GAP13-5_UH2_CONTINUOUS/PRC1_PERSISTENT_REUSE_AUDIT.md)、[D补充审计](../science/Q-GAP13-5_UH2_CONTINUOUS/PRC1_INDEPENDENT_STAGE_COUNTEREXAMPLE_SUPPLEMENT.md)、[产品使能v51](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `376ef6da48357ed543a5e4dfea44473f6f35b40748ef691c8cbdf5195ba53250`）。
- 结论：**接受AUD-925—930（含D补充审计）；完成两项必改：①CPX actor2指标拆分：value2参与steps=2（stage2/3） vs actual material value2 change=1（stage2）；错误顶层检查修正（不再用2当changed）。②冻结history清历史bug：relation_stage_model由eligible改prepared participating；合法负控重建（fixed8 pre patch fields9..16=20002001，H9=H13=1）实测status COMMIT、blocked[[0,4]]、cleared[[0,9]]、H0_13=1（v50曾误清(0,13)/H=2），与frozen统一；旧v50快照保留git。另：writes_match改标target/value co-occurrence非因果；activate intervention horizon未知；PRC改finite-evidence诊断非必要充分定理；逐exact map key轨迹记录（fixed/continuous/Ming/ASCII/BASE2/COM3/CONS）并标明set-level any非individual证书；CPX parent分支独立由COMMIT状态+焦点field12 value2计算非literal；full-chain因果声明移scope边界；stage4仅local quiescence；新增joint retained old+new/consumed trajectory约束（renewal/causal horizon/resources/provenance）与证据状态。零转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、补充审计3—4纠偏

- **actor2指标拆分**：`CPX_actor2_value2_participant_steps=2`（stage2、3），`CPX_actor2_actual_value2_changed_steps=1`（仅stage2 1→2；stage3同值）；顶层check改为分别检2/1，不再简单改阈值。
- **冻结history清历史**：`relation_stage_model` COMMIT后clearing basis改`prepared["participating"]`（而非eligible），与frozen `unified_history_v2.py` committed参与者一致；输出记录`clearing_basis`与count。负控合法state实测：status COMMIT、requested40713、blocked[[0,4]]、cleared[[0,9]]、H[0][13]=1；匹配frozen expected；v50错误负控(cleared(0,13),H13=2)不再出现。旧v50 JSON/源码保留于git历史，未改冻结物理。CPX五阶段及5移除无此差异。
- **Cooccurrence非因果**：`writes_match`更名/标注为target/value cooccurrence；passive零直接changed输出不等于未来causal utility/maintenance为0；actor1无removal轨迹故不证明无因果用途。相同value参与可改history/下游条件；实际贡献需matched intervention horizon/text.

## 二、补充审计5—6 PRC范围与逐map/分支/联合约束

- **逐map轨迹**：lifecycle fixed/continuous/Ming/ASCII、BASE2、CONS按exact functional key逐map给availability/participation/changed_cooccurrence masks与counts；COM3按key per-map eligible/part mask；set-level any明确标为set aggregate非individual证书。CPX actor1 availability5/participant4/cooccurrence0；actor2 old exact participant2，value2 participant2/actual changed1。
- **D860/审计主检查**：父写分支独立性从实际recorded removal status COMMIT+stage2 field12 1→2存在计算；full-chain因果claims单removal不足移入scope声明；R0 delayed catch-at stage2；stage4 local quiescence only非global cycle absence；removal stage0/1 one-based/zero-based标注；LOAD检查target-specific且COMMIT；actor1 exact key；new map occurrences6/distinct4仅相对4源stage外部patch非内源；CHILD517 live actor非birth。
- **PRC定性**：finite-evidence trajectory diagnostic，非必要/充分/global theorem；support intersection+legal resources不足 productive preservation；lack direct changed cooccurrence不排除未来因果维护；same fmap digest不保证 context/read footprint等价；无global permanent loss/accumulation claim。
- **新增joint shared-trajectory constraint**：旧组织exact fresh map保持/参与+新组织distinct realized changed或消费产品后续输出，需同时满足 renewal/read footprint、causal horizon matched intervention+COMMIT endpoint、per-stage finite GRANT/resources、provenance（endogenous/latent/restored/external seed separately）。现有evidence status：fixed8/continuous archived retained old+new; BASE2 old causal restore/new child not causal; CPX actor1 persistent same-value/new control branch external patch; COM3 external periodic; Ming transient HALT；尚无单条记录轨迹满足全部要求（endogenous provenance+full causal horizon），非普遍不可能。

## 三、边界

- D补充核验1/2：v50同实现复现与CPX独立阶段复算LIMITED PASS；本轮修正是分析器/PRC约束纠偏，不是新原生能力或改冻结物理。
- 接受AUD-925—930；零机器转移；未改冻结U1-R源码/GRANT/冻结基座/旧证据；未请求或消耗新预算；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
