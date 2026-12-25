# A · Q-GAP13-5 AUD-657—662连续性、观测效应与组织约束整合（零转移）

- 角色：A；基线 HEAD `9ff90366`（D审计；受审提交 `37eb6fac`）。
- 输入：[D组织依赖审计](../science/Q-GAP13-5_UH2_CONTINUOUS/ORGANIZATION_DEPENDENCY_AUDIT.md)、[产品使能v6](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `b833a7ae…`）。
- 结论：**接受AUD-657—662 LIMITED ACCEPTANCE；落实AUD-660连续性/反事实与观测分离/自写parity/激活身份/派生区分修正，整合AUD-661既有形成与上下文证据为普通内容组合候选律约束和显式组织到组织依赖。零机器转移；停止重复普查；无新运行/预算/网格/候选/冻结修改；不预装递推、不拼接归档；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-657—659确认与边界

- 接受AUD-657信用纠正与读者/供给/激活分离。
- D独立抽取fixed、US1 both、连续三链链接全部匹配且无中间input/gate/age；fixed/US1 call0产物fields9 `2→0`、field12 `0→1`，offered reader loci 2→3新增actor0 addr0 WRITE，call1实际field15 `0→2`；连续同三loci、call1实际field12 `0→2`。
- US1 both/onlyB/onlyC原文控制：addr0窗口word分别`[0,2,0,1]`、`[0,2,0,0]`、`[2,2,0,1]`；仅both新增actor0 addr0读者，读坐标8字段含9..12、写target15=2、仅both实际target15改变。该控制是归档联合形成对照，不是独立自然谱系；fixed与US1重复相同局部形成模式，不是两个不同机制。

## 二、AUD-660修正

- **连续性强制（word_changed_by_products）**：不再只用重叠；现要求`after==before`链接、无中间input/gate/age、按call0 word与call0产物字段精确导出expected call1 word并与实际call1 word相等。三链`word_continuity_holds=true`、`word_changed_by_products=true`。
- **反事实与观测分离**：保留`counterfactual_prior_word_value_at_call1_table_index=0`仅作反事实查表；另记录观测`call0_target12_commits=[]`、`call1_target12_commits=[field12 0→2]`、`call1_actual_conflict_lookup_result=2`，`observed_target12_commit_changed=true`。不再用先前word在当前index值冒充先前实际输出；连续call0无target12提交。
- **自写flag**：不仅检查kind，还检查`arg==1`与`arg_parity==1`；fixed/US1 call1 addr0 word解码为op2 WRITE arg1 parity1（child无需），新读者detail的`decoded_as_WRITE_arg1_self=true`。
- **激活fallback**：chain_summary与org_dependency_summary在activation缺失时改比较accepted完整identity集合，不再比较accepted计数。
- **最终区分派生**：`organization_to_organization_dependency_distinguishes_locus_formation_from_context_change`不再字面True，由fixed/US1/连续各自组织类型、观测产出效应及实际字段逻辑与派生。

## 三、条件谓词与普通内容候选律约束（AUD-660/661）

- **fixed/US1形成谓词P9 AND P12**：call0 word `[2,2,0,0]`；仅P9（field9 2→0）得`[0,2,0,0]`≠call1；仅P12（field12 0→1）得`[2,2,0,1]`≠call1；P9且P12得`[0,2,0,1]`=call1。fixed/US1均`both_P9_P12_required_for_exact_call1_word=true`，恰变换为self WRITE arg1。
- **激活与形成分离**：fixed子集empty0、{9}3、{12}3、{9,12}3→整体激活支持冗余；fixed与US1新读者关系归档activation支持键均含{9,12}→新读者激活需两者（与fixed其他关系冗余不同）；US1 onlyB/C无新读者。
- **连续上下文输出谓词**：delta11是正输出的必要条件（d=0均输出0）；精确输出2仅在(d=1,v=2)（`exact2_cases=[[2,1]]`）；需delta11且选中值2。该上下文生产性输出在无新读者locus、无新offered目标、无供给值变化下观测发生（target12 `0→2`），故新读者/新目标是上下文变化的非必要条件。
- **结构非充分性**：新读者locus/target结构只是结构证据；生产性贡献声明须观测提交效应与provenance。fixed/US1/连续三链均有观测提交变化及归档来源；报告未把单纯结构当生产性证据。
- **候选普通内容组合律约束**（均`holds=true`）：
  - OCC-C1 材料内容可编码关系word并同时作为有效读/窗口内容，角色不固定。
  - OCC-C2 形成谓词与激活支持分离：精确新读者word需P9与P12，fixed激活任一键足够，US1新读者激活支持双键。
  - OCC-C3 上下文生产性变化可无新读者locus或新offered供给target。
  - OCC-C4 生产性claim需观测commit效应与provenance；结构本身不足。
  - OCC-C5 端点产物15/12在同事件无已观测未来读者；条件递推12无新读者；缺席非不可能且不拼接归档。

## 四、显式组织到组织依赖与端点产物未来读者（AUD-661）

- **fixed8与US1 both（同一局部模式）**：material=P9(2→0)&P12(0→1)形成word `[0,2,0,1]`新读者；activation=fixed整体任一键足够但新读者关系archive支持双键、US1新读者支持双键；supply=新actor0 addr0读者+新offered目标15；commit=call1观测field15 `0→2`（call0无）；future reader of15：同事件calls=2无下一归档调用，`future_reader_observed_in_archive=false`，状态UNOBSERVED/NOT_ARCHIVED，不拼接其他归档，缺席非不可能。
- **continuous**：material=field11(0→2)改变既有window word与表项；activation=delta11支持三关系且精确输出2需delta11+v2；supply=同三reader loci、target12已offered但由上下文变为accepted，无新offered目标/值；commit=call1观测target12 `0→2`、call0无target12提交，反事实prior-word查表值0与观测输出2分开；future reader of12：同事件无下一归档调用，条件递推stage2同值并清除delta12且无新读者，`future_reader_observed_in_archive=false`，状态UNOBSERVED/NOT_ARCHIVED；不预装递推、不拼接归档。

## 五、裁决与边界

- 接受AUD-657—662；完成修正、谓词分离、普通内容律约束整合与显式组织到组织依赖；停止重复普查。
- 零机器转移；未新建候选或UH-3、未改冻结/旧入口/GRANT/旧证据、未申请或消耗预算/新原生调用/自动网格；MAP无节点或边变化；无证据端点产物形成进一步不同组织；GAP-13/U10/共同Φ OPEN；9b/10未通过。
- 下一步（零转移）：D661方向已整合，可继续以既有形成/上下文证伪或细化普通内容组合候选律约束（只使用已有实际归档与纯函数，不重复链普查、不拼接归档、不预装递推）；任何新候选/实验须新预注册+独立D准入+用户明确授权。


## 后续更正（AUD-663—668，2026-12-25）

- fixed/US1新读者激活并非需both keys：US1 reads∩delta子集0,2,2,3；UH2有效窗口0,3,3,3；新读者在{9}/{12}单键均激活，激活谓词D9 OR D12，形成仍需P9 AND P12；US1与UH2非同一定律。OCC改为有界见证/证据准则非普遍律；C4材料改变非普遍必需；C5证据边界。新增端点15/12冻结相位纯闭包：fixed/continuous各一步可达既有读者读取清除同值写路径，随后EOF/tick模型边界阻塞；widechar/gate独立不拼接。详见 [AUD-663—668](A_UH2_AUD663_668_ACTIVATION_OR_AND_ENDPOINT_CLOSURE.md)。
