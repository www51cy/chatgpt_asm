# A · Q-GAP13-5 AUD-871—876 基础组合因果保留构造与严格new→further有界阻碍（零转移）

- 角色：A；基线 HEAD `5db469fa`（D审计；受审提交 `6dd37d67`）。
- 输入：[D PDC-1审计](../science/Q-GAP13-5_UH2_CONTINUOUS/PDC1_DEVELOPMENT_AUDIT.md)、[产品使能v42](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `fd668737ff0a79d6fbdc85a260612f5fc0b55f81e980df473a96cfc6bf84456e`）。
- 结论：**接受AUD-871—876。修正JPF旧proof_sketch与scope一致性；PDC窄共存predicate改为“nonempty preserved participant intersection AND nonempty committed changed material set”，独立于writer-match；直接校验fixed8 table_history_trigger raw candidate0：field(0,10) pre1、actor1/2 offers0/1、table word2100 index0 result2→changed1→2且zero matching writers，证明writer-match非必要（不声称raw scene preservation）。continuous check不再要求match；CONS1 computed；BASE1 hardcoded negative移除/标未分类；有限观察非bounded impossibility；S3 stopped live carrier非non-live/recovery possible；blocked key只针对participating writer；fresh availability/restoration不在代码中验证。按D875给出BASE2显式基础组合因果保留构造：old actors1/2 maps step0/1保持participants；old actor2受控移除丢next field15=2 changed与next old participants，其field12 2→1恢复actor0 word0201机制明确；new actor0 child15移除只丢current输出不影响next。并给出严格“new basic map自身导致later changed且old全保留”在已测assets（BASE2/BASE1/CONS1/COM3）中有界阻碍，非普遍/无PDC2/无新坐标变体/无native。零机器转移；无原生/新预算/冻结修改；MAP不例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-871—874修正

- **JPF（871/874）**：移除旧proof_sketch中与修正后不符的writer-match/changed prerequisite必要断言；classification predicate改为窄共存=nonempty preserved participant map intersection AND nonempty committed changed material set，独立于matching writer；matching writer仅descriptive；fresh availability/restoration未在相邻digest代码证明。
- **PDC raw table（873）**：直接读取fixed8 `S_uh2_table_history_trigger` candidate0：field(0,10) pre1；actor1/2 addr48 participants offers0/1；table word[2,1,0,0] index0 result2；actual changed1→2且**zero matching writers**。因此continuous check/PDC不再以writer match作共存必要；raw scene不声称满足preservation，仅作match必要性反例。
- **PDC scope（874）**：S3为stopped live carrier（非non-live），derive blocked但child WRITE p>=48 changed recovery可能；blocked-key条件只约束participating writer非全局无blocked offer；BASE1不再硬编码false/未分类；CONS1由实际changed材料计算；有限asset观察非穷尽bounded impossibility。

## 二、AUD-875 BASE2基础组合因果保留构造

**基础组合**（从whole network既有bases；researcher recombination非native）：
- fixed8 F基：actor0 fields9,10,11=(0,2,0)，P0=6,R0=2；old producers actors1/2 addr48 word0202写9=0/12=1。
- continuous C基：actor0 field12=2 changed值。
- Ming M基：live actor2作为child目标 via CHILD=517=handle(actor2,E1)；无birth/ALLOC/SEAL。

**构造结果（纯relation-stage，cost/credit/Q检查）**：
- stage0 COMMIT requested40712≤GRANT Q合法无blocked；old actors1/2原functional maps保持并participant；actor2写field12 2→1；new actor0 word0202写child actor2 field15=2 changed0→2。
- stage1 COMMIT40709 Q合法无blocked；old actors1/2 maps继续保持并participant；actor0 word因field12变回0201并写own field15=2 changed0→2。
- stage2 COMMIT40709 Q合法；无changed材料；old不再participant；剩余delta actor2 field15，无stage2 reader；不是global stop。

**受控因果验证**：
- **old actor2 offer移除**（保持state/history/其他offers固定）：丢current field12 2→1；丢next delta(0,12)；丢next changed材料field15=2；丢next participants old actors1/2；subset actor0仍经child15同值但无parent15变化；其他offers preserved identity true。机制：old actor2 field12写恢复actor0 word0202→0201，fresh derive next actor0 WRITE field15 changed。→**old function retention（old maps step0/1参与）且old actor2因果促成further productive capability**，非匹配writer/仅co-occurrence。
- **old actor1 offer移除**：无next material差，但history clear差(1,2)，不能称无贡献。
- **new actor0 offer移除**：只丢current child15=2与next delta child15，next parent15仍由old actor2恢复产生；new map被restored0201取代，child15未被消费 → new map非further因果。

## 三、严格new→further新map有界阻碍（非普遍）

对更严格性质“**new basic map自身唯一导致later changed材料输出且old maps全部保留**”，在已测assets：
- **BASE2**：old actor2因果恢复next field15；new child15移除不影响next；new map被restored取代。
- **BASE1**：new addr0/addr12 child15输出冗余；addr36唯一parent15但old maps未keep；无next unique loss。
- **CONS1**：new field10移除丢old next participants/delta但old outputs同值，无changed材料。
- **COM3**：new field9移除丢old restoration changed但属既有周期/外部ZERO0 seed。
故在现有tested assets中该严格new→further性质有界阻碍成立；非结构/普遍不可能、无新坐标变体搜索、无新PDC2、不强制reader/loop/birth/native。

## 四、边界

- BASE2因果证据为回顾性受控offer-removal代数，非native reachability/完整Q-credit重放；old retention只验证报告step0/1；不声称global persistence；92是研究对象非固定设计目标。
- 接受AUD-871—876；零机器转移；无原生/新预算/冻结修改；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
