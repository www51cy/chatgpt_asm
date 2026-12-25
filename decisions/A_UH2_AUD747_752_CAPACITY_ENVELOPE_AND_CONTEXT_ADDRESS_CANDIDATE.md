# A · Q-GAP13-5 AUD-747—752因子化限制、容量包络与不同上下文寻址候选D（零转移）

- 角色：A；基线 HEAD `5292cf1c`（D审计；受审提交 `10b04444`）。
- 输入：[D上下文形成整合审计](../science/Q-GAP13-5_UH2_CONTINUOUS/CTX_FORM_CONSOLIDATION_AUDIT.md)、[产品使能v21](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `bc4e6755…`）。
- 结论：**接受AUD-747—752 LIMITED ACCEPTANCE；记录因子化剩余限制；确认CAND-CTX-FORM-1为baseline consolidation非独立候选；计算resources.py容量包络；派生真正不同上下文寻址候选CAND-CTX-ADDR-1并在两个归档冲突见证上做有界判别计算（D被两者拒绝）。零机器转移；无新原生调用/预算/网格/冻结修改；不扩展P0；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-747—749因子化限制与分类

- **747因子化限制**：条件引理已关闭，但prepare在raw credit预检前、无全成员stale read验证、无charged-cost后继；明确not full transition。
- **748聚合确认**：D独立求和47 eligible/36 bundles/66 true comparisons/11 COMMIT-Q-credit flags；未独立重跑66 checks。
- **749 CAND-CTX-FORM-1分类**：显式继承state/derive/effective reads/whole-writer/latent history/cost；无changed transition law、无discriminating witness；分类`BASELINE_CONSOLIDATION_NOT_DISTINCT_CANDIDATE`，不重标为A新候选；既有见证保留原证据边界。

## 二、AUD-750容量包络（resources.py）

- unified23窗；fixed612+latent276=888：
  - ABSENT base 26464/33120/39776，residual 25896/19240/12584；
  - present input base 28512/37216/45920，residual 23848/15144/6440；
  - max scanned windows 23/46/69。
- 3 active+present+69 offers：平均compare allowance ≤6440/69=93.333（composition前）。
- 仅条件预算界，不是物理精化或可达过载证明。

## 三、AUD-751真正不同上下文寻址候选CAND-CTX-ADDR-1

- **显式差异于A**：A材料冲突使用target-field aligned 4-cell material window；CAND-CTX-ADDR-1选择conflicting eligible writers中字典序最小relation instruction word作为冲突表word，再按sorted conflict values索引；其余state/derive/effective-read/whole-writer/atomic/history/resource约束同A；无新字段/host arithmetic/持久索引。
- **有界判别计算**（两个归档冲突见证）：
  - fixed `S_uh2_table_history_trigger`：conflict field10 values[0,1] index0；A表word[2,1,0,0]结果2；D选writers word[0,2,0,2] index0=0→与归档2不符。
  - continuous cond call1：conflict field12 values[1,2] index2；A表word[2,1,2,0]结果2；D选[0,2,0,1] index2=0→与归档2不符。
  - D被两个归档冲突拒绝；A匹配两者；这是有界判别计算，不是普遍不可能性证明。
- 候选D不重标A、不扩展P0、无原生运行；上下文寻址/形成与bounded discovery联合方向保留，但该具体候选失败。

## 四、边界

- 接受AUD-747—752；全部零机器转移/只读归档/纯函数/构造计算；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。


## 后续更正（AUD-753—758，2026-12-25）

- 候选D helper改raw committed_participating；fixed actors1/2 word0202、continuous actors0/1 words0201/0202确认；W1单写者词障碍继承自AUD483-488七冲突，lexicographic为子集，两检查为继承佐证非新障碍；选词成本/effective context未证，仅拒绝exact inheritance非普遍viability；PROJECT_MAP升v0.6 DRAFT并在S01整合推理/反馈链/约束链接/事前理由，待D复核与记忆无关接续。详见 [AUD-753—758](A_UH2_AUD753_758_W1_INHERITED_CONTEXT_ADDRESS_AND_MAP_SYNTHESIS.md)。
