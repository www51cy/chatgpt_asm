# A · Q-GAP13-5 AUD-741—746条件因子化引理、缺陷修正与容量上下文候选（零转移）

- 角色：A；基线 HEAD `7431f893`（D审计；受审提交 `2db2af30`）。
- 输入：[D有界因子化审计](../science/Q-GAP13-5_UH2_CONTINUOUS/FACTORIZATION_AUDIT.md)、[产品使能v20](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `d27fd412…`）。
- 结论：**接受AUD-741—746 LIMITED ACCEPTANCE；记录聚合47/36/11与66/66；修正因子化credit/Q/COMMIT清理缺陷；将因子化关闭为条件引理（无资源改进/无新物理能力/无持久索引）；派生容量下内容上下文候选CAND-CTX-FORM-1并确认无超越A的新判别见证。零机器转移；无新原生调用/预算/网格/冻结修改；不扩展P0；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-741—744聚合与条件代数引理

- **741**：ALLOC eligible比较器2关系修正、39068、native保留两delta确认。
- **742聚合**：7+4=11 maps中eligible47（8+39）、distinct write bundles36（7+29）、fewer representatives11、field value-set maps equal11/11、checks66/66；D未独立重放全部checks。
- **743条件代数引理**：有效fresh derived maps下，相同write bundle有相同blocked-key交集；dedup保持per-key value sets（whole-writer rejection/table lookup/composition cost）；eligible成员union effective reads∩delta在COMMIT时保持cleared keys；multiplicity/identity需重建；stale read validation须在分组前；仅为条件代数非完整transition等价。
- **744缺陷修正**：
  - factorized_stage现先查credit、再查Q legality/status，仅COMMIT清history；异常/credit/Q拒绝union空且cleared空；7+4回归status均COMMIT/Q合法/credit内。
  - ALLOC仍扫描全部46 offers；eligible2 distinct bundles2，无代表减少；group union reads197=92+3+102；member0 delta key为potential support非actual clear；actual native clears none；eligible组union reads∩delta等于成员交集并集，inactive成员不能添加delta keys；保留member provenance用于identity；撤回“group union必然过清”声明。

## 二、AUD-745关闭因子化并派生容量上下文候选

- **因子化关闭**：status `CLOSED_AS_CONDITIONAL_LEMMA_NO_OPTIMIZATION_CLAIM`；无资源改进（ALLOC仍39068，grouping overhead未计费）；GATE/AGE invalidation仅声明未独立测试；停止工程等价轮次。
- **内容上下文候选CAND-CTX-FORM-1**：
  - 显式law：state不变；formation继承derive/ordinary content/atomic whole-writer；effective reads/activation=A declared+隐式E+target window；consumption/history native whole-writer/table resolution、仅COMMIT且成员特异effective reads清history；cost base+612+compare+276+composition，per-tick requested≤GRANT，无持久索引。
  - 正既有见证：fixed/US1 P9&P12新读者word；continuous P11上下文输出；widechar外部输入；token49控制重定向。
  - 判别：无超越A的新capability判别见证；B/C/per-key/factorization替代均已有数学阻碍（B损失capability；C被连续target12证伪；per-key原子ALLOC非法；factorization仅条件引理无资源收益）；无P0扩展/原生准入。

## 三、边界

- 接受AUD-741—746；全部零机器转移/只读归档/纯函数/构造快照；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。


## 后续更正（AUD-747—752，2026-12-25）

- 因子化剩余限制记录（prepare-before-credit/no all-member stale/no charged successor/not full transition）；D748确认聚合47/36/66/11；CAND-CTX-FORM-1分类BASELINE_CONSOLIDATION_NOT_DISTINCT_CANDIDATE；容量包络abs/present bases/residuals与3 active avg6440/69=93.333（条件预算界）；CAND-CTX-ADDR-1 relation-word表候选在两归档冲突（fixed table trigger、continuous target12）均给0 vs A/归档2被拒绝；有界计算非不可能证明。详见 [AUD-747—752](A_UH2_AUD747_752_CAPACITY_ENVELOPE_AND_CONTEXT_ADDRESS_CANDIDATE.md)。
