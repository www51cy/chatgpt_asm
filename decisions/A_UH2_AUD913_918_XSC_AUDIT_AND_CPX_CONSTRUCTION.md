# A · Q-GAP13-5 AUD-913—918 XSC修正与CPX-1显式耦合构造（零转移）

- 角色：A；基线 HEAD `64fa3949`（D审计；受审提交 `25192833`）。
- 输入：[D XSC审计](../science/Q-GAP13-5_UH2_CONTINUOUS/XSC1_CROSS_STAGE_AUDIT.md)、[产品使能v49](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `fc548f7dd5305f3ed9c9bd7b5d5bbe3a4e8a541f23e46372f4cf3ef36e6744d8`）。
- 结论：**接受AUD-913—918。GJD 7 persistent-only label仅指full endpoint diff且无lost next triple（如BASE2 mask1差异为parent12非直接child15产品）；joint endpoint predicate收紧为removals lost字段集两两非空不交，实际COM3四行保持4。XSC修正：新增四subset fixed8 raw解码（mask0 2200 op8；mask1 0200 op2 arg0 child absent；mask2 2201 op8；mask3 0201 op2 arg1 self target15 supply2）；both old offers必要性改target-specific lost[0,15]=2+actor0 participant，去除generic/empty vacuity；scope补cost未独立重算/fixed offers alone不足2m/cross-target bundle-blocking-Q-credit排除/3 occurrences non-global lower bound。按D917新建CPX-1显式新耦合构造（非提取）：fixed8基+word0202+live actor2 CHILD517+P0=1/R0=0；5 stages全COMMIT/Q合法≤GRANT无blocked（costs40712/40713/40714/40714/40714）。stage0 old actors maps保持participant，new child2field10 0及field12 2→1；stage1 word0201 parent10 2→0+actor2 LOAD R0 1→2；stage2 actor2 same word0202写field12 value2（1→2，R0 changed）+actor0 word0002 ALLOC empty；stage3无changed；stage4 delta空无participant停止无loop。移除step1 LOAD致step2 changed[]；移除step0 actor2失parent10/word0202；移除step0 actor0失child10。new maps6相对archived sources；actor1 old map preserved steps0-3；actor2 old map保持至step1后R0改变输出值。零转移；无原生/新预算/冻结改/MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-913—916修正

- **913—914**：CTS修正接受；GJD recount7 persistent-only/4 joint endpoint。persistent-only仅指full endpoint差异而无lost next triple（BASE2 mask1差异parent12非直接child15产品）；joint endpoint严格需≥2 removals且各自lost字段集非空两两不交，实际COM3四行满足，无新witness。
- **915**：fixed8 four-subset raw decode：mask0 word2200 op8 unsupported；mask1 word0200 op2 arg0 child absent(CHILD0)；mask2 word2201 op8 unsupported；mask3 word0201 op2 arg1 self target15 supply2；both old writes necessary for focal map fixed context；CI两removal records各失actor0addr0和target15=2。
- **916**：XSC target-specific检查改lost next changed含[0,15]=2与participant[0,0]，不用generic loss或all(empty) vacuity；scope标明cost40696/40709仅报告未独立重算；fixed offers alone不足独立2m；cross-target bundle/blocking/Q/credit排除；三offer occurrences非global lower bound。

## 二、D917 CPX-1显式新耦合构造（新能力，非提取）

**构造**：archived fixed8 call0 pre/history + actor0 word0202（fixed8 fields9-11与continuous field12=2）+ CHILD=517（live actor2 E1/S2）+ P0=1/R0=0；legal；纯relation_stage_model五步，全COMMIT/Q合法/requested≤GRANT/无blocked，costs **40712/40713/40714/40714/40714**；step4 delta空无participant停止，无loop。

**阶段实际新能力**：
- **step0**：old actors1/2 maps保持participants；new actor0 word0202写child actor2 field10 `1→0`；old actor2写actor0 field12 `2→1`，使actor0 word0202→0201。
- **step1**：actor0 word0201写parent field10 `2→0`；actor2 addr0新派生LOAD word2000写actor2 R0 field4 `1→2`；old actors1/2 maps仍保持participants。
- **step2**：actor2 old locus同word0202因R0=2写field12 `1→2`（value2），actor0 word变0002 ALLOC空写无changed；actor1 old map保持，actor2旧map控制改变输出值。
- **step3**：无material changed；**step4**：delta空/无participant停止（非周期）；无forced reader/loop/birth。

**受控移除**：
- 移除step1 actor2 LOAD offer→step2 changed[]（field12 value2丢失），证明跨阶段控制传播LOAD→R0→writer value2 causal。
- 移除step0 old actor2 offer→next parent10/word0202失；移除step0 actor0 offer→失step0 child2field10=0。
- actor1 old map steps0-3均保持participant；relative archived sources new functional maps6。

**意义/边界**：CPX-1为观察坐标组合的纯构造研究性重组，非archive extraction/native/自然谱系；展示word/child/sharedP0R0/LOAD/history/resource耦合与显式多阶段新能力；costs/GRANT/Q仅纯模型检查；new maps非普遍功能类；不强制loop/reader/birth；无common Φ/9b/10证明。

## 三、边界

- 接受AUD-913—918；全程零机器转移；未改冻结U1-R源码/GRANT/冻结基座/旧证据；未请求或消耗新预算；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
