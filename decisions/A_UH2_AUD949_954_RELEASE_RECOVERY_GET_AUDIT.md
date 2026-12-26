# A · Q-GAP13-5 AUD-949—954 首次缺失释放恢复、真实get审计与聚集/集合纠偏（零转移）

- 角色：A；基线 HEAD `1104ddce`（D v54 release/recovery审计；受审A `86cc7d60`）。
- 输入：[D v54独立审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCE1_V54_RELEASE_RECOVERY_CAUSAL_AUDIT.md)、[产品使能v55](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `31740f0a050d6aca46d9ec8cc9764c20e997bd571e0f995cbe7daebe51e483c8`）。
- 结论：**LIMITED ACCEPTANCE：接受v54确定性/后续区间/集合端点与有限conditional recovery结论。修正文案歧义；新增首次eligible缺失后释放（single old/all-old once）反事实、frozen derive(audit) actual get vs old_only、new-key身份分离及强生产性语义门槛。fixed8单缺失补偿后可恢复但仅具补偿性；联合stage0缺失不能恢复；continuous/BASE2单缺失后不重新参与；CPX无追平；CONS全old仅stage0缺失释放后全等，持续双缺失才暴露history-only。后续/持续生产性旧贡献与recurrent productive renewal仍全negative。零转移；无原生/新预算/冻结改/MAP不例行修订；GAP13/U10/Φ OPEN，9b/10未通过。**

## 一、AUD-949—950 复算与歧义修正

- D在PYTHONHASHSEED17/314两次复算同JSON SHA `1abce0...`；本轮v55两次重跑同SHA `31740f0a050d6aca46d9ec8cc9764c20e997bd571e0f995cbe7daebe51e483c8`；排序保持确定性；未改冻结/旧证据。
- **纠正先前裁决歧义**：从stage1持续抑制全部old maps后完整rows/history相等仅适用 fixed8/continuous/BASE2/CPX（`all_old_maps_from_stage1_complete_state_equal_states`）；**CONS1是例外**（`all_old_maps_from_stage1_history_only_exception_states`：rows equal、H(0,10) baseline0 vs干预2 stages1-3）；先前“CPX/CONS同理”及“全部old-maps全等”错误，撤回该概括。

## 二、AUD-951 首次缺失—释放恢复

逐state/old key首eligible缺失一次后完全解除抑制：
- **fixed8**：121a(actor2)首缺→actor1写(0,9)2→0为stage1 actor2支持；f879(actor1)首缺→actor2写(0,12)0→1为stage1 actor1支持；两键后续阶段1-3可派生、stage1/2参与、endpoint stage3完整rows/history追平；后继(0,15)值2延至stage2；是补偿性恢复非稳态无缺席再产。
- **fixed8 all-old仅stage0缺失后释放**：两键stage1-3可派生但Eff∩delta空、无参与；最终rows/history差各3：材料(0,9),(0,12),(0,15)；单缺失恢复不推出集合缺失恢复。
- **continuous** old9c7f首缺：后续1-3可派生但无参与，recovery None，终点rows差2[(0,11),(0,12)]、history差2。
- **BASE2** old121a首缺：后续1-3可派生无参与，recovery None，终点rows差2[(0,12),(0,15)]、history差3加(2,15)。
- **CPX all-old仅stage0缺失后释放**：未追平，终点rows/history各差1 (0,10)。
- **CONS1 all-old仅stage0缺失后释放**：终点完全等于baseline；仅持续双缺失才暴露历史差异。
- 结论：fixed8有限轨迹具有双向材料激活支援与单缺失补偿，且存在同时缺失有限反例；不称可独立自持的可再生组织，不推广普遍不可恢复。

## 三、AUD-952 实际get读者与new身份

- 使用frozen `relmod.derive(..., audit=tr)` 分离`consumed`(实际get)与`old_only`(读取但非consumed/自动追加target旧值相关)，输出各stage/relation：
  - `consumer_actual_get_consumed_overlap_coords`
  - `consumer_old_only_overlap_coords`
  - `consumer_declared_read_overlap_coords`/`window_epoch...`
- 旧键实际get交叠存在于fixed8/continuous/BASE2/CPX actor2；CPX新键9cc4/b090出现old_only overlap(2,4)@stage1，证实部分declared overlap来自自动追加而非实际get；即使actual get也不等于独立输出因果作用，Eff/declared仅候选证据，非消费/输出证书。
- **new键身份**：new仅relative old-key参与map集合差，不是新形成证明；9个new actual键中4个在stage0已派生：continuous cb55、BASE2 c1b66、CONS1 69278、CPX 9cc4；其余首派生晚于0仍依赖档案前史/外部构造，不认endogenous。分离存在/激活/形成/贡献。

## 四、AUD-953—954 强语义门槛与机制边界

- current `recurrent_productive_renewal_established_states=[]`正确；记录`strong_recurrent_productive_certificate_requires`（后续独立区间完整输出差、actual-get reader+下游反事实、同机制provenance、旧新联合条件）；未来bool true亦非充分证书。
- 机制边界汇总：
  1. 材料产物→相邻真实条件→另一map再激活→下游产出：fixed8单缺失补偿可观察；
  2. 初始支持耗散/全体未激活：fixed8联合缺失后仅可派生无Eff支持/参与，差异保持；
  3. baseline recurrent productive effect：所有5轨迹后续区间零差异。
- 全部干预/集合/首次释放/audit均为COMMIT、Q合法、≤GRANT；未新增构造变体；无原生/新预算/冻结修改；MAP保持v0.6 DRAFT不例行修订；92研究object；GAP13/U10/Φ OPEN，9b/10未通过。
