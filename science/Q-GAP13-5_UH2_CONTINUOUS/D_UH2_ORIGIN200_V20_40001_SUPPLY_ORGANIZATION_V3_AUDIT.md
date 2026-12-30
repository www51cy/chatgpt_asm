# D · UH-2 origin200 v20 v3 有效供值/共同生产组织独立增量审计

2026-12-30（Asia/Shanghai）。裁决：**LIMITED_ACCEPTANCE_V3_WITH_CONSUMER_SCHEMA_CORRECTIONS**。
受审 main 163783c289c6b9e8b7de7e64a48e96beda285bae，父 4c1e17badbf13e30b3a8ad9fac8c39967e14ec08。真实提交仅变更 CURRENT、HANDOFF、A 裁决、v3 程序/结果、R1–R6 清单共6项，无冻结物理和生产证据改动。生产原件绑定 430d3dad4ca6251c861843ed886789826e62d8ec。v3 三件实际 SHA256 分别为 2f9698e9055eb06dd6085a523ba95893981d26f7f524fa4e30c7c368705f550f、4f0c9eada055332d78a4da5634e9224dbc4ee3a383992b9cd6f8425c9ed48aa0、188350ebc04f37a11090d5d94bf6b3186a8712a589bad433e278231f50faaefe，与 A 声明一致。

## 1. 真正新增的独立计算
继承前轮 D 的 313 CLOSE 锚认证，补取生产原件 56 个缺失对象，全部 SHA256 相符。逐事件对 manifest、已认证 CLOSE 的压缩/raw SHA、tick、真实 pre_rel/后像、完整 accepted R0 供值关系逐项交叉核对；从冻结 relations.derive 重建 actual GET/old_only，监控禁止原生转移入口。累计本轮 254 个不同实际事件，native=0。
- v2 全部已列供值群组 139/139，575 条 READ/LOAD 关系推导匹配真实读写；86 个有效改变 R0，53 个同值。逐步从真实 root R0=0 重建当前有效版本起源与历史，139 组实际 pre/post 值首尾一致。
- 38 个被引用供值步 25 有效/13 同值，162 条被引用供值 actual GET/old_only 与 v3 sidecar 逐项一致；其中 21/60 首填最近供值同值。
- 根据全部139组实际原件、严格在首填之前选择最后供值步并保留最新有效改变步，60/60 首填的 latest / effective origin 与 v3 一致；21 个同值首填中 20 个回到10个不同 payload 步，1 个回到 root；精确步骤为 0,182,2580,5595,13000,17162,23204,25790,26778,29324,32996。全部60首填不同有效来源步数为29（含 root），不与21子集的11步混淆。
- A v3 源码依据 v2 的供值群组时间表寻找较早来源，只在被引用的38步加载原件；本轮 D 实际验证全部139个已列群组，补足早期来源及其组间前后值交叉确认。未独立重取全部40001 event payload，故“不存在任何未列的 ABA R0 改值/其他历史途径”仍依赖 A v2 的完整扫描，不把此次有限验证称为全面动力学证明。这里的 origin 仅为已证的数值版本来源，不是功能身份、唯一因果或必要性。

## 2. 固定接受集与7个竞争事件
在原件上对163个变化逐项删除每个历史共同写者的局部写投影，实际核验273关系、92单写者必需、71多写者组中181个单独可移除 occurrence。每次单独移除后剩余写覆盖该格；不等于能同时移除181条，也不等于重新解析竞争或信用后仍保持全状态。首填60、覆盖103。未执行重解析，未证明未来功能冗余。
7个孔竞争事件完整 accepted/rejected 指针与供值候选、P0/R0 前后像、gate/冲突字段、偶参数子写缺失均与v3一致。4步 P0 移动（3568,12865,21605,27612），3步停孔49（12590,12643,12674），7/7 无接受供值且 R0 不变。此为实际同拍上游控制结果，不是已证明长程生产失败的充分原因；未执行跨拍反事实。
 
## 3. 下游消费必须纠正的2个确定错误及范围限制
1. v3 的 `supply_provenance.same_value_firstfill_trace` 实际包含60条（源码将 trace_rows 整表赋给该字段，又赋给 all_firstfill_trace），不是21条。若直接消费会混入39个有效最近供值案例。应使用 `all_firstfill_trace` 中 `latest_supply_effective == false` 的21条；本 D 结果提供精确过滤后的 `same_value_firstfills`。A 后续修复字段语义，不必重跑自然实验。
2. R3 statement 写成“20 payload-supply origins (11 distinct steps) plus one root origin step0”；实际是20个首填案例对应10个不同非零 payload 步，加1个root案例（总11个不同来源步）。数值数组正确，statement 的计数错误，应按本 D 结果修订。
3. R1 的163/273/60等具体计数和R5的92格/fullness属于当前冻结机器历史固定回归条件。不能无条件要求结构不同的候选复现完全相同的历史计数或格数，否则与R6“92非下一代硬约束”冲突。候选必须保留真实生产能力、合法竞争和外部开放边界，比较功能对应、实际读写及反证；精确计数仅用于同物理固定档案回归，不把计数当作新候选普遍目标。R3 的有效版本可由观察证据追溯，不自动要求物理中预置来源标签或历史表。R4 需同拍竞争、后续词形成/执行时序与后继条件分账，不能用7次相关性作为未来因果证明。
 
## 4. 审计裁决与下一义务
核心 v3 计算限定接受；R1–R6 作为研究输入可用，但上述两处确定字段/文本错误必须在机器消费时纠正。不需等待重复完整历史扫描或重复同一局部覆盖统计。B/C 下一步对真实 pre_rel 候选集合进行冻结规则下竞争重新解析，比较移除/替换后的实际接受集、字段值、控制与成本；明确这是固定夹具分析而非任何原生转移或自然功能必要性证明。利用 D 精确21案例及139组实际GET证据、7竞争事件固定原件，将结果反馈候选组合结构。若仅得到局部候选覆盖、不能保持旧生产能力或未形成新组织，则不得宣称能力升级。Stage9/10仍不通过；无新自然运行授权；68,488已耗预算不重跑。D 不修改 CURRENT/HANDOFF、A原文件、原始档案与冻结物理。

## 5. 复算交付
- d_v20_40001_v3_increment_verify.py SHA256 59fae791df818c783be6405932ca25e1234b3bf51e82dd28c6cb1e5e79cdfdeb
- d_v20_40001_v3_increment_result.json.gz SHA256 d81eb1db3a152a312bdcedceb8c2846ed5d87ce97cc12427de51a4641cc46728（解压 204c28aa0d291d53007012c1bb320909fb1619b0be9a461acb85eb374efaf277）。
- 命令 python -B d_v20_40001_v3_increment_verify.py WORKSPACE > result.json。WORKSPACE 下 audit_v3 放三件精确v3文件与新增对象 data/segment_NNNNN/objects/<chunk-sha>；audit_v2、audit_increment、audit_v20 为前D轮原件缓存，路径遵循原审计恢复说明，D v2 result 解压为 audit_v2/independent_v2_result.json。全部139供值组来自v2 child.supply_step_groups，以固定production ref 的manifest找到精确event对象与CLOSE；此前缓存缺失即从固定ref恢复，不新增机器拍。
