# MANIFEST · BR-W 最小记忆构件

**日期**：2026-10-05
**状态**：v0.1（二元构件）＋ v1.0（$\mathbb{Z}_3$ Cell 代数）＋ runtime v1.0（counter 参考单元）＋ kernel v1.0（三谓词通用内核，规则代数统一）＋ Formation v1.1（⊕/⊗ 组合代数，审计 PASS .94）＋ Network Formation v0.1（组合层，审计 PASS .94）＋ Network Formation v0.2（anchor 接口，复审 PASS .93）＋ Network Formation v0.3（seed 动态赋值，复审 PASS .95）＋ Network Behavior Probe v0.1（闭合网络组合取证，审计 PASS .96）＋ Memory Workload/Phenotype Probe v0.1（36 强 Cell 行为分型，复审 PASS .95）＋ Temporal Cell Datasheet v0.1（时序单元行为规格，审计 PASS .96）＋ **Temporal Behavior v0.1（单器件外部时序行为刻画，审计 PASS .97）**，独立可导入包

## 产物与 sha256

### v1.0 Cell 代数（docs/CELL_SPEC_v1.0.md）

| 文件 | sha256 |
|---|---|
| docs/CELL_SPEC_v1.0.md | 34e9bcb800b20fe491efe580091efe58009184e7e5cfc682994110901a417 |
| brw/cell.py | e1426ca09179dcaa618bf0f01b0c97e4e9871a9dc6cac9e1ab5e5c41ddb11bdf |
| scripts/brw_verify.py | b0b3acddbe3d4853fc7ff885dc5ad8cf31b0e1d08fd3695f5d065aadc3548f4c |
| scripts/brw_classify.py | e61d2eb8fa51ae469be4e59debc959e4dcb12da86d2da603f2446d83f7587d6b |

### runtime v1.0 参考单元（docs/RUNTIME_SPEC_v1.0.md，垂直切片）

| 文件 | sha256 |
|---|---|
| docs/RUNTIME_SPEC_v1.0.md | 54795757f93355f2005b4be976df869c1f60dbc41499d44b7332fa885e63f29f |
| brw/runtime.py | 3b80bfbf2282800a1814fcd2a3ff67a515edad9110c000fc304c8afe318206c8 |
| brw/\_\_init\_\_.py | bbafbd34c52f8321636e6015a65c8419a6a4a704a5efc3e6d1f7cb72f99b3442 |
| tests/test_runtime.py | 138a92ba9a6bb0f4cf53dd2db2f2742ee181ef908c7766958235bcfe181026b0 |

### kernel v1.0 通用内核（docs/KERNEL_SPEC_v1.0.md）

| 文件 | sha256 |
|---|---|
| docs/KERNEL_SPEC_v1.0.md | a0e889ce95468a52b230dca1d42413de7b9af43965796638a75c9ef3961dbb87 |
| brw/kernel.py | b7d9efdfc3ff02136ad14c53438fb6bffbc39404980cbe0239a6573b9cf9765c |
| brw/\_\_init\_\_.py | bbafbd34c52f832163e6015a65c8419a6a4a704a5efc3e6d1f7cb72f99b3442 |
| tests/test_kernel.py | 1887718ac5569144b97242eb5942d377321d91a508f985399c928f99ff6f926e |

### Formation v1.1 组合代数（仅 Formation，未物化/未运行）

| 文件 | sha256 |
|---|---|
| docs/SUBSTRATE_COMPOSITION_SPEC_v1.1.md | b4e31ba178e55733e4ce757917cc5e24748f490ca279989985c01345b0f86f42 |

独立 Formation 审计 **PASS .94**（四处返工逐项闭合、§6 四条断言独立重枚举复现；三条次要观察已吸收）。

### Network Formation v0.1（仅起草，未物化/未运行/不改 v1.1）

| 文件 | sha256 |
|---|---|
| docs/NETWORK_FORMATION_v0.1.md | 1b3336f379979c6c86f755c029e9085e2cb7eb0dc198ff4e3db3a0c0ce569901 |

独立审计 **PASS .94**：node/edge/聚合契约/timing contract 四节 scope 守住；§3.3 聚合 19683 候选全枚举、15 项计数逐项复现（latin 12、结合 113、群 3＝Z3 加法重标号）；"36＝f(a)+f(b)+c"结构猜想经枚举真否决（30/36 在外）；两条措辞 minor 已吸收。组合代数闭合律不在本版证明。

### Network Formation v0.2 · Anchor 接口（仅起草，anchor-only）

| 文件 | sha256 |
|---|---|
| docs/NETWORK_FORMATION_v0.2.md | f176225403b07ca51597dbfa9bef94876e01e68c444051512534ca3e7bab04a0 |

独立审计 PARTIAL .90 → 符号勘误后复审 **PASS .93**。核心：fork↔(δ,α)、P(δ,α)=(α,(α−δ)mod3) 为 Z3×Z3→H×H 双射（穷举），δ 沿用 v1.1 封板约定 (h_A−h_B)；三值 anchor 达放置最小自由度下界（每 δ 类 3 放置、二值不足）。anchor 由网络侧提供、不改单元；不选 ANCHORED/CARRY。event-window/timing/策略/代数仍 OPEN。

### Network Formation v0.3 · Seed 动态赋值取证（仅 Formation＋机械实验）

| 文件 | sha256 |
|---|---|
| docs/NETWORK_FORMATION_v0.3.md | 528342dd052786a18ca1501ee48a8ce4339db0a2f216497aa08b870d3c643a59 |

首轮独立审计 FAIL .90（把 counter 双平移窗口行为错误外推全部 36 条）→ 穷举修正后复审 PARTIAL .88 → docs-only 三处修订后 **PASS .95**。核心：可分辨性 δ≠0 对全部 36 强规则 CLOSED；定向 δ 仅 9/36 双平移规则守恒，27/36 含奇置换规则下 δ∈{δA,−δA}（随词效应 π∈S3 奇偶）；派生源输入为置换元（上界 6 值——12/27 ≤2 达 6 fork、18/27 生成 S3、9/27 闭轨仅 2 元），双平移下降为 Z3 window-sum；timing order 沿用 v0.1 契约 CLOSED。当前不立 timing/window 契约（独立 anchor 已使静态放置闭合、无派生需求）；window 登记为 OPEN 可选 provenance。

### Network Behavior Probe v0.1 · 闭合网络组合取证（仅 Formation＋机械实验）

| 文件 | sha256 |
|---|---|
| docs/NETWORK_BEHAVIOR_PROBE_v0.1.md | 1b46d41b8c68bba8f96708bad196eadd9de4b1703811782d126593dd2ffb99e2 |

独立审计 **PASS .96**（五组事实从零重枚举，逐项一致；异型规则塌缩分布 {0:36,2:216,3:144,4:324,5:432,6:144} 复现）。核心：single／A⊕B（独立/共享通道）／A⊗B 三形态不产生单节点之外的新结构——全部归约到 v1.1 乘积基数、v0.3 δ 奇偶律、v0.2 anchor 放置；B 端碰撞类 [3,3,3]＝single sum 类；异型规则下共享驱动的 δ 塌缩不构成失败（联合有序对读出恒单射）。登记事件扇出耦合（共享/独立）为 OPEN 布线自由度。**出口 A：组合是语法，Composition Algebra 不被需要（NOT STARTED），不扩 3-node。**

### Memory Workload / Phenotype Probe v0.1 · 36 强 Cell 实际行为分型（仅 Formation＋机械实验）

| 文件 | sha256 |
|---|---|
| docs/MEMORY_WORKLOAD_PHENOTYPE_PROBE_v0.1.md | 8e6a9b6c1cf29155abbd43d38aed7dbadc737f68d9ff2f6d785b2583f92c8c8d |

首轮独立审计 PARTIAL .88（误称 P4 类内不全部共轭）→ 标准共轭公式修正后复审 **PASS .95**。核心：统一最小 workload（词≤3、全起点）下，36 个强 Cell 分成 **7 个稳定行为 phenotype**（计数 12/6/6/6/3/2/1）；差异轴＝定向保持率 {.571,.714,1} 与读出碰撞纤维，可分辨性 δ≠0 与 reset response 全部一致（0 偏差）。同一子群阶依 workload 退化再分裂；6 个事件盲对（1/3/2）三起点纤维皆 (8,)。36 Cell 共 11 个结构（共轭）轨道、7 个行为等价类——行为比结构粗。仅登记结构—行为对应，未新增机制、未立 Composition Algebra。

### Temporal Cell Datasheet v0.1 · 时序单元行为规格（仅规格转写，不新增机制）

| 文件 | sha256 |
|---|---|
| docs/TEMPORAL_CELL_DATASHEET_v0.1.md | 9745379851a7ba63a61d88174ccb73a56c8f78ac0111c8def294cb360dced3ac |

独立审计 **PASS .96**（三项覆盖性检验从零重算）。核心：单一 datasheet 结构（Identity/State/Event/Transition/Retention/Readout/Reset/Timing/Behavior/Equivalence）**完整、无损**描述 36 个强 Cell 的全部已测行为，无字段外行为、无新自由度；结构字段恢复 11 共轭轨道、行为字段恢复 7 phenotype（12/6/6/6/3/2/1）；"36→11→7"三级无损承载成立。钉死纤维规范化约定。**工程定位**：Cell 具时序状态单元的行为骨架，但不断言＝flip-flop/register（clock/setup-hold/enable/output-timing 明确排除）；phenotype 机制名称留空，workload 作参数。

### Temporal Behavior v0.1 · 单器件外部时序行为刻画（仅机械刻画，不新增机制）

| 文件 | sha256 |
|---|---|
| docs/TEMPORAL_BEHAVIOR_v0.1.md | c1e75178d6061bed6737b010260c1e154ecbc6af71aa7e63c5835703e711ea56 |

独立审计 **PASS .97**（六项从零重枚举，逐项一致）→ docs-only 两处措辞修订后复审 **PASS**。核心：36 强 Cell 作为单台时序器件的五面孔（产生／维持／改变／暴露／碰撞）全部可由现有 datasheet 字段承载，无字段外行为、无新自由度。外部接口＝单值 $h\in\mathbb Z_3$，内部事件词坍缩其上；但未来只依赖 $h$（Markov，机械零违背），碰撞不隐藏信息。外部可达态随词长四轮廓（8/4/4/20），恒单态 8 件＝6 事件盲对＋2 两图共固起点对。排序纤维摘要丢弃"退化起点身份"产生 15 个 $(L,h)$ 表面歧义（270 规则-实例），加入 Transition 字段直接可读的退化起点身份后残余＝0——表示产物非 GAP。**裁决＝characterization complete / NO NEW MECHANISM**；不推进到 Interconnect/Network。

### Memory Capability Chart Formation v0.1 ＋ Chart v0.1 · 科学层首案（委裁 Engineering STOP / Science OPEN）

| 文件 | sha256 |
|---|---|
| docs/MEMORY_CAPABILITY_CHART_FORMATION_v0.1.md | 5a21e4a569644f2fc3b8f2632b6326f6cbd03764dbf7ccd9f46ef81a0c0faf17 |
| docs/MEMORY_CAPABILITY_CHART_v0.1.md | 8ac4081a5c7991c4124fd3cf7fa4a8fbaf13f71b03a18a589c269ced232cd720 |

Formation 两轮独立审计 PARTIAL .90→.91（formation_sound=true），docs-only 勘误（E2 值域／E4·E6 起点条件化／E9 资源口径等）。枚举结果独立审计 **PASS .96**（result_exit_correct／candidate_fact_supported 皆 true；自写码逐项复算），两处文字小瑕已吸收。核心：E1–E9 预注册估计量覆盖 7 phenotype 全部能力差异，**出口 A＝chart complete / NO NEW MECHANISM**；按命名起点 P1 8/4、P2 4/2 分裂经 iff 核实＝退化起点归属旋转，被退化起点身份完全吸收，出口 B 未触发。能力两轴——词信息回忆：P3＝P4＝P1·N＞P2·普通（1 bit 集体奇偶）＞P5＝P6＝P7＝0；饱和容量：P1＝P3＝P4＝P6（log2 3）＞P2＝P5＞P7。容量与回忆分离（P6 有 log2 3 轨道但词信息 0）。组合效率 log2 9/6≈.5283 bits/slot，容量按器件数乘法缩放。枚举脚本留 /tmp、无仓库输出边；封板件零修改。

### Minimal Temporal Unit Formation v0.1 ＋ Audit v0.1 · 规范优先路线（先定义合格时序单元，再审现有 Cell）

| 文件 | sha256 |
|---|---|
| docs/MINIMAL_TEMPORAL_UNIT_FORMATION_v0.1.md | 876b0e5efb31e1d6bd33c1a72780d4de03dc58babf41d45e10f875e29b16818e |
| docs/MINIMAL_TEMPORAL_UNIT_AUDIT_v0.1.md | 458dab4b5f9454f27d37179d42c48bbd3e5b20ee21195b6b80afb675921c349b |

Formation 首轮独立审计 PARTIAL .90（formation_sound=false）——D1 核心：T4 在确定性总函数宇宙同样公理恒真、判别力仅及签名外机器；D2 T3③ 跨边读出保证涉双边协议应 OPEN；D3 R-role 无限量词改为有限变换幺半群封闭。docs-only 修订（T4 落为实现范围门、实质判据＝签名符合性＋R-role＋最小性）后复审 **PASS .96**；minor（弱器排除实际靠候选界定＋层 B 事实非 R-role）已吸收。

审计枚举独立结果审计 **PASS .96**（result_exit_correct／candidate_fact_supported 皆 true）。机械结果：R-role 36 强 36/36 PASS（幺半群规模 1–6、只含置换）；全 729＝180 PASS/549 FAIL（谓词有判别力）；弱 252＝180/72、非强弱 216 中 144 PASS。T4② 实现静态核验 PASS（cell 纯映射对、runtime __slots__ 单 _h、无 H 外隐变量）。最小性两层——层 G 通用：n=2 S2×S2 4/4 PASS、n=1 假；层 B BR-W 内嵌：引用 B-box 封账（n=2 十一个合法基底全 0、n=3 首证 61/610/374）。**出口 A：现有 Cell＝层 B 最小时序单元完整实现、不改；不引入 clock/edge/enable/latch。** 保持 OPEN＝v1.1 §3 播种时序、window/fan-out、T3 跨边读出保证（均非单元缺口）。枚举脚本留 /tmp、零仓库输出边；封板件零修改。

**2026-10-06 docs-only errata（委裁①，判门事实零改）**：①T3 标注零延迟 expose 为本 Formation 最小抽象语义选择、非普遍必要性质（延迟暴露须另案 STOP-G）；②层 B n=3 登记 B-box 条件性 OPEN（放宽几何约束后 n=2 是否可现 witness 未证，不得升级为全称否定）；纯分叉保持 n=2 已足、n=3 来自非退化 Z3 保留代数，两条证据显式分立。独立定向复审 **PASS .96、errata_correct/scope_clean=true**。

### Task Capability Formation v0.1 · 任务驱动（先定义任务可完成性判据，再审最小单元组合）

| 文件 | sha256 |
|---|---|
| docs/TASK_CAPABILITY_FORMATION_v0.1.md | 2c7fad53fb9715f2ac6489caee3eb0937ec2f08c6221c40e92a799d4fe752500 |

委方 10-06 定向任务驱动、工程重新打开须逐案授权；本件坚持规范优先——拒绝"拿任务测能力"的 Capability Chart 换皮。核心：任务按 (任务,L) 逐案裁决；判据＝切片最小机器态数 C_min（声明词切片上正确的最小机器，切片搜索＋表填充）＋信息容量上界（必要非充分）＋枚举存在性；裁决四态 PASS／FAIL-理论／FAIL-结构（须附可重算见证：枚举证明全部可行件带禁止结构性质，如模式检测需非单射吸收而强集全置换）／FAIL-穷尽（唯一触发出口 C、真实缺口候选）。任务目录 7 项 pre-data 钉死：T1 计数 mod3（C_min 按 L＝2/3/3/3，errata D1）／T2 奇偶／T3 回声1（C_min=2，强置换宇宙 2 态 0/4、3 态 4 对）／T4 回声2（C_min=3，强 Cell 4 对、2 态全宇宙不可行）／T5 模式11（L≥3 强 0/36＝FAIL-结构）／T6 模式101（全长 DFA 4 态；L3 FAIL-结构、L4 FAIL-理论，errata D2；2-node 共享词有界切片 L3/4 有候选、全长 0/1296）／T7 级联单跳（T7a/T7b 钉死，各 864 可行对）。实现宇宙穷尽于 36／36²(⊕ 共享词)／36²(⊗ 单跳)，不扩 3-node；不构造 scheduler/Ψ。

三轮独立 Formation 审计：PARTIAL .80（C_min 语义/T7 未钉死两 blocking）→ conditional .92（T3 行事实错误）→ **PASS .96、formation_sound/scope_clean=true**。

**Audit v0.1（机械枚举执行，2026-10-06，委方授权）**：

| 文件 | sha256 |
|---|---|
| docs/TASK_CAPABILITY_AUDIT_v0.1.md | f0b8f87fbb9c2d829731c95d8d904f1d16141910439afb0fe5a590e060534587 |

出口 A 条件机械满足：全部 (任务,L) 四态裁决、**无 FAIL-穷尽——现有结构穷尽承载本目录 7 任务**，寻址/状态→事件编码未被逼出。单 Cell：T1 24/6/6/6、T2 24/16/4/4、T3 4、T4 4、T5 36/36/10/0/0（L≥3 FAIL-结构）、T6 L0-2 36/L3 0 FAIL-结构/L4 0 FAIL-理论。2-node ⊕ 共享词：T5 L3 408/L4 24、T6 L3 472/L4 24 全 PASS（T6@L4 组合质变）。T7a/b ⊗ 单跳：合格 A 24、864 对 PASS。FAIL-结构 见证：T5 L3/L4、T6 L3 全部切片正确 3 态机器均要求非双射转移（双置换机 0）。执行暴露冻结表两缺陷，按 §5.4 登记 STOP-G 不就地改——**D1**：T1@L1 C_min 实测 2（表先验 3）；**D2**：T6@L3 实为 FAIL-结构（表笼统称单 Cell 必 FAIL-理论，仅 L4 成立）。独立 Science Result Audit **PASS .95、result_exit_correct/candidate_fact_supported=true**（零导入全数字复算）；NEW-1 minor（18＝标注机口径、16 转移结构）已注明。

### Task-Induced Minimal Composition v0.1 · T6@L4 跃迁结构薄壳

| 文件 | sha256 |
|---|---|
| docs/TASK_INDUCED_MINIMAL_COMPOSITION_v0.1.md | 434d07052bc938cf8448c99512d84097329d4fb0f5696d563d8842c652c5a852 |

核心事实（委方要求钉死）：**9 个联合状态是 T6@L4 成功的必要容量条件，充分条件不是容量而是任务特异的分区互补性谓词。** ①容量必要非充分——C_min=4（全 5832 个 3 态 Moore 机器穷举零正确），⊗ 下游呈案 3 态、对全部 t* 均不能跃迁；1296 对仅 24 成功。②互补谓词——两规则公共加细的每个非空格子答案单一（任何答案关键词对不被两 Cell 同时合并）；三种独立表述在全宇宙集合级等价；解码器由格子唯一强制、不增 DOF。③任务特异——T6 的 24 对剖面 (6,3)×12/(3,6)×12（S3 配 C3，T6 特有；S3 侧成员为 4 条零纯净纤维规则中的 2 条，C3 唯一纯 0 位置落入 S3 混合位置、加细恒得 8 个单一格子）；T5 的 24 对剖面 (6,6)×24；两集合交集 0，无任务无关黄金配对。

两轮独立 Formation 审计：PARTIAL .80（D-1/2/3 三 blocking——均系超出探针数据的未验证写入）→ 出口 B docs-only 勘误后 **PASS .96、errata_correct/scope_clean=true**。**仅 Formation，不物化不组装；结论域＝T5/T6、L4、2-node ⊕ 共享词。**

### Primitive Candidate Formation v0.1 ＋ Audit v0.1 · 跨任务复用判据清理（信息足够 vs 共同必要）

| 文件 | sha256 |
|---|---|
| docs/PRIMITIVE_CANDIDATE_FORMATION_v0.1.md | d87c689cdd99b75d737eec6cda5049f2dece65f6a107bcba1ed8175e32019418 |
| docs/PRIMITIVE_CANDIDATE_AUDIT_v0.1.md | 26905ee5b12835156757a57b1d4b506140f51985dac3704120ff8ebd6ba7f698 |

委方 10-06 STOP-G 裁方案 1（Formation-only，不扩 3-node，scope＝判据清理，非证明原语、非研究子令集）。判据 pre-data：A 前沿性（候选须处单 Cell FAIL-理论→组合首次 PASS 的 L4 前沿，自动排除低 L 容量饱和假象：L2 552/L3 264 对承载全任务）／B 公共必要性三档——B1 边际（两支均不能单独成功任务对）、B2 条件增量（每任务×每成员在控制另一支后仍有分辨，4 布尔全真）、B3 公共必要见证（存在两任务答案同时不同、一混淆一分辨的词对）／C 跨 L 稳定／D 可连接＝OPEN（2-node 宇宙不能答，不扩机制）。

机械结果（24/24 同构）：**0 对获原语候选资格，共同 24 对判为信息足够结构**——每对＝一条 C3 规则（阶 3，即单独 PASS T1 的 [3,4,18,22,24,27]，三条纤维全 T1 纯）＋一条 S3 规则（阶 6，仅 9/10，无 T1 纯纤维）；B1 FAIL（T1 被单支穷尽），B2 仅 S3 对 T1 增量为假（机械伴随 B1），B3 每对 15 见证（共 360）全为 C3 分辨/S3 混淆、反向 0——T6 借用 T1 承担者已有分区，非共同必需分辨。C 跨 L2/3/4 稳定（交集 732/312/24）。

独立审计 **PASS .96、result_exit_correct=true**（零导入自写码全复算，n≤3 转移表穷举证 C_min=4，见证逐词路径追踪）；D1 minor（B1-FAIL 的「信息足够结构」标签补机械派生条件）docs-only 修订后定向复审 **PASS、errata_correct/scope_clean=true**。脚本与逐对结果留 /tmp、零仓库输出边；封板件零修改；结论域＝T1/T6、L2–4、2-node ⊕ 共享词。

### Computational Unit Closure Probe v0.1 · 计算单元问题 CLOSED／2-node 能力边界首次量化

| 文件 | sha256 |
|---|---|
| docs/COMPUTATIONAL_UNIT_CLOSURE_PROBE_v0.1.md | dcce61b847f01cc912ce5976fdfd581ff0e3eb5ebb3d74d02c869909d36b1244 |

委方 10-06 采认出口 A。把任务宇宙从 7 人工任务扩为**全部二元答案函数**（L3: 256、L4: 65536，掩码机械穷尽），同一封账设备宇宙内重算：①**「Cell 太小、需另立 Minimal Computational Unit」假设被否**——672/1296 对存在 B1 双任务（两支单独均失败 f/g、联合同时解决）；机械引理 B1⇒B2 四布尔全真；B3 双向见证对 672 对在 L3/L4 均成立（672/672，独立实测）；能力由联合结构首次产生，区别于 T1/T6 24 对的单向借用。②**2-node 能力边界**：单 Cell 可解 L3 50／L4 52；2-node 可解 L3 **256（穷尽充分）**／L4 **5390**；**60146 个 L4 函数任何 2-node 不可解**——登记为下一坐标（非授权）：先做不可解必要性见证、不先造 3-node 机制，启动须新 STOP-G。

独立审计 **PASS .96、result_exit_correct=true**（零导入自写码、256 掩码全量暴力复核＋L4 抽样、引理抽 10 对实测、见证逐词路径）；D1 信息性（672 双向 B3）docs-only 吸收后定向复审 **PASS、errata_correct/scope_clean=true**。脚本留 /tmp、零仓库输出边；封板件零修改；结论域＝全二元函数 L3–4、36 强规则、2-node ⊕ 共享词。

### Computational Behavior Merge Formation v0.1 ＋ Audit v0.1 · 672 见证归并为 26 种计算行为

| 文件 | sha256 |
|---|---|
| docs/COMPUTATIONAL_BEHAVIOR_MERGE_FORMATION_v0.1.md | f2e4d7d2115584d376631ad83b74bacd90eac3bc6b314b5640d91ba4d7761bfa |
| docs/COMPUTATIONAL_BEHAVIOR_MERGE_AUDIT_v0.1.md | 62478e31993fd48f0de51a3635ff8f90c630356b39b5fb4ea0c46808fe52f365 |

委方 10-06 授权，scope＝按输入→输出行为（非规则长相/共轭/编号）归并 672 见证，不扩边界、不新增任务、不替类命名。行为定义 pre-data：$\mathcal B(p)$＝联合分区上全部常值二元函数集（$2^k$ 个），等价＝函数集相等＝规范分区相同。

机械结果：L4 全 1296 对仅 **36 种**联合分区，**672 B1 对归并为 26 类**——类规模 72×3／48×2／24×12／8×9；块数 k9×15／k8×4／k6×5／k5×2（无 k7、无 k≤4）。**B1 内在于联合分区**：26 类分区零非 B1 承载，另 10 种分区恰由 624 非 B1 对承载。类间近乎反链：仅 2 条覆盖——B(类3)、B(类4)（k5，32 函数）⊆ B(类1)（k9，512）。L3：30 分区、B1 672、无离散 8 块单对（256 全解为并集事实）。

独立审计 PARTIAL .94（D1 散文包含方向倒置，脚本/JSON 本正确）→ docs-only 勘误后定向复审 **PASS .95、errata_correct/scope_clean=true**。脚本与全量类表留 /tmp、零仓库输出边；封板件零修改；结论域＝全二元函数 L3–4、36 强规则、2-node ⊕。

### Computational Behavior Callability Formation v0.1 ＋ Audit v0.1 · 「调用」机械判据：函数级调用成立、行为单元级不可表达

| 文件 | sha256 |
|---|---|
| docs/COMPUTATIONAL_BEHAVIOR_CALLABILITY_FORMATION_v0.1.md | a9822411af38eaf8063ac995b6cfa5407043a17e102c3c4f093925e058aeeaa8 |
| docs/COMPUTATIONAL_BEHAVIOR_CALLABILITY_AUDIT_v0.1.md | bf2c28d00f1f51f5255a961ddf44b94098e7efdd736513239ed0b1d3214460f1 |

委方 10-06 STOP-G 授权：先定义「调用」与最小证据，在封账宇宙内检验 26 行为；不扩 3-node、不新增机制。封账宇宙唯一结果传递通道＝v1.1 ⊗ seed（调用方前缀→s∈Z3→被调方以 s 初态受续程→单态输出）。三契约 pre-data：A 输入（任意种子初态良定）／B 输出（种子经续程保异）／C 跨上下文语义保持（存在不随种子/调用者变的统一解码器 ⇔ 输出分区精化 f）。

机械结果：A/B 全规则见证 PASS。**可传递函数 454 个**（非常值 452）：与 ⊕ 可解集 5390 交 **126**、**seed 链独有 328**（前缀结果保持过续程为 seed 通道独有能力）；两拓扑合计 5718。26 类每类均含可调用函数（逐类非常值 8–32 个），但**最小指纹（权重≤2）零传递**；**行为单元级调用不可表达**——⊕ 读出 Z3²（9 有序对）与 Z3 seed 通道不相容，所需聚合/路由语义登记新 OPEN（非授权）。见证：f＝前两 bit 为 00（掩码 0x000F），p=2、规则 3→规则 0，统一解码器 d(0)=1。

独立审计 **PASS .95、result_exit_correct=true**（3888 配置×全 65536 函数零导入复算；不可表达性经枚举证；见证逐词路径）；trivial 溯源项已由自足全枚举脚本 /tmp/brw_callability_full.py 闭合。脚本留 /tmp、零仓库输出边；封板件零修改；结论域＝L4、全二元函数、36 强规则、seed 链。

### Behavior Call Interface Formation v0.1 ＋ Audit v0.1 · 行为单元最小调用接口：26/26 数学接口层可调用，聚合路线鸽笼封死

| 文件 | sha256 |
|---|---|
| docs/BEHAVIOR_CALL_INTERFACE_FORMATION_v0.1.md | 5ef227a686ee90516356d95653cd4a8e60ed18a584a67dae0a3edcab37b75a54 |
| docs/BEHAVIOR_CALL_INTERFACE_AUDIT_v0.1.md | 11584797c3d842e4b6a418f816e4fd7e2c9e127f4630f6a6741cc5987bc84a75 |

委方 10-06 STOP-G 候选 1 窄授权：**只定义接口、不发明接口**。前置：26 类全部 k>3（k＝5×2、6×5、8×4、9×15），鸽笼机械封死聚合 Z3²→Z3 承载行为类的可能；pair 逐分量双播种 9→9 全程单射（v1.1 定理 2 分量推论）。接口三契约：A′ 输入（pair 种子轨迹良定）／B′ 输出（续程后 Z3² 置换）／C′ 语义（Q(X,Y,p) 精化 P_c ⇔ B(c) 全部函数各有单一 d:Z3²→{0,1} 解码器，双向证明）。

机械结果（3×1296²＝5,038,848 配置，纯 stdlib）：A′/B′ PASS；**C* ＝ 26/26**——每类都有精化见证、最小 p 全为 1；见证配置数 2208–52632（合计 256056），共 3392 种不同 Q。k=9 类见证中 Q=P 严格相等。具体见证：类 1（k9）p=1、上游 (2,2)、下游 (3,8)，9 个 q 与 P 九块一一对应，512 函数全部单一可解码。

旧「聚合语义 OPEN」拆为三条：聚合 CLOSED／双通道宽度（接口已形式化、机制身份 OPEN）／pair 级语义契约（26/26 有见证）。独立审计 **PASS .96、result_exit_correct=true**（零导入重建 672/26/36、全量复算逐项 0 失配、5 类对抗注射判门均捕获；措辞建议 docs-only 已采纳）。脚本留 /tmp、零仓库输出边；封板件零修改；结论域＝L4、36 强规则、解析双播种对象。**接口成立 ≠ 装置可调用**：通道物化/子令集候选身份须另案 STOP-G，本件不授权。

### Pair Channel Formation v0.1 ＋ Audit v0.1 ＋ Materialization Audit v0.1 · 双播种通道：spec 封死→装置物化（26/26 行为类装置可传递）

| 文件 | sha256 |
|---|---|
| docs/PAIR_CHANNEL_FORMATION_v0.1.md | c4c642d4e4e67277ec7ef91cae5de50627819bd42b364a882db498ccbb108f7f |
| docs/PAIR_CHANNEL_AUDIT_v0.1.md | b27a1a13044638da9383ad6ea41283b74be29b469be79067cde27d4e058a67c9 |
| docs/PAIR_CHANNEL_MATERIALIZATION_AUDIT_v0.1.md | 5bb9df01dc5b713902e7912709f49c7adeb045ceaa86b96305bf0210b82c53b1 |

委方 10-06 STOP-G 候选 1：仅授权机制关系定义，不物化。沿用 v1.1 §2.2 差值约定与两相位结构：pair 读出 (δA,δB)∈Z3²；τ_pair(a,b)=(a,b) 逐分量嵌入下游对两 Cell；相位1 上游对受前缀、相位2 下游对受续程；工作状态空间非四元积、资源 2+2、类型闭合（Z3² 入＝出）。许可谓词：A′/B′/C′＋分量定理2，均机械可判。

机械核验：差值读出＋τ_pair 下 p=1 全量 **26/26 见证保留**。多跳探针（固定外对 (2,2)/(3,8)、切分1,1,2、1296 中间对）：**63 个中间对有见证**（81 class-event：类4=36、类3=36、类1=9），中对 (3,8) 给类1 九块 Q=P；不外推为一般定理，一般多跳仍 OPEN。

首轮审计 **FAIL .50**——我 chain2 漏 append 致输出空元组、误报「零精化」；脚本订正＋三处 docs 改写后定向复审 **PASS .95**。

**物化（第二道门，委方 10-06 授权）**：新增 `brw/channel.py`（PairChannel）＋`tests/test_channel.py`（__init__ 导出）。工程先导：类1见证逐位复现、26/26 类装置 C′ 精化、A′/B′ 0 违例、重置/纪元正确；独立物化审计零导入全量 **1,679,616 配置×16 词＝26,873,856 次比对 0 不符**，判 **PASS .96、materialization_faithful/result_exit_correct=true**。封账代码件（cell/kernel/runtime）零修改。

第三道门（26 类子令集身份）未授权，须委方另案；一般多跳、60146 独立。

### Sub-instruction Identity Formation v0.1 ＋ Audit v0.1 · 子令身份判据封死：26 类全满足（类1 覆盖登记），身份授予待终审

| 文件 | sha256 |
|---|---|
| docs/SUBINSTRUCTION_IDENTITY_FORMATION_v0.1.md | 5318fd1c27ecf7d9f59690c6f140c22c6572284a418197ff314dd94bc29452ec |
| docs/SUBINSTRUCTION_IDENTITY_AUDIT_v0.1.md | 53742fa8eb7b747045ca88389d155d1d778b95aafb04094e132ce4080438e4be |

委方第三道门候选 1：只立判据、不授身份。四判据：I1 行为身份／I2 跨承载不变（全部成员对重算同 P_c）／I3 装置单跳可传递（Q≤P_c，完整函数集可解码）／I4 独占位点 I4a 或覆盖登记 I4b（更细分辨、按完整函数集包含）。

独立零导入全量（3×36⁴ 配置×16 词）：I1/I2/I3 均 **26/26**；I4＝**25 类 I4a、类1 I4b**——类1 唯一见证 Q（(2,2)→(3,8) p=1、Q=P1 九块）命中 {1,3,4}，B(3)、B(4)⊆B(1)，登记为覆盖 3、4 的更细行为、不重复计。对抗注射判门均拒；审计 **PASS .95、criteria_sound/result_exit_correct=true**；两条 docs 建议已采纳。装置/代码零改动。

身份授予须委方终审 STOP-G（本线第四道裁决）；一般多跳、60146 独立。

### Sub-instruction Set Grant v0.1 · 身份授予终审：BR-W 拥有 **26 成员子令集**（25 独占＋类1 覆盖登记）

| 文件 | sha256 |
|---|---|
| docs/SUBINSTRUCTION_SET_GRANT_v0.1.md | 5b5303e4fc2fc1fd3ad12e8064720662f0d62fcb4ce29e88d7672bda73c8fb27 |

委方 10-06 终审授予（身份事件、无新实验、零装置改动）。依据四身份条件全闭合：I1 行为身份／I2 672 成员重算零例外／I3 PairChannel 装置 26/26 单跳传递／I4 25 独占＋类1 覆盖登记；判据独立审计 PASS .95。类 1 因 B(3)、B(4)⊆B(1) 作为更细分辨单列、不重复计数。

阶梯封口：**Cell → 函数 → 行为 → 子令**（逐级被逼出，非人工设计）。

边界：一般多跳仍 OPEN、60146 独立悬挂，均不随授予成立；不主张程序自组合/编排主体/carrier/re-entry/L4–L6 等。**Execution STOP 于本裁决点**；后继（多跳、程序组装、60146、模块对外门面收口）须委方另案授权。

### Program Composition Formation v0.1 ＋ Audit v0.1 · 子令程序组合：终态层一般多跳 CLOSED 26/26＋逐级正确性判据（终点 26/26、贯穿 20/26）

| 文件 | sha256 |
|---|---|
| docs/PROGRAM_COMPOSITION_FORMATION_v0.1.md | 745e0c0a1871a488cdd02b2ac9fbec045329d3457beeeb031f4dc7f6cf53db09 |
| docs/PROGRAM_COMPOSITION_AUDIT_v0.1.md | 22d9011df8c257e5fc4c3d6ab4205954e5dd8e5872d663d48f3e3337fb0304b0 |

委方 10-06 STOP-G 候选 1 窄授权（无装置改动、不扩 L、不碰 60146、不做 Run）：把 PAIR_CHANNEL §3.3「一般多跳 OPEN」收口为终态与逐级两类事实。多跳链＝通道相位串接、两轨各自独立，pair 输出分区＝两标量分区公共加细。

**终态层机械封账**：切分 (1,1,2)（105 个不同标量分区）与 (1,1,1,1)（260 个）下，全部 **26/26 子令**各有一般多跳终态见证（missing＝∅）；63/1296 为其固定外对小宇宙投影。**逐级判据（pre-data）**：子令 c 的前缀块集 S_c(q)，中间跳诚实＝携带相同 pair 值的前缀非 c_k-可区分，终点＝精化目标子令。切分 (1,1,2) 枚举：3,339 个逐级签名（首跳对 26 类全兼容），**268,596 个组件签名对**有逐级见证。终点覆盖（逐跳类可变）**26/26**；单目标贯穿严格口径 **20/26**（缺 17、18、19、22、24、25，只能由变类程序完成；严格计数与变类逐位相等）。

独立审计（零导入、异代码形态：位元组＋段状态映射表＋等价对关系）全量复算逐项 0 偏差，5 项对抗注射/已知阴阳控制机械翻转，判 **PASS .96、formation_sound=true**，无缺陷无勘误。结论不主张编排主体／程序嵌套／60146 闭合／carrier、re-entry、L4–L6 等；深度受词长约束。**Execution STOP 于本封账点**；后继须委方另案授权。

**2026-10-06 docs-only errata（委裁①，封账数字零改）**：§6 所列 /tmp 复算入口随 10-06 /tmp 系统清空失效，全部置换为库内 `urd_lab/brw/tmp/` 等效链——`brw_regen_merge.py`（26 类分区全钉）／`brw_regen_terminal.py`（§3：105/260 分区、两切分 26/26）／`brw_regen_staged.py`（§4：3,339／268,596／逐目标计数／严格 20/26 全钉）；AUDIT 头注 /tmp 脚本同此失效，其 §4 复算职能由 `brw_transition_structure_audit.py` 承继。勘误核验：diff 仅触 §6；库内三脚本链按封账钉逐条断言全过；Formation 正文封账数字零改。原审计 PASS .96 不受影响。

### Program Transition Structure Formation v0.1 ＋ Audit v0.1 · 子令程序转换空间：前缀可区分性诱导的 20+6 两层结构

| 文件 | sha256 |
|---|---|
| docs/PROGRAM_TRANSITION_STRUCTURE_FORMATION_v0.1.md | 0e6a91c574821c36ebdb442700972d96f85f6ba2c328960fe734ac6b1890e142 |
| docs/PROGRAM_TRANSITION_STRUCTURE_AUDIT_v0.1.md | 788281cf0978b068796e3120576c52227231a95bb6bbde5a22d276935e1dbea3 |

委方 10-06 授权正式 Formation 封账（只封转换图事实／无特殊桥梁／机理压缩三项；不授权扩 L、换切分、程序嵌套、60,146）。转换边 c→t＝存在逐级见证对第 2 跳诚实集含 c 且终点精化 t。

**转换图事实**：26 目标全可达、538/676 边；20 核心类 {0–16,20,21,23} 出度 26 含自环，6 受限类 {17,18,19,22,24,25} 出度 3 恰入 {1,3,4} 无自环；入度 {1,3,4}＝26、其余 23 目标＝20；第 2 跳诚实集恰两形状（全26 ×95,904／核心20 ×172,692）。**无特殊桥梁**：6 受限目标 pred 均＝整个核心层，最小桥梁覆盖＝1，桥梁是核心层整体能力非子令身份。**机理压缩**：2-bit 前缀可区分性图恰分两团——20 类空图／6 类同一张 4 边环图；引理链 M1（空图⟹恒诚实，268,596 对 0 违例）、M2（受限类仅现于 95,904 全 26 形状对）、M3（全 26 形状对终点只落 {1,3,4}）逐条机械闭合，严格/变类二分获机理层解释。

独立审计（零导入、异形态：itertools 原始序规则＋整数词＋frozenset 诚实＋相等掩码备忘精化）全量复算零偏差，输入完整性钉全过，对抗注射 A（篡改→256,932）／B（判门反转→76,788）／C（对象错位→0）机械翻转、F（标号置换边集不变）证实内在性，判 **PASS .96、formation_sound=true**，无缺陷无勘误。成立域严格限 L=4、切分 (1,1,2)、当前逐级判据；「20+6」不提升为 BR-W 普遍定律。工作件与复算入口在仓库内 `urd_lab/brw/tmp/`（2026-10-06 /tmp 清空后按封账钉重生验证）。**Execution STOP 于本封账点**；后继须委方另案授权。

### Program Legality Verifier Formation v0.1 ＋ Audit v0.1 ＋ 物化 ＋ Materialization Audit v0.1 · 程序合法性验证＋执行机器

| 文件 | sha256 |
|---|---|
| docs/PROGRAM_LEGALITY_VERIFIER_FORMATION_v0.1.md | 48a308ae42166e894b191234d89dd3e72363fe9311a504e1cd3a8e4d0f0443dd |
| docs/PROGRAM_LEGALITY_VERIFIER_AUDIT_v0.1.md | 8c425948837e78b67c25df180863f20a5a4bb2c94a3e3d0bc30ab7b301150c69 |
| docs/PROGRAM_LEGALITY_VERIFIER_MATERIALIZATION_AUDIT_v0.1.md | 857ae1426d1f6470e7cc882e1faff5a158e7c9e4140be95fafc27657928ba59f |
| brw/verifier.py | 044351fc6a504ffb26f0ae307e116cfacef6969ee61e4df6ce23837417395d75 |
| tests/test_verifier.py | 42cf79a5c3df8795b3bcbb99da8bf06b3f5769f6d2a732f48cf73b59d8af17c3 |

委方 10-06 裁决授权候选 2（十条 scope 锁逐字入契约 §9）：现有 26 子令＋现有转换图＋现有逐级正确性判据，输入候选链＋目标，输出 ACCEPT／REJECT＋证书；第一阶段只答「现有封账能力能否独立成为可调用的验证＋执行机器」。契约 pre-data：7 种多胞切分；判据逐字沿用 PROGRAM_COMPOSITION §4.2（含偏严口径注记）；裁决有序互斥穷尽——ACCEPT／V-k（最小失败边界）／V-T0／V-T1＋V-F0–F4 格式拒绝；证书含逐跳对诚实集、T、联合分区 Q、精化见证、(1,1,2) 边登记（「冗余但展示」，⊆538 边图）、逐词执行段。阴阳对照钉死：P1＝封账 (1,3) 类 1 见证 (2,3)/(2,8)（T={1,3,4}、Q=P₁、16 词执行表）、P2 (1,1,2) t=21、P3 (2,2) t=23；N1–N6 覆盖 V-1/V-2×2/V-3/V-T0/V-T1。

Formation 独立审计（零导入异形）**PASS .95**：跨 Formation 钉（3,339／268,596／538／pred(21)）全过；七切分全签名对**裁决普查**（互斥穷尽）——ACCEPT 对：(1,3) 72、(2,2) 310、(1,1,2) 310，其余四切分 0（(3,1) 全 V-1；(1,2,1)/(2,1,1) 主 V-2；(1,1,1,1) 主 V-3）；§5 判据层登记（R1 vacuous、(1,1,2) 无 V-2）成立；对抗注射 A/B/C 全翻转。

物化 `brw/verifier.py`（纯 stdlib＋仅 import brw.channel；分区由调用方供给，不携自有数据）＋测试 27/27；既有四测试套零回归。物化独立审计 **PASS .95**：生产 vs 异形 **42,295 次调用 0 不符**（四切分全量＋三切分步进采样）、310 个 (1,1,2) ACCEPT 证书边列表全 ⊆ 重算 538 边图、对抗注射全检出；`__init__` 门面未动（收口属未授权登记项）。**第一阶段回答：能**——附带机械事实：合法程序只出现在 (1,3)/(2,2)/(1,1,2) 三切分。第二阶段（LLM 候选生成器接入）未授权，**Execution STOP**。

### Adder Task Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 任务线③ 2-bit 加法器观察实验

| 文件 | sha256 |
|---|---|
| docs/ADDER_TASK_FORMATION_v0.1.md | 9ffb2a3ffbd0094e3a362980d228c0c331f2e69d1ce808b991a03ccd31c81dfa |
| docs/ADDER_TASK_AUDIT_v0.1.md | dd9631748b7645132816023cb0e437376f866ebb9e4457cc9c162ad08ecb880c |
| docs/ADDER_TASK_RESULT_v0.1.md | 1c72e3d1c7cdf298209fed98d0f47a4a5eaf623e83d2e5ef254d2f574cd16974 |
| docs/ADDER_TASK_RESULT_AUDIT_v0.1.md | 758b3605e7f1759c950dc577994469262b4cbd80ef11e3aef49b7d786e6c262e |
| tmp/brw_adder_run.py | 4c65ae6a02dcfe4a1efef373facc6cc4c5da815cdc7e2a0d56e52375ec907316 |

委方 10-07 裁决授权任务线③（scope 锁逐字入契约 §9）：2-bit 加法器仅用于观察真实任务依赖与 Verifier 自发边界的关系；比较器 A>B 为对照臂；不授权 LLM／新子令／L 扩展／改 Verifier。契约 pre-data：编码 w=(a1,a0,b1,b0) 唯一约定；候选机械构造（认证宇宙从封账输入重算，7 任务臂＋3 对照臂，F_X＝精化臂内全部位的联合分区）；预测 P-1（|Q|=50、活切分恰三）／P-2（F_all 单例）／P-3（对照 ∅/∅/非∅）／P-4（Q_add 精化 O）；度量 M1 压缩格／M2 Q_add 身份／M3 边界存活／M4 变量对齐／M5 对照；阅读规则 R-1/R-2/R-3 与「不救」条款；四出口纯函数。

Formation 独立审计（零导入异形，不读 layers 探针产物）**PASS .95**：P-1…P-4 全复现（Q_add＝9 块单例、严格细于 O——额外区分＝对角词 A=B）、§2 内部一致性 8/8、死切分 T 阶段钉 72/360/684、出口分类法 32 组合全定义互斥、三对抗注射全真实扰动；登记 AUD-ADD-OBS-1（非阻塞）：M1 双主链 4→1→1，R-3(b) 执行前已由封账输入定假。

执行（brw_adder_run，重跑字节一致 sha ba903b8d）＋结果独立审计 **PASS .95**（全字段 0 不符、死切分复核、三注射含元注射全检出）：出口 **EXIT-NOT-ALIGNED**，唯一失败条件 R-3(b)——{s0,s1} 已唯一压出 Q_add，c 在可行性序上免费，「每位输出各消耗一层可行性」的强对齐在本任务/本编码/本判据下不成立；(a) 边界维度操作数对齐确实出现（Q_add 在三活切分各恰 2 对见证、对诚实集全 FULL、T={1,3,4}）；(c) 失败侧同时在（A>B 处处 V-T0）。M4：Q_add 与 14 个真变量子集分区全不可比、不精化操作数/进位分组。按契约 §8：否定读法限本任务本编码本判据，不推出第 27 子令之必要或不需要。**Execution STOP**；LLM 接入/换编码/新任务臂均未授权。

### Boundary Forcing Scan Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 边界强制群体扫描（跨任务强制边界谱与边界间稳定关系）

| 文件 | sha256 |
|---|---|
| docs/BOUNDARY_FORCING_SCAN_FORMATION_v0.1.md | eeb0a8c10393c5790fc0968db0caee0e806382d1ae9592ec717cd337aa60f165 |
| docs/BOUNDARY_FORCING_SCAN_AUDIT_v0.1.md | b16e33b26398c2d04cef8ff3cf4928e801e2a1a32b7f8641851bc5945ac8f669 |
| docs/BOUNDARY_FORCING_SCAN_RESULT_v0.1.md | e5a4eef94dfc17deacb701c4f97587d9acb78c1af2c884d439578f1d8bbb2be3 |
| docs/BOUNDARY_FORCING_SCAN_RESULT_AUDIT_v0.1.md | 69b00307168a684dfe300a50bfe30a8e0226f05785cae64bb6eb5777d1cb68ed |
| tmp/brw_boundary_scan_run.py | 55ac1afdf92a9d9fdf821a29f89e83b153f7f925d63763cd4e5b51e6c3789958 |

委方 10-07 演进裁决（加法器 STOP-G 候选 1+2 合并，scope 锁逐字入契约 §9）：群体机械扫描为主线、边界强制窄实验并入为登记子集；目标逐字＝「寻找是否存在跨任务重复出现的、被任务强制的边界，以及这些边界之间是否存在稳定关系」——不写「寻找层」（证据三级：约束分区→强制边界→层；Verifier＝机械尺子非造层者）。契约 pre-data：状态四态（dead/forced/flex-all3/flex-mixed）＋F_X＝∩F_f 恒等式＋边界强制机械化（∅≠F⊆J24）；24 登记位封闭自然族清单（加法器 7／乘法器 11／比较器 3／parity4·AND-red·OR-red 3）；预测 P-1…P-7（宇宙钉、forced=4,194、p1 forced(1)、|F| 分布、族状态表、遗传零违例、严格链容量 120,848）；度量 M1 强制谱／M2 承载排名／M3 族表／M4 条件强制联合分布（主要新机械内容）／M5 J24·p1 剖析／M6 严格链登记；阅读规则 R-1…R-5（谱非孤例／组合逼界／稳定关系限本粒度／不判层／尺子定位）；二出口。

Formation 独立审计（零导入异形）**PASS .95**：P-1…P-7 全复现、定义机械（四态穷尽互斥、F 交恒等式 24/24）、出口分类法 128 组合全域、三注射真扰动检出；审计过程自纠 1 处（P-6 违例条件极性写反→8,386 假违例→修正 0 违例，非契约缺陷，如实登记）。

执行（brw_boundary_scan_run，重跑字节一致 sha c66af8f5）＋结果独立审计 **PASS .95**（全字段递归比对 0 不符、注射 A/B/C 含元注射全检出、确定性）：出口 **EXIT-SEALED**。封账事实：M1 强制谱 forced 4,194（43.76%）／flex-all3 4,206／flex-mixed 1,184——边界强制是谱非孤例；M2 forced 散布 24 个 J24 分区（top-1 仅 8.69%，无主导分区）且 81.3% 强制函数单见证；M3 族内 forced 仅 p1 与 {p1,p3}（同一见证分区，遗传非新生），乘法器全组合与比较器 g/{g,e} dead；M4（主要新机械内容）新生强制 flex∧flex→forced＝146,752 对>0（组合逼界机械存在）且唯一来源 flex-mixed×flex-mixed、联合死亡 25,066,760 对（约 171:1）、自然族 24 登记位无 flex∧flex→forced 例（族对致死或遗传）；R-3 零违例规则四条——遗传（forced∧任意→forced∨dead）、all3 封闭（all3∧非forced→all3∨dead）、新生强制单源、forced×flex-all3 恒死（单向 17,639,964 对 0 例外）；M5 J24 全为 ≥7 块更细分区、p1 见证＝9 块分区 0123234516373758；M6 严格链容量 120,848 仅作精化代价侧登记不作边界证据。按契约 §8：强制谱存在 ≠ 层出现、J24 不命名「第二层」、不推出第 27 子令之必要或不需要。**Execution STOP**；LLM／walk-synthesis／L 扩展／改 Verifier／编码敏感性对照（另案）均未授权。

### Boundary Relation Scan Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 边界关系扫描（强制边界间机械关系登记）

| 文件 | sha256 |
|---|---|
| docs/BOUNDARY_RELATION_SCAN_FORMATION_v0.1.md | 2e544d0b2250e0dd21522e3ca1344b6e678151566a38e14ee591e5efb70920d8 |
| docs/BOUNDARY_RELATION_SCAN_AUDIT_v0.1.md | 044747045a58aa187ecaaa0468a4107a0c6ced2a68b03df66b0c0b9357b47bd3 |
| docs/BOUNDARY_RELATION_SCAN_RESULT_v0.1.md | aa9b393f1d3bde019c725b627fe0b79ac2c9f68b14b70a9912b13f968fc21466 |
| docs/BOUNDARY_RELATION_SCAN_RESULT_AUDIT_v0.1.md | 10981e4ea28b6405f43689b6ac33d10ab391f20f38f273cc3183ca81ed7421ea |
| tmp/brw_boundary_relation_run.py | 7aac37570d2c46935c2c7a4b89512c8150dad439e57c37e348dd96d055599b56 |

委方 10-07 定向（边界扫描封账后，研究链 Boundary emergence→relation，scope 锁入契约 §9）：只问「不同强制边界之间到底存在什么关系」——六格共存／排斥／蕴含／独立／新生／顺序；不判层、不回修 R-3(b)、不重复群体扫描。契约 pre-data：边界＝24 个 J24 分区（机械编号 B0–B23）；$D$ 掩码与细化等价引理；六关系机械化；276 对四类配分（refine+co／co／excl／surv-third）；预测 P-1…P-8（宇宙钉、24 行身份表、蕴含 6 对、共存 103 边、组合总量、新生承接分布、分类配分、Z1–Z6 零违例规则候选）；阅读规则 R-1…R-5；二出口。

Formation 独立审计（零导入异形）**PASS .95**：P-1…P-8 全复现、§2.3 等价引理 576 对双向确认、出口 256 组合全域、三注射真扰动检出；候选准备探针（分析级 brw_boundary_relation_postmortem）入库。

执行（brw_boundary_relation_run，重跑字节一致 sha 56083b88）＋结果独立审计 **PASS .95**（全字段递归比对 0 不符、注射 A/B/C 含元注射全检出、确定性）：出口 **EXIT-SEALED**。封账事实：M2 蕴含恰 6 对全 Hasse 覆盖、两个 V 簇 {B0,B3,B4}→B5 与 {B7,B8,B9}→B11（粗 7/8 块→细 9 块）、无 ≥3 节点链；M3 共存 103/276 边（top B9×B11=206）；M4 组合交通 28,047,616／死亡 24,751,728／存活 3,295,888、全排斥 20 对（B17 涉 6、B14 涉 5）、第三边界中介存活 2,040 条；M5 新生承接 23/24 边界、top-1 B16（＝p1 见证）37.19%、top-3 53.71%、B19 唯一零承接；M6 配分 6/97/20/153 无真空。零违例规则 Z1–Z6（蕴含⇒共存权重＝粗端 load；singleton=0 ⟺ 有细化后继；无长链；全对有交通；无真空；B19/B16 极值）。按契约 §8：六关系登记 ≠ 层出现、V 簇 ≠「两层」、surv-third 不读作互不影响、不推出第 27 子令之必要或不需要。**Execution STOP**；LLM／walk-synthesis／L 扩展／改 Verifier／换编码均未授权。

### surv-third Provision Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · surv-third 承接机理（第三边界提供什么）

| 文件 | sha256 |
|---|---|
| docs/SURV_THIRD_PROVISION_FORMATION_v0.1.md | 7dd829dceb64af58b974e24655d2bc95732f8c0f1dfbd89fd1a45347390d9a9b |
| docs/SURV_THIRD_PROVISION_AUDIT_v0.1.md | b516b69b2ed2d89b4dfd5a0adf113b41772acec38ed3864840663a08c51fc08e |
| docs/SURV_THIRD_PROVISION_RESULT_v0.1.md | c04e25dff7a6b47edcec651e6519657d7d0a71be69c081391c309bd0e5914b43 |
| docs/SURV_THIRD_PROVISION_RESULT_AUDIT_v0.1.md | 1f63b53dedada89ec284c1e9cba4cc6d078a3bd4fcafea7796001fcb9ba7049a |
| tmp/brw_surv_third_run.py | 231a13a1503d1e1b879693bf416015f2586ef15ef4ed460db72faa8ab9341e41 |

委方 10-07 定向②（关系扫描封账后，研究链 Boundary relation→关系的条件性；scope 锁入契约 §9）：只问「第三边界到底是在提供什么，使原本不能直接共存的两个边界重新获得可行性」；明确排除再扫描更多二元边界关系；不判层维持。契约 pre-data：L1 覆盖引理（$F_f=\{Q:D_f\subseteq D(Q)\}$）操作化；承接者＝$F_{f1}\cap F_{f2}$ 的 J24 位（自动第三）；提供量＝覆盖／超额 slack／取材模式（重组 vs 增补）／位置／唯一承接／服务／碎片；预测 P-1…P-8；零违例规则候选 T1–T8；阅读规则 R-1…R-6；二出口。

Formation 独立审计（零导入异形）**PASS .95**：P-1…P-8 全复现、出口 256 组合全域、三注射真扰动（A 类篡改宇宙动、B 抹除非 singleton 交叉参与者 funpairs 42,688→42,392、C D(B5) 故障翻转 T8）；singleton 交叉对本契约恒等扰动的语义登记在案；候选准备探针（分析级 brw_surv_third_postmortem）入库。

执行（brw_surv_third_run，重跑字节一致 sha 5bd57a4b）＋结果独立审计 **PASS .95**（全字段递归比对 0 不符、注射 A/B/C 含元注射全检出、确定性）：出口 **EXIT-SEALED**。封账事实：M1 L1/L3/覆盖/需求全宇宙 0 违例；M2 承接 485 关联、|R| 分布 {1:27,…,9:4}、2,040 third 条目分解 surv-third 占 970；M3 **重组 236（双向取材 236/236 零违例）／增补 249（novel 1–9）**、共同细化恰 2；M4 位置 II 463（95.5%）／RI 18／IR 2／RR 2，22 条可比承接全走 V 细端（T7 零例外）；M5 存活交叉 42,688 对、**承接从不紧贴 slack≥8（T5 零违例）**、shared[1,54]／union[29,96]；M6 **V 细端精确积分**——D(B5)＝D(B0)∪D(B3)∪D(B4)、D(B11)＝D(B7)∪D(B8)∪D(B9) 恰等（T8）；M7 **唯一承接 27 对**、B19 唯一零服务、无权对等服务 10 对（8 对加权亦等，成因未问 R-5）；M8 碎片分布、碎片 1 ≡ 唯一承接。零违例规则 T1–T8（覆盖引理／自动第三／承接必覆盖／交叉有需求／从不紧贴／重组双向取材／可比承接走 V 细端／V 细端精确积分）。按契约 §8：承接机理登记 ≠ 层出现、唯一承接 ≠ 生成顺序、T5–T8 ≠ 跨宇宙定律、不推出第 27 子令之必要或不需要。**Execution STOP**；LLM／walk-synthesis／L 扩展／改 Verifier／换编码／编码对照（另案）／宇宙自同构探针均未授权。

### Boundary Input Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 边界输入可行性（D(B) 自然通道普查）

| 文件 | sha256 |
|---|---|
| docs/BOUNDARY_INPUT_FORMATION_v0.1.md | 228979290dd8fc65cf0988bbb15e2bcf5f1f651c1bcdb9002c4d297152902824 |
| docs/BOUNDARY_INPUT_AUDIT_v0.1.md | 8973c1c9f8810ea47fce40e81cb5249354927fb094e52ee023a267f799f03b40 |
| docs/BOUNDARY_INPUT_RESULT_v0.1.md | 551d9ee7b26559c7c43d36727a598385167af20823432045aa9d9f8d6add433a |
| docs/BOUNDARY_INPUT_RESULT_AUDIT_v0.1.md | 8e2ef171891bcdff0018ebe357e1a05c75c1b69cacdca209aa5bb0f04afd2eb4 |
| tmp/brw_boundary_input_run.py | b1329beb5ac0bf8c9ff262809680173a35b86329c411594a67275b37445fb867 |

委方 10-07 定向③（surv-third 封账后，研究链 可计算对象→动力变量？；scope 锁入契约 §9）：只问「D(B) 这个已经存在的机械表示，能不能自然地成为下一轮结构生成的输入」；判据＝能且不需硬塞新机制才算结构生成结构；明确不命名变量／二生三。契约 pre-data：自然通道判据 N1–N3（类型已定义／对象已封账／差异可检测）＋驱动口/判据口二分＋一阶/二阶分层；三层普查（分析/可行性、程序合法性判定、动力）；预测 P-1…P-8（宇宙＋负载、J26==类集合等式＋J24∩类=∅、53 行端口表、层 B 三锁＋ACCEPT 控制、层 C 四口强制、基数表、E1–E3 无实现、三层裁决推导）；阅读规则 R-1…R-6；二出口。

Formation 独立审计 **PASS .95**（宇宙零导入异形＋端口普查独立 inspect 遍）：17 检查 0 失败、出口 256 组合全域、三注射真扰动（A 篡类宇宙钉全动 QU 50→47/J24 24→22、B 删加行检出、C 负载钉检出）；AUD-OBS-1（参数名扫描代理的语义边界）非阻塞登记；候选准备探针（分析级 brw_boundary_input_postmortem）入库。

执行（brw_boundary_input_run，重跑字节一致 sha 074730ff）＋结果独立审计 **PASS .95**（全树递归 0 不符、注射 A 37 路径分叉／B 表行检出／C 元注射检出、确定性）：出口 **EXIT-SEALED**。封账事实（三层裁决表）：**层 A 分析/可行性＝自然通道存在且在用**（J24⊂QU 24/24、QU 50/50 已实现、负载 60–460 零空缺、PairChannel.refines 判据口可供应边界标号）；**层 B 程序合法性判定＝边界不可点名**（classes arity 锁 26（25/27→ValueError）、target 锁 0–25（26→V-F3）、**J26==26 类集合等式**＋**J24∩类=∅**——26 子令类恰为 (1,3) 可实现认证联合分区全体，24 边界无一可被 target 点名）；**层 C 动力＝无驱动口**（驱动输入穷尽为一阶类型：事件/词/规则索引/Z3² 种子/切分点/无参 reset，四口类型强制实测全检出；全包 53 行端口表中分区类型参数恰 2 处皆判据口，无 mask/边界索引/QU 分区驱动参数；编码候选 E1 索引→词（24>16 须双词摆放约定）／E2 mask→事件流（须配对手序约定）／E3 mask→种子（mod-3 有损塌缩）皆无实现）。按委方判据：D(B) 已是判定与分析的自然输入；不能自然成为综合选择/动力驱动的输入——进入层 B/C 的任何路径皆须新编码约定。按契约 §8：层 B/C 否定仅限当前 spec（非普遍定理 R-2）、不授权任何编码构造/动态喂入试验/物化 Ψ、不命名变量/结构生成结构/二生三、不推出第 27 子令之必要或不需要。**Execution STOP**；LLM／walk-synthesis／L 扩展／改 Verifier／换编码／编码对照（另案）／宇宙自同构探针均未授权；动态喂入试验若需要另案 STOP-G。

### Two-Round Task Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 双轮任务存在性（边界 → 下一轮结构生成？）

| 文件 | sha256 |
|---|---|
| docs/TWO_ROUND_TASK_FORMATION_v0.1.md | e7cd05f85c1ccac5881ef508bdcf23bd94f3b8e49a605b4c581a6a8a4850dcbc |
| docs/TWO_ROUND_TASK_AUDIT_v0.1.md | ddd88c7ddd4d4dccd07fd1b951ed0760f78b94764fac39cc6fec79ec9391c32b |
| docs/TWO_ROUND_TASK_RESULT_v0.1.md | 2870919b55eb1f97215bb1e05f8acb502c5f7fdb8346c8c66f800dcf1b0adf6c |
| docs/TWO_ROUND_TASK_RESULT_AUDIT_v0.1.md | f65b41c861495418d38ebdcd4f86aedfb779cc9303445fee4ca35dc373baadff |
| tmp/brw_two_round_run.py | 4aec1bb84a61dab2a4d72b228ad218160f52dbb53a407c9b317d06d264d4c4d0 |

委方 10-07 定向④（边界输入封账后；同型先例第五次：定向散文＝授权判据先行管线）：核心条件逐字「第一轮产生的边界，必须成为第二轮继续完成任务所必需的信息」；方向＝递归拆解/自适应路由型任务；硬判据四点逐字（①边界不能预先定义②必须影响第二轮正确动作③抹掉后第二轮须可机械检测失败④不能经现有状态/事件/普通 seed 重编码绕过）；闭合分支逐字「如果前者（边界只是关于结构的描述），当前 BR-W 到此为止是闭合的」。契约 pre-data：判门 G1–G4 操作化（REQ 必需关系 ⟺ D(B)⊆INT[f]；G3＝E-partition 抹除 ⟺ 实现集变空；G4＝通道存在性＋任务合法性双审）；预测 P-1…P-10（宇宙、必需普查 3,800 全外在、二分 18+6、偏序 6 边、严格配对 0、链 576、基数锁 64<102、抹除双表、通道 Z3²<24≪2^120、宇宙固定性）；阅读规则 R-1…R-6；三出口（EXIT-NO-CANDIDATE＝委方明示合法出口）。

Formation 独立审计 **PASS .95**（宇宙零导入异形，从不读探针产物）：32 检查 0 失败、出口分类法 16 组合全映射、三注射真扰动（A 篡类宇宙钉全动 QU 50→47/必需 3,800→3,696、B req 钉检出、C 抹除选择性对照——恰抹杀必需者、放过非必需者）；**AUD-01**（P-5 钉文「∀b 第二因子＝0」对 6 粗端为假——配对 0 由双因互补见证）检出并封账前原地修为双因分解；候选准备探针（分析级 brw_two_round_postmortem）入库。

执行（brw_two_round_run，重跑字节一致 sha 9e6be409）＋结果独立审计 **PASS .95**（全树递归 0 不符、注射 A 39 路径分叉／B M1 表行检出／C 元注射检出、确定性）：出口 **EXIT-NO-CANDIDATE**。封账事实：**必需普查** 3,800/9,584 函数必需 ≥1 边界且**每条必需皆外在**（基数锁 max|D_f|=64<102=min|D(B)|——内在必需机械不可能）；**二分定理** 24 边界＝18 force-only（req(b)≡R1(b)，必需者恰为自身单例，单例总 3,408）＋6 require-only（B0/B3/B4/B7/B8/B9＝两 V-cluster 粗端，零单例）；**细化偏序恰 6 边**（(0,5),(3,5),(4,5),(7,11),(8,11),(9,11)，深度 1）；**严格配对（唯一强制→被他者必需）总数 0**（双因互补覆盖 24 边界）；**细化链 576＝3×100＋3×92**（细端单例必需粗端＝静态包含，B0 必需者 mask 解剖 {(5,):100,(0,5):44}）；**G4 双向夹死**——结构留存无通道（续轮口 Z3²＝9 态<24 身份≪2^120 内容；E3 有损；驱动口分区参数 0；J24∩类=∅）＋数据留存可归约（块身份＝f(B,w)，B 静态可导、w 经词口重供 → 绕过成立、任务型不合法）。四门裁决：G1 可满足、G2/G3 静态成立（动态留存为空）、G4 夹死——**无三元组同时满足 G1–G4；边界停留为「关于结构的描述」，不成为「产生下一结构的原因」**（委方闭合分支的机械证据）。按契约 §8：一切否定仅限当前冻结栈（非普遍定理 R-1）、不授权编码构造/动态喂入试验/物化 Ψ、不命名变量/结构生成结构/二生三、不改动在先各封账、不推出第 27 子令之必要或不需要。**Execution STOP**；动态喂入试验若需要另案 STOP-G。

### Structure Recursion Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 结构递归生成任务（第一不可继续位置＋最小需求）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE_RECURSION_FORMATION_v0.1.md | f36726fdc6e3db3832979354445801037b1e74c348ff6402c0abba1ff09a07f2 |
| docs/STRUCTURE_RECURSION_AUDIT_v0.1.md | f63acde6c2ac0788a9b6faf4535bc53e1076bb6f59d59fe5ced358844f895a01 |
| docs/STRUCTURE_RECURSION_RESULT_v0.1.md | 13f0c6c08c41ab33f02156259247793f4777de18f7e57ec65602342765b70747 |
| docs/STRUCTURE_RECURSION_RESULT_AUDIT_v0.1.md | c9f4f96465bb42bca8ea1f38d98eaac3b6c8e87404678ea701af7fa860f6366a |
| tmp/brw_structure_recursion_run.py | 5ead8c58ba1c68c0ddaff398072c7fbb6e104030ed39652ed8751277cd9866b5 |

委方 10-07 定向⑥（双轮任务封账后；同型先例第六次）：「结构生成结构」本身＝真实任务，命名**结构递归生成任务**（S₁ 须作为对象参与生成 S₂，S₂ 同；**硬禁止**降级编码为普通事件/seed/规则索引）；方法逐字「任务可以直接确定，不能直接确定机制」——冻结栈、定义「第二轮确实使用 S₁」、跑现有能力、记录第一次不可继续位置、问「最小缺什么」；真正问题逐字「第一轮产生的结构，究竟最小需要以什么形式存在，才能让第二轮真正使用它」。契约 pre-data：使用判据 U1 参与／U2 有效（真实非恒等注射）／U3 保真（降级编码禁令写入型检）＋U4 生成性强弱读法分账；生成链 S0–S7／转换 T01–T67；first-break＝首个 U1∧U2∧U3 失败转换；预测 P-1…P-12；M6 最小需求表推导规则（需求刻画非机制设计）；阅读规则 R-1…R-7；三出口。

Formation 独立审计 **PASS .95**（宇宙零导入异形，从不读探针产物；brw 仅 inspect 普查）：17 检查 0 失败、出口分类 4 组合全映射、四注射真扰动（A 篡类钉全动、B 钉值检出、C 元注射判定树翻转 BREAK-LOCATED↔CHAIN-CLOSED、D 机制设计记号扫描）；**AUD-01**（P-7 钉文「均为 verifier 判断口」——refines 实在 PairChannel 上）检出并封账前原地修为点名两行；候选准备探针（分析级 brw_structure_recursion_postmortem）入库。

执行（brw_structure_recursion_run，重跑字节一致 sha 4b51251b）＋结果独立审计 **PASS .95**（全树递归 0 不符、注射 A 38 路径分叉／B M1 表行检出／C 元注射检出、确定性）：出口 **EXIT-BREAK-LOCATED**。封账事实：**T01–T56 全段使用成立**（U1 数据流／U2 双注射——衬底 W16[0] 翻转 24 见证规则、类 P[21] 交换 QU 50→47／J24 24→22／REQ 3,800→3,696——／U3 型检全过，T23 U2 封账复引 d1f9b132）；**第一不可继续位置＝T67 关系→回灌**（无消费者、无可注射对象、无结构型驱动口——普查 53 行 partition 型参数恰 2 皆判断/查询方法，`PairChannel.__init__(upstream, downstream)` 无结构参数；驱动口恰 6 类一阶，容量 1/4/5.17/3.17/2.81/0 bit）；**最小需求表**——R1 型（驱动侧结构型口，进入生成非判断，现状 0）／R2 容量（身份 ≥4.58／向量 64／掩码 120 bit，现有口无一满足，规则索引数值适配但语义降级不计）／R3 效（生成输出须成为所馈结构的函数，现状固定性 RULES×W16×P）。分析层递归三轮先例（d1f9b132／87602726·6d6fdb39／5fd28d01）登记：断点精确位于分析层→衬底回灌一段，非「递归处处失败」亦非「递归已成功」（R-2）。按契约 §8：一切否定仅限当前冻结栈（非普遍定理 R-1）、M6 仅需求刻画不反推机制/命名/接口/第 27 子令（R-3）、不授权机制构造/动态喂入试验/物化、不改动在先各封账。**Execution STOP**；是否立项构造满足 R1–R3 的对象＝委方另案裁决（STOP-G）。

### Minimal Realization Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · R1–R3 最小实现存在性＋0/1/2 保持（交集非空@身份粒度／内容粒度封闭）

| 文件 | sha256 |
|---|---|
| docs/MINIMAL_REALIZATION_FORMATION_v0.1.md | 8e69d1c23b79e7f948c09ed7c6f771b30c3c9dc6c78d7499f0c707804f58247e |
| docs/MINIMAL_REALIZATION_AUDIT_v0.1.md | 7f674e851ed01588437d93656cc99531cf4927c6acc6686e235f0cb4ab7d8d81 |
| docs/MINIMAL_REALIZATION_RESULT_v0.1.md | a3887d03c756dd20c89caed7e7dad5e7597c232821d8ece1a8b24c08f83fdb9c |
| docs/MINIMAL_REALIZATION_RESULT_AUDIT_v0.1.md | af778128d92ad5b1d72a1609cba2f35b0841824538a92cc90a7a6a5724d74f77 |
| tmp/brw_minimal_realization_run.py | 39a92ef5a27568e2e19910fcb2da091a46e3e170cde8e07ea2ccff28cd24b87f |

委方 10-07 定向⑦（定向⑥采认后；同型先例第七次）：「下一次真正值得做的 Formation，不应该再证明『缺口存在』——这已经证明了。而应该研究：**R1–R3 的交集是否存在一个最小实现，以及它是否能保持 0/1/2 这个最小单元，而不是把最小单元整个推翻。**」从三约束反推、不命名对象（「它最后可能叫 Boundary/Partition/Constraint/Structure 或完全是另一个东西——现在不要命名」）。契约 pre-data：可采性 A1 型（新参数类型＝16 词典范分区）／A2 约定自由（原料穷尽：差掩位原样／典范索引同数／MSB 二进制同法——定向⑥ U3 禁令操作化）／A3 容量／A4 效／A5 仅加式（d3=0，指纹仪器）；最小性序字典序 (d1,d2) 钉死；三粒度 G1 身份 4.58／G2 向量 64／G3 掩码 120 bit 全裁不事后选档；预测 P-1…P-10；阅读规则 R-1…R-7；三出口。

Formation 独立审计 **PASS .95**（宇宙零导入异形，从不读探针产物；brw 仅 inspect 普查）：15 检查 0 失败、出口分类 3 支全映射、四注射真扰动（A 篡类钉全动、B 容量 +30 翻转 G2 裁决、C W1 效力失效翻转出口 NONEMPTY→EMPTY、D 命名扫描）；两缺陷封账前原地闭合（均收缩 claim 非松门）——**AUD-01** W1/W2 域收缩为类(26)/边界(24)（QU 50 元索引超规则线域 36 与 5-bit 域 32；QU 非需求粒度登记，裁决不变）、**AUD-02** P-9 `__init__.py` 非「未封」——实封 v1.0 两表 `bbafbd34`（封时快照真实），经授权 Pair Channel 物化 6d6fdb39 合法变更至现行 `9d87079d`（supersession 登记、历史行不改写）；根因链＝MANIFEST 转义下划线→候选准备 regex 误判 unsealed，审计仪器纠正；候选准备探针（分析级 brw_minimal_realization_postmortem，4bd38495）入库。

执行（brw_minimal_realization_run，重跑字节一致 sha ccff28ae）＋结果独立审计 **PASS .95**（全树递归 0 不符、注射 A 18 路径分叉／B 容量 +30 翻转 G2／C 元注射检出、确定性）：出口 **EXIT-INTERSECTION-NONEMPTY**。封账事实：**G1（边界身份 4.58 bit）＝REALIZABLE，最小可采类 (d1=1, d2=0)**——存在性见证 W1 身份@规则线（276 规则对全可区分）／W2 身份@词线（位 0..4 全敏感）／W3 部分内容@词线（16/120 bit，登记部分）；A2 约定自由机械验证（BID/QU 典范排序序重导、同数识别无自由常数）；**G2（64）／G3（120）＝CAPACITY-CLOSED @d2=0**（最大可调制通道 α5 联合 42.66 bit；d2≥1 缺口登记 ≥22／≥78 bit 新状态维，抽象存在非探索非授权）；d1=0 类机械封闭（普查 53/2/0 复验）；**0/1/2 保持**：仅加式 d3=0，指纹仪器 13 件——11 封 0 漂移＋`__init__` supersession pin＋channel 未封基线。阅读规则：G1 只载身份，禁止读作「结构递归生成已成立」（R-1）；W1–W3 非接口非实现非命名（R-2）；封闭裁决仅限本冻结栈 d2=0 加式类本判据集（R-4）；数字限本宇宙 36/16/26/L=4（R-7）。按契约 §8：不授权构造/接口/物化/动态喂入、不实现 W1–W3、不命名、不改冻结件、不重开定向③–⑥。**Execution STOP**；是否立项实现某最小类对象（含 d2≥1 类是否值得）＝委方另案裁决（STOP-G）。

| 文件 | sha256 |
|---|---|
| SPEC.md | d98f47e4686e2977ca5183ab784f8e963f549555488086df810a035f259b9c7d |
| brw/substrate.py | e437009ee8816838263a5203d177c9445e34a0fbfd19ff9cd6534e7a1e5c7594 |
| brw/history.py | 9586aedb14e4734cf6d5814f25b4679646c0f0ebe49146ab358adf73b6f39c39 |
| brw/witness.py | 61e4e750d88ec5ec885a46921c6c7f0b57ec89c0e0461feb799ca005c3268bc4 |
| tests/test_brw.py | 25e4d4520727496903f286c18a8f4260c79edaf3b0c0d04807c0ad7f72a4c27c |
| audit_evidence/independent_check.py | b2ae8d2ce614a97b0dfb39a0bd2ff7f33e0f546766a662950ed070dfc2a54f82 |
| audit_evidence/independent_check_output.txt | 92e12ce9737ca608f359fc59ce120afcebff76b4039134102f2868da6c4d1332 |

### Identity Sufficiency Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · (1,0) 身份充分性（身份依赖 S₂ 存在@中槽形态／余族全裁不充分）

| 文件 | sha256 |
|---|---|
| docs/IDENTITY\_SUFFICIENCY\_FORMATION\_v0.1.md | b679af26c60d9ae3b5eeef51a62b29cee332667cfdf362b3729f742b9bcb69ef |
| docs/IDENTITY\_SUFFICIENCY\_AUDIT\_v0.1.md | 56ad4db6eb055e7b25edb5a517c06762125ec1dba7cc58f82338700761253616 |
| docs/IDENTITY\_SUFFICIENCY\_RESULT\_v0.1.md | 99d0a81b3790ef820e57a844b3ffa69e85a3eac88cd179120e9998bb4fb6f269 |
| docs/IDENTITY\_SUFFICIENCY\_RESULT\_AUDIT\_v0.1.md | 25bc95e7ae592f44987842664c8d216044160694934267460f06e748bf06525e |
| tmp/brw\_identity\_sufficiency\_run.py | cb708f9030b16476ba85b0fa98f8846da45f0c2e34fa15beec28d71adeae10eb |

委方 10-07 定向⑧（定向⑦采认后；同型先例第八次）：「真正的实验应该问：**一个『只携带结构身份、不携带完整结构内容』的最小对象，能否在下一轮产生依赖于该结构身份的、可检测的新结构？**」成功形态 S₂(B17)≠S₂(B18) 且非查表／非旧 rule-index 绕路／非 D(B) 偷运；scope 决定 d2≥1 不碰；禁令「不能马上做 B0→0…B23→23 让 Cell 吃这个编号」（降级编码绕过）。契约 pre-data：身份对象＝J24 典范索引（4.58 bit，不含 120 bit 内容）；族全裁 F1 W1 单通道 8 变体（切分×身份槽，上下文空间 36^k 存在式量化）／F2 W1 对级（1,296 伙伴）／F3 W2 词线（Z3 标量容量先验）；判据 C1 存在式单射（仿定向⑦ W2 ∃-效力先例，禁事后选档）／C2 反查表／C3 反绕路（声明类型＝结构身份）／C4 反偷运（零掩码位引用机械断言）／C5 型闭（典范 16 词分区）／C6 0/1/2 保持；上下文＝身份无关固定装置；候选准备探针地形数字（aeac235f，分析级未封账）禁用于拟合判据；预测 P-1…P-12；阅读规则 R-1…R-7；三出口。

Formation 独立审计 **PASS .95**（宇宙零导入异形，从不读探针产物；brw 仅 inspect 普查）：18 检查 0 失败、判据矩阵独立重裁（仅 F1 中槽过 C1–C6）、出口分类 3 支全映射、五注射真扰动（A 篡类钉全动、B 中槽见证→0 翻转出口、C F3 容量承重、D 动力学敏感性确定性搜索、E 命名/禁令扫描）；零缺陷。

执行（brw\_identity\_sufficiency\_run，重跑字节一致 sha 67cedd38）＋结果独立审计 **PASS .95**（全树递归 0 不符、注射 A 18 路径分叉／B F3 容量 +21 翻转 C1 且 C5 仍阻断 pass／C 元注射检出、确定性）：出口 **EXIT-IDENTITY-SUFFICIENT**。封账事实：**身份依赖的完全单射在冻结栈内存在——充分形态恰一处：F1 (1,1,2) 中槽（身份居 1-bit 中槽、2-bit 下游放大），见证上下文 288/1,296（22.2%，范例首见证 (2,9)，范例登记非选用）**；24 个 S₂ 为两两互异典范 16 词分区、对封账资产成员资格 0/0/0（全新自由分区，型闭凭共同类型）；反平凡对照规则 0 退化填充全变体 ≤10/24；F2 对级封顶 10/24、F3 词线封顶 3/24 且型闭失败；上下文预算 10.34 bit 身份无关。阅读规则：SUFFICIENT＝分析层映射层事实，非端口实现／接口／命名对象（R-1）；存在式裁决不选上下文，构造须另案授权且不直接搬用见证（R-2）；身份充分 ≠ 内容回灌（G2/G3 封闭不动）≠ ③ 内容参与生成（仍 OPEN）（R-3/R-4）；S₂ 全新不得读作无结构或新资产已立（R-5）；中槽形态＝地形事实禁止命名机制（R-7）。按契约 §8：不授权端口构造/接口/物化/动态喂入、不命名身份对象、不选用上下文实现、不碰 d2≥1、不改冻结件、不重开定向③–⑦。**Execution STOP**；是否立项实现 (1,0) 身份端口（含是否/如何固定上下文）＝委方另案裁决（STOP-G）。

### Identity Port Experiment Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · (1,0) 身份端口最小实验（结构身份作下一轮动力因果输入成立）

| 文件 | sha256 |
|---|---|
| docs/IDENTITY\_PORT\_EXPERIMENT\_FORMATION\_v0.1.md | f1a15818455ac4497f238fe2387fe99a243cf7a1103f2af9e4de0edae9a4a124 |
| docs/IDENTITY\_PORT\_EXPERIMENT\_AUDIT\_v0.1.md | 50e04a92198b1c2eaed8f805b4dc980c20d26794c8abbf4bd0b475b3657a426f |
| docs/IDENTITY\_PORT\_EXPERIMENT\_RESULT\_v0.1.md | 9ce4113a7ad6c752f3692321edbf0e9963a73b1c2c9b1f8cd0b80a416b7f9d90 |
| docs/IDENTITY\_PORT\_EXPERIMENT\_RESULT\_AUDIT\_v0.1.md | 31cf911032b46568546b7c1108e1173079c4f9610d02178923ba63aa020a956c |
| tmp/brw\_identity\_port\_experiment\_run.py | 8414d7a98e463fc57802a8b745e315515d7b85b294ddff3494c8cf3ee73ef4e9 |

委方 10-07 授权最小端口实验（定向⑧采认后；判据先行第九次）：唯一问题＝**已生成结构的身份能否作为下一轮动力过程的真实输入、并因身份差异生成不同的下一结构**；输入仅携带一个已封账边界身份（≤4.58 bit），禁 D(B)/d2≥1/新 Cell/L 扩展/改 Cell-Kernel-Verifier/新 sub-instruction/改封账机制；五项验证 ①I_i≠I_j ②动力真实读取使用 I ③S₂(i)≠S₂(j) ④差异由 I 导致（非查表/rule-index 绕路/D(B) 偷运/固定上下文人为指定）⑤S₂ 现有机制真实生成；§3「需新增约定、上下文选择或动力机制 → 先 STOP-G」；§5 完成后 Execution STOP，d2≥1/D(B)/L/新 Cell/新 sub-instruction/LLM/多轮递归/接口工程化均另案。契约核心设计＝**上下文不选择**：非身份槽全 36²＝1,296 机械枚举、同一上下文集对全部 24 身份，归因由固定上下文内身份扫描＋消融控制承载；切分×槽位由定向⑧封账地形唯一钉死（仅 (1,1,2) 中槽），非本案选择——全程未触发 §3 STOP-G。判据 E1 身份互异／E2 真实读取（**消融 I→规则 0 ⇒ 全 1,296 上下文 distinct＝1**，逻辑必然＋实测；辅以定向⑦ W1 276 对复引）／E3 依赖（见证 288 预钉）／E4 归因（退化 ≤10、确定性、禁逐身份换上下文）／E5 反绕过账目／E6 真实生成；预测 P-1…P-8；四出口 DEFECT/PORT-BREAKPOINT/PASSTHROUGH/STRUCTURE-TO-STRUCTURE。

Formation 独立审计 **PASS .95**（13 检查 0 失败、设计合规核验（上下文不选择／绕路禁令解读一致／委方验证项 ①–⑤ 全映射）、五注射真扰动）。执行（brw\_identity\_port\_experiment\_run，重跑字节一致 sha de0d8af4）＋结果独立审计 **PASS .95**（全树递归 0 不符、确定性、注射 A 17 路径分叉／B 消融不塌陷→P-4 失败→出口翻转 DEFECT（E2 承重）／C 见证→0→PASSTHROUGH／D 元注射检出）：P-1…P-8 全过，出口 **EXIT-STRUCTURE-TO-STRUCTURE**。封账事实：**最小身份类 (1,0) 在冻结动力学下作为下一轮动力过程的因果输入成立（存在式：1,296 中 288 个身份无关装置）**——消融控制证明身份通道承重（I→常数 ⇒ 全 1,296 上下文 S₂ 塌陷为 1）；范例对 S₂(BID 17)≠S₂(BID 18)@(2,9) 成立；S₂ 全由冻结 RULES 轨道动力学现算（零包修改、零既有编码、零掩码位引用、无预存表）。阅读规则：本出口＝因果输入成立的存在式裁决，非内容回灌、非③内容参与生成（仍 OPEN）、非工程化实现（R-1）；288/1,296＝鲁棒性登记非选用（R-2）；中槽形态＝地形事实禁命名（R-3）；与身份充分性封账不互读（R-4）；S₂ 对封账资产 0/0/0＝登记事实（R-5）；数字限本宇宙（R-6）。按委方 §5：**Execution STOP**——d2≥1／完整 D(B) 回灌／L 扩展／新 Cell／新 sub-instruction／LLM 生成／多轮递归／新接口工程化均另案授权。

### Natural Boundary Scan Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 结构生成后自然边界形成扫描（S₂ 群体新结构候选 24 登记）

| 文件 | sha256 |
|---|---|
| docs/NATURAL\_BOUNDARY\_SCAN\_FORMATION\_v0.1.md | e8828900a312d9e15a44be1a43063c1aa0a0081fc0ad29e26237e60c55f2aee8 |
| docs/NATURAL\_BOUNDARY\_SCAN\_AUDIT\_v0.1.md | 8c8cf4585d5c5ab0815196619a6f819acfaa61cd7f1b932439645b000f4521a9 |
| docs/NATURAL\_BOUNDARY\_SCAN\_RESULT\_v0.1.md | 6d8e635c4e2e0ed797ef18aa176b679f6a12d1f1d8b1c4c4276742c75e3ca4f0 |
| docs/NATURAL\_BOUNDARY\_SCAN\_RESULT\_AUDIT\_v0.1.md | 012cf86ed5207e1651622514a05641de6f3861d918552ddbe6e19305263107d0 |
| tmp/brw\_natural\_boundary\_scan\_run.py | 202b5c9ae6e14ec93c33965c7f91b6977eefbd809f9c4a47cb0e6947fc052d0c |

委方 10-07 授权（身份端口采认后；判据先行第十次）：唯一目标＝**S₁ 经 (1,0) 身份类进入冻结动力学生成 S₂ 后，S₂ 是否自然产生新的不可合并性结构**；仅 288 承重上下文为主实验（1,008 不承重仅作对照臂）；不寻找「层」、不预定义「第二层/新层/第 25 个 boundary」；不做 S₂→S₃；候选登记七条件（机械检测／非重命名／非再编码／非编号差异／非查表／可复现／消融归因）。契约核心：三臂 S₂ 群体（主 288×24／消融 I→0／对照 1,008×24）＋解释性三路径全裁（membership／细化 D⊊／联合⋈再编码——全冻结谓词复用）＋七条件过滤；扫描数字全不预钉；三出口 NO-NEW-STRUCTURE／NEW-STRUCTURE-CANDIDATE／UNRESOLVED。

Formation 独立审计 **PASS .95**（15 检查 0 失败：再生保真全 1,296×24 重扫与封账 run 全等、消融 288 全 1、J24 24 行表三向一致、蕴含图 6 边、canon/D/⋈ 不变性、指纹普查；5 注射真扰动——B 解释性承重（池 20→0 翻转出口）、C 条件⑦承重）。执行（brw\_natural\_boundary\_scan\_run，重跑字节一致 sha a5a97580）＋结果独立审计 **PASS .95**（全树递归 0 不符＋确定性＋4 注射——B 池注 QU 翻转 NO-NEW-STRUCTURE／C 候选注消融集翻转 UNRESOLVED）：P-1…P-10 全过，出口 **EXIT-NEW-STRUCTURE-CANDIDATE**。封账事实：**三臂普查——6,912 次承重生成仅落 36 个互异 S₂（全 3 块典范分区）、消融臂 6、对照臂 69；membership 三族全 0/0/0（扩展定向⑧ P-10 至全群体）；36 中 30 个三解释路径全否、其中 24 个不见于消融臂 ⇒ 24 个新结构候选登记（只可由身份承重生成过程产出）**；群体结构登记：12 条 S₂→B12/B13/B22/B23 细化边（新节点接入封账蕴含图）、上下文内 24-S₂ 全联合恒 16 块（极大分离）、群体内 ⋈ 产 570 互异积含 **524 全新分区**（块谱达 7–9，入边界块数域——分析层承接机理，不命名、不入候选池）。阅读规则：B＝候选登记**非新资产已立、非层出现**（是否称「层」另案裁决）；不触动结构生成结构封账；委方 Q4 类型层答案＝候选 ∉ J24 不能经封账 (1,0) 端口再输入（只登记未执行）。按委方 §6.B：**立即 Execution STOP**——S₂→S₃／(2,0)/d2≥1／D(B)／新 Cell／新 rule／新 sub-instruction／接口修改／LLM／改编码／人工指定形状均另案。

### Candidate Relation Scan Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 新结构候选关系扫描（24 候选间／新×旧稳定结构关系登记）

| 文件 | sha256 |
|---|---|
| docs/CANDIDATE\_RELATION\_SCAN\_FORMATION\_v0.1.md | 80da970d33c03d3bd14586f565a1f7652d47f3c3e6623588d1e8c62bfb9c0eba |
| docs/CANDIDATE\_RELATION\_SCAN\_FORMATION\_AUDIT\_v0.1.md | 454f8894348ea85d0f4b31b5bb646a0fe461397aa211d1eafd2d34d34d6d6452 |
| docs/CANDIDATE\_RELATION\_SCAN\_RESULT\_v0.1.md | 5bb827ad15b257fba3e08ea47619d9e94c042b7dcc37caf1bccd5d5d9ac2014c |
| docs/CANDIDATE\_RELATION\_SCAN\_RESULT\_AUDIT\_v0.1.md | de1df74c41e0cc07e0a6a05f9dcca3cd5c9dcf7232e9eee9427d28a4a24798c4 |
| tmp/brw\_candidate\_relation\_run.py | 601edb66e2f500a669589cbe126baf238e7b06d4864c240c21d49897cb4d3439 |

委方 10-07 授权（自然边界扫描采认后；判据先行第十一次）：唯一目标＝**24 个封账新结构候选彼此之间、以及它们与既有结构资产之间，是否存在稳定的、机械可检测的、不可再表达的结构关系**；明定「本实验不判断层」。固定研究对象＝封账 24 候选（不再生 S₂、不改生成过程）＋既有资产（J24／QU／P／Σ 三臂）；扫描 N×N 276 对（细化／共存／排斥／surv-third）＋N×B 576 对（细化／共存／排斥／独立）＋联合注册表；新关系登记五条件（独立可复算／与既有关系型明显不同／非编号命名编码差异／非旧关系简单复制／反事实或消融独立性证据）；三出口 NO-NEW-RELATION／NEW-RELATION-CANDIDATE／UNRESOLVED。

Formation 独立审计 **PASS .95**（15 检查 0 失败、4 注射真扰动；审计驱动两处契约修正——共存 ⟺ 改正向单向＋反向失配登记（271/276 反证）、条件⑤ 类型级改实例级（消融臂实测产 8 个 7–9 块新积，类型级沉默为假））。执行（brw\_candidate\_relation\_run，重跑字节一致、内容 sha 67c7a6f1／文件 sha fc598c0a）＋结果独立审计 **PASS .95**（全树递归 0 不符＋确定性＋4 注射——候选掉包发散 87 处／C5 池积注消融集翻转 UNRESOLVED／池积注已知集翻转 NO-NEW-RELATION；审计侧两处自缺陷登记，生产产物未触碰）：P-1…P-10 全过，出口 **EXIT-NEW-RELATION-CANDIDATE**。封账事实：**载量表——6 候选（N2/N3/N8/N15/N19/N21）forced 载量 >0 且全为独占 singleton；N×N 276 对＝carrier-vacuous 261＋excl 15（6 有载量候选两两全排斥，无 forced 函数同载两候选），细化钉 0（等块引理）；N×B 576 对＝vacuous 432＋co 8＋excl 94＋independent 42（144 守恒）；联合注册表 N⋈N 300 积块谱 3–9；新关系池 184 实例（N⋈N 积块数 7–9 且三解释路径全否）184/184 过五条件（C1 重跑＋异形复算、C2 型异于封账六关系型、C3 canon 不变、C4 无资产包含且积未知、C5 实例级非消融可达）**。阅读规则：出口＝关系候选登记，**非层出现、非候选间全部关系已穷尽**；24→24 巧合不赋义（R-4）；群体共现未作关系定义（R-8）。按委方 §6：**立即 Execution STOP**——候选处置／是否称「层」／是否进入下一轮动力过程均另案裁决。

### Relation Pool Structure Scan Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 新关系池内部结构扫描（184 新关系实例池内五关系分类／组织登记／二阶不可合并性）

| 文件 | sha256 |
|---|---|
| docs/RELATION\_POOL\_STRUCTURE\_SCAN\_FORMATION\_v0.1.md | 9fde63e46e9f8b8cf4c6ac2d266912019098164824541298505563b0523e4c66 |
| docs/RELATION\_POOL\_STRUCTURE\_SCAN\_FORMATION\_AUDIT\_v0.1.md | 8c5ed01a1c693df2ae060691bfbb4fbed9ce6b2a85da8e105374483510def263 |
| docs/RELATION\_POOL\_STRUCTURE\_SCAN\_RESULT\_v0.1.md | f6be2087f74ae63157b83a103b978d145cc6478cbea5a80b8c8ccd4425341926 |
| docs/RELATION\_POOL\_STRUCTURE\_SCAN\_RESULT\_AUDIT\_v0.1.md | c56b2cc2fde561dd245a1c362434d61595b14c8c5c488775028f732c0b0536ab |
| tmp/brw\_relation\_pool\_scan\_run.py | 991b666eb57a063ae54bf9efe8e5a958e810bd786ee3e1ba285bcccea576f756 |

委方 10-07 正式授权 Formation-only（候选关系扫描采认后 STOP-G 裁候选 1；判据先行第十二次）：唯一目标＝**判定 R184 内部是否存在可机械检测、不可由既有关系型重表达的内部结构**——成员间五关系完整分类／稳定关系簇与细化链登记／二阶不可合并性（「关系产生新的结构」的机械候选通道）；委方判门「**184 个关系实例 ≠ 184 个关系类型**」落地为 pool2 五条件（C1 独立可复算／C2 型签名不交／C3 非方向翻转端点交换／C4 非重复计数非简单复制／C5 非对照臂可达）；明定不判断「层」；「结构产生了新的关系」与「关系产生了新的结构」两层次机械分开；四出口 DEFECT-ABORT／NEW-RELATION-CANDIDATE／UNRESOLVED／NO-NEW-RELATION。

Formation 独立审计 **PASS .95**（15 检查 0 失败、4 注射真扰动；起草阶段自检修正一处——R×R 独立类死分支（非 co 有载量 ⟹ excl XOR surv-third）契约改五类＋穷尽引理，非审计驱动）。执行（brw\_relation\_pool\_scan\_run，重跑字节一致、内容 sha 88aa36fd／文件 sha cd9ec7ff）＋结果独立审计 **PASS .95**（全树递归 0 不符＋确定性＋3 注射真扰动——池成员掉包发散 183 行／C5 注对照臂翻转 UNRESOLVED／E-路径注已知集翻转 NO-NEW-RELATION；C1/C2 deferred 条件终裁闭合）：P-1…P-11 全过，出口 **EXIT-NEW-RELATION-CANDIDATE**。封账事实：**R184 184/184 全元 forced 载量 >0（min 6／max 122；对照 N24 的 6/24）；R×R 16,836 对＝co 6,540／surv-third 10,269／excl 27／refine 0／carrier-vacuous 0，可区分基线全过；co-图单连通分量 [184]（非平凡簇登记，按 R-5 不触发出口）；细化 DAG 0 边、7→8→9 长链 0；二阶 17,020 积＝E4 184（自积）＋E2 7,870＋novel 8,966——pool2 8,966 实例／318 互异积（块谱 8–15：11/366/522/707/516/5,020/1,824），五条件 8,966/8,966 全过（C5 对照臂 ⋈ 闭集 17/1,264/333 与 318 积零交）**。阅读规则：出口＝**池内二阶结构候选登记**——184 新关系经 ⋈ 再联合产生全部既有注册表不可解释的 318 互异新积；**非层出现、非高阶结构已立、非关系型已穷尽**；8,966 实例 ≠ 8,966 型、318 积 ≠ 318 型（R-4 对称）。按委方授权边界：**立即 Execution STOP**——候选处置／是否称「层」／回灌／任何后续 Formation 均另案裁决。

### Product Pool-318 Structure Scan Formation v0.1 ＋ Audit ＋ 执行 ＋ Result Audit · 新积池内部结构扫描（318 互异积池内五关系分类／组织登记／三阶分析性闭合检查）

| 文件 | sha256 |
|---|---|
| docs/PRODUCT\_POOL318\_STRUCTURE\_SCAN\_FORMATION\_v0.1.md | c3c1e0f4b09a236c422f57f9186831f7e065ea5484f47a9d4d5bc10208916394 |
| docs/PRODUCT\_POOL318\_STRUCTURE\_SCAN\_FORMATION\_AUDIT\_v0.1.md | 8422af103f1d715883671dde544a617fff50dc577c8800a6abd6967340ee12c3 |
| docs/PRODUCT\_POOL318\_STRUCTURE\_SCAN\_RESULT\_v0.1.md | abd7637e88afa50887c49143414fd862362e90bad5027b146d5d7b55577c419c |
| docs/PRODUCT\_POOL318\_STRUCTURE\_SCAN\_RESULT\_AUDIT\_v0.1.md | eb7fd7342fd22d63bfc4c1d5ebdb87552d2123c69f254b88a6abdfce103475b5 |
| tmp/brw\_product\_pool318\_scan\_run.py | 3ac3b4003bb4ca73d447ecc0ed5a0a763df78cdd18631acccb307aa4c12e67e4 |

委方 10-07 正式授权 Formation-only（池内扫描采认后 STOP-G 裁候选 1；判据先行第十三次）并加边界修改：**授权三阶 ⋈ 的「分析性闭合检查」，不授权三阶递归生成**——唯一目标＝**判定 R318 内部是否存在可机械检测、不可由既有注册表重表达的内部组织关系，及三阶 ⋈ 是否产生既有对象池无法解释的新对象**；委方判门「**实例数 ≠ 类型数，对象数 ≠ 结构类型数**」落地为 pool3 五条件（同构上案）＋首匹配七路径注册表（E1→E2→E3→**E4R**→E5→E6→**E7S**→novel，平凡自对单列）；E4R 先于 E5 的顺序引理（R184 ⊆ N⋈N 积集）钉入契约防摆设判门；「现在只允许验证这一格，不允许自动走下一格」；五出口 DEFECT-ABORT／NEW-STRUCTURE-CANDIDATE／UNRESOLVED／NEW-RELATION-CANDIDATE／NO-NEW-RELATION。

Formation 独立审计 **PASS .95**（15 检查 0 失败、4 注射真扰动；起草阶段自检修正两处——E4R 首匹配顺序／审计脚本占位残句，均非审计驱动）。委方再裁**授权执行、且只授权执行、不授权任何后续递归**（pool3 即使非零不得自动推进；观察表预钉：E4R＝0＋E7S>0＋pool3＝0 三联）。执行（brw\_product\_pool318\_scan\_run，重跑字节一致、内容 sha 13ade546／文件 sha a14159ff）＋结果独立审计 **PASS .95**（全树递归 0 不符＋确定性＋4 注射真扰动——池成员掉包发散 316 行／16 块 E2 解释器摘除翻转 STRUCTURE-CANDIDATE／对照臂注射翻转 UNRESOLVED／E7S 摘除翻转 STRUCTURE-CANDIDATE 证承接通道承重；C1/C2 deferred 条件终裁闭合）：P-1…P-11 全过，出口 **EXIT-NEW-RELATION-CANDIDATE**（判定树第 4 支）。封账事实：**R318 318/318 全元 forced 载量 >0；R×R 50,403 对＝co 47,944／refine 644／surv-third 1,815／excl 0／carrier-vacuous 0，可区分基线全过；co-图单连通分量 [318]；细化 DAG 644 边但 chain3＝0、最长链 2（细化存在不串长链）；三阶 50,721 积＝self 318（平凡）＋E2 44,631（近九成落 16 块离散分区）＋E7S 5,772（池内跨成员闭合 12 块 548／14 块 3,856／15 块 1,368）；E4R＝0（对旧关系池直通承接未命中）；pool3＝0**。阅读规则：出口＝**池内组织／闭合候选登记**——委方观察表三联合确认成立：**新结构池已经形成自己的内部组织，但这种组织尚未越过对象边界产生下一代新结构**；**非层出现、非高阶结构已立、非关系型已穷尽、非 S₃ 开始**（R-1）；318 积 ≠ 318 型、50,721 积对 ≠ 新结构数（R-4）；簇/链仅组织登记（R-5）。按委方授权边界：**立即 Execution STOP**——是否称「层」／回灌／三阶递归／下一格／任何后续 Formation 均另案裁决。

### Organization Objecthood Formation v0.1 ＋ Audit · 组织对象性裁决（第三代「组织」是关系集合还是独立结构候选——身份×内容两问）

| 文件 | sha256 |
|---|---|
| docs/ORGANIZATION\_OBJECTHOOD\_FORMATION\_v0.1.md | ee5232c20228d2fb5c51642ef77531b9ef7b2258ea5194fefb2f881fa4d8a47e |
| docs/ORGANIZATION\_OBJECTHOOD\_FORMATION\_AUDIT\_v0.1.md | 80c03481e784a21d66f736e918667d76b9a751fea468715ad0b8e817bc8749ed |
| tmp/brw\_org\_objecthood\_formation\_audit.py | c416f19a8398dc78d6ef2f6b06d4c0ce576ef1a0390c0720bc93b58c781fab29 |
| tmp/brw\_org\_objecthood\_null\_sizing.py | d6eee0d53158e2f629a4bca9db8a417fc2ecd7d1e78a4deb5a9d4d430c39db3e |

委方 10-07 正式裁决 Formation-only（318 池执行封账采认后 STOP-G 裁候选 1；判据先行第十四次）：**只测身份＋内容；不测参与生成；不生成新对象；不新增 ⋈；不进入动力学；不命名「层」；Formation → 独立审计 → 再回 STOP-G**。核心问题＝**第三代「组织」到底只是关系集合，还是已经成为一种独立结构**——「什么时候，一个关系形成的组织，开始有资格被叫做一个对象」。四象限委方预钉：A（318 显著＋40 消融显著→组织整体对象性，40 内部核心）／B（318 显著但 40 消融不显著→有组织性候选但 40 非承重核心）／C（318 不显著但 40 核极显著→更像 40 成员自身形成的结构，318 只是外围）／D（皆不显著→RELATION-SET-ONLY）；零模型硬审计点（**不要只做一次随机置换**：保持成员数／保持关系实例数／保持必要的边类型/度分布约束／不把真实 40 核信息泄漏进零模型）落地为三腿零模型（NM-1 对象层块谱匹配 318／NM-2a 注册表 284 无块匹配抽 184＋同第二阶段管线／NM-2b 剖面匹配 N24′ 全管线重抽，各 R＝31 复本、种子钉死）＋NM-3 关系层置换构造性退化登记＋「块匹配抽 184」退化登记（REG 7–9 块子集恰＝R184）＋核消融 vs 31 均匀随机 40 对照；预注册诚实条款：U1/U2 消融不对称在封账结构（CORE＝更细侧集＝E7S 积集）下近定义性；上限 ORGANIZATION-OBJECT-CANDIDATE。

Formation 独立审计 **PASS .95**（20/20 检查 0 失败、5 注射全真扰动——池成员掉包发散真实行／种子扰动换池／合成超真实复本翻转 bit1 出口 A→C／E7S 摘除 T2 归零／**CORE 掉包零模型逐字节不变证零泄漏**；审计侧缺陷 D1 下标/成员类型错位＋D2 核盲行选错均原地修复登记，Formation 零改动；**管线保真 P-14：异形第一阶段(N24)＝R184、第二阶段(R184)＝R318 逐等**——零模型管线即封账管线本体）。工程先导（brw\_org\_objecthood\_null\_sizing，非钉）证 R＝31 算力可行（4 核跨复本 ≈15min）。按委方授权边界：**Formation-only 完成，回 STOP-G 裁执行**——不授权执行／物化／任何后续动作。

### Organization Objecthood Execution v0.1 ＋ Result Audit · 组织对象性执行（身份三腿零模型电池 R=31＋40 核消融 ⇒ 象限 C）

| 文件 | sha256 |
|---|---|
| docs/ORGANIZATION\_OBJECTHOOD\_RESULT\_AUDIT\_v0.1.md | 4fa7c4fc32f73b07612b4c91456c7e7a888d665676b60ecb0ff0bb31ee769da6 |
| tmp/brw\_org\_objecthood\_run.py | a0d64a94c0057e16888aad10048e19d1f65b57287d367e90c8c8bb69219ef336 |
| tmp/brw\_org\_objecthood\_run.json | a8397f97d8b8a641e0f8311a74046fc3c8473503d85b251d148a6a508ec87cd6 |
| tmp/brw\_org\_objecthood\_run.out | 5c398d320bf9ab53f5c4d8286bbeee20624e6f9285b641ddc65d8f6c027d54b0 |
| tmp/brw\_org\_objecthood\_result\_audit.py | 38ec88d7fa93e4fecd982be60541738fb57d96dd12c366e5a572358361f76a62 |
| tmp/brw\_org\_objecthood\_result\_audit.out | 01e8f3e20971101b111aa6e394f479d4a5cd5ab34d3d0b77c5d0ca5b92ff5825 |

委方 10-08 执行授权（STOP-G 裁选项 1）：**仅执行 brw\_org\_objecthood\_run 生产探针**——按已封 Formation v0.1 执行、三腿零模型电池 R=31、子进程字节一致重跑、结果独立审计、执行完成立即 STOP 回 STOP-G；不授权：改 318/R184/内核、新生成轮、新增 ⋈、测参与生成、新 Cell/规则/子指令/L、预认 40 核为组织、以先导提示为结论、因结果指向 C/D 临场改判据。执行（生产探针 P-1…P-13 钉全过，内容 sha `a156fd1a…`）：**真实行** T1＝644/50,403＝.0127770、T2＝5,772/50,403＝.1145170、五类 {co 47,944／refine 644／surv-third 1,815／excl 0／vacuous 0}、co 单连通 [318]、CORE′＝40 逐等封账、U4＝0；**身份电池**——NM-1 腿过（0/31 复本超限，零 max T1 .002897／T2 .019562）、**NM-2a 腿不过**（T2 31/31 复现真实量级，零 max T2 .117786；CORE′ 全 31 复本恰 40）、**NM-2b 腿不过**（T2 16/31 复现，零 max T2 .165127；attempts 全 1、R′full 259–275）⇒ **bit1＝False**；**内容消融**——CORE-40 摘除后 U1＝U2＝0（残池 278 单连通、U4＝5,128）vs 31 均匀对照 U1 min 438／U2 min 3,466 ⇒ **bit2＝True**（近定义性，R-3 非独立证据）；**判位：象限 C ⇒ 出口 EXIT-CORE40-STRUCTURE-CANDIDATE**（上限 ORGANIZATION-OBJECT-CANDIDATE 未触及）。

结果独立审计 **PASS .95**（22/22 检查 0 失败、6 注射全真扰动——RA-1…RA-8 异形全字段复算一致、**result_exit_correct＝true**（异形判位==生产）、**RA-8 子进程重跑 JSON＋stdout 逐字节一致**；INJ-A 成员掉包发散／INJ-B 种子驱动／INJ-C bit1 承重（放瘪零复本⇒False→True、出口 C→A）／INJ-Cb bit2 承重（反消融注入⇒True→False、出口 C→RELATION-SET-ONLY）／INJ-D E7S 摘除 T2 归零／**INJ-E CORE 掉包零模型逐字节不变再证零泄漏**）。**生产侧发现 PR-1 登记不改**（生产冻结）：P-12 聚合遗漏确定性核心消融池 ⇒ M6 totality\_pools＝125 vs §9 字面 126——结果中性（M3.core pairs\_total\_ok＝true 在案、审计侧第 126 池独立穷尽通过、判门不受影响）。**审计侧缺陷 D1/D2 原地修复登记**（D1 INJ-Cb 翻转条件多层 not 恒 True；D2 RA-1 sha 配方 int 键谱字段经 JSON 往返字典序错位——定点恢复 int 键后重算 sha 一致），两轮均全量重跑，第二轮 22/22。阅读规则执行：R-2（C 出口不断言 40 核宇宙特异——NM-2a 零模型核谱同量级 40 在案）、R-3（bit2 近定义性非独立证据）、R-4（NM-2a/NM-2b 复现真实量级 ⇒ 318 身份不显著）、R-7（每腿 31 复本＝一个 p 界 ≤.03125）。按委方授权边界：**立即 Execution STOP**——候选处置／「层」命名／参与生成／任何后续 Formation 均 NOT AUTHORIZED，另案裁决。

### Structure Causal Re-entry Formation v0.2 ＋ Formation Audit · 生成结构因果再入 Formation（⋈ 再生成单轮／双臂消融／汇聚 bit-A＋判别 bit-B）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_CAUSAL\_REENTRY\_FORMATION\_v0.1.md | 58faed9a1ad063372c09c87a757ccb1e88b7ba036a140c304a35e52f39a8533a |
| docs/STRUCTURE\_CAUSAL\_REENTRY\_FORMATION\_v0.2.md | 5b0af4b1229f1a3c5e119308f35758e6ae670a3ac50b3f0292a14af8473b9380 |
| docs/STRUCTURE\_CAUSAL\_REENTRY\_FORMATION\_AUDIT\_v0.2.md | 04d288873a185eca21eda8fb1f5d86769d80f5c7038c42adf625cbf5d94f8fb4 |
| tmp/brw\_structure\_causal\_reentry\_formation\_audit.py | 81d06ade736805e679121f3cc7a4b73fee7128ae79c477c02618d5577bbc0adb |
| tmp/brw\_structure\_causal\_reentry\_formation\_audit.out | efd59205fbfd0051a48896f5d2aac3906a31a2cda0b3f40ee108938a43799b7f |

委方 10-08 正式授权（逐字要义）：**AUTHORIZED：Generated Structure Causal Re-entry · Formation-only。其余全部保持 NOT AUTHORIZED。**——四钉：①下一轮生成机械定义（⋈ 再生成 vs 时序动力学择一不混）②结构再入通道（structure(S₁) 非 identity(S₁)，identity port 仅作基线）③S₁′ 消融（去结构信息但普通输入能力等价——「整个实验最关键的控制」）④机械判据＋零模型（S₂≠S₂′ 不可由普通输入差异解释）。不授权物化/执行/多轮/预定义 S₂、S₃ 更复杂更高层/新 Cell/改 ⋈/以 318 组织分析结果为因果机制/引入 g0h/自动进阶；链＝Formation→独立异形审计→STOP-G。Formation v0.2 设计：⋈ 再生成唯一通道（时序动力学出 scope）；S₁ 以全部 16 词分区作 ⋈ 操作数（BID/digest 类型上不可入 ⇒ 结构本体通道构造性非身份）；**双臂消融**——Arm-0 同块径向量均匀随机排布（R=31、种子配方钉死）＋Arm-1 同向量伴侣穷举（7,299 对、零采样）；**判据**——bit-A 汇聚门（真实总闭合 11,544 vs 31 零 cast C_r max 2,393，分离 ≈4.82×）＋bit-B 判别门（318/318 操作数 PROF-E7S 与全部伴侣相异、组内最小对称差 14、伴侣 Jaccard 中位 3/68）；出口树 DEFECT-ABORT／NO-STRUCTURAL-EFFECT／CLASS-LEVEL-ONLY／STRUCTURE-REENTRY-CANDIDATE（候选上限）。**v0.1→v0.2 修订（Formation 阶段判据先行迭代）**：审计异形先导（9,858 复本全量）证伪 v0.1 bit-A 近零预测——复本池闭合命中 61,588/3,124,986（盆地结构：6,706 零命中、非零均值 ≈19.54、max 72），逐操作数严格门 139/318 失败 ⇒ bit-A 改汇聚门、逐操作数计数级降级为描述登记 bit-A′（计数由尺寸类/盆地承载、后果身份由排布承载，R-1 诚实分层）；采样器与种子配方两版逐字相同。

独立 Formation 审计 **PASS .95**（19/19 检查 0 失败、5 注射全真扰动——P-1…P-13 异形全复算一致（含 Arm-0 先导三件钉：C_r 列表 sha `4ace1127…`／复本分布 sha `3422b15c…`／失败集 139 sha `fbbeceb3…`）；INJ-A 成员掉包发散／INJ-B 种子驱动／INJ-C bit-A 承重（充气零 cast⇒出口 NO-STRUCTURAL-EFFECT）／INJ-D bit-B 承重（伴侣 profile 强制相等⇒CLASS-LEVEL-ONLY）／INJ-E Arm-0 零泄漏（同 (seed,sizevec) 复本逐字节不变））。**审计侧缺陷 D1 原地修复登记**（首轮 P-9 不变性检验误用位置置换——改封账先例配方：标号重标＋幂等＋D-mask 并守恒），两轮均全量重跑，第二轮 19/19。审计不对科学主张表态；按链回 **STOP-G** 裁执行授权——物化/执行/多轮/后续 Formation 均 NOT AUTHORIZED。

### Structure Causal Re-entry Run ＋ Result Audit · 生产探针执行（出口 STRUCTURE-REENTRY-CANDIDATE，候选上限）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_CAUSAL\_REENTRY\_RESULT\_AUDIT.md | 530310566ee31c28709e51dd19deb82f82cf736dad84f2264f107384e3c3616e |
| tmp/brw\_structure\_causal\_reentry\_run.py | 78ba02dfa1bed6ff260aff63a8a5ac7a5dea9a1fbf2beb82513c142e98433035 |
| tmp/brw\_structure\_causal\_reentry\_run.json | ad0a6e356d20559fdac02c1229d90329a55c02ac60769c03c793550cd4b503e9 |
| tmp/brw\_structure\_causal\_reentry\_run.out | 5db23be934c52537be9100b25afd228f4ffd8ab0de9c1af076e9e10b333dfdac |
| tmp/brw\_structure\_causal\_reentry\_result\_audit.py | a0077f1e9b2480e36e283df57a14fbd7653f0604bc091383d773167582dee0f7 |
| tmp/brw\_structure\_causal\_reentry\_result\_audit.out | e84ebc271bf068a2622b96867a6a7169cf430801395cd1656814b054b444d1a6 |

委方 10-08 执行授权（逐字要义）：**AUTHORIZED：仅执行 Formation v0.2 生产探针。**固定链＝Arm-0 9,858 复本＋Arm-1 7,299 伴侣对＋真实侧 100,806 积→生产结果→子进程逐字节一致重跑→独立结果审计→立即 STOP→STOP-G；先导数字（bit-A 11,544 vs max 2,393 ≈4.82×、bit-B 318/318）只作执行前钉死预测，事实层出口只能来自生产执行＋独立结果审计；多轮递归/新机制/自动后续 Formation NOT AUTHORIZED。执行结果：13/13 预测钉全过＋子进程重跑 JSON/stdout 逐字节一致＋出口 **STRUCTURE-REENTRY-CANDIDATE**。独立结果审计 **PASS .95**（20/20 检查 0 失败——RA-3/4/5 异形复算逐字段全等（实侧 318 行＋Arm-0 9,858 行＋Arm-1 7,299 行＝17,475 行全比较，含 P-13 三件钉逐等）、RA-6 判位三方逐等 `result_exit_correct=true`、RA-8 子进程逐字节、5 注射全真扰动（INJ-C/D 双门承重、INJ-E 零泄漏））；生产与封账侧零改动、审计侧零缺陷登记。出口语义（R-2/R-3 生效）：**候选上限**——普通输入签名固定下，结构排布对全部 318 操作数决定下一轮 ⋈ 再生成后果的身份，且剥除排布在汇聚层面瓦解池内闭合；不构成时序/动力学/多轮/持续因果效力主张，不证明 S₁→S₂→S₃ 链，不证明结构已成为完全独立的动力学对象。按授权链立即停于 **STOP-G**——任何后续（多轮/新 Formation/处置）另案委裁。

### Structure Continuous Generation Formation v0.2 ＋ Formation Audit · 结构连续生成 Formation（S₁→S₂→S₃／F 集通道／五出口）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_CONTINUOUS\_GENERATION\_FORMATION\_v0.1.md | 14bca7df81c9913d2d23ca194bb115d1f06bc2aed6d9966c3dfe8aa0de1e885f |
| docs/STRUCTURE\_CONTINUOUS\_GENERATION\_FORMATION\_v0.2.md | b6f4b32ee16f0d05bc8f454f43d25f93ced2eb6644e26774f1611d82f2b6a1d1 |
| docs/STRUCTURE\_CONTINUOUS\_GENERATION\_FORMATION\_AUDIT\_v0.2.md | 05dc0fb4e58112a3122067ced224e190226a9eae2743c1851747664278dab500 |
| tmp/brw\_structure\_continuous\_generation\_pilot.py | 54882a0bbbb7beb6bc29905c1490683143038932b432e390743f7e1736decbf7 |
| tmp/brw\_structure\_continuous\_generation\_formation\_audit.py | 61d021ccbcce06ba0672670513f28ea9629462ba8abb5d0f12e314abf777c193 |
| tmp/brw\_structure\_continuous\_generation\_formation\_audit.out.json | 62a07050eba9ae1911c36df34cb601b0379e9860572baffdf40472bae33253c4 |

委方 10-08 正式授权（逐字要义）：**Formation-only「结构连续生成（S₁→S₂→S₃）」**——三钉 pre-data 固定：①S₂ 资格规则（禁先跑后挑，尽量全部纳入或机械规则固定抽样）②Y 固定（数据前固定，Y 不得偷携 S₂ 信息）③「S₃ 非简单重复」canon 级机械定义（最重要新东西，不靠 W16 字符串不同）。硬边界（逐字）：「本案只证明 S₁→S₂→S₃ 的连续结构生成能力。不得把 Formation 结果解释为时间动力学、持续演化、无限递归或自组织。」出口天花板＝STRUCTURE-CONTINUOUS-GENERATION-CANDIDATE；链＝Formation→独立异形审计→STOP-G。Formation v0.2 设计：cast＝round-2 互异非池积全集（钉①，恰 3 词）；Y＝R318 全 318（封账先于 round-2 存在，构造性不携 S₂ 信息，钉②）；非重复四量 fixpoint/copy/G-closure/novel 全 canon 级（钉③）；判据改锚 **F 集通道**（fixpoint 通道，引理 L-1 粗化⟺fixpoint／L-2 parents⊆F／L-3 c\* 左吸收子／L-4 12 块二元后果）：bit-A 逐成员真实 F 对 31 复本 F（R=31）／bit-B 对 jset 同 sizevec 伴侣穷举／bit-N novel>0；c\*（`0123456789abcdef`，canon 退化、排布自由度 0）按 pre-data 规则出 bit-A/bit-B 分母。**v0.1→v0.2 修订（执行侧异形先导驱动，v0.1 文内预设条款）**：先导证伪三预测——E7S 通道 round-3 全灭（0/954）、PROF-E7S 平凡为空、novel＝0；并钉 cast＝3（非 ≤152 宽上界）。核心事实：round-2 塌缩 100,806 积→43 互异对象（c\* 单点承载 88,338＝87.6% 众数命运）；round-3 全 954 积落 E2、互异积恰 cast 自身、fixpoint 362／copy 0／G-closure 954／**novel 0**——R318∪jset 对 ⋈ 在授权链内闭合（R-4 强形式否定定位，不外推）；非退化两成员 F 通道最大分离（0/31 共享、13/13 伴侣相异、min symdiff 22、F＝池父母＝来源回读 R-8）。

独立 Formation 审计 **PASS .95**（25/25 检查 0 失败、6 注射全真扰动——P-1…P-14 异形全复算零差异（不信任先导输出）、L-1…L-4 引理全量核验、EXIT 路由复算＝**REENTRY-CLOSED-NO-NOVELTY**（bit-A 过 ∧ bit-B 全 ∧ novel＝0）；INJ-A 掉包发散／INJ-B 种子驱动／INJ-C bit-A 承重（出口 4→2）／INJ-D bit-B 承重（4→3）／INJ-E bit-N 承重（4→5）／INJ-F Arm-0 零泄漏）。审计不对科学主张表态；按链回 **STOP-G** 裁执行授权——物化/执行/四轮及以上/时序/后续 Formation 均 NOT AUTHORIZED。

### Structure Continuous Generation Run ＋ Result Audit · 生产探针执行（出口 REENTRY-CLOSED-NO-NOVELTY）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_CONTINUOUS\_GENERATION\_RESULT\_AUDIT.md | 4cf178c1f500cfc00eac33fe9bbf913ecb0ab2bf0d7b146caa45d75da5b50cf6 |
| tmp/brw\_structure\_continuous\_generation\_run.py | a486aa0baef384fddb8ad8ed427772cc0293daffb88204b9f60421fe6d24df64 |
| tmp/brw\_structure\_continuous\_generation\_run.json | 7ce23e36806567883de987af8aeb8af7ced8f797c9e41d3f4875e4482ed72d9d |
| tmp/brw\_structure\_continuous\_generation\_run.out | 6c46a4107a785d54639afc8c25db99fcbf0ea1d7050d5509c99be48fa82dd6de |
| tmp/brw\_structure\_continuous\_generation\_result\_audit.py | cec464b092342d40c41d0b1197572e4552c79a31308fc4e0d35bed51b5eed116 |
| tmp/brw\_structure\_continuous\_generation\_result\_audit.out | 3e8521bf16f5230288ef10578d1b3627a3033dddd5620838baaf18814a0956ba |
| tmp/brw\_structure\_continuous\_generation\_result\_audit.out.json | d60c9a8bffb6c0a5fdb232f7bee618f9b0f74bcf1ae9685dd2780563025b1066 |

委方 10-08 执行授权（STOP-G 裁候选 1，逐字要义）：**授权 1 → 生产探针 → 独立结果审计 → 立即 STOP → 若确认 REENTRY-CLOSED-NO-NOVELTY 则正式封闭「当前粒度下的连续结构生成」线**；治理上必须跑——先导钉死预测但事实层出口只能来自执行＋结果审计；**解释边界（逐字）**：结果应写「强形式连续生成在当前冻结宇宙、当前 ⋈、当前粒度和本授权链下被排除」，不得写「结构不能连续生成」；负结果的真正内容＝S₁→S₂ 成立过但 S₂→S₃ 未把已有宇宙推出去，且 c\*⋈y＝c\* 强吸收盆地为承载机制（比裸 novel=0 更值得保留）；**不为找连续生成而加轮次**——下一阶段问题＝「S₂ 再入后必然被当前宇宙吸收，缺什么最小条件才能让结构把生成空间推出当前闭合宇宙」（定向非授权）。执行结果：**14/14 预测钉全过**＋子进程重跑 JSON/stdout 逐字节一致——round-2 谱 {E7S 11,544／E2 89,262}、43 互异对象（c\* 载 88,338＝87.6%）、cast＝3 逐词逐等；round-3 954 积全 E2、互异积恰 cast 自身、fixpoint 362／copy 0／G-closure 954／**novel 0**；bit-A=True（0/31 共享）∧ bit-B=True（13/13、min symdiff 22）∧ bit-N=False ⇒ 出口 **REENTRY-CLOSED-NO-NOVELTY**（内容 sha `fe34eb08…`）。独立结果审计 **PASS .95**（27/27 检查 0 失败——RA-2a–n 异形复算 Formation 全 14 钉、RA-3/4/5 逐字段全等（3＋93＋26＝122 行）、RA-6 **result_exit_correct＝true**（三方逐等）、RA-8 子进程逐字节、6 注射全真扰动（INJ-C/D/E 分别承重翻转出口 4→2/4→3/4→5、INJ-F 零泄漏））；生产与封账侧零改动、审计侧零缺陷，一轮全量通过。出口语义（R-4/R-5/R-6/R-8＋委方解释边界）：排布经 F 集通道决定 S₃ 身份（内容＝出身回读）∧ 生成宇宙在授权链下闭合；c\* 吸收子＝模态命运；非连续生成成立、非全案否定、非「结构不能连续生成」；出口 5 pre-data 不可达。按授权链立即停于 **STOP-G**——采认封账/封闭该线/「打破闭合的最小条件」后续 Formation 均另案委裁。

### Structure S₁/S₂ Difference Formation v0.2 ＋ Formation Audit · S₁/S₂ 结构差异 Formation（既有量 SEP＋EXP 判据／四出口）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_S1S2\_DIFFERENCE\_FORMATION\_v0.1.md | 412f0232200cb8ffbc90db5eb7efd95a38bc896f53510b35f32c1eac96d18f45 |
| docs/STRUCTURE\_S1S2\_DIFFERENCE\_FORMATION\_v0.2.md | bfde0152f6c8be87bdc76a3e417bcc458a1663bc1c1b9b9c35528054188e48d7 |
| docs/STRUCTURE\_S1S2\_DIFFERENCE\_FORMATION\_AUDIT\_v0.2.md | 0483ae1f04be8c6222765a462cd68c99687b93714307b2ba3a9b24f09a03ce2e |
| tmp/brw\_structure\_s1s2\_difference\_pilot.py | 61975f069c54f384cf149a29172020568d151c6c1280ee3f25032907d63c2464 |
| tmp/brw\_structure\_s1s2\_difference\_pilot.json | c91bbcf0037ebbfe82c20f1245ef8737fb2fd9943903c2d5c149e95eaae6f056 |
| tmp/brw\_structure\_s1s2\_difference\_formation\_audit.py | 2e97521302e27045a5c02d51c2446d889957dd0bdd96c60696db5a4537484482 |
| tmp/brw\_structure\_s1s2\_difference\_formation\_audit.out | f6fe822ab12a4416b7380bf42a726e4b507f51b5c70dd0e2ee2ff89943231a0f |
| tmp/brw\_structure\_s1s2\_difference\_formation\_audit.out.json | bd8da30d4f5b53414b2a882ad8e68e5bc1d7546c07e4c262171e04a753bf3492 |

委方 10-08 正式授权（与连续生成线 CLOSED 两裁决相连，逐字要义）：**Formation-only「S₁/S₂ 差异」**——科学问题：「有没有某个既有机械量 X，使得 S₁ 与 S₂ 在 X 上存在稳定差异（SEP），而且这个差异能够解释为什么 S₁ 有效再入、S₂ 被吸收（EXP）？」找不到同为完整答案＝既有描述量无法解释断点（「是否缺结构自由度」属下一层另案）。授权边界（逐字清单）：允许 S₁↔S₂／比较已有量／建立「差异→吸收行为」；禁止 S₃／S₄／无限递归／时序动力学／新 Cell／新规则／新自由度／预设差异类别（容量/时间/记忆/复杂度/层级/维度）；链＝Formation→独立异形审计→STOP-G。Formation v0.2 设计：封闭量表（A1–A8 静态/出身＋B1–B4 行为剖面＋C1/C3/C4 类级普查，近定义性排除清单）；SEP＝数值三值全越界同侧／离散零频；EXP＝SEP ∧ 非排除清单 ∧ 预注册机械链（型-(a) ∀W16 结构引理／型-(b) 冻结宇宙有限验证）∧ 全覆 S₂；出口树 DEFECT-ABORT／NO-STABLE-DIFFERENCE／SEPARATION-WITHOUT-EXPLANATION／EXPLANATORY-DIFFERENCE-FOUND（天花板）。**v0.1→v0.2 修订（执行侧异形先导驱动）**：先导证伪 v0.1 全部三条定性预测——H1（S₁ 含 62 个 (1⁸,2⁴) 词，SEP(sizevec) 失败）／H2（U 内 (1⁸,2⁴) 类 76 元行为三方分裂，类级决定不成立）／H3（S₁ 含 40 吸收词，恰＝D2 被重产 40 池成员）；先导另确立 F-A…F-E 五项新事实（吸收排布级化横跨 S₁/S₂/jset 三群体；同类三分；**jset×R318 不闭合——89/152 产 novel**（封账 R-4 闭合 scope＝R318×R318 与 cast×R318，不冲突）；cast 右像亦闭；(1¹⁶) 独元 c\*）。v0.2 重锚：SEP 集预测恰 {in_jset}、EXP 集预测空（in_jset 型-(b) 决定方向被 C3 否证——jset 152 词吸收谱 {True:25, False:127}）、出口预测 **SEPARATION-WITHOUT-EXPLANATION**；新增 R-9（novel 计数＝诊断求值非生成主张）／R-10（词级失效读法——关系级判定与 ABSORB 定义性等价属近定义性排除；支持另案结构自由度之问，本案不裁决）；L-4 诚实点保留（(1⁸,2⁴) 非 ∀W16 决定吸收，中间加细构造性存在）。

独立 Formation 审计 **PASS .95**（21/21 检查 0 失败、6 注射全真扰动——P-1…P-16 异形全复算零差异（不信任先导输出）：321 行量表 digest `3c9b4909…`／C1 76 类 digest `b973d7b3…`／C3 jset152 digest `f3b07f78…` 逐等，SEP 集恰 {in_jset}、EXP 空、EXIT 路由复算＝**SEPARATION-WITHOUT-EXPLANATION**；L-4 诚实点构造性复核（中间加细 (1¹⁰,2³) ∉ {self,c\*}）；INJ-A 掉包⇒P-5 失败⇒DEFECT／INJ-B 种子驱动／INJ-C SEP 承重（出口 3→2）／INJ-D C3 承重（谱翻转⇒P-9 失败）／INJ-E 近定义性守卫／INJ-F 诊断求值零泄漏）。审计不对科学主张表态；按链回 **STOP-G** 裁执行授权——执行/物化/后续 Formation 均 NOT AUTHORIZED；生产脚本路径预留 `brw_structure_s1s2_difference_run.py/.json/.out`。

### Structure S₁/S₂ Difference · 生产探针执行＋独立结果审计 · 事实层出口

| 文件 | sha256 |
|---|---|
| tmp/brw\_structure\_s1s2\_difference\_run.py | 862bff86efa155343c7fd4542aa3f52a15a559c5387eed613b5f93cb707cc096 |
| tmp/brw\_structure\_s1s2\_difference\_run.json | 713b45c4f83c9867d7dd3caee66ad32e9cc795afcb1931ed7682de9a2f3d2a37 |
| tmp/brw\_structure\_s1s2\_difference\_run.out | 76ddf2f681aa50511c5a61a326d7c6057e93b967f297f2d04c92bd63b414007d |
| docs/STRUCTURE\_S1S2\_DIFFERENCE\_RESULT\_AUDIT.md | 389539d7b69e89314cc1ef1434fa775c55d7e646accfa5d6b25adf306215a9a4 |
| tmp/brw\_structure\_s1s2\_difference\_result\_audit.py | b6866cebdaebdd09d474deb1d9e9b6055d06d7b6e809137bdff26470fd7a98bb |
| tmp/brw\_structure\_s1s2\_difference\_result\_audit.out | e94a12752b5d8f01a6feaa9e7f6585cc9d8787d881b6df49c7442d4901a470a3 |
| tmp/brw\_structure\_s1s2\_difference\_result\_audit.out.json | 0ac6d354537f54fbb55a54b1ddf60da7ea19194e2ce3b763d90b763d8d7b4d2b |

委方 10-08 执行授权（STOP-G 裁候选 1，逐字要义）：**授权执行生产探针**——「现在不是继续研究怎么解释 S₁/S₂，而是把已经得到的『无法解释』这个结论正式跑实」；生产探针非重新探索，而是验证「生产链是否忠实地实现了已经封账的 Formation 判据」（先导数字只能钉死预测，不能直接充当事实）；**硬边界（逐字）**：「只授权这一条已经封账的生产探针链，不授权任何借执行之名继续探索的新问题」——链＝生产探针→生产 JSON→子进程逐字节复现→独立结果审计→STOP→STOP-G，**「到这里必须停」**；若执行＋审计逐项复现 Formation 预测，事实层出口＝SEPARATION-WITHOUT-EXPLANATION；「结构自由度」之问只能作为下一案问题另案委裁，「不能提前变成答案」——「现在不是证明『缺了某个东西』，现在只是把『现有东西解释不了』正式做成事实」。执行结果：**16/16 预测钉全过**（宇宙/R318/jset/cast/D2/round-3/321 量表/SEP/EXP/C1/C3/C4/B4-S₂/采样器/型闭/指纹/反绕行/出口映射），子进程重跑 JSON＋stdout 逐字节一致；生产 JSON（271,091 B）内容 sha `30835a68d5b317d57d8f27ba9fe3c69a0da84d812da60bff7c7851d57a61c863`。独立结果审计 **PASS .95**（23/23 检查 0 失败——RA-2a–j 异形复算全钉零差异、RA-3/4/5 逐字段比对 603 行（321＋11＋76＋152＋40＋3）全等、RA-6 **result_exit_correct＝true**（异形复算＝run exit＝M6＝Formation 预测三方逐等＝**SEPARATION-WITHOUT-EXPLANATION**）、RA-8 子进程逐字节、6 注射全真扰动：INJ-C SEP 承重出口 3→2／INJ-D C3 承重谱翻转⇒P-9 失败／INJ-E 近定义性守卫／INJ-F 零泄漏）。**事实层出口成立：SEPARATION-WITHOUT-EXPLANATION**——SEP 集恰 {in_jset}（身份分离）、EXP 空（jset 吸收谱 {25,127}＋89 产 novel 否证型-(b) 决定）、吸收排布级横跨 S₁/S₂ 边界（S₁ 40 吸收词恰＝D2 被重产池）。按授权链到此停止，回 **STOP-G** 裁采认封账——「结构自由度」另案 Formation 与委裁，不得由本结果预答。

### Lineage Identity vs Content Transmission · Formation v0.2＋独立 Formation 审计

| 文件 | sha256 |
|---|---|
| docs/LINEAGE\_IDENTITY\_CONTENT\_FORMATION\_v0.1.md | 67aed7bb7112882d9c18ea8c0c8fe7893d5d588dd90759af23f79f3d81d3e074 |
| tmp/brw\_lineage\_identity\_content\_pilot.py | 44bbe0e2492a767ab8c061b47902af280da0e946437e1bb2ac8d81f989fb078a |
| tmp/brw\_lineage\_identity\_content\_pilot.json | 内容 sha da5c8977446b1872b717b324a71e4db62a5621d5eeeba0a1eaf11b033e90e1d2 |
| docs/LINEAGE\_IDENTITY\_CONTENT\_FORMATION\_v0.2.md | 7f27bc35538501397adde8d7c378d33a95ff688bf120269846cb540e4bdb07d6 |
| tmp/brw\_lineage\_identity\_content\_formation\_audit.py | 241a3262925b4bb70c18d9ae17d7a4ae1455cf2a1063c7863a19de870e23dbeb |
| tmp/brw\_lineage\_identity\_content\_formation\_audit.out.json | 内容 sha d1f063bbbdb69352f2d7773109b8b270461b8aa54e7f0f5629235f47b182bad5 |
| docs/LINEAGE\_IDENTITY\_CONTENT\_FORMATION\_AUDIT\_v0.2.md | 21977fe628dbedeaea30acdd2d80002ea35d11e9288e9828fe5a39988e433d00 |

委方 10-08 正式授权（考古后裁决，逐字要义登记于 memory topic）：**Formation-only「身份遗传 vs 内容传递分离」**——科学问题（待验证假设非已存在机制）：「S₁→S₂ 的生成过程中，是否存在超出普通出身记录的、可被下一代继续携带的身份信息？」；I_input（J24 边界输入侧，历史封账）与 I_lineage（谱系侧，本案对象）故意隔离；问题①严格形＝排除 prov/parent/F-set 直接定义性来源后 S₂ 是否仍保留可检测的 S₁ 身份信息；五出口含 D（DEFINITIONAL-COLLAPSE 干净失败）。链＝Formation→判据先行先导→独立异形审计→STOP-G。执行：v0.1 判据先行先导（24/26，两 FAIL＝结果）**证伪 H3（IL-B 全不过⇒通道分裂 T1/T2 过、T3 不过）与 H4（CT-2 不过⇒低向强极端 96.41 vs [282.08, 286.29]；CT-3 高向严格）**，确认 H1/H2/H5/H6；v0.2 按先导事实重锚 §5（采样器配方逐字不动，新增 R-9 信号读法纪律）。独立 Formation 审计 **PASS .95**（28/28 检查 0 失败——锚/CT-1/IL-A 三通道/IL-B 分裂/CT-2 低向/CT-3 高向/IL-C 显著/AS-CONFOUNDED/D-筛查（D-2：S₁ 上 fp>0⟺prov>0 精确重合登记）/出口复算＝**C-SIGNAL-WITHOUT-ABSORPTION-LINK**/先导七组比对零差异；6 注射全真扰动；子进程逐字节复现）。**Formation v0.2 定状 FORMATION-CLEAN**——本审计不构成执行授权；生产执行／物化／任何后续 Formation 另案委裁。按链回 **STOP-G** 裁执行授权。

### Lineage Identity vs Content Transmission · 生产探针执行＋独立结果审计 · 事实层出口

| 文件 | sha256 |
|---|---|
| tmp/brw\_lineage\_identity\_content\_run.py | 5638022c1123b43167cd9f06c7889ccfca4a8b9510e1042d44af4dff63a7e620 |
| tmp/brw\_lineage\_identity\_content\_run.json | 内容 sha 0a4fcdf40ac29787716043cf5d55f3dcdec2168a6f9926a1be550a7128706907 |
| tmp/brw\_lineage\_identity\_content\_run.out | dfcb1881d77bc1f83f881a090288e23b433a69286d53055a6018999c35844a28 |
| tmp/brw\_lineage\_identity\_content\_result\_audit.py | c798d9d8f878d45241bc28660b0e4702b52fb0eaec31d095d0fc10ee29cc556e |
| tmp/brw\_lineage\_identity\_content\_result\_audit.out.json | 内容 sha 68647646429486d6f7dd7c3669912986dbb46cdb7ff511d06f2f3d6296ee63b6 |
| tmp/brw\_lineage\_identity\_content\_result\_audit.out | b779b72927153f8f81a8902b7ade9d5871a7f752394075f2848db50ba476313f |
| docs/LINEAGE\_IDENTITY\_CONTENT\_RESULT\_AUDIT.md | d17c5fa5c8f87d545971f9acd47d02e03eb63ace66f0685a063b927e8515b53c |

委方 10-08 执行授权（STOP-G 裁候选 1，逐字要义）：与差异案同型——「Formation 已经完成了科学判断，剩下的不是继续探索，而是把 Formation 出口按既定证据链升格到事实层」；纪律＝先导钉预测／执行产事实／审计认事实；**出口理解（委方定稿）**：事实层不是「身份遗传导致吸收」，而是「存在超出声明性出身记录的谱系身份信号；存在内容传递信号；但二者都没有被证明与当前吸收现象存在谱系级因果关联」；硬边界＝仅此一条已封账生产链（生产探针→生产 JSON→子进程逐字节复现→独立结果审计→STOP→STOP-G），不授权 S₃/S₄/重开连续生成/容量机制/结构自由度/改 ⋈/重新设计身份/深层内容机制追问。执行结果：**20/20 生产钉全过**，子进程重跑 JSON＋stdout 逐字节一致。独立结果审计 **PASS .95**（28/28 检查 0 失败——锚/P-H1..P-H6 全钉异形复算零差异、RA-12 生产 JSON sha 自证＋事实七组逐等、**result_exit_correct＝true**（异形复算＝run exit＝Formation 预测三方逐等＝**C-SIGNAL-WITHOUT-ABSORPTION-LINK**）、RA-13 子进程逐字节、6 注射全真扰动含 INJ-D 半同胞承重 292→291／INJ-E 近定义性守卫）。**事实层出口成立（待委裁采认）：C-SIGNAL-WITHOUT-ABSORPTION-LINK**——谱系身份信号存在（IL-A 三通道／IL-B T1·T2／IL-C jset）且超出声明性出身（D-1/D-3 ρ＝0.1238 不吞没；D-2 S₁ fp⟺prov 重合登记）、内容传递信号存在（CT-2 低向 96.41 vs [282.08, 286.29]／CT-3 高向 0.0238 vs [0.0126, 0.0145]）、但与吸收无谱系级关联（AS-CONFOUNDED：76 类内 AUC 0.4286 在零模型带内）。按授权链到此停止，回 **STOP-G** 裁采认封账——「为什么 S₂ 仍进入吸收」另案 Formation 与委裁，不得由本结果预答。

### Structure S2 Absorption Boundary Formation v0.2 ＋ Formation Audit · S₂ 吸收边界 Formation（既有冻结量决定边界扫描／四出口）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_S2\_ABSORPTION\_BOUNDARY\_FORMATION\_v0.1.md | 2be7fc841b9dca2bf00dfb3d7ef02f3798b07da0ddd7b106a2432358b4355ed5 |
| docs/STRUCTURE\_S2\_ABSORPTION\_BOUNDARY\_FORMATION\_v0.2.md | fffdf50154c8a756a99bde16b7a5a72f25229a1283b9756ec34cf64b88933d1a |
| docs/STRUCTURE\_S2\_ABSORPTION\_BOUNDARY\_FORMATION\_AUDIT\_v0.2.md | 989f943b6727c89e6f6f722a5909a8590efdb854883575d48044ecbb648598b0 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_pilot.py | 552abafd4eb8931bc46dafca24c7815a2ac72f42194197973ed31c96ad5b72e1 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_pilot.json | a4c81601f685b1f2e4a2968062044ed37e92b7efa980f5f1bf3278130460d0f9 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_formation\_audit.py | 799b2b34fa9de437d83b5e71344448417ed290396bb22c39fc784eded835ac26 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_formation\_audit.out | ecca2fa5e41b86754b7f30cd2e4445c1d8f267aa8f5f200a1c9e622b520c3656 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_formation\_audit.out.json | abdf7a61e7b6118f4a6985531a36d5d33717984a32f9b1caa10dc3ecfac4856b |

委方 10-08 正式授权（身份遗传案采认封账相连两裁决之二，逐字要义）：**Formation-only「S2 吸收边界」**——授权面压成一句话：「只允许寻找现有冻结量中，是否存在一个已经存在的可观测差异，能够区分 S₁ 的『可再入』与 S₂ 的『吸收』；不得预设原因」；行为身份条款（逐字要义）＝行为身份只能作为观察角度、不能升级成新 primitive（先问 S₁/S₂ 在下一轮 ⋈ 行为上有哪些已存在可机械测量的差异，让结果决定命名资格）；范围（逐字）＝`既有冻结量 → S1/S2 吸收边界扫描 → 判据先行先导 → 独立异形审计 → STOP-G`；禁止（逐字清单）＝S₃/S₄/时间动力学/修改 ⋈/新 Cell/新自由度/预设容量不足/预设结构自由度不足/以任何方式重开连续生成案；出口约定（逐字要义）＝若全部既有量仍解释不了吸收，得到的不是「自由度不足」而是更强的「现有表示无法解释 S₂ 吸收边界」的事实——届时才有资格另裁自由度方向。Formation 设计：对象＝吸收/生产**边界本体**（S₂ 为实例非全集；不重跑差异案群体 SEP/EXP、谱系/内容量先案排除）；扫描域 D₀＝R318∪jset＝470；封闭候选清单 Tier-1（sizevec/degen/in_jset/in_R318/in_cast/prov/\|PAR\|）＋Tier-2（fp／F digest）；D 注册表（分裂模式构造量＝本案解剖交付物非决定候选）；新机械量族＝分裂模式结构 S(y,w)/K_i/Venn 原子（冻结词标号比较零 ⋈ 求值）＋构造引理 L-B1（块 ≤2 词积 sizevec 由 \|S\| 唯一决定；ABSORB ⟺ 全有或全无）／L-B2（S-union 恒等式＋保留子传播）；亚型 ABS-RETAIN/ABS-TOTAL；判据 DET 精确划分／型-(a)/(b)/(b′)；四出口（天花板 BOUNDARY-STATICALLY-DETERMINED）。**v0.1→v0.2 修订（判据先行先导驱动，先导 JSON 内容 sha `80830e06…`）**：先导**部分证伪 v0.1 H2**——「F≠∅ ⟹ ABSORB（59 全吸收）」不成立，恰 6 个 fp=1 jset 词生产；同时确立精化正则 **fp≥2 ⟹ absorb（53 词全吸收含 S₂ 全 3 词）∧ fp=1 ⟹ 生产（6/6）∧ absorb∧fp=0 ⟹ ABS-TOTAL（12 词像恰 {c\*}）**；修正中间加细举例（76 类 k 谱 {2:2,033, 3:162}，k=1 积不存在，反例由 k=2 (1¹²,2²) 承载）；ABS-TOTAL 计数 6→12；L-B1/L-B2 经验级落地（302/302；S-union 全真＋1,047 三元组）；65 吸收者全部块 ≤2。v0.2 钉死 P-1…P-13＋出口预测 **BOUNDARY-PARTIALLY-DETERMINED**，新增 R-10（fp 分界读法——经验精确正则非吸收机制因果链）。

独立 Formation 审计 **PASS .95**（FA 15/15 检查 0 失败、7 注射全真扰动——P-1…P-13 异形全复算零差异（不信任先导输出）：470 注册表 digest `66566178…`／分裂模式表 302 行 digest `c7e3c421…`（ABSORB ⟺ 全有或全无 302/302）／亚型表 digest `36afbc31…`／jset-12 对比 digest `8af38921…` 逐等；DET 十一量无一精确划分；fp≥2 覆盖 53／fp=1 反例 6 清单逐等；先案复核含差异案生产表 c1/c3 逐字段全等；出口路由复算＝先导＝Formation 预测三方逐等＝**BOUNDARY-PARTIALLY-DETERMINED**（残留 12 ABS-TOTAL vs 399 F=∅ 生产词子边界无决定量，jset-12 静态盲为例证）；INJ-A 掉包⇒DEFECT／INJ-B 种子／INJ-C 构造承重（注入部分分裂者⇒全有或全无翻转）／INJ-D 对比承重（伴侣 K_i 0→1）／INJ-E 近定义性守卫／INJ-F 零泄漏／INJ-G fp 分界承重（剥保留子 fp 22→1⇒P-9 失败））。**Formation v0.2 定状 FORMATION-CLEAN**——本审计不构成执行授权；生产执行／物化／任何后续 Formation 另案委裁；生产脚本路径预留 `brw_structure_s2_absorption_boundary_run.py/.json/.out`。按链回 **STOP-G** 裁执行授权。

### Structure S2 Absorption Boundary · 生产执行 ＋ 独立异形结果审计（委方 10-08 授权 Production Probe Chain only）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_S2\_ABSORPTION\_BOUNDARY\_RESULT\_AUDIT.md | 5ed76184f5bf1b9fd21804b29519e35b7a93e97d8f5707d2c247c822ce9fca72 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_run.py | e985e4cc3e5a691741d2a0cef9e2f59041d33343ba996c52acd8892801472267 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_run.json | 23bfa010edb42e2ce3bef8cad880bce127322e796720baf0465cf90a17921ba2 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_run.out | 05eae162932df6df23057a6b001b0dac3cfb7ef10bc00a78cf8ef43f318d5cb8 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_result\_audit.py | afb56d8f30f4996bd1c766f07b890f887233a715668124a6450bd6adc64a5bbd |
| tmp/brw\_structure\_s2\_absorption\_boundary\_result\_audit.out | 98572544ce7c048f0340b981c9bf9d507e14de7e3636380d4c1cc428bcb0aff0 |
| tmp/brw\_structure\_s2\_absorption\_boundary\_result\_audit.out.json | 6743aab80a01b11e81d95ba365ab0260f468f361dc2583a8784d22d8f82505bd |

委方 10-08 裁决（Formation 审计 PASS 后 STOP-G 回裁，逐字要义）：**AUTHORIZED — Production Probe Chain only**——「生产探针 → 生产 JSON → 子进程逐字节复现 → 独立异形结果审计 → STOP → STOP-G」仅此链；禁止借生产执行做 S₃／自由度实验／新机制／新可观测量／修改 ⋈／新 Cell／时间动力学／追问「为什么分裂模式会产生吸收」；明定 **Formation 通过 ≠ 事实成立；只有生产＋独立异形审计之后，才允许把 BOUNDARY-PARTIALLY-DETERMINED 升格为事实**；钉不住则 DEFECT、不得为保 Formation 修改判据；若钉住，事实层可写为「S₂ 的吸收不是一个完全无结构的黑箱。现有冻结量能够决定其中一部分边界；但仍有一部分边界不能由现有冻结量决定，而需要更细的分裂结构信息」——较 SEPARATION-WITHOUT-EXPLANATION 向前推进一层。

**生产执行**：探针与先导同一异形内核；P-1…P-13 **13/13 全真**；出口 **BOUNDARY-PARTIALLY-DETERMINED**（first-match 路由：任一钉失败⇒DEFECT-ABORT／任一六量精确划分⇒STATICALLY／fp≥2 决定 ∧ S₂ 覆盖 ∧ 残留⇒PARTIALLY）；det_set＝∅；新决定＝fp≥2 覆盖 53（40/10/3，**S₂ cast 全 3 词在内**）＋fp=1 决定 6 生产词；残留 12 ABS-TOTAL（像逐词恰 {c\*}）vs 399 F=∅ 生产词子边界不由 T1–T9 静态量承载而由分裂模式 D 注册构造承载。生产 JSON 内容 sha `d0c6c42d…`；子进程逐字节复跑 JSON＋stdout 均逐字节一致。

**独立异形结果审计 PASS .95**：RA 16/16——RA-1…13 不信任生产 JSON 自有管线全复算逐钉零差异；RA-14 生产 JSON sha 自证＋pin_pass 全真＋M1–M7 逐字段全等（首轮 False 定位为审计比较式形式问题：JSON 序列化 int 键→字符串／元组列表→列表的列表，数值逐项同一，生产 JSON 零改动，比较式归一后复审 PASS）；RA-15 `result_exit_correct=true`（重算＝生产＝Formation 预测三方逐等）；RA-16 子进程逐字节重跑（stdout 逐字节＋重跑 sha 逐等）；INJ-A…H 八注射全真扰动（新增 INJ-H 生产 JSON 篡改侦测：pin 翻转⇒sha/pins 失配被捕获）。**生产定状 EXECUTION-CLEAN**——委方升格条件（生产＋独立异形审计均钉住）已满足；本审计不构成采认封账，事实层正式升格按链回 **STOP-G** 委裁。

**委方 10-08 采认封账**：执行侧按授权链报 STOP-G（裁决面：候选 1 采认封账——升格条件已机械满足，推荐置信 .95；候选 2 不采认／退回——无在案依据），委方回裁「**继续**」＝采认候选 1（授权依据＝10-08 授权链预承诺「生产＋独立审计钉住⇒事实层可正式写为」＋对 STOP-G 裁决面之回裁）。**事实层正式升格（委方预定表述逐字）**：「**S₂ 的吸收不是一个完全无结构的黑箱。现有冻结量能够决定其中一部分边界；但仍有一部分边界不能由现有冻结量决定，而需要更细的分裂结构信息。**」——较 SEPARATION-WITHOUT-EXPLANATION 向前推进一层。**S2 吸收边界案 CLOSED；Science STOP**。阅读边界不变：本出口＝部分决定事实非吸收机制主张（「保留子数量是吸收的原因」禁读）／非自由度裁决（399 区域＝现有冻结量无决定力，非自由度不足已证）／非天花板（残留 12 未被判不可解）／无 S₃／行为身份未获命名资格／「为什么分裂模式会产生吸收」按授权明令不追问。任何后续（残留子边界深挖／自由度方向／S₃）均 NOT AUTHORIZED，须另案委裁。

### Structure S2 Absorption Split-Boundary · Formation v0.1→v0.2 ＋ 先导 ＋ 独立异形 Formation 审计（委方 10-08 授权 Formation-only）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_S2\_ABSORPTION\_SPLIT\_BOUNDARY\_FORMATION\_v0.1.md | 613e648ea090c19f1fb09c59f518437b40b79aa4c7184f137eb638405a785d8a |
| docs/STRUCTURE\_S2\_ABSORPTION\_SPLIT\_BOUNDARY\_FORMATION\_v0.2.md | a2f75384e52d7b8fab44ffbf59abd6e378358ce2569dd1d2170406f82291b8e0 |
| docs/STRUCTURE\_S2\_ABSORPTION\_SPLIT\_BOUNDARY\_FORMATION\_AUDIT\_v0.2.md | f842d2804f3e0378bf13bbe80ddc2febf4bca8160b778ba21e7ef78417911a45 |
| tmp/brw\_structure\_s2\_absorption\_split\_boundary\_pilot.py | e6a3d1584e0aae9d2cf830623389c0c1acd4caade62961f84c46f9a4c4ee941d |
| tmp/brw\_structure\_s2\_absorption\_split\_boundary\_pilot.json | 7a68a10f8e073292873a90bbe09ad1025249b308fc15af0fd2772e7fc5be7337 |
| tmp/brw\_structure\_s2\_absorption\_split\_boundary\_pilot.out | 0f00a04ebaa5b22d7f4858142e6ed8b2f16e7036a2307864eabdb80aca6092d6 |
| tmp/brw\_structure\_s2\_absorption\_split\_boundary\_formation\_audit.py | 85ea49915a2c56a6338fb5b50f94f343c7ff43f473d92ea0e038c06ddfea0df2 |
| tmp/brw\_structure\_s2\_absorption\_split\_boundary\_formation\_audit.out | f04f9bb47c0956b9c6acb4ce38c9967dd66e6ddda6f041e3615bbdf635654d6b |
| tmp/brw\_structure\_s2\_absorption\_split\_boundary\_formation\_audit.out.json | 9e901f671fda9ffe54986861c1af5cac7bd9b3a8a8e11c32f65467c52a2dd746 |

**授权链**：委方 10-08 定向（阶梯图＋三层设计，方向≠授权，登记在案）→ 执行侧 STOP-G（授权裁决面）→ 委方回裁＝重发定向全文（读作候选 1 授权 Formation-only，依据读法在案可裁正）→ Formation v0.1 → 判据先行先导 → v0.2 锚定 → 独立异形 Formation 审计 → STOP-G。核心问题唯一：「分裂模式 D 承载的吸收边界能否被现有已定义结构量进一步解释」（边界分解非机制解释）。禁止：第三层（为什么 D 有边界能力）／机制问题／S₃／新 Cell／改 ⋈／时间动力学／新自由度宣布／「结构决定后续过程走向」当事实写／预挑答案；执行/物化 NOT AUTHORIZED。数字校正在案：12 ABS-TOTAL ∥ 399 F=∅ 生产词**并列**两侧、无 387 类。

**Formation 要义**：对象＝A（12 ABS-TOTAL，fp=0 吸收）vs B≤2（fp=0 生产且块 ≤2）；B>2 由 maxblock 平凡分离（登记既有量部分决定）。三层判据 pre-data：ALIAS-1/2（Tier-E 九量＋注册有界阈值组合——round-3 成员位因封账 JSON 无逐词身份按预注册规则弃用不补造）；STAB-1…5（ρ-等变协变／重标号不变／留一扰动对应保持＋翻转同步／跨 sizevec 类三分／跨来源层三分）；DECOMP（Tier-A Q-1…Q-10 解剖信息性）；出口树 first-match 五出口（DEFECT-ABORT／RESIDUAL-STATICALLY-DETERMINED／D-FRAGILE／D-STABLE-DECOMPOSED／D-STABLE-PRIMITIVE），v0.1 无出口预测（委方明令不预挑答案）。

**先导→v0.2 锚定**：P-1…P-12 12/12 全真；剖分实测 B≤2＝235／B>2＝164（A∪B≤2＝247，校正 v0.1 先验估计 243）；470/302 digest 逐等前案；别名零命中（ALIAS-1 九量全负、ALIAS-2 零）；STAB 五项全过（留一 78,546 对对应保持 ∧ 翻转同步 ∧ **翻转集＝∅**）；DECOMP 真（A 侧 5 个 (m,ns) 组合；B≤2 侧 q2 全谱 50 值／q4 K 尺寸谱 49 值／q7 𝒮 digest 30 值等）；出口路由实测 **D-STABLE-DECOMPOSED**。

**独立异形 Formation 审计 PASS .94**：RA 16/16（不信任先导全复算逐钉零差异；解剖高链 DFS 记忆化 vs 先导 DP、STAB-3 offender 由像推导 vs 先导由谱推导——异源殊途同归；先导 JSON CLAIM 集逐字段全等含 247 行全表）＋ INJ-A…G 七注射全真扰动且判门敏感（域掉包⇒DEFECT／种子⇒复本字节变／保留子注入⇒类翻转／像-谱解耦⇒D-FRAGILE 点火／Tier-D 伪候选⇒守卫拒绝出口不变／零泄漏 c1/c3 仍全等／伪分离量⇒RESIDUAL-STATICALLY-DETERMINED 点火）。Formation 定状 **FORMATION-CLEAN**；出口＝Formation 层候选事实（冻结域内 D 稳定独立且可再剖，委方断点位形未至）——**Formation 通过 ≠ 执行授权 ≠ 事实升格**；生产／物化／后续 Formation 须另案委裁。按链 STOP-G 待委裁。

**委方 10-08 采认封账**：执行侧呈 STOP-G（候选 1 采认 FORMATION-CLEAN/CLOSED，推荐 .9／候选 2 退回——无在案依据／候选 3 采认并同裁后继 Formation）；委方裁 **候选 1：采认 Formation 封账，CLOSED**（理由逐字要义：三条件同时钉住——非别名「九量全负＋有界组合零命中，D 不能简化成 F/block spectrum/source spectrum/degeneracy/jset/path/self-product/fixpoint/⋈ 的重命名」；稳定「留一扰动族保持＋对应保持＋翻转同步＋翻转集空，非单次数据巧合」；有内部机械结构「DECOMP 成功，D 不是解释完的终点而是可继续剖开的结构对象」）。**Formation 层事实登记（委方表述逐字）**：「**D 是冻结域内非既有量别名、在留一扰动族下稳定、且具有可机械解剖内部组织的边界承载结构。**」委方明定未证边界：未证明 D 是机制／未证明存在新自由度／未命名行为身份／未涉及 S₃／未证明「为什么 D 会产生吸收」；**明令现在不授权生产**——D-STABLE-DECOMPOSED 证「D 有结构」但下一层有无稳定边界尚无生产预测，自然链＝Science STOP → 另案委裁 → D 内部结构再剖 Formation-only → 判据先行先导 → 独立异形审计 → STOP-G，而非 D-STABLE-DECOMPOSED → Production。**委方定向（方向≠授权）**：若继续仅支持候选 3 且再压窄——「**D 内部已经出现的机械组织，能否进一步形成稳定的边界区分？**」；q2 谱／q4 谱／q7 digest 为观察对象非预设答案；判据自决——q2 是否有独立边界信息／q4 是否有独立边界信息／q7 是否只是编码或来源痕迹／彼此组合关系／是否仍可继续拆／或终为 D 的不同投影。委方远景标注（非事实）：「真正要找的不是更多结构，而是结构内部什么时候出现了能够改变后续行为的差异」——已找到该方向第一个可靠坐标。**Split-Boundary 案 CLOSED；Science STOP**。下案授权未下，另呈 STOP-G。

### D Internal Structure Formation · v0.1→v0.2 ＋ 先导 ＋ 独立异形 Formation 审计（委方 10-08 授权 Formation-only）

| 文件 | sha256 |
|---|---|
| docs/D\_INTERNAL\_STRUCTURE\_FORMATION\_v0.1.md | 4167436f0a8ec12779876cba905cff4f9d9f234a5a4a8f81c989b7cadb11e885 |
| docs/D\_INTERNAL\_STRUCTURE\_FORMATION\_v0.2.md | 378b4b00a8269ea80da92a12b46107ba0438a58526d08c49786b22f3147f81e0 |
| docs/D\_INTERNAL\_STRUCTURE\_FORMATION\_AUDIT\_v0.2.md | 8a3f0b2a6d490f79c4243408bf94a38c0c4b778a3a6d3f1d55c46bd622873d31 |
| tmp/brw\_d\_internal\_structure\_pilot.py | 7504179a772c343b5247578c210065ce7dcc69e7bd72f6faf4f9cab6be556362 |
| tmp/brw\_d\_internal\_structure\_pilot.json | 0770c48f256cd6c8f8647b52a2295ca2401186f3f7446740417f85f5af789d36 |
| tmp/brw\_d\_internal\_structure\_pilot.out | 15fe50e7ea4072c5a60798228aa8be726eb10230def73db9b9a8dc46161b4875 |
| tmp/brw\_d\_internal\_structure\_formation\_audit.py | f19507fb393240627fa145aa656706ce3d66c2ea2c2e3ab30c2f0dffe6b9fbe4 |
| tmp/brw\_d\_internal\_structure\_formation\_audit.out | cbcf17fa226b93c164a2999805fcd7987e426becc82ceb0b0045df98aa2d3140 |
| tmp/brw\_d\_internal\_structure\_formation\_audit.out.json | 29d6076ffd1b3064aae9bea721aba1251714d16d2105b2f5330b02092e243b1b |

**授权（委方 10-08 逐字）**：「**授权 D Internal Structure Formation-only：仅对已封账 D 的既有 DECOMP 结果进行机械再剖，预先固定别名、稳定性、独立性及停止判据；不得引入新量或新机制，不得执行生产，不得触及 S₃、时间动力学、自由度及机制解释；链止于 Formation＋独立异形审计＋STOP-G。**」不授权（委方明令）：生产执行／新可观测量／新 Cell／新规则／改 ⋈／S₃/S₄／时间动力学／自由度实验／「为什么 D 导致吸收」机制解释／把 D 命名为行为身份／预设 q2/q4/q7 中某一个就是答案。唯一问题（委方逐字）：「D 内部已经观察到的机械组织，是否还能在不引入新量的情况下，被进一步分解为稳定、可区分的结构差异？」

**Formation 要义**：对象＝A∪B≤2＝247 词（A＝12 ABS-TOTAL canon 清单逐等前案锚定；B≤2＝235）；四材料封闭于已封账 DECOMP 解剖表（247 行 digest `a6af15d9…` 同域复用）——M-a (m, n_singletons)／M-b q2 全谱／M-c q4 K 尺寸谱排序向量／M-d q7 𝒮 族（digest 仅作类标签）。判据 pre-data 四项：ALIAS（Tier-E 九量单量决定＋注册有界阈值组合 C(7,2)×2；Tier-D 三谓词守卫不得充材料）／STAB-P1 位置置换（仅 M-d 实质——𝒮 位置索引编码痕迹试金石）／STAB-P2 重标号（定义性）／STAB-P3 留一扰动 318 全枚举（值可变、等价类集合须同；破裂 y\* 集全行登记）／INDEP（侧内 ≥2 类 ∧ 非 Tier-D 决定 ∧ 非平凡）／HALT（四材料全裁决、材料集封闭不扩）。出口树 first-match：DEFECT-ABORT／STABLE-INTERNAL-STRUCTURE（委方 A）／D-FRAGILE（委方 C）／DECOMPOSED-BUT-NONINDEPENDENT（委方 B）；混合位形落 C 但逐材料裁决矩阵 M5 全行随案呈 STOP-G。P-1…P-13 钉（含前案先导 JSON 内容 sha `f172c9df…` pop 自证）；采样器签名 `_v0.1|` 钉死 R＝31。**Formation 通过 ≠ 生产授权**；生产路径不预留。链：v0.1 → 判据先行先导 → v0.2 锚定 → 独立异形 Formation 审计 → STOP-G。

**先导→v0.2 锚定**：P-1…P-13 13/13 全真；470/302/247 三表 digest 逐等前案；材料表 digest `3aa1f6e6…`；逐材料类数 M-a 7／M-b 55／M-c 54／M-d 35。**别名**：M-a 命中 {sizevec, nblocks}（块 ≤2 域机械可推，R-3 在案注）；M-b/M-c/M-d 单量全负、组合零命中。**稳定**：STAB-P1 M-a/b/c 真、**M-d 假**（编码痕迹试金石点火）；P2 全真；STAB-P3 留一 318 全枚举——M-a 真（上下文无关）、**M-b 假 317/318／M-c 假 317/318／M-d 假 198/318**（M-b/M-c 唯一不破裂 y\*＝`0123456745670123`）。**独立性**四材料全真（A 内各 5 类；B≤2 内 6/50/49/30）。**M5 裁决**：M-a「别名」／M-b·M-c·M-d「fragile」；HALT 满足（材料集封闭不扩）。出口路由实测 **D-FRAGILE（委方 C）**——读法守 R-4：D 边界坐标身份已于前案封账不受影响；C 仅指其内部已观察机械组织在注册扰动族下不保持为稳定划分。

**独立异形 Formation 审计 PASS .95**：RA 15/15（不信任先导全复算逐钉零差异；解剖高链 DFS 记忆化 vs 先导排序 DP、M-d P1 逐对等价检验 vs 先导划分签名、STAB-P3 减上下文直接重建＋位图 popcount vs 先导代数捷径——异源殊途同归；先导 JSON CLAIM 集逐字段全等含 M1 全表 247 行与 62 复本记录）＋ INJ-A…G 七注射全真扰动且判门敏感（域掉包⇒DEFECT／种子⇒复本字节变／伪决定量⇒M-b 改判别名／**STAB-P3 双向承重：反事实修复⇒出口 C→A 翻转＋字面破裂⇒破裂集 digest 变**／Tier-D 伪材料⇒守卫拒绝出口不变／零泄漏 c1/c3 仍全等／材料值篡改⇒DEFECT）。审计侧勘误在案：INJ-D(ii) 两版恒等扰动（已破裂 y\* 注入／独元迁独元）被真扰动纪律拦下，终版两类合并注入——仅审计脚本内部迭代，Formation/先导/锚定零改动。Formation 定状 **FORMATION-CLEAN**；出口＝Formation 层候选事实——**Formation 通过 ≠ 生产授权 ≠ 事实升格**；生产／物化／后续 Formation 须另案委裁。按链 STOP-G 待委裁。

**委方 10-09 采认封账**：委裁＝**采认封账，出口 C＝D-FRAGILE，本案 CLOSED，不附带后继授权**（采认依据：四材料裁决矩阵清晰——M-a 别名／M-b 留一 317/318 破／M-c 317/318 破／M-d P1 即破＋P3 198/318 破——＋判据先行先导全真＋独立异形审计 PASS＋七注射全真扰动且判门敏感，无在案退回理由；与前案不矛盾——Split-Boundary 证 D 本身稳定，本案证 D 内部现有三类候选组织在注册扰动族下均不保持为稳定划分）。**事实登记（委方限定表述逐字）**：「**在本案冻结域、四项既定材料及注册扰动族下，D 内部候选组织未形成稳定、可钉住的进一步划分。(m,ns) 是已有量的别名；q2、q4、q7 的候选划分均表现出脆弱性。**」**层次边界（委方明定）**：D-FRAGILE 不得扩大解释为「D 本身不稳定」——D 的边界性质稳定（前案）与 D 内部现有细分方式不稳定（本案）处于不同层次；亦不意味所有可能的内部结构都不稳定，更不意味系统必然缺少自由度。**研究状态链（委方表述）**：`BOUNDARY-PARTIALLY-DETERMINED` → `D-STABLE-DECOMPOSED` → `D-FRAGILE`——吸收边界已部分确定，剩余边界由稳定的 D 承载，但现有方法尚不能把 D 内部进一步分解成稳定的边界坐标。**下一步（委方明定）**：采认后先停，不立即授权下一轮再剖——材料集已按预定规则封闭，继续尝试新组合/新材料/新指标易从验证既有结构滑向为寻找稳定结果而不断扩展候选集；后续若要继续，应另行提交 STOP-G 明确新的研究问题与候选材料的来源；**本案采认不自动转成新量构造、自由度研究或机制解释的授权**。

### S1→S2 结构增量 Formation · v0.1 ＋ 先导 ＋ v0.2 锚定 ＋ 独立异形 Formation 审计（委方 10-09 授权 Formation-only）

| 文件 | sha256 |
|---|---|
| docs/STRUCTURE\_S1\_S2\_INCREMENT\_FORMATION\_v0.1.md | cac5c69a2a7401f29bc67b09a6ce64a6b906db9becae16cf2f2e157924218c4d |
| tmp/brw\_structure\_s1\_s2\_increment\_pilot.py | e5f600e322193dc8cef06423aa9da42d1350b86b66422ad66d0d863168c32c0a |
| tmp/brw\_structure\_s1\_s2\_increment\_pilot.json | 6f3bf664ba9b6bdf5c9040de771447f0a11e66968ef5b1de9e241c87b374a7eb |
| tmp/brw\_structure\_s1\_s2\_increment\_formation\_audit.py | 34938ef9af3bc2f1ce5918b12bab8a775b5b636beddcf4894317d3e9530dcba0 |
| tmp/brw\_structure\_s1\_s2\_increment\_formation\_audit.out | e776517e897cd49684ffdfd7ae84426af01be16d8594e700133cc4e9e1b43fff |
| tmp/brw\_structure\_s1\_s2\_increment\_formation\_audit.out.json | ab221ab4a53e26b9ebaa65abc81f692b62a96919f810e8501b1b4c90bd46d724 |

**授权（委方 10-09）**：研究问题（逐字）「**第二次输入同一个 X 后，S2 相比 S1 实际增加、改变、保留或消失了什么？这些变化中，是否存在能够区分继续生成与吸收的已观测差异？**」（X=A+B；S1=A+B；S2=S1+X；当前冻结条件下 S2+X 未产生新的 S3 结构）。禁止（委方 §三）：不修改 Cell、Kernel、运算符或冻结对象；不引入未经授权的新指标或机制解释；不执行新的 S3 生产实验；不把结构差异直接升级为停止原因；不把相关性、区分能力或 Formation 结果升级为因果事实。封账条件（委方 §五）：完成既定差分、复算与独立审计后停止；任何后续生产实验、机制认定或范围扩展均须另行授权。

**Formation 要义**：§2 schematic→冻结映射（X≜R318 上下文／S1≜R318 池态／S2≜D2 后宇宙态／S2+X≜round-3）＋**三参考系预注册并记**（RF-1 注册表 ∅／RF-2 池成员 ∅／RF-3 生成事件 43——全机械为真，禁选其一为「真增量」）；§5 判序 R→L→N→C→K（R 三子判据：R-a 定义性重述／R-b 封账逐字重登记／R-c 已封决定关系重述；两封账事实之简单合取未逐字登记者不落 R-b——落 C 并标注）；§6 J1–J4 对照（J2 语义守卫：G/Ā 两侧积对象全吸收者⇒只区分事件型不区分行为；J3 断点不作候选比较对——操作数集不同定义性混杂）；§7 唯一候选承载比较对 **CP-1＝L_gen vs cast**（L_gen≜{w∈R318:e(w)>0}，静态封闭字段集；退化规则：L_gen=R318⇒cast vs R318＝差异案分组重述落 R-c）＋**近定义性双守卫**（出身回读 fp/par_n/prov/F 由构造引理 L-2/L-3 蕴含⇒M4；in_jset/path＝差异案 SEP 换皮预注册 C-4 拒绝）；§9 四出口不设预测；P-1…P-9 钉；本案自身无随机通道（封账表复算沿用各案冻结采样标签）。

**先导→v0.2 锚定**：P-1…P-9 9/9 全过（470 digest `66566178…`／R318 `905b2bc2…`／D2 43 `41a51552…`／321 `3c9b4909…`／302 `c7e3c421…`／65 `36afbc31…`／c1 `b973d7b3…`／c3 `f3b07f78…`／T1 2,500→152／T2 8,966→318／T3 100,806→43／round-3 引用核验 954/362/0/0；九件全值 sha 钉死）。**结果（出口 first-match 复算＝METRICS-INSUFFICIENT）**：**CP-1 退化**——L_gen＝R318 全集（318/318 池词均参与非池发射）⇒ §7 退化规则点火、候选路径关闭，退化对上分离（in_jset／path／unionK_n {0,22} vs {13..59}）全 MOOT 落 M4；**CP-2 语义守卫点火**——D2 43 积对象全为吸收者（43/43 ⊆ 65 注册表），G/Ā 一切分离落 M4；**出身回读守卫**——fp {22,318} vs {0,12,13,14,18,23}／par_n／prov／F_digest 四字段均有精确取值集分离但全由 L-2/L-3 构造引理蕴含，落 M4；M1 差分表 16 项唯一类 R5/L1/N3/C4/K3（L＝∅ 预注册合法结果；表 digest `04d3f153…`）；M3 表 digest `8f07dae1…`；先导 sha `55639961417a…`。

**独立异形 Formation 审计 PASS .95**：formation_sound=true、0 blocking；P-1…P-9 全量独立复算全过（stdlib 异形管线自建宇宙＋D2；9 件全值 sha 对 v0.2 锚定 9/9）；INJ-A…G 七注射全真扰动且判门敏感（注册表掉包⇒470 digest 变⇒DEFECT／单积改写⇒43 digest＋谱变⇒DEFECT／不可分类项⇒DIFF-ILL-DEFINED 点火／**INJ-D 反事实**：e_count 篡改使 L_gen 318→256 真子集非退化＋sizevec/nblocks/unionK_n 三静态字段精确分离过 bar⇒出口 2 点火、撤除回 3／ABSORB 复述⇒落 R 出口不变（关守卫反事实⇒1 证非恒等）／c1/c3/321 零泄漏／L3 误标 L1⇒标注门失败）；observation 4 非阻塞（OBS-P9-PREFIX／OBS-P3-FORM／OBS-INJD-FIELDS／OBS-UNIV-26）。审计复核：M1 十六项类归属逐项一致、三项 R-b 均封账逐字（无合取错落）、CP-1 退化实现正确、两跑 stdout 逐字节相同。Formation 定状 **FORMATION-CLEAN**——**Formation 通过 ≠ 任何执行授权 ≠ 事实升格**；按链 STOP-G 呈委裁。

**委方 10-09 采认封账**：委裁＝**采认 METRICS-INSUFFICIENT / CLOSED，不附带后继授权**（「这份报告回答了我们上一轮授权的问题，而且没有越过证据边界」；这不是说 S1→S2 没有结构增量，而是说现有指标没能从这些增量中找出一个精确区分「继续生成」与「吸收」的差异）。**事实登记（委方限定表述逐字）**：「**在本案冻结域、封闭量域及三参考系操作化下，S1→S2 增量中不存在由既有指标给出的、能精确区分继续生成与吸收的已观测差异。**」——不得扩大成「任何指标都找不到差异」。**命题表（委方明定）**：S1 与 S2 存在可观测差异＝已有证据支持；16 项差分完成且复算通过＝已有证据支持；现有指标能够精确区分继续生成与吸收＝本案未找到；系统缺少自由度＝未证明；当前结构存在不可突破的天花板＝未证明；S2 停止的根本机制已经确定＝未证明。**下一步（委方明定）**：先封账，不立即另开研究案——已连续排除几条看似合理的解释（S1/S2 既有属性差异未解释吸收／出身字段分离不能脱离构造引理单独承担解释／D 内部候选分解在注册扰动族下不稳定／本次结构增量差分未找到精确区分项），继续枚举相似指标很可能只是重复已有工作；下一次研究若要启动，应先明确一个新的、尚未被回答的科学问题，而不是换一组指标再做同样的差分；委方候选问题示例（仅候选、不构成生产授权、不代表已证明原因在运算符或闭包）：审查当前的吸收判定究竟是由结构本身决定，还是由现有组合运算及其封闭范围共同决定。**核心问题保留（委方明记）**：为什么第二次再入停止，而第一次能够产生新结构。**本案 CLOSED；Execution STOP**；任何后续 Formation/物化/生产/新指标 NOT AUTHORIZED，须另案 STOP-G 委裁。

### S1/S2 差异逐项替换 Formation · v0.1 ＋ 先导 ＋ v0.2 锚定 ＋ 独立异形 Formation 审计（委方 10-09 授权）

| 文件 | sha256 |
|---|---|
| docs/REPLACEMENT\_S1\_S2\_ITEMWISE\_FORMATION\_v0.1.md | 5e400e4e56ebeca49dc330beb20abb67a90c2cf22ba52425106de9afd2f5b6c9 |
| tmp/brw\_replacement\_s1\_s2\_itemwise\_pilot.py | f6f4e3df520f2f3f26f52ab81dfd40226e809cc1034b33fb2ce86608f43e020f |
| tmp/brw\_replacement\_s1\_s2\_itemwise\_pilot.json | fd6ec46dfce3f9f468e35d86c093dfeb9ea26367965e065d2fe6500abfd29c67 |
| tmp/brw\_replacement\_s1\_s2\_itemwise\_formation\_audit.py | 9c09a0720c721fa3b70ac3e6ea180a2e086568457fc771e08f12bb0033fc436a |
| tmp/brw\_replacement\_s1\_s2\_itemwise\_formation\_audit.out | 0e784354ca54d81e059b9159d68a2e10f213174343e602e9ec0796dc7151462f |
| tmp/brw\_replacement\_s1\_s2\_itemwise\_formation\_audit.out.json | 892c6162b8d4e99a864776a087465b1e1b1bc63943c528ab83d5047e7cbf884b |

**授权（委方 10-09 要义）**：研究问题从「哪些差异与停止有关」推进到「**哪些差异对继续生成是否必要**」——对 Δ＝{d₁,…,d₁₆}（增量案 M1 16 项，不预设独立变量）逐项替换（S2→S1），用同一 X、同一套冻结运算检查生成结果。授权仅覆盖：①16 项逐项评估可替换性；②合法且可隔离项之单项替换探针；③预注册生成成功／吸收／无效／混杂判据；④独立复算与审计。**暂不授权（委方明令）**：任意组合替换、运算符修改、正式生产实验；单项测试完成后是否进入组合实验另裁。**方向（委方明令）**：第一轮统一 S2→S1（反向＝另一实验）。**核心守卫（委方明令）**：替换的必须是真实结构中的差异，不只是改动统计标签。**归因边界（委方 §二要义）**：仍吸收＝该次替换不足以解除吸收；恢复生成＝可能参与限制生成、须独立复验（单次恢复≠根本原因）；结构不合法＝不能判断；同时改变多项差异＝不能单独归因；全单项无效＝不能排除组合。

**Formation 要义**：替换＝**词替换非字段编辑**（核心守卫机械化）；候选源封闭＝冻结宇宙既有对象（U470∪R184∪N24∪E5/E6，禁构造新词）；T 类 first-match（T-0 非词级／T-1 结果定义性循环禁替／T-2 静态／T-3 关系冻结）；隔离集＝静态 {sizevec,nblocks,maxblock,degen}；行为量下游条款（fp/F/par_n/prov/左像/absorb/分裂模式＝词身份下游，不充隔离、共翻只登记）；定义性耦合 {in_jset,path}（归因以类整体）；探针强度层级 ABSORB/ESCAPE-BASIN/POOL-NOVEL/REGISTRY-NOVEL（ABSORB 先判——c\*∉R318）；项级判定（RESTORED 须全候选一致 ≥ESCAPE-BASIN 均匀；部分恢复＝MIXED 登记分裂点）；五出口不设预测；P-1…P-8 钉；零随机通道、零生产。

**先导→v0.2 锚定**：P-1…P-8 8/8 全过。M1：16 项唯一落类 T-0×11／T-1×1（s2_absorbed_restatement）／T-3×4（rf3→operand_identity、cast_F_sets→fp、cast_in_jset→in_jset、fp2_cover→fp），表 digest `7a74a317…`。M2：FU＝895（E5 284／E6 177）；in_jset 76/76/NO-CANDIDATE(c\*)、fp 82/82/NO-CANDIDATE(c\*)、operand_identity 805/805/894；c\* 静态独元类无候选＝§5 预登记定义性事实实测确认。M3：静态定义性三项全成立；{in_jset,path} 定义性耦合成立；jset∩E1SET＝50（＝QU 全集）登记为证据；下游共翻（fp/par_n/prov）登记不触发混杂。M4：2,820 行逐候选左像全枚举（digest `f84e1362…`）；ESCAPE-BASIN 零例＝L_gen=318 真实后承。M5：12 项 NON-REPLACEABLE；**4 项完成合法探针全部 MIXED**——cast_in_jset {6 吸收／56 池新／14 册外}（6＝76 类 R318 吸收者封账计数独立再现）、cast_F_sets＝fp2_cover 同探针 {11／56／15}（82 候选中 12 词保持 in_jset=True）、rf3 {83／592／220}（895 并集）；**无项均匀恢复**；分裂点 ∅；无 CONFOUNDED。M7 出口：**ALL-SINGLE-INEFFECTIVE** ⇒ 不排除差异组合产生作用（委方 §二末行）；组合实验本案不授权、不预答。

**独立异形 Formation 审计 PASS .95**：formation_sound=true、0 阻塞、与先导零分歧；P-1…P-8 独立全量复算；无 RESTORED 独立确认；INJ-A…G 七注射全真扰动且判门敏感（注册表掉包／册外伪候选／无法落类项／结果类篡改⇒DEFECT；反事实均匀恢复⇒出口 2 点火、撤除回 3；构造恒共翻⇒CONFOUNDED、出口 2 不点火；前案六项 digest 零泄漏）。观察闭合：P-1 470 校验自比→审计独立直对 `66566178…` 补齐；锚定散文勘误 6→12（F3 封账 470 表逐词复核）；ABSORB-first 忠实 §7；下游豁免未滥用；sizevec-flip 过滤非任意（不过滤出口不变）；分裂点独立复算 ∅（扩展 9 注册量）。**Formation 通过 ≠ 任何执行授权 ≠ 因果事实**；按链 STOP-G 呈委裁（定状＋组合另裁）。

**委方 10-09 采认封账**：委裁＝**采认 ALL-SINGLE-INEFFECTIVE / CLOSED，不附带后继授权**（与增量案同模式——先封账，组合方向保留为候选问题另案再议）。**阅读边界（封账再述）**：出口＝在本案冻结域、候选源与单项替换探针下无可单独替换之差异项恢复均匀生成——**不排除差异组合产生作用**（委方 §二末行）；不得读作「16 项差异与停止无关」（4 项全 MIXED＝部分恢复普遍存在、单项非单独决定）；不得升级为根本原因／机制／因果事实；方向仅 S2→S1；组合替换／运算符修改／生产实验 NOT AUTHORIZED（另案委裁）；不回写任何已封案。**核心问题保留**（为什么第二次再入停止，而第一次能够产生新结构）——单项必要性路径闭合，组合路径与「吸收判定由结构本身 vs 组合运算及封闭范围共同决定」（委方候选问题示例，未裁）留作后续候选方向。**本案 CLOSED；Execution STOP**。

### S1/S2 全量回退基准与单项回加 Formation · v0.1 ＋ 先导 ＋ v0.2 锚定 ＋ 独立异形 Formation 审计（委方 10-09 授权，顺序反转实验）

| 文件 | sha256 |
|---|---|
| docs/ROLLBACK\_ADDBACK\_S1\_S2\_FORMATION\_v0.1.md | 9c2b8f56d300b63a988f13283f9c58c345d3b4a4855b4f45ccc378d747ac4d84 |
| tmp/brw\_rollback\_addback\_s1\_s2\_pilot.py | 4798da00322f00d85b0be6d96bff9b4763b211b430c30b0da3efc47fff7eae57 |
| tmp/brw\_rollback\_addback\_s1\_s2\_pilot.json | 58d647e9559f2cfbf20c43376df584dd8992933ce9a3c3d3d30200fe3322f4d8 |
| tmp/brw\_rollback\_addback\_s1\_s2\_formation\_audit.py | d78ea8f86a09721fb746886bbe9f37eacb3f5fa0d2ed625a26bdb95f00bdbbf0 |
| tmp/brw\_rollback\_addback\_s1\_s2\_formation\_audit.out | a55d44ab95e719396195f23ed33380c26db55181fd7f4ca2d3bd64472307797b |
| tmp/brw\_rollback\_addback\_s1\_s2\_formation\_audit.out.json | 2fb7f3316501f02e5a5bee5e3ef3e80b422a51dcb866f021e5b51a32a6bc5af1 |

**授权（委方 10-09 要义）**：顺序反转——**先**把 S2 的可替换差异全部回退到 S1 侧得基准对象 S\*，**实际构造并验证** S\*+X→S₃^new（不能直接假设全部替换后必然成功；非词级差异或循环禁替先明确可替换范围）；**再**从已验证基准出发每次只回加一项差异（S_i＝S\*+d_i），观察仍生成／进入吸收（可能单独触发停止、需要复验）／结果混合／对象不合法。S\*+d_i+X ≠ S2−d_i+X（前案不等价）。研究问题：「当生成能力已经恢复时，哪一项差异的重新加入，会让它再次失去生成能力？」**第一步若不成立，后续步骤就不执行**；组合回加、运算符修改和正式生产仍 NOT AUTHORIZED。

**Formation 要义**：回退＝词替换（静态逐等 ∧ in_jset＝False ∧ fp∈S1 谱 {0,12,13,14,18,23}）；基准＝回退类中验证生成子集（左像 ∃ 非池词，behav ≥ POOL-NOVEL）；门控＝cast0/cast1 两操作数基准皆不成立⇒NO-BASELINE、第二步不执行；回加候选源封闭冻结宇宙；隔离＝静态逐等＋非目标可替换量持 S1 侧类级；TMAP 继承封账不重开；prov 回加边界登记未授权；载体回加＝cast 词自身＝B0 重述不充单项触发；五出口不设预测。

**先导→v0.2 锚定**：P-1…P-8 8/8 全过（rows470 按 F3 封账配方独立重算对 `66566178…` 非循环校验）。第一步：cast0/cast1 回退类 **70** 词（digest `ded60150…`）→ 验证生成基准 **64** 词（`d850ad0c…`）、仍吸收 **6** 词（`59f57be8…`，登记子发现：可替换范围内全量回退不普遍恢复生成）；c\* NO-CANDIDATE（静态独元类）；**gate_ok＝True，第二步已执行**。第二步：in_jset 回加 12 词/cast ⇒ **MIXED**（ABSORB 5／REGISTRY-NOVEL 7，委方「作用依赖具体候选或上下文，不能直接判定」，分裂点 ∅）；fp 回加候选 0 ⇒ 两项 **NO-CANDIDATE**（fp＝22 静态匹配词皆在 jset 内）；载体回加 2 词全 ABSORB ⇒ CARRIER-RESTATEMENT；11 项 NOT-INDEPENDENTLY-TESTABLE；无 CONFOUNDED。M4 探针 26 行（digest `090150b4…`）。出口：**NO-SINGLE-TRIGGER（出口 3）**——全部可回加项无一均匀触发停止；按 R-4 不排除组合回加；按 R-7 出口 3 ≠ 差异与停止无关。

**独立异形 Formation 审计 PASS .95**（提交 `0e087650`）：formation_sound=true、0 阻塞、与先导零分歧；P-1…P-8 独立全量复算；64 基准词逐词独立复验仍生成、6 仍吸收词与 12 回加候选词逐词复验全真；INJ-A…G 七注射全真扰动（含 INJ-D1 基准门承重：回退类全吸收反事实⇒NO-BASELINE 点火且第二步不执行、撤除复原；INJ-D2 出口 2 承重：单项均匀 ABSORB 反事实⇒SINGLE-TRIGGER-FOUND 点火、撤除复原；INJ-F 零泄漏五表全等）。非阻塞观察：分裂点 ∅；6 仍吸收词仅登记；出口效力限本案 scope。**Formation 通过 ≠ 任何执行授权**；按链 STOP-G 呈委裁（定状＋后续另裁）。

**委方 10-09 采认封账**：委裁＝**采认 NO-SINGLE-TRIGGER / CLOSED，不附带后继授权**（与增量案、逐项替换案同模式——组合方向保留为候选问题另案再议）。**阅读边界（封账再述）**：出口＝在本案冻结域、候选源与单项回加探针下，基准已恢复生成后无单项差异的重新加入能均匀触发停止——**不排除组合回加产生作用**；不得读作「16 项差异与停止无关」（唯一被探项 MIXED）；候选级结论不升级为根本原因／机制；「6 词全量回退后仍吸收」为登记子发现；组合回加／运算符修改／生产实验 NOT AUTHORIZED（另案委裁）；不回写任何已封案。**核心问题保留**——单项必要性路径（逐项替换案 CLOSED）与单项充分性路径（本案 CLOSED）**双序皆闭**；组合路径留作后续候选方向。**本案 CLOSED；Execution STOP**。

### S1/S2 组合回加 Formation · v0.1 ＋ 先导 ＋ v0.2 锚定 ＋ 独立异形 Formation 审计（委方 10-09 候选 1 授权，身份假设装置内检验）

| 文件 | sha256 |
|---|---|
| docs/COMBINATION\_ADDBACK\_S1\_S2\_FORMATION\_v0.1.md | 89e4bb01dca6552fd07786dc3527ddfdb2eb7948ffca580ca7c3721b35dbe275 |
| tmp/brw\_combination\_addback\_s1\_s2\_pilot.py | e8a3b5d69890bd788cdc20f7f2c7b05b51e92113b5096c0c593d51bfa1aea2ce |
| tmp/brw\_combination\_addback\_s1\_s2\_pilot.json | 77f0341ab55e64af94702f5319bcf19fe213127ebce4cd2ce99d346b3b0dbfab |
| tmp/brw\_combination\_addback\_s1\_s2\_formation\_audit.py | f39df9f3cbaf704955991197c4230e6b3b3baad587c39430c7ea3c341128b1b1 |
| tmp/brw\_combination\_addback\_s1\_s2\_formation\_audit.out | a6579103f6b0251c7f22caa38fba26af1e77a728a0dae68881b4ddecf1341423 |
| tmp/brw\_combination\_addback\_s1\_s2\_formation\_audit.out.json | 0b74c8b8fc4d5688cdf5a7b7563e90834404dc73c1aa782a095a73b1e6e6cb4d |

**授权（委方 10-09 候选 1 要义）**：身份假设（「不是 X 使用了两次，而是第二次使用 X 时接收对象已从 S1 变成具有不同身份的 S2」）经三量可区分性只读核对（输入身份＝封账事实／接收对象身份差异＝16 项 Δ 全枚举／历史通道装置内机械不可识别）后，装置内残余＝注册层组合——**从已验证基准出发回加差异组合，直接检验身份差异的组合效应**。prov/谱系组合（T-0 边界）、新对象、运算符修改、内容考古 NOT AUTHORIZED。

**Formation 要义**：可回加量继承 F9 封账＝{in_jset, fp} ⇒ 组合空间＝恰一个二组合；2×2 侧值网格——(S1,S1)＝F9 回退类 70、(S2,S1)＝F9 in_jset 回加 12、(S1,S2)＝空，三格封账引用集合逐等不重测，**(S2,S2)＝静态∧in_jset∧fp22 本案唯一新探针格**；退化裁决（组合承载者是否恰为 cast 词自身）优先于均匀性裁决；prov 边界登记；五出口不设预测。

**先导→v0.2 锚定**：P-1…P-9 9/9 全过。(S2,S2) 格＝**{cast0, cast1}**（digest `d274d68b46ba…`）——承载全组合之真实词恰为两个 S2 身份词自身，2/2 ABSORB ⇒ **退化裁决成立**。**唯一性事实（注册层登记）**：{静态, in_jset, fp} 联合在 cast 静态类内唯一锁定 cast 词——注册层身份由该三量完全决定；组合效应＝身份恢复重述（B0）。网格吸收分布登记（描述层）：(S1,S1) 6/70 → (S2,S1) 5/12 → (S2,S2) 2/2。出口：**COMBINATION-IDENTITY-RESTATEMENT（出口 2）**——注册层组合空间退化、可检验空间穷尽；R-4：不得读作组合效应不存在（prov/内容层组合未测、另案）。

**独立异形 Formation 审计 PASS .95**（提交 `9a610360`）：formation_sound=true、0 阻塞、与先导零分歧（重放逐字节一致）；P-1…P-9 独立全量复算；(S2,S2) 二词逐词独立复验＋退化裁决独立复验；INJ-A…G 七注射全真扰动（**D1 退化裁决承重**：篡真实词 fp=22 入格⇒退化翻转、出口 4 点火、撤除复原；**D2 出口 3 承重**：注入非 cast ABSORB 候选⇒均匀、出口 3 点火、撤除复原；F 前案六表零泄漏）。**Formation 通过 ≠ 任何执行授权**；按链 STOP-G 呈委裁（定状＋后续另裁）。

**委方 10-09 采认封账**：委裁＝**采认 COMBINATION-IDENTITY-RESTATEMENT / CLOSED，不附带后继授权**（与前三案同模式——prov 组合与内容考古保留为候选问题另案再议）。**阅读边界（封账再述）**：出口＝注册层组合空间退化（组合承载者恰为 S2 身份词自身、组合效应＝身份恢复重述）；**不得读作**组合效应不存在（prov/内容层未测）或身份假设已证/已否；唯一性事实＝注册层结构登记不升级机制；prov 边界未授权；不回写任何已封案。**核心问题保留**——单项必要性、单项充分性、注册层组合**三序皆闭**；剩余候选方向：prov/谱系组合、6 词仍吸收者内容考古、「吸收判定由结构 vs 运算闭包决定」（均未裁）。**本案 CLOSED；Execution STOP**。

### 6 词仍吸收者内容考古 Formation · v0.1 ＋ 先导 ＋ v0.2 锚定 ＋ Errata 1（重路由）＋ 主会话自审（独立性降级）（委方 10-09 候选 1 授权）

| 文件 | sha256 |
|---|---|
| docs/CONTENT\_ARCHAEOLOGY\_STILL\_ABSORB\_6\_FORMATION\_v0.1.md | e14097c7490d88e659a732bee01effb31209d91a0e15816342b9c71a448db030 |
| tmp/brw\_still\_absorb\_6\_content\_archaeology\_pilot.py | 30b9bd29c950b6c9980faa572d79d04c34fa473cdbd91c43992476be37b01cc9 |
| tmp/brw\_still\_absorb\_6\_content\_archaeology\_pilot.json | 837339ccd3da079f21cdd824859473772abba0242a1eb37f67690360a5630cef |
| tmp/brw\_still\_absorb\_6\_content\_archaeology\_audit.py | 5140f13865715a8bd810440a5511b34f5422bc7fe432c4ca6cff96933e5bbf68 |
| tmp/brw\_still\_absorb\_6\_content\_archaeology\_audit.out | e8f507ae8499047b9151c73147ed1a50a75ca8e8e60ce9adfa361745baa04b08 |
| tmp/brw\_still\_absorb\_6\_content\_archaeology\_audit.out.json | f6fc04f766a80346d9c376d032ef71b43316ac885bcf20baf887fba4e32b943b |

**授权（委方 10-09 候选 1 要义）**：注册层身份三序皆闭后收窄——「先查清这 6 个词在现有封账材料里还有什么未被登记的内容差异，能帮助我们判断下一步究竟应继续研究对象，还是转向运算关系」；批准 scope＝集合身份登记（6＝F3 CLS8_4 类）＋注册量判别（预注册清单、不预注册分离值）＋内容层只读分析（F-集构成／右操作数分类／块结构）；零新对象零生产；F3/F4/F9/F10 只引用不重开。prov 组合、「结构 vs 运算闭包」NOT AUTHORIZED。

**Formation 要义**：群组 CLS8_4＝sizevec (1,)×8+(2,)×4；G70＝F9 回退类、G64＝基准、G6＝仍吸收 6 词、G56／G8＝56＋8 分解、B5＝jset CLS8_4 非 cast 吸收者边界组；身份声称 G6＝F3 存储行表 R318∩CLS8_4 吸收者类；C1–C4 预注册盘点＋机械值集不交分离裁决（资格标记 definitional-static／definitional-absorb／one-side-degenerate／content／registry）；五出口。

**先导→v0.2 锚定**：10/10 引脚、身份 4/4 全过（G6 六词＝`01232301456789ab`／`01234567230189ab`／`01234567674589ab`／`0123456789ab2301`／`0123456789ab6745`／`0123456789abab89`＝F3 CLS8_4 R318 吸收者类；B5 五词经 c\* 盆全吸收、fp＝0）。首跑出口 CONTENT-SEPARATOR-REGISTERED（薄：唯一 content 分离子 partition digest 于 G70 单射 70/70）。

**Errata 1（委方 10-09 重路由）**：`c3_partition_digest` content→definitional-static（单射＝身份重述）；`F_digest` one-side-degenerate→definitional-absorb（G70 内 F≠∅ ⟺ ABS-RETAIN，P-7 已钉 fp 集 {12,13,14} vs {0}）——两项并改方达出口 4，逐条登记不静默。**重跑**：10/10 引脚、身份 4/4、content 分离子 ∅、注册分离子 {fp,prov,par_n}；M3/M4/M5 表 digest 与首跑逐等；出口 **REGISTRY-ONLY-SEPARATION（出口 4）**。

**主会话自审（独立性降级）PASS .90**：委方 10-09 授权——异形代理委派两次均账号配额 429（weekly→10-12／monthly→10-09 23:59:59）；独立性来源仅为自封账输入重实现，与先导共享 ⋈/rail/honest 内核（共同假设错误不可排除），置信上限由 .95 下调 .90；先导 JSON 仅作 digest 对照。checks 无失败；7/7 注射真扰动（INJ-A 注册表增伪词⇒rows470 digest 变／INJ-B 篡基词行为⇒G6 重建变且身份翻／INJ-C 伪造 content 分离子⇒出口 3、掩注册分离子⇒出口 5／INJ-D 漏枚举元⇒P-6 假／INJ-E 群组污染⇒G6/G64 digest 变／INJ-F 零泄漏／INJ-G 结果类篡改侦测）。**Formation 通过 ≠ 任何执行授权**。

**委方 10-09 采认封账**：委裁＝**采认 CLOSED，不附带后继授权**（先裁「重路由」后**采认 Errata 后版本**）。**出口登记**：REGISTRY-ONLY-SEPARATION（出口 4）。**终读**：预注册内容盘点清单内，6 词与其 56 同静态类生成同伴之间**无任何内容分离子**（含 definitional 判定后）；可机械分离者仅下游注册量 `fp`／`prov`／`par_n`（归因禁令 R-3）；出口 4 ≠ 内容无差异（清单外未测）。注册子事实：G6＝F3 CLS8_4 R318 吸收者类（双向逐等）；B5 五词 c\* 盆全吸收（登记「fp>0 非吸收之普遍必要」）；C3 对块标签母题 {0123,4567,89ab} 与部分 56 同伴共享（未分离）。**审计等级如实登记**：主会话自审（独立性降级）置信 .90；异形独立审计未执行（配额不可得）。**不附带后继授权**：prov-谱系组合／「吸收由对象自身结构 vs 当前运算闭包决定」两方向仍 OPEN，须另案 STOP-G。**本案 CLOSED；Execution STOP**。

### 生成—吸收分界可识别性 · 只读 Formation 前置审查 v0.1（委方 10-09 STOP-G 授权，只读，非生产）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_DISTINGUISHABILITY\_PRE\_REVIEW\_v0.1.md | a79485f3273341f5eb12b25db5f299c10423ae21d2f079e21de1f29da0ae583d |
| tmp/brw\_gen\_absorption\_distinguishability\_pre\_review\_crosscheck.py | fa74c8fa02cc9efead488e345fa627e85871b159bb77aa0b01c6cc88300c05a4 |
| tmp/brw\_gen\_absorption\_distinguishability\_pre\_review\_crosscheck.out.json | 393c9f247cbe90cd6609bf5202f544f628ec7c72f872427b66cd45ae4974a510 |
| docs/GEN\_ABSORPTION\_DISTINGUISHABILITY\_PRE\_REVIEW\_ACCEPTANCE\_v0.1.md | 52d4900121e15b41ec3ed724a61901c749222bcadc9b3c8e297b4ac8305971e2 |

**授权（委方 10-09 要义）**：只读 Formation 前置审查——现有封账材料能否区分 A（对象内在结构）／B（当前运算闭包）／C（生成谱系）；分别分析不预合并；五项强制内容（①已区分什么②仅相关不可升级为因果③CLOSED 路径不得重开④证据缺口⑤冻结装置内是否存在尚未使用且能实际区分 A/B/C 的观测量或比较条件）；四出口（可识别／部分可识别／当前冻结域内不可识别／材料不足）。**明确禁止**：创建新对象、运行探针、生产、改算子/池/宇宙/粒度/判据、重开 CLOSED、把 fp/prov/par_n 分离读作因果、把装置内不可识别升级为宇宙范围、预设必须选某方向。**报告完成即停止**，不自动建后继案、不构成后继预授权。

**执行**：仅建只读交叉核对件（抽取已封账值、不产新量），全部数值自 JSON 原始件抽取（不采散文），与各案出口逐条对齐。

**主出口**：**当前冻结域内不可识别**（针对 A/B/C 机制性区分）；复合子结论三项「部分可识别」（A 内容清单含有界负 `content_separators=[]`；B 关系侧承担性——B5 纯 c\*-basin 吸收 fp=0；C 谱系信号存在但 `C-SIGNAL-WITHOUT-ABSORPTION-LINK`）。**排除「材料不足」**。**不外推**为宇宙范围。

**结构论证（§7）**：α：算子 ⋈ 与池 R318 固定 ⇒ 拆 A/B 的唯一比较条件（固定 w、改 ⋈/改池）越权 ⇒ A/B 装置内观测纠缠；β：`canon` 为纯内容函数且宇宙内无同内容不同历史对 ⇒ C 与 A 装置内不可分离；γ：上述**仅限装置内**，不外推。候选未用观测量 u1（`F_digest`，偏 B）／u2（更细内容不变量，偏 A）／u3（非 cast 多步闭包谱，偏 B）均**待验须另案**；u4（池跨层比较）非对照；u5（关系侧扰动）越权；u6（同内容异历史对）不存在。

**治理性质**：报告即止；不改变封账状态；**不构成**后继研究预授权；独立复核需求 R1–R5 已列（**不在本授权内执行**，执行须另案）。

**验收（委方 10-09 指令「报告可进入验收；后继研究暂不授权」）**：验收＝只确认**完整性／证据可追溯／边界守住**，**不**把「当前冻结域内不可识别」升级为普遍定律。结果 **acceptance=PASS**——完整性 PASS（①-⑤ 五节＋四出口齐、每结论四栏齐）／可追溯 PASS（3 件 sha256 逐字一致；19 项出口与数值＋`D_REG S1 exact` 全部对齐源件；B5 逐词 `n_fix=0,n_tocstar=318` 行级核对）／边界 PASS（交叉核对件仅写自身 `.out.json`、无 `behav/prof/joint` 调用；未建新对象/未跑探针/未重开 CLOSED/未升级因果或宇宙范围/未预设方向/未写成预授权）。**独立性降级登记**——独立验证代理委派 429（月度配额 2026-10-09 23:59:59 重置），§7 α/β/γ 结构论证**未获独立复核**，置信 .90；R1–R5 未执行（须另案）。**后继暂不授权**：是否设计专门解决可识别性缺口的 Formation 案须**另行单独 STOP-G**，新案先写清 要区分什么／何量须固定／何量须独立变化／何结果推翻预期。

### 生成—吸收分界可识别性 · Breakthrough-Design Formation v0.1（委方 10-09 STOP-G 授权，**仅研究设计**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_IDENTIFIABILITY\_FORMATION\_v0.1.md | 58c6eb4557f47039444ba8d7424779894c84fd096ddb809cb0b995d7423fd7da |
| tmp/brw\_gen\_absorption\_identifiability\_pool\_overlap\_probe.py | 42de11fa0d7bad21414b900570131f255e6a28bf261c0b040581018a935bf43d |
| tmp/brw\_gen\_absorption\_identifiability\_pool\_overlap\_probe.out.json | 52587a54945f535c749c05c4f14b6b45777fe8402e9cf1d237aee2e24f05c09a |

**授权（委方 10-09 要义）**：授权设计一个专门解决生成—吸收分界**可识别性缺口**的 Formation 案；**仅研究设计**——不授权新对象物化、探针运行、生产执行、算子修改。核心问题不变（为何 S1⋆X 生 S2、S2⋆X 不生新 S3；什么条件决定结构能继续生成结构）。强制要求：操作性命题（非循环）、独立对照、审查现有证据（禁重复 CLOSED）、评估 u1–u3/GAP-1..4、反证条件、设计与执行分离、保留阴性出口。禁止：建对象/跑探针/生产/改算子·池·宇宙·粒度·判据/重开 CLOSED/把 `fp·prov·par_n` 升级因果/把装置内不可识别外推普遍/预设 A/B/C 为正解/**因设计提出实验而自获执行权**。**设计文书完成即停止**，待委方审阅。

**执行（只读取证，非探针）**：建只读**池重叠件**——对已封账池定义做集合运算（大小/交/包含/含 `c*`），不运行 behav/prof、不产新对象。**关键结构事实**：`R318` 与其余全部池（R184/jset/QU/N24/E5/E6）**互不相交**（overlap≡0）；`c* ∈ jset,CAST`、`c*∉R318 及其他`。⇒「当前池 P」在装置内是**有 ≥6 个既定取值、彼此非嵌套**的变量。

**设计要义**：
- **因子分解**：O 对象内容／M 算子（唯 ⋈，纯内容函数）／P 运算池／H 谱系；吸收只可能依赖此四因子。
- **操作性命题**（非循环）：H_A 内容归约（∃仅含内容分类器拟合 `ABS_{R318}`）／H_B 关系不可归约（¬H_A）／H_C 谱系附加（去混淆下 H 有增量预测力）；由**同一观察**（内容分类器能否拟合）两分。
- **独立对照表**：C-O 类内配对（**已 CLOSED=6 词考古，禁重开**）／**C-P 池反事实**（固定 w、⋈、H，变 P∈{R318,R184,…}；w 与池互不交；**可用既有物**）／C-M 算子反事实（须新算子=装置变更）／C-H 历史反事实（须同内容异历史对=装置变更）。
- **细化前置审查 α**：前置审查把「拆 A/B 须改算子·池」并提；本案**细化**——**池侧 C-P 可能无须改任何池定义、仅换既有非嵌套池**（降低装置门槛）；**算子侧 C-M 确须装置变更**。
- **§6 反证条件**：H_A 支持/推翻、H_B 支持/推翻、H_C 支持/推翻、C-P 判别力退化分支，逐条列。
- **§7 装置变更与授权边界**（标记不实施）：C-P＝**唯一不可约治理叉**（换用非 R318 池作操作数集**是否落禁止项「不修改…池」范围**——不可由既有规则确定，须委裁）；C-M/C-H＝明确装置变更（禁）。
- **§8 出口**：①可识别（A/B 决定性）②部分可识别 ③**当前设计条件下不可识别**（C-P 若被裁为改池且 C-M/C-H 未授权）④材料不足（**不触发**）。出口 ③ 仅限当前条件不外推。
- **§11 后继授权清单**：治理裁决(C-P 是否改池)→探针(C-P/u2/u3)→装置变更(C-M/C-H)→审计；**均为待授权项，本案未执行任何一项**。

**性质**：设计文书即止，待委方审阅；**不改变**封账结论；**不构成**实验预授权；**不预设** A/B/C 为正解；因设计提出可执行实验**不自动获得执行权**。**本案无 Execute；后继实施须另行单独 STOP-G。**

### C-P 池反事实对照 · 探针方案与执行准备 v0.1（委方 10-09 STOP-G 裁决：C-P 不属改池；**授权方案+执行准备，不授权运行**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_CP\_POOL\_COUNTERFACTUAL\_PROBE\_PLAN\_v0.1.md（**＋§11 F-1/F-2/F-3 修正**；原 `e006f4c9…`） | 7058657950ffe472d8a380e4a063c3a5391a6ef5158cd65659bac7b31eecaa80 |
| tmp/brw\_gen\_absorption\_cp\_pool\_counterfactual\_probe.py（**v0.2** F-1/F-2/F-3；未运行） | b2b59d9c2e144d3b9aaf416812464a1c724fdc447d0cd458d6a353b7bb0bbde3 |
| tmp/brw\_gen\_absorption\_cp\_pool\_counterfactual\_probe\_v0.1\_orig.py（原 v0.1 归档，逐字节一致） | 2dd84f41a46324f01c10d33bc6bc15268acbb0c6f34693192e71b264e525c61e |

**授权（委方 10-09 裁决要义）**：**C-P 不属改池** → 授权「使用既有非 R318 池，设计 C-P 池反事实对照，并完成探针方案与执行准备」。**不在授权内**：实际运行探针、创建新对象、修改池定义、修改算子、启动生产执行。**方案完成 ≠ 探针执行许可**；后继须另行 STOP-G。

**科学目标**：固定对象 `w` 与算子 `⋈`，**仅改变吸收判据使用的既有池 `R′`**，观察 `ABS_{R′}(w) ⟺ {w⋈y:y∈R′}⊆{w,c*}` 是否随 `R′` 变化。委方解释边界：变化⇒**池依赖直接证据**；不变化⇒仅「所检验池与对象范围内未观察到变化」，**不得**证明池无关。

**方案要义（判据先行）**：
- **对照**：O=w 固定、M=⋈ 固定、H 固定，**P=R′ 独立变化**（`R′∈{R318,R184,jset,N24,E5,E6}`）；域 `DOMAIN=FU`（895 既有对象，零新对象）；R′ 互不交且与 R318 不交 ⇒ 不污染他因子。
- **引脚 P-1..P-6**（期望值已列，附只读取证核验）：池大小/摘要（R318 `905b2bc2…4a178d1` 与封账逐字一致）/池不交/c\* 归属（`c*∈jset,CAST`、`c*∉R318` 其余）/域 895/规则 36。
- **测量 M1..M6**：M2 每池吸收者计数；**M3 翻转集 `Δ(R′)={w: ABS_{R318}(w)≠ABS_{R′}(w)}`**（核心）；M4 退化判定（`n_abs(R′)=0` 不得记作「不变」）；M5 R318 吸收者在各池的分布；M6 出口。
- **判据**：阳性＝∃非退化 R′ `Δ(R′)≠∅`（池依赖直接证据，反 H_A）；退化＝全备选池 `n_abs=0`；阴性＝全非退化 R′ `Δ=∅`（**仅限所测池族与域，不外推**）。**反循环声明**：`ABS_{R′}` 引用 R′，「池依赖」有定义成分，非平凡处＝「**是否存在对池盲目的内容分类器**同时拟合多池」；`Δ≠∅` 即证不存在此分类器 ⇒ 阳性非循环。
- **出口树**（首命中）：1 ABORT-PIN／2 DEGENERATE-ALL-ALT／3 POOL-DEPENDENCE-OBSERVED-PRIMARY（R184）／4 …-SECONDARY／5 NO-POOL-DEPENDENCE-OBSERVED。
- **§6 反证与边界**：H_A 被出 3/4 推翻；阴性不是「池无关」证明；阳性≠唯一机制（禁升级因果）；结论仅限当前装置。
- **执行准备**：脚本已备**未运行**（仅 `py_compile` 语法自检）；运行命令/输出/确定性（无随机、逐位可复现）/预算/零新对象零装置改动 已列。
- **§10 提交 STOP-G**：是否执行＝下一最小裁决面（授权执行／暂不执行／调整后执行）。

**治理性质**：方案与执行准备即止，**提交证据与判据**等待委方**另行 STOP-G**；脚本**已备未运行**；不改变封账结论；**不构成**执行预授权；不预设 H_A/H_B 为正解；出口均**不外推**普遍机制。

### C-P 池反事实探针 · 执行前核对 v0.1（委方 10-09 选 ③「调整后执行」之前置；**只读核对，不运行、不修正**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_CP\_POOL\_COUNTERFACTUAL\_PROBE\_PREEXEC\_VERIFICATION\_v0.1.md | 4d75385a22d066a5da54e9174b20f069e92bbec2309a7e4cefd0e58fd624f050 |

**核对四类（委方要义）**：①吸收判据适用性 → **PASS**（`ABS_{R′}` 是冻结 `ABSORB ⟺ img⊆{w,c*}`（`brw_combination_addback_s1_s2_pilot.py` L253/L271）的**池参数化**，Rset=R318 逐字一致 ⇒ 适用于全部候选池、非只对 R318 语境）；②池成员资格 → **PASS**（重建与封账同式、DOMAIN=FU、只读旁证件 `52587a54…` 实测一致）；③翻转判据 → **PASS**（`Δ(R′)={w:ABS_R318≠ABS_R′}` 逐点、域/基准明确）；④出口优先级 → **FAIL**。

**两处缺陷**：
- **V-1（出口路由假象，实质）**：§4 判据「阳性」与 §6 反证表**要求 R184 非退化**，但 §5 出口线 3 与脚本 L207（`|Δ(R184)|>0 → PRIMARY`）**未要求**；若 R184 退化而其他池非退化 ⇒ 线 3 命中误报 PRIMARY（§4/§6 前置全不成立）。**方案 §4 与 §5 自相矛盾，脚本照 §5 实现**。R184 是否退化须运行方知 ⇒ **运行前无法排除，须先修路由**。
- **V-2（引脚未强制）**：方案 §2 声明 P-5(`|DOMAIN|=895`) 为引脚、「任一失败⇒ABORT-PIN」，脚本 `pin_ok`（L179-182）**缺 P-5**。

**最小修正建议（F-1/F-2/F-3，列出未实施）**：F-1 出口线 3 增 `n_abs(R184)>0` 前置（对齐 §4/§6）；F-2 `pin_ok` 增 `P-5==895`；F-3 可选标注 `main_pool_degenerate`。修正将改脚本 sha 与方案定状，**须委方裁**；修正后**须重核**再申请运行。

**仪器有效性裁定**：判据定义侧/成员侧/翻转侧**干净**；**出口路由侧存在 V-1 假象路径**——须修正后方可运行。委方要义「测到的须是池变化效应而非判据定义或出口路由假象」：判据侧无假象、路由侧有假象。

**治理性质**：只读核对；**核对完成 ≠ 探针执行许可**；**不自行修正/不运行**；出口与边界仅限当前装置、不外推。

### C-P 探针 · F-1/F-2/F-3 修正与重核 v0.1（委方 10-09 STOP-G：**仅授权修正＋重核，不授权运行**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_CP\_POOL\_COUNTERFACTUAL\_PROBE\_F123\_RECHECK\_v0.1.md | ae5db0675ccde353bd0db954b3c9c397830ed14dd293b5bb2ce24d05a91ea6cb |
| tmp/brw\_gen\_absorption\_cp\_pool\_counterfactual\_probe_preexec\_recheck.py（只读重核件） | 9e651a81aac4a068f33d9d16df85b26b52eed8a0037cfd44d2197fbaf53b4848 |
| tmp/brw\_gen\_absorption\_cp\_pool\_counterfactual\_probe_preexec\_recheck.out.json | 46d42f7f151b74d72c85dbd6ba3be7864e2c8f13cbd205ce6d60414311e40d52 |

**授权**：委方 10-09 裁决——**采纳 F-1/F-2/F-3，仅授权修正与重核，不授权运行探针**。**不在授权内**：运行探针／生成探针 `.out.json`／建新对象／改池定义/算子/研究域/吸收判据定义／借修正扩展范围。**修正通过 ≠ 执行许可**。

**修正落地**：F-1 出口线 3 增 `n_abs(R184)>0` 前置（主池退化不得报池依赖阳性，对齐 §4/§6）；F-2 `pin_ok` 增 `P-5==895`；F-3 输出 `main_pool_degenerate`。脚本升 **v0.2**（`b2b59d9c…`，`py_compile` 通过，**未运行**）；原 v0.1（`2dd84f41…`）归档 `tmp/…_v0.1_orig.py`（逐字节一致）；方案增 §11 修正记录。**未改**吸收判据/池/算子/域/M3 口径/出口词汇。

**重核结果（只读；exact parity——提取脚本源码的 `pin_ok` 与 M6 出口块以合成输入 `exec`；`all_pass=True`）**：
- **A（F-2）PASS**：`P-5=895⇒pin_ok True`、`P-5=894⇒pin_ok False`；含 `ABORT-PIN` 分支 ⇒ **P-5 不匹配必 ABORT**。
- **B（F-1）PASS**：真值表六行全对；**R184 退化永不入 PRIMARY**（退化主池 ⇒ 落 `NO-POOL-DEPENDENCE`；非退化次池翻转 ⇒ 落 SECONDARY）；各出口与 §5 首命中序一致。
- **C PASS**：`joint`/`abs_and_profile`（吸收判据）/`POOLS`·`DOMAIN`/M3 翻转集 四区代码 v0.1↔v0.2 **逐字节相同** ⇒ 委方强制项①（判据适用）②（池成员）③（翻转集合）修正后仍成立。

**治理性质**：修正与重核即止；脚本**未运行**、无探针 `.out.json`；不改变封账结论；**不构成**执行预授权；**修正通过 ≠ 执行许可**；后继须委方**另行执行 STOP-G**。

### C-P 池反事实探针 · 执行结果 v0.1（委方 10-09 STOP-G：**授权执行 v0.2**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_CP\_POOL\_COUNTERFACTUAL\_PROBE\_RESULT\_v0.1.md | e957e526d1f98c7fcfa765f99092a4c88582348f933bc0b0bbcc7c84c61884f5 |
| tmp/brw\_gen\_absorption\_cp\_pool\_counterfactual\_probe.out.json（原始输出） | 2e4f6be150e9e92085a7cb86fde2661f3397b43fba5a058bacbcf2749b6cd43f |

**执行**：脚本 v0.2 `b2b59d9c…`（运行前 sha 与登记一致）；命令 `.venv/bin/python …probe.py`；**EXIT=0**，wall ≈ 11.9 s，无随机通道（逐位可复现）。严格沿用 FU 895 域、既有池、冻结 ⋈/判据；未改池、未建新对象。

**引脚 P-1..P-6 全 PASS ⇒ `pin_ok=True`**（未 ABORT-PIN）。

**M2 吸收者计数**：R318 **83**、R184 **83**、jset 52、N24 78、E5 78、E6 82。**M3 翻转 `|Δ|`**：**R184 0**、jset 35、N24 5、E5 5、E6 53。**M4 退化**：`[]`（全非退化）。**M5**：R318 吸收者 83；仍吸收 per_pool＝R184 83／jset 50／N24 78／E5 78／E6 56。**F-3 `main_pool_degenerate=False`**。

**出口＝`POOL-DEPENDENCE-OBSERVED-SECONDARY`**（线 3 不成立 Δ(R184)=0 → 线 4 成立：非退化次池 jset/N24/E5/E6 翻转）⇒ **阳性·池依赖直接证据（次池）**，**H_A（对池盲目的内容分类器）被反驳**。**分池登记（§4「部分」不合并）**：主池 R184 无翻转（与 R318 本域内不可区分），信号集中次池 ⇒ 出口为 SECONDARY、**不得**读作主池亦依赖。

**边界（§6）**：阳性≠唯一机制、`Δ`≠因果机制；**结论仅限本装置**（⋈、池族、FU 895），**不外推**；R184 no-flip **不证明** R184 与 R318 池无关。

**治理性质**：**本次执行即止**——不追加探针／新分析案／生产；不改变封账结论；不构成任何后继授权；独立审计（方案 §8 R1–R4）与后继须委方**另行 STOP-G**。

### C-P 池反事实探针 · R1–R4 审计 v0.1（委方 10-09 STOP-G：**授权独立审计**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_CP\_POOL\_COUNTERFACTUAL\_PROBE\_AUDIT\_v0.1.md | 050a848fcbf17d6b0adff838b85c463c640e1464ff259a096061a6a7cd3ee0fb |
| tmp/brw\_gen\_absorption\_cp\_pool\_counterfactual\_probe\_selfaudit.py（自有码复算/注射） | d216535eac6ed98c64a8e23edc6a5a6b76291166ad865a8cb1603a31236c8886 |
| tmp/brw\_gen\_absorption\_cp\_pool\_counterfactual\_probe\_selfaudit.out.json（审计输出） | 6d4381bec452357364b526662a96edcdc5db9930a2b9e10a81dac40ddd82c61b |

**审计层级**：**主会话自审（独立性降级 .90）**——授权要求独立审计，**Verification 独立审计代理 429 `AccountQuotaExceeded`**（月配额账户级、与模型无关）；上报缺口后委方明示授权自审。自审与被审**共享冻结内核配方** ⇒ 共同假设错误不可排除，**置信上限 .90**。

**R1 完整性 PASS**：脚本 `b2b59d9c…`／输出 `2e4f6be1…`／报告 `e957e526…`／方案 `70586579…`／冻结输入 ×5 全部 sha 一致；提交 `50d7c360` 含工件；EXIT=0、逐位可复现。

**R2 独立复算 PASS**：自有码（零 brw import、不 import 探针）重建域/池/算子/判据，引脚与 M2–M5 **逐项复现一致**（M2 83/83/52/78/78/82；M3 0/35/5/5/53；M5 83→83/50/78/78/56）。

**R3 判据/路由 PASS**：判据同式；出口树**独立重推**＝SECONDARY（与输出一致）；主池 Δ=0、非退化正确；**5 对抗注射全真扰动 5/5 命中**（含 I2「R184 退化永不 PRIMARY」、I4「pin 失败⇒ABORT」）；判据灵敏度在真实数据确认真变（c* 换→n_abs 83→1；增操作数→83→78）；单元素移除对照为恒等扰动已留痕弃用。

**R4 边界 PASS**：仅次池、主池不升级、不外推、Δ 非因果、域限 FU 895——报告措辞全部成立。

**裁定 `PASS`（.90）**。**口径留痕**：授权书 R1–R4 名目与方案 §8 措辞不同，两套皆覆盖。**不采认出口**——审计结束即止，采认与任何后继须委方**另行 STOP-G**。

### C-P 池反事实探针 · 出口采认封账 v0.1（委方 10-09 STOP-G：**采认次池依赖出口为封账观测事实**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_CP\_POOL\_COUNTERFACTUAL\_PROBE\_CLOSURE\_v0.1.md | 1233226ccb5e7b5dbaa58ba4c0b91a3fe22b0c72b4f34892b75942d62ddf8704 |

**委方裁决**：采认出口 **`POOL-DEPENDENCE-OBSERVED-SECONDARY`** 为**本装置范围内封账观测事实（封账观测层）**——冻结算子、固定对象、**FU 895** 域及本次既有候选池内，换池使部分对象吸收判定翻转，信号在**次池**，主池 R184 相对 R318 翻转数＝0。

**审计等级**：**主会话自审 PASS，置信上限 .90**（独立审计代理 429 不可得，独立性降级；报告 `…AUDIT_v0.1.md` `050a848f…`）。

**采认边界（5 条，明定不越）**：①不将主池判定升级为池依赖证据；②不将相关性解释为已识别因果机制；③不扩大 H_A 反驳、不排除所有内容结构模型；④不外推至未测池/对象/算子/域；⑤不视为结构连续生成能力之证明。

**治理性质**：本次**仅**出口采认＋文档/索引/状态登记——不运行新探针、不扩对象、不改算子、不机制分析；**仅限本装置**、**不外推**；**任何后继**（含机制追问、域/池/算子扩展）须委方**另行 STOP-G**。封账件 `…CLOSURE_v0.1.md`；依托 sha 见该件 §3（探针 `b2b59d9c…`／输出 `2e4f6be1…`／报告 `e957e526…`／审计 `050a848f…`；提交 `50d7c360`＋`6800ad94`）。

### C-P 后继研究 · 池依赖—生成能力可识别性 · 只读设计审查 v0.1（委方 10-09 STOP-G：**授权只读设计与可识别性审查**）

| 文件 | sha256 |
|---|---|
| docs/GEN\_ABSORPTION\_POOL\_GENERATION\_IDENTIFIABILITY\_DESIGN\_REVIEW\_v0.1.md | 730597c61a8b01a85f7361d4f3c247f56db79425438e22d808505924324ee5b1 |

**授权**：委方 10-09 STOP-G——只读设计与可识别性审查，明确「能否区分 H1（换池只改变吸收判定）与 H2（换池还改变结构进入下一轮并生成新结构的能力）」。明禁：运行探针/生产/新建对象/改算子·池定义·吸收判据·域/重开已封账禁开方向/把「尚不可识别」改写为「机制不存在」/把设计当授权。

**H1/H2 判定标准（§1）**：变池使 ABS 翻转而生成结果不变 ⇒ H1；某池使生成结果改变（尤其 `novel 0→>0`）⇒ H2；二者共变 ⇒ 与 H2 一致但**不构成机制**；无池改变生成结果 ⇒ 测试池族内不支持 H2。**不预设 H1/H2 成立。**

**核心发现（§2，INFERRED）**：**无一封账案在同一条件下共测「吸收判定」与「生成结果」**——变池材料（C-P）只有吸收判定；生成材料（连续生成/因果再入）只有固定池 R318。**缺最小可观测量＝「池 P × 多轮再入生成结果」联合测量**；亦无一案给出「某池使 S2→S3 停止消失（novel>0）」。**逻辑缺口具体化**：C-P 的「变池→吸收翻转」与既有「固定池→生成停止」各自成立、从未相连。

**结果变量警示（§4.0）**：差异案 F-C 的 **89/152 jset 生产词**被 `R-9` **明确注销**（非新结构）⇒ `novel` 计数对**预注册操作数域/参照宇宙**敏感，仅凭 `novel>0` **不足以**操作化「真新 S3」；须 pre-data 补定「因果输入」判据或将主张收窄。

**设计候选（§4，仅设计不执行）**：D1 最小＝固定 cast（S2）、变池 P∈6 池、逐池测 `ABS_P(cast_k)`＋再入产物 novel；D2 扩至 S1=R318/40 吸收词；D3 两因子（较重，或须新独立 Formation）。

**出口（组合态，§7）**：`UNIDENTIFIABLE-WITHIN-FROZEN-SCOPE`（就既有证据，H1/H2 不可分）＋ `DESIGNABLE-WITHIN-FROZEN-SCOPE`（设计可构造于冻结约束内；池替换经 C-P 裁定为「非改池」）＋ `REQUIRES-NEW-AUTHORITY`（执行须新授权）。**不得以设计可行性代替科学结论。**

**证据等级**：本报告＝**INFERRED（设计级）**，非 FACT、非科学结论。**逻辑缺口保留**：吸收判定随池改变（FACT）**仍不**等于生成能力随池改变（未证）。

**治理性质**：报告即止——不运行探针、不建对象、不改装置；**不改变**既有封账；**不构成**后继授权。**任何后继执行（D1–D3 及治理论断）须委方另行 STOP-G。**

### Errata 2026-10-23 · cell.py 字节替代 ＋ channel.py / test_channel.py 基线登记（委方 10-23 授权）

**事由**：「strong」一词两义修复（委方 10-23 授权，commit `4a423e20`）。修复前 cell.py 的 `strong()` 定义为 R(k≤2) 谓词（长度≤2 复合全单射），channel.py 的 `_STRONG` 却由 `permutations()×permutations()` 构造并自称 strong rules——同包同名两个定义，仅靠外延巧合相等（36 规则；`verify_counts()["strong_iff_both_permutations"]` 即穷举证明）。修复内容：公共词表 `strong()`／`strong_rules()`／`rule()`／`NRULES`／record 键 `"strong"` 全部不动；`_STRONG`→`_PERM_PAIRS`；两侧 docstring 互锚等价证明；tests/test_channel.py 新增第 0 节定义层对拍（封表集合==`cell.strong` 外延·封表顺序==permutations×permutations），此后该等价由测试机械重验，不再靠巧合。

**行为零变更证据**：五测试套全过；`scripts/brw_verify.py` 输出逐项不变（729 规则·强 36／弱 252／非强 216·strong iff both perms True·子群阶分布 {1:1, 2:9, 3:8, 6:18}）。

**字节替代（追加不改写——上方 v1.0 表旧行原样保留，记录 2026-10-05 封账时点字节）**：

| 文件 | 旧 sha256（封存，见 v1.0 表） | 新 sha256（当前生效） |
|---|---|---|
| brw/cell.py | e1426ca0…5c41ddb11bdf | 7ac3115c3781f313e83528b935d045df5bd45ad845a578bc3a6f50267efab003 |

**基线登记（channel 此前未封基线，本次起入总账）**：

| 文件 | sha256 |
|---|---|
| brw/channel.py | 4321b91aa0167740db2cfdaa6ab290595520f27d6d1fa2f94387591674ab43e6 |
| tests/test_channel.py | adf7a7a8553e0a9ebccb4c0a73d41dfaa1d159c2eed4be060992b2252755d07e |

**历史 pin 不动**：`tmp/brw_minimal_realization_postmortem.json` 含 cell.py／channel.py 两旧 sha，系封账时点的历史记录，不随本 errata 修改；当前生效字节以本节为准。

### Errata 2026-10-23（二）· manifest_check 工具自身与设计件入总账（委方 10-23「授权总推荐」）

**事由**：B 工作台冷启动件 manifest_check v0.1（设计 `docs/MANIFEST_CHECK_FORMATION_v0.1.md`，commit `a488d7e9`）交付时按名自除名（守卫未封账的过渡态，反哺候选 C-1）。本节闭合 C-1：工具自除名逻辑已删（宇宙 17→18 件），两件入总账。闭合顺序实证：去自除名后工具正确自报 DRIFT（17/18·exit 1）→ 入总账后 18/18 REGISTERED——门在自指情形下有效性获活体验证。

| 文件 | sha256 |
|---|---|
| scripts/manifest_check.py | 62bac3d8aabe220fa75a640b462f77109dac0445190582f65c465c9a51fc45d8 |
| docs/MANIFEST_CHECK_FORMATION_v0.1.md | f6e7859c919ec41b1a39eef1dd5797d0e7d68fdded83fb0ab5c510f14da05614 |

**反哺余账登记（不入本节）**：C-2（docs 宇宙扩展）＋C-3（L1 membership 盲区修盲）合并为 v0.2 设计案（账本驱动反向对拍＋现行生效判定＋登记格式机读化），Formation 级另案；hook 化／阻断化另裁。

### Errata 2026-10-23（三）· manifest_check v0.2 物化入总账（委方 10-23 授权实现）

**事由**：v0.2 按 `docs/MANIFEST_CHECK_V02_FORMATION_v0.1.md` 物化（commit `19a972b8`）——账本驱动宇宙＋现行生效判定（末次登记＝生效·回滚报 STALE，L1 修盲）＋表格变体机读（路径注记剥离／内容 sha 只报不败）＋散文遗留过渡解析。验证：`tests/test_manifest_check.py` 28/28；沙盒四基线全中（真账本回滚 cell.py 至 `e1426ca0` 判 STALE——v0.1 判 PASS 的同一案例，L1 裁决性闭合）；真仓自指 DRIFT（C-1 式活体验证）。本节登记新工具字节与测试件；v0.1 工具字节 `62bac3d8` 转入历史。

**字节替代（追加不改写——errata（二）行原样保留）**：

| 文件 | 旧 sha256（封存） | 新 sha256（当前生效） |
|---|---|---|
| scripts/manifest_check.py | 62bac3d8…a51fc45d8 | 768290568d5398d6ae637cb3401f7bf17d66a237b5705b90f4cc8edf54871161 |

**基线登记**：

| 文件 | sha256 |
|---|---|
| tests/test_manifest_check.py | e5b40bdb24ccc16d0f7732270e3b08f3b667587659d7886dd502afbd2c36ef59 |

**首跑候选登记（只登记不修复，处置另裁）**：v0.2 首跑浮出 2 件真漂移——`docs/REPLACEMENT_S1_S2_ITEMWISE_FORMATION_v0.1.md`（现行 `56116fee` vs 登记 `5e400e4e`）与 `tmp/brw_replacement_s1_s2_itemwise_pilot.json`（现行 `82ed1082` vs 登记 `fd6ec46d`），疑 v0.2 锚定＋散文勘误后漏 errata；另浮出解析候选 11 条（2 件残缺 hex 登记／4 件内容 sha／1 件注记格／4 行歧义散文），作补充映射 errata 原料，另裁。

### Errata 2026-10-23（四）· 首跑 2 件漂移处置（委方授权）

**事由**：v0.2 首跑 2 件（errata（三）登记候选）查证结论——均非越权。案1＝合法修订漏 errata：委方 10-09 采认封账提交（9b00636f）改文档未同步表格，现行字节＝授权链内最终封账态。案2＝登记形式错：fd6ec46d 系该 JSON 自报 payload sha（审计 P-8 对 SEAL 复算至今成立），误入字节 sha 列。处置判例（DRIFT 三分）：(a) 合法修订漏 errata→补替代；(b) 登记形式错→形式勘误；(c) 真越权→恢复＋升级；本案 (a)(b) 各一。

**案1 字节替代**：

| 文件 | 旧 sha256（封存） | 新 sha256（当前生效） |
|---|---|---|
| docs/REPLACEMENT_S1_S2_ITEMWISE_FORMATION_v0.1.md | 5e400e4e…afd2f5b6c9 | 56116feecfc7f85651be68323e14e29f16bfdf70c1226e6473a85a073738ed39 |

**案2 形式勘误（字节 sha 补登记生效；payload sha 转内容语义注记）**：

| 文件 | 旧 sha256（封存） | 新 sha256（当前生效） |
|---|---|---|
| tmp/brw_replacement_s1_s2_itemwise_pilot.json | fd6ec46d…abfd29c67（内容语义：JSON 自报 payload sha，审计 P-8 复算成立） | 82ed1082b03d6ebd649cf50063684a196415bc625496b09d4263984091c5329f |

### Errata 2026-10-23（五）· 补充映射——遗留形态转化＋散文登记面关闭（委方 10-23「授权下一步」）

**事由**：按 v0.2 设计 §2.3，一次性补充映射 errata——13 条解析候选逐类裁定转化、line 422 散文替代登记转表格、散文登记面按账本规则永久关闭。原行一律不改写（追加纪律），故工具候选清单仍显示原 13 条＝残留固有成本，语义已由本节全部裁定关闭。

**散文硬化条款（账本规则，即时生效）**：自本 errata 起，登记只认两种冻结表格形态（两列登记／三列替代）；表外散文中的 hex 一律不构成登记——无论是否反引号、是否恰好单路径可解析。工具过渡散文解析保留至解析器硬化另案；其间散文解析产出与本条款不一致时，以本条款为准（line 422 散文替代已由本节表格承接，散文面再无在效登记）。

**转化一·残缺 hex 两格＋散文替代一处（形式勘误，字节语义不变）**：CELL_SPEC 原格 61 位残缺（前缀与现行字节一致＝登记意图即现行字节，尾部转写残缺）；`brw/__init__.py` 原格 63 位残缺（历史值）且其替代关系仅存于 line 422 散文——一并转为三列替代，散文登记面由此清空。

**转化二·注记格一件转正**：PLAN 文档路径格注记内封存的修正前字节转三列替代旧列，注记格依赖解除。

| 文件 | 旧 sha256（封存） | 新 sha256（当前生效） |
|---|---|---|
| docs/CELL_SPEC_v1.0.md | 34e9bcb8…（原格 61 位残缺封存） | 34e9bcb800b20fe491efe58052962c8f1df3169b6160a79a26b149d326ad3fb5 |
| brw/__init__.py | bbafbd34…（原格 63 位残缺＋line 422 散文替代一并封存） | 9d87079d1e048a5d89b34d07a61ab40dec48e54ee80ffb59ce248b9005c657c0 |
| docs/GEN_ABSORPTION_CP_POOL_COUNTERFACTUAL_PROBE_PLAN_v0.1.md | e006f4c9…（原注记格内封存） | 7058657950ffe472d8a380e4a063c3a5391a6ef5158cd65659bac7b31eecaa80 |

**转化三·内容 sha 四格追认**：「内容 sha」格追认为第三种合法格形态（内容语义·只报不做字节判定）；lineage 四件 JSON 原格即合法登记，候选标注关闭。

**转化四·歧义散文六行裁定＝非登记**：line 588／635／744／849（授权引文与锚定记录中的 digest／commit 引用，无路径绑定登记意图）与 line 1072／1086（errata（三）事由散文，真登记在该节表格内）——均非登记，候选关闭；任何解析产出无效。

**设计件入总账**：v0.2 设计件补登记（v0.1 设计件已于 errata（二）在账）。

| 文件 | sha256 |
|---|---|
| docs/MANIFEST_CHECK_V02_FORMATION_v0.1.md | 59976aa4b5e1df0ca96a22d3d91f0d07da0fb5424877a024dfa3102c43689eeb |

## 验证记录

- **机械测试总计 81/81 PASS**：
  - `tests/test_kernel.py` **20/20**——一般 n 三谓词（错排数、n=1–4 公式＝枚举、事件盲 n!、三处接点）
  - `tests/test_runtime.py` **21/21**——counter 参考单元端到端协议（分叉→δ 逐位守恒→δ 播种→reset→第二轮、重跑字节一致）
  - `tests/test_brw.py` **40/40**——v0.1 24 项＋v1.0 Cell 16 项
- **v1.0 穷举脚本**：`scripts/brw_verify.py` PASS（729 规则，强 36/弱 252/非强 216）；`scripts/brw_classify.py` PASS（子群阶 1:1/2:9/3:8/6:18，子群数 1/3/1/1）
- **v0.1 独立零导入复核**：8/8 MATCH（`audit_evidence/`，sha 自重构后未变）

## runtime 接地要点（2026-10-05）

- counter（φ₀=id、φ₁=+1）δ 在两支接受**相同续程事件**时逐位守恒；测试按 CELL_SPEC §2.3 全表核对（非泛称"稳定"）。
- reset() 无事件参数，是 counter 唯一遗忘机制（δ 永不自然衰减）；方法边界用 assert 机械封死。
- "最小单元＝一个对象；最小记忆切片＝两单元间一次 δ 转移"——排除组合子但保留原始播种动作。
- 至此悬空代数层首次端到端接地；零触碰在役记忆线。

## v1.0 复核过程要点（2026-10-05）

委方提供 v1.0 规格书时，§6 所列脚本尚不存在。执行侧先以独立内存穷举确认全部断言，再物化为包内模块：

- 强 $\mathcal{R}(k{\le}2)$ = 36，与"双映射均为 $S_3$ 置换"双向等价（定理 2.1）
- 弱 $\mathcal{R}(k{=}2)$ = 252，精确谓词＝存在初始不同状态对，使全部四个长度-2 续程复合都保二者不等
- 强单元双置换半群封在 $S_3$ 内 $\Rightarrow k=\infty$；$k=2$ 是认证窗非容量
- $\delta=(h_A-h_B)\bmod 3$ 商表（0 汇合/1 左偏/2 右偏）逐项核对
- $n=2$ 修正：id/swap 可永久保单分叉；$n=3$ 是最小**非退化**保留代数（$\mathbb{Z}_3$ 商）的临界，非"能存分叉"的临界
- 吸收映射不入强集；Latch/Reset-age 须走正交纪元线 $\mathcal{R}_{\text{rst}}$

## 调用方式

```python
import sys
sys.path.insert(0, "<...>/urd_lab/brw")
import brw

brw.cell.verify_counts()        # v1.0 全计数
brw.cell.counter_rule()         # (id, +1 mod 3)
brw.primary_witness()           # v0.1 主见证
brw.campaign()                  # v0.1 (61, 610, 374)
```

CLI：`python -B scripts/brw_verify.py` / `python -B scripts/brw_classify.py` / `python -m brw.witness`

## scope 红线（再述）

全部构件均为工程-only。不主张 carrier、re-entry、自写回闭环（$\Psi$/R-C/RF-C）、自累积、自然选择、OEE、cumulative improvement、L4-complete/L5/L6、F_M→F_M′、predictive sufficiency，亦不主张其 negative。串联（§4.3）只证明许可条件成立，未定义 $\delta_A$ 播种 $B$ 的调用协议。
