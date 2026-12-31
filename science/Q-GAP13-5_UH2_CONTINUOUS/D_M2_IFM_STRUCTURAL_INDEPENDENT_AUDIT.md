# D · M2-IFM 独立结构审计：真实公共材料因果与有限复制形成成立，active 同机继承被反证

- 日期 2026-12-31；角色 D。受审 main `936f4727ee494890ab31f0ae8043c52813ba83e1`；继承D `c0ddd330ea1004e46025038f417bc6d639d57ce0`；A开启 `5b01a88a3769ad674ba721638c2f0898e5feaa3e`，引用修正与C输入 `62208761cb4668af43d4bfff36231bc89b0a2cdf`。3 commits/12 files，冻结bases与旧证据无diff。16/16增量及根文件内容Git blob一致；6项C交付SHA一致。继承上一D已取18项冻结src及2项固定ROM。
- 裁决：`LIMITED_ACCEPTANCE_M2_PUBLIC_MATERIAL_CAUSAL_COPY_FORMATION_BLOCKED_ACTIVE_INHERITANCE`。真实局部形成/消费进步；不接受同机完整继承或完整发展性组织，不签发READY_TO_RUN、无Stage9/10。

## 1. 实际独立复算

固定合法测试6/6通过。原C evaluator完整运行exit0，结果逐字节相同 SHA256 1ca4153efa4a0c7e9636a258ae28f2145f7919952e4c26576fb39b24185673f1。原G1 archive gzip Git blob d1fb081e1563f123991a4c3b94fecff6df50cf4d；SHA256 4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c，逻辑519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80，远端SHA256SUMS两项吻合。C 320/320兼容模式两record状态digest匹配、基线/3拍替代/27覆盖形成与反馈/阻断与保持H单格恢复/信用拒绝/4身份篡改等原结果全部复现。
注意C报告“零新自然运行”正确；程序docstring“Zero-native”不应笼统用于全路径：active 与兼容模式均实际进入冻结U1-R step/advance_state；原C evaluator兼容至少320+320原生调用，另有固定active测试。D实际重放固定合法测试及原归档固定前像，非新自然历史，不重跑68488；独立脚本显式记录799次fixed U1-R step及640次archive paired step（另有原C evaluator和unit test重放，未统一插桩；这些计数不是本D全部调用次数）。不声称全部native=0。

## 2. 真实结构增量与 D 独立新增验收

- M2 F与形成阶段直接读取公共 OUT 材料，而非M1私有回执/active_prop遍历。C的27种公共三元组覆盖、反馈仅原映射可恢复，已逐字节重现。D进一步做**无任何公共输出override**的27种合法P payload固定单拍，27/27实际源生产后形成原空白B完整8格；随后源A位置屏蔽、B 27/27自身 accepted P输出原映射。在M1不能增长的资格集合，此路径有1→2有限增长。没有把初态预置B当形成。
- 更实质的独立消费证据：从同一固定合法fixture分别置A为ready、B为完整但未就绪p0=0，27种A内容×27种B内容=729配对单拍。B未参与该拍任何P事件；27/27相同函数映射的B因A产出获得反馈、token变1；702/702不同映射B无feedback且token仍0。这排除了只在自己生产后才能执行F的M1限制（独立材料关系扫描），是真实跨单位资格因果。
- 原C形成后抑制A的证据实际为第1拍形成、第2–4拍抑制（三拍，不是四个抑制拍）；源抑制自始/形成阻断无替代，单键H/credit保存控制复现。抑制只作用M2层，不能声称抑制全部U1-R物理。外部OUT覆盖非自然新功能形成；27个真实源payload sweep补足原单源覆盖的范围。
- 但形成公式恰为 pword_for_map(map_of(P))=P（p0=1）。27/27形成B的P词与源P词完全相同；F是固定模板(1,0,0,0)，并未由材料动态决定新的算法。证明有限材料介导复制/资格扩张，而非形成新类型有效加工函数。对M2层自身，在未发生继承legacy材料干预且无外部override时，现有P payload不被修改；新单位只逆编码复制同一公共映射，最多两个固定槽。不能外推所有旧物理会永远不产生变化；但M2未证新功能、动态组织边界、持续再组合或开放性。
- 默认4拍公共输出边界实际变化格数[3,0,0,0]，row1材料差[12,2,2,2]，后3拍变化来自两个f1计数器；9种A/B ack初值对照均2P/2F、输出同[1,2,1]，ack仅按mod3推进，M2选择不读取其值。不是R22意义的新增/再生成不同材料值；清除公共OUT再按同值写回，是固定法则的生命周期接口，不是新增功能累积。M2具有真实公共输出依赖，不应因固定循环而否定其局部因果；但预置清空/计数不能当发展指标。
- 宽字符两固定单拍：0时P/F/FORM各1，B形成；0x10ffff时P/F/FORM均0，B仍孔、OUT孔、反馈mismatch，credit23395 vs23417；说明旧输入确实影响M2可执行性，而非全输入等价或持续形成。C数学中“不匹配公共输出阻断形成”措辞过宽：任意完整不同三元组仍形成，只有不完整/孔或阻断形成才不形成；错误值阻断匹配反馈。原代码实现与实测一致。

## 3. 重大阻断：在同一已有合法前像上 active 模式无法保持旧能力

C 的320/320是 composition_enabled=False，仅返回U1-R后继；与A要求同一active模式的继承不是同一命题。D对已归档40个8拍窗口的320个真实前像逐一重建，先验证旧权威before/after digest 320/320，再从每个完全相同前像独立执行一次 M2 active；不将任何active后像串入历史。结果：
- 251/320拒绝或异常：249 `M2 successor illegal`，2 `M2 credit insufficient`。
- 仅69/320合法成功，其中7/320完整inner digest相同；合法成功中53行矩阵不同、25历史不同、53 credit不同（交叉）。69成功臂的已accepted且等于proposal的旧写/旧firstfill未观测到被覆盖，但由于251失败不能声称旧能力全保。53差异不是全为业务损失，历史及信用变化需要独立闭合。
- profile分账：compat 37合法/123失败；unified 32合法/128失败。全部249非法例旧后像slot1为S=2或3（30/219）：M2不检查该槽是否allocated，直接清空OUT为HOLE；S=2/3要求完整材料，若无M2 P重写就非法。例compat tick40881：旧合法S=2、2 accepted、credit33198，但M2抛非法后继。合法例中也对S=3执行M2 P/F（compat tick40947，修改row1 abs22与89）；不是合同声明的仅allocated子体材料。
- M2无论有无真正新增能力，将HistoryWorld.history替换为legacy **后像**行，不保留原history（legacy pre_rel）；因此即使rows相同，下一拍潜在激活也可能变。无任何合成P/F也可能清公共材料/改H/余额。不能将执行过legacy就等同保留其生产功能。
- M2 丢弃legacy_obs，record=True只返回M2事件（兼容返回M2_LEGACY_ONLY）；旧实际GET/WRITE/AGE/GATE等不能从当前M2事件直接追溯。预算使用 min(legacy_after.credit,state0.credit)，不同于旧每拍GRANT-cost重新发放规则，2例信用拒绝及固定基线余额23395→23383→23371→23359；属于候选资源律改变，而非证明原完整成本继承。P/F/FORM4/2/4及清除扫描费用仍抽象，D04未过。
- 这不是新的自然实验，只是同一已认证归档前像的配对反事实单步复算。archive SHA和before/after全量320局部通过，不代表重新提取全部旧40001事件或完成源认证。保留此负证据，不扩大自然预算。

## 4. 工程改进与尚未闭合

record true/false基线一致、credit5双模式同抛不足，结构参数接口移除，四种checkpoint字段非法篡改拒绝，H保持的单格恢复；均实测通过，纠正了M1相关确定缺陷。M2 checkpoint绑定声明ID/LAW/STRUCTURE/flag而非精确源码/ROM哈希或外部可信准入身份；源认证待补。未把结构全局常量可变/任意输入域视为已安全。C原报告“4步来源抑制”口径应更正。B由公共OUT形成P内容，但预置F功能、固定槽及硬编码逆变换仍属于研究者元法则；不等同通用规则形成/开放进化。资产综合不能替代旧能力继承实际配对证明。

## 5. 科学裁决与交接

相较M1，M2有真实科学与工程增量：独立公共材料消费、空白位置有限复制形成、跨单位资格恢复；不是重复旧实验。这三个证据应保留。M2同时被**active合法域/旧能力继承硬门槛**反证，且其新增单位是函数同构复制、没有已证新类型加工机制或递归发展。按A三项同时满足及停止条款，不晋升M2-v1为整机默认候选，不再默认扩窗/槽数/ack循环或统计优化。后继构造若由A批准，应继承真实公共材料机制而将其嵌入合法主体/生命周期/读写/历史/资源的一致组合律，不先把旧机器全部输出覆盖掉；以320已认证单步失败前像作为真实构造输入，明确既有旧能力保持与功能类型形成/重组的反证，而非只把复制数量当机制积累。无新自然运行、无READY、Stage9/10、D04/完整来源未过；D未修改冻结bases/原始证据/CURRENT/HANDOFF/manifest。

复算入口：`python -I verify_m2_independent.py --repo /path/to/repo --out /tmp/d_m2_independent_result.json`，repo需原候选目录、冻结U1-R及固定ROM、归档U1_R_G1 gzip与SHA256SUMS。独立结果 `d_m2_independent_result.json.gz` 及SHA256SUMS；完整C重放使用C原程序与同一archive。全部固定域证据。
