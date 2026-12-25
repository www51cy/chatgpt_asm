# A · Q-GAP13-5 AUD-735—740候选拒绝确认、ALLOC会计与有界精确因子化（零转移）

- 角色：A；基线 HEAD `e123a341`（D审计；受审提交 `e1d860d9`）。
- 输入：[D候选拒绝与扫描瓶颈审计](../science/Q-GAP13-5_UH2_CONTINUOUS/CTX_CAP_REJECTION_AUDIT.md)、[产品使能v19](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `6839f159…`）。
- 结论：**接受AUD-735—740；确认候选拒绝（无普适不可能性）；修正ALLOC原生比较器仅取2个eligible address0关系；记录ALLOC费用/宽度/重复组；完成有界精确因子化回归，确认仅为工程等价优化无新物理能力/无节省/无持久索引；总结容量下内容上下文形成。零机器转移；无新原生调用/预算/网格/冻结修改；不扩展P0；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-735—738候选拒绝与ALLOC会计

- **735**：候选`REJECTED_PER_KEY_IDEA_NOT_ADMITTED`；11测试maps无有用见证，非普遍不可能。
- **736原生比较器修正**：46 ALLOC offers中仅2个eligible（address0 actor0/1，history delta `(0,9),(1,9)`）；此前误传全部46非空offers；两者均得native空union，但比较器已修正为仅eligible2。
- **候选/native历史**：native history保留两个delta；候选per-key清空两个delta；拒绝结论保持。
- **737费用会计**：每ALLOC effective reads109；full scan compare46×110=5060；base33120；fixed612；latent276；requested39068≤GRANT；Q非法独立于credit（credit admitted但Q invalid）。
- **738扫描宽度与重复组**：unified23窗/active slot vs compat11；reservation3×23×256=17664 vs8448差9216；46 offers=2组各23成员，write bundle相同但read窗口23个不同；按writes去重丢失activation provenance；group support须保留成员read并集与成员特异history clearing，不可清全部group reads；无完整会计不声称cost saving。

## 二、AUD-739有界精确因子化与上下文形成

- **算法**：每snapshot派生全部active-slot windows（无持久关系索引）；按相同write bundle分组eligible relations；每bundle一代表参与prepare/conflict/union；保留全部eligible成员effective reads；cleared=参与bundle成员的effective reads∩delta；每物理阶段重算（GATE/AGE使分组失效）。
- **回归**：7 reused snapshots + 4 successors上union/cleared/retained/history/cost与A全匹配；ALLOC快照full/factorized费用均39068、compare5060、无节省；compat宽度reservation差9216保留。
- **工程vs物理**：因子化是工程等价优化，不产生新writes/targets/readers/new physical combination capability；无原生准入。
- **容量下内容上下文形成总结**：既有fixed/US1 P9&P12新读者、continuous P11上下文、widechar外部输入、token49控制重定向；容量约束为per-tick credit、effective-read compare成本、scan reservation；无新实验/P0扩展/原生运行。

## 三、边界

- 接受AUD-735—740；全部零机器转移/只读归档/纯函数/构造快照；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。


## 后续更正（AUD-741—746，2026-12-25）

- 聚合47/36/11、66/66；条件代数引理记录；factorized_stage修正credit/Q/COMMIT清理（异常/拒绝清空）；ALLOC全46扫描eligible2 bundles2无减少；group reads197、potential support非actual clear、native清none、撤回过清声明；因子化关闭无资源收益/无新物理能力；容量上下文候选CAND-CTX-FORM-1 consolidates既有fixed/US1/continuous/widechar/token49，无超越A新见证；B/C/per-key/factorization阻碍记录。详见 [AUD-741—746](A_UH2_AUD741_746_FACTORIZATION_LEMMA_AND_CONTEXT_CANDIDATE.md)。
