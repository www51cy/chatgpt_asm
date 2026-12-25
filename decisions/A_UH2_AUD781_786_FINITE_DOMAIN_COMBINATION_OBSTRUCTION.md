# A · Q-GAP13-5 AUD-781—786 整网约束修正与有限域组合阻碍（零转移）

- 角色：A；基线 HEAD `01087343`（D审计；受审提交 `0440de40`）。
- 输入：[D整网约束审计](../science/Q-GAP13-5_UH2_CONTINUOUS/WHOLE_NETWORK_CONSTRAINT_AUDIT.md)、[产品使能v27](../science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.json)（SHA256 `02225e24f34b02017ea22ec52816c6764d6c823c9d2acb3ce536f971a013a7b0`）。
- 结论：**接受AUD-781—786；确认既有因果修正；补齐producer map持久性核验；撤销“整网有界不可能/无新位点即无功能组织”等过强表述并明确有限域边界；实际计算7个归档材料冲突快照上的具体有限域组合阻碍（161条候选规则0条全匹配，现行FCCL-1查表律7/7匹配），明确现有约束下不强制新法。零机器转移；无原生运行/新预算/冻结修改；MAP不做例行修订；GAP13/U10/共同Φ OPEN，9b/10未通过。**

## 一、AUD-781—784修正

- **781既有因果修正确认**：延续AUD-775—780对支持/current-value/原始producer/因果归因的修正，不再把delta坐标、matching pair或旧retention谓词当作因果证明。
- **782原始producer map持久性**：四个需求案例（ABSENT、65、26126、49）中原始producer actors1/2 addr48均保持word `0202`与write maps（actor1写field9=0，actor2写field12=1），**8/8**实例保持；eligibility **6/8**（ABSENT两producer均ineligible，其余3个external case两producer均eligible）；matching changed-output pair **2/8**（仅actor1在token65/26126）；两producer在每个案例的support keys相同（65/26126为9，49为11）。eligibility/matching并集不等于实际individual contribution。
- **783整网表述边界**：
  - 原整网块为字面字典而非可执行构造/不可能性证明；缺观察见证不等同有界不可能，除非定义穷尽域与证明；代码改标`observed_no_witness_not_bounded_impossibility`并记录`bounded_impossibility_proven=false`；descriptive synthesis明确关闭为约束集而非可执行构造/不可能性证明。
  - continuous窄见证无新位点不等于一般无新功能组织；external input在ROOT允许且须明确provenance；既有continuous 3×2 grid是复用证据，不是新配对干预。
  - 构造约束集修正：changed output并非preservation/enabling contribution必要条件；paired value/history干预有用但非普适必要定义。
- **784独立逻辑核验**：原producer map在四需求下保持8/8、eligibility 6/8、matching changed pairs 2/8；仅支持条件性map persistence，不推导必要性或个体贡献；程序化写入`producer_map_persistence_check`与retention findings。

## 二、AUD-785具体有限域组合阻碍（实际计算）

**有限域**：固定四归档中7个same-key材料冲突commit：fixed8 1、continuous8 1、ub1_16 5、widechar6 0。冲突value sets为`(0,1)`结果集合`{1,2}`（同value set在不同pre_rel给不同结果）、`(0,2)`→`{1}`、`(1,2)`→`{2}`；所有7个table word与pre_rel对齐窗口一致，table-index law结果匹配7/7。

穷举候选族并实际计算：

| 候选族 | 穷举域 | 规则数 | 7/7匹配 |
|---|---|---:|---:|
| F0 以conflict value set为输入的固定标量函数 | 3个值集→{0,1,2}全部映射 | 27 | 0 |
| F1 每场景任选一参与写者同索引relation-word项 | 7场景各2项全组合 | 128 | 0 |
| F2 lexicographic min/max参与写者word同索引 | min/max两规则 | 2 | 0 |
| F3 固定table-word坐标i（不依赖value set） | i=0..3 | 4 | 0（各坐标匹配6/1/1/0 of 7） |

- 总161条局部候选规则全匹配数为0；F1中7/7场景两个参与写者同索引项相等且均异于归档结果。
- 现行FCCL-1/UH2 pre-relation table坐标`TABLE_INDEX[sorted(values)]`匹配7/7。**结论**：在该明确限定的7场景局部冲突域，候选族受具体有限域阻礙而现行查表律足够，不强制新法；不是全World态/全law不可能性定理。
- 显式律复用（非新机器法）：effective reads=declared∪actor E∪material write target aligned 4-window；delta=history与pre_rel差异；eligibility=writes非空且effective reads∩delta非空；distinct keys坐标patch；same-key material冲突取pre_rel对齐table word在`TABLE_INDEX[sorted(values)]`处值；nonmaterial/非ternary拒绝写者；clear=committed participants的effective reads∩delta并集；资源为fixed+latent+compare+composition且charged≤GRANT。
- 计算结果写入`finite_domain_combination_obstruction`、`explicit_combination_law_reuse`；脚本零原生调用，仅读取既有归档与固定源码。

## 三、边界

- 接受AUD-781—786；零机器转移/只读归档/纯函数计算；未修改冻结U1-R源码、GRANT、冻结基座或旧证据；未请求/消耗新预算；未运行原生step/fetch/恢复/反事实轨迹、未扩展token grid/P0、未重复fixed8 endpoint分析；MAP保持v0.6 DRAFT不做例行修订；GAP-13/U10/共同Φ OPEN；9b/10未通过。
