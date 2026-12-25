# A · Q-GAP13-5 AUD-651—656信用规则纠正、读者/供给分离与组织到组织因果依赖（零转移）

- 角色：A；基线 HEAD `aa8e24c1`（D审计；受审提交 `b42a07b9`）。
- 输入：[D递推与组织审计](../science/Q-GAP13-5_UH2_CONTINUOUS/RECURRENCE_ORGANIZATION_AUDIT.md)、[产品使能v5](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `dad2bcaa…`）。
- 结论：**接受AUD-651—656 LIMITED ACCEPTANCE；纠正先前A对信用的错误解释，分离读者位点/读坐标、供给目标、供给值与激活归因，并按D655开展实际fixed/US1形成路径与连续上下文路径的组织到组织因果依赖分析。零机器转移；无新预算/网格/候选/冻结修改；不预装递推/不证递归累积或全局吸收；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、信用规则纠正（AUD-653）

- **先前A错误**：将多拍cumulative requested与单一GRANT比较当作物理信用极限，并声称条件递推stage2需额外信用。该解释**错误**，现已从报告/结论/文档纠正。
- **原生源码核验**：`bases/U1-R/src/u1r/unified_history_v2.py` SHA256 `1802885a…`，匹配行：
  - `if raw_total > GRANT:`
  - `if requested > GRANT:`
  - `after_inner = HistoryWorld(b._successor(rows, GRANT - charged), h_new)`
  - 规则为每拍raw_total/requested与GRANT比较，后继信用存`GRANT-charged`，不扣除先前剩余信用。
- **归档实证**：连续call0 charged40709、remaining12539；call1 charged40717 > call0 remaining12539，但call1仍COMMIT、remaining12531。证明先前剩余信用不是准入上界。
- **递推含义**：stage2 requested40717<=GRANT53248，按每拍规则信用准入会通过；无需额外信用。模型每阶段记录`successor_credit=GRANT-charged`与`per_tick_requested_within_GRANT`；累积requested/charged仅作为算术和标记，不作为物理信用限制。删除此前“cumulative exceeds GRANT for d1”作为限制的发现，改为`all_stages_per_tick_requested_within_GRANT=true`。
- **实际边界修正**：归档连续call1端点cursor2/tape3（非物理EOF）、tick2、delta12、planned_steps2已耗尽；stage1之后需要**新授权的物理/原生调用**，授权已耗尽，不是物理EOF或信用耗尽；物理阶段可能不同；无第三调用授权。

## 二、读者/供给/激活分离与递推派生（AUD-654）

- **分离字段**：
  - 读者位点/读坐标：`actor,address,kind,word,read_coordinates`（不含写值/写目标）。
  - 供给目标：写字段target集合。
  - 供给值：同读者位点+目标下的写值集合。
  - 激活：归档activation状态/资格变化。
  - 因果来源：归档路径、事件、调用数；实际归档链与条件变体分开。
- **六链分类重算**：
  - fixed8 `S_uh2_rule_chain`与US1 `S_recombine_both`：新增读者位点`actor0 addr0 WRITE word[0,2,0,1] read_coordinates含9,10,11,12`及新增offered供给目标field15→`new_reader_locus_and_new_offered_supply_target`。
  - 连续`S_endogenous_cond_chain`：无新读者位点、无新offered目标、无供给值变化；activation_changed=true，既有目标12由上下文激活→`activation_or_context_change_no_new_reader_target_or_value`。
  - `S_endogenous_no_table_write`、US1 onlyB、US1 onlyC：无新读者/目标/供给值；激活/上下文变化，无新target（控制类）。
  - 旧结构键含写值问题已移除；新分支`existing_reader_locus_new_offered_supply_target`在逻辑上可达（读者位点与目标/值分离）。
- **条件递推读者/目标派生**：不再使用字面`new_reader=False`。逐阶段从实际推导关系计算reader loci、supply targets、supply values；六例d1三阶段均`new_reader_loci_formed=false`、`new_supply_targets_formed=false`、`supply_values_changed_on_existing_locus_target=false`，组合标志由二者OR派生。

## 三、组织到组织因果依赖（AUD-655落实）

- **fixed8**：
  - call0产物fields9/12改变addr0窗口word `[2,2,0,0]`（op8 UNSUPPORTED）→`[0,2,0,1]`（op2 WRITE arg1 self）；word窗口重叠产物fields9,12，新读者位点read_coordinates也包含9,12，并形成新offered目标field15与输出15=2。
  - 类型：`organization_forms_new_reader_locus_and_new_offered_supply_target`。
- **US1 recombine_both**：与fixed同一结构，call0产物fields9/12将word `[2,2,0,0]`→`[0,2,0,1]`，新读者位点actor0 addr0及新目标15；类型相同。
- **连续cond chain**：
  - call0产物field11改变既有窗口word `[2,1,0,0]`→`[2,1,2,0]`（两者均op7 UNSUPPORTED），表选中index2项0→2，activation变化，输出既有target12=2。
  - 无新读者位点、无新offered目标、无供给值变化；类型：`organization_changes_existing_reader_context_or_activation_no_new_locus_or_target`。
- **对比结论**：实际归档显示两种组织到组织依赖：fixed/US1通过产物改写读者位点word/读坐标形成新读者位点+新供给目标；连续路径通过产物改写既有读者上下文/表项/激活而不形成新位点或目标。均为构造归档链有限证据，非自然或递归累积证明。

## 四、AUD-651/652/656边界与裁决

- D652独立11/11投影与本地递推结果一致（v0/v1三阶段、v2两阶段，均收敛(2,2)等历史）；D651模块哈希存在但未独立重算，本报告继续绑定归档/实现模块/原生信用源SHA。
- 接受AUD-651—656；全部工作零机器转移、只读归档/纯函数派生；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算、未运行原生调用/自动网格；MAP无节点或边变化；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：D655方向已启动，可继续对比既有fixed/US1新读者形成与连续上下文路径的组织依赖条件和反证，优先使用实际归档与已有纯函数，不重复固定点枚举，不建重复通用转移平台，不把条件递推变预装循环；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-657—662，2026-12-25）

- 组织依赖连续性补全：word_changed_by_products现强制链接/无中间物理/按产物导出word值连续；反事实prior-word lookup与观测target12提交分开；自写检查含arg1/parity；激活fallback改identity；最终区分派生；新增US1控制、P9&P12形成谓词、连续delta11+值2谓词、普通内容律约束与端点产物未来读者（同事件无归档读者，UNOBSERVED非不可能）。详见 [AUD-657—662](A_UH2_AUD657_662_CONTINUITY_OBSERVED_EFFECT_AND_ORGANIZATION_CONSTRAINTS.md)。
