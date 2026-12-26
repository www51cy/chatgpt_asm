# A · Q-GAP13-5 AUD-931—936 PRC v51回归确认与CPX联合端点（零转移）

- 角色：A；基线 HEAD `eae2c855`（D v51纠偏/243-case回归审计；受审提交 `b652c188`）。
- 输入：[D v51纠偏回归审计](../science/Q-GAP13-5_UH2_CONTINUOUS/PRC1_V51_CORRECTION_REGRESSION_AUDIT.md)、[补充审计](../science/Q-GAP13-5_UH2_CONTINUOUS/PRC1_INDEPENDENT_STAGE_COUNTEREXAMPLE_SUPPLEMENT.md)、[产品使能v52](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `8958a7ef88c4ec1823749ea62746e5377931145e342cc5aefeaf11d87cdf9b84`）。
- 结论：**接受AUD-931—936。确认v51纠偏已通过D检验：独立重构v51 JSON SHA一致、输入/模块hash16/16、native entry禁止0调用、五PRC summary true、actor2 2/1 predicate修复；D 243-case frozen committed clearing回归243/243匹配、65 blocked、旧eligible公式58例history/clear偏差。按D提示继承更强delayed focal recovery：LOAD移除后stage2 parent12=1、stage3 field12 1→2延迟恢复、stage4仍有delta(0,12)和2参与者≠baseline local quiescence。新增显式old/new端点：old actor1 stage0移除后stage2 focal field12=2仍生成且old map在stage1-3 renew；new LOAD stage1移除立即失value2、stage3 delayed恢复、old actor1 stage2在/stage3 gap/stage4返回；所有continuation COMMIT/Q合法/≤GRANT。CPX联合轨迹满足有限horizon old preservation/renewal+new independent/延迟productive formation端点；provenance外部patch非内源、无global horizon/必要充分/普遍定理。PRC保留finite diagnostic、cooccurrence非因果、per-map/set-level区分、support+legal非充分、zero cooccurrence不排除未来维护；joint status更新。零转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、D v51回归确认

- D独立复现：v51 PY `3c8c0f...`/JSON `376ef6...`（对应受审b652c188）；输入/modules16/16；profile guard native step/prepare/physical/advance/evolve 0调用；JSON重生同SHA；PRC五项summary true含原false actor2 predicate；无关false flags未升级。
- 独立CPX五阶段/五移除四字段匹配；actor2 value2参与stages2/3、actual change仅stage2；actor1 availability5/participant4；per-map14/14；negative control committed clear `[[0,9]]`,H13=1匹配frozen；旧v50 eligible-only错误快照保留。
- 新243-case clearing sweep：243 legal/COMMIT，status/requested cost/rows/history/cleared/committed count 243/243匹配；65 blocked；旧eligible-clearing公式在58例改变clear/history；0 mismatch/0 forbidden entries。该回归有限targeted，非完整Q/credit/physical证明。我们不改写D证据，记录其SHA。

## 二、CPX更强delayed focal recovery与old/new显式端点

**continuation fields**：每个removal现序列化后续3 stage的status/Q合法/requested cost/delta/changed material/participants/actor1 exact availability/word/R0。  
- **new endpoint：移除stage1 actor2 LOAD offer**：
  - immediate stage2 changed材料空（focal field12 value2丢失），R0=2；
  - stage3 `field12 1→2` 实际delayed恢复（非永久loss）；
  - stage4仍有delta `(0,12)` 且2参与者，不同于baseline stage4空delta/无参与者local quiescence；
  - old actor1 participant stage2存在、stage3 gap、stage4返回（renewal after gap）。
- **old endpoint：移除stage0 actor1 offer**：
  - stage2 focal field12 `1→2` 仍发生（new independent productive formation存活）；
  - old actor1 exact map在stage1-3重新derive并participant（absent stage0→renewal）；old removal改变next delta/R0 chain，支持same-value participation有history/downstream causal maintenance而非仅output cooccurrence。
- **resource/legal**：所有removal continuations COMMIT/Q合法/requested≤GRANT/无blocked；baseline stages costs40712/40713/40714/40714/40714≤GRANT。
- **joint constraint status**：CPX固定law构造轨迹在有限horizon及显式old/new移除端点下满足old preservation/renewal与新独立/延迟productive formation；但输入为外部研究patch非内源形成，周期/长horizon普遍必要性未证，无single endogenous recorded trajectory全部满足；joint requirement仍为design constraint非必要充分定理。

## 三、PRC范围保持

- actor2 split metric 2 participant/1 actual changed；writes_match只cooccurrence，不证明causal；actor1 zero direct changed cooccurrence不排除history/downstream维护（old removal端点显示影响）。
- exact per-map tracks（fixed/continuous/Ming/ASCII/BASE2/CONS1/COM3）与set-level any标明非individual证书；context-sensitive functional equivalence不在本关系阶段证明；COM3 periodic external seed、Ming S3阻断/child未birth、CPX local quiescence均有限。
- PRC finite-evidence diagnostic，非global necessary/sufficient；support+legal资源不足productive preservation；actual contribution需matched intervention horizon；无global permanent loss/accumulation claim。

## 四、边界

- 接受D v51回归与补充审计；零机器转移；无原生运行/新预算/冻结修改；旧证据、frozen law/ROM保持；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
