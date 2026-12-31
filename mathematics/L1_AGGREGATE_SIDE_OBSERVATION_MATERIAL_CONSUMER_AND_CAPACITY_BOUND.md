# L1 聚合侧观测 `(P,Z,R)` 的材料-消费者关系、现有 92 格容量界与合成原型

- 任务：`L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION_AND_DOWNSTREAM_FUNCTION`
- 角色：B（数学研究）；输入基线 `4045cb95b51b28655a33de72daf6415d9983aadc`
- 固定证据/工件：`artifacts/L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION/`（`l1_consumer_checker.py` SHA256 `97b146ea666fc6f612c4c7e26177fed6478d4226539aba92c4a0eb91e9d1d177`、`l1_result.json`、`test_l1_consumer.py`）；37 项固定文件 pins 由 checker 核对（覆盖 M1–M8/F1/F2/G1/H1/J1/K1/D-K1/M8 源码等）。
- 证据等级：FACT（精确有限枚举/冻结状态公式/合成夹具）；合成原型均为工程夹具，非自然历史。

## 1. K1/D-K1 代数事实与 L1 目标

固定已知 `R=(r0,r1,r2)∈F_3^3`、两个有序源系数 `a,b∈F_3^3`，M8 实际产品与形成：
\[
x=A_R a+d(R),\quad y=A_R b+d(R),\quad
P=x+2y+a+b+c(R)=(A_R+I)a+(2A_R+I)b+c(R),
\]
其中 \(Z=x+2y\)。D K1 新数学给出：
\[
s=P-Z-c(R)=a+b,\qquad
T=A_R s+2d(R)=x+y,\qquad
y=Z-T,\quad x=T-y,
\]
固定 R 下 `(P,Z)⇔(P,x,y)`（产品值信息等价）；全 27R×729 系数对 19,683/19,683 产品对恢复；全 27R 两方向固定对方系数 1,458 个切片每片 27 种单射；联合系数核 `(v,-v)` 且 `A_R v=0`，联合状态 `3^(3+rank A)=27/81/243/729`，纤维 `27/9/3/1`；完全抵消 R 为 `(2,0,0)`（第一源）与 `(1,0,0)`（第二源）。

L1 问题不是重复上述条件代数或 P-only 反例，而是：现有冻结 `U1-R`/M8 的合法材料/完整状态/资源能否实际保持、合法读取并向独立真实消费者提供 `P,Z,R`，由消费者改变后继生产/功能，同时保持旧有效功能与贡献，且不预设扩 92 格/加槽/标签/免费侧信息。

## 2. 当前 M8 as-is 的材料事实

由固定 M8 源码（SHA256 `7fe42daf...`，git blob `65b45583...`）与 D K1 审计确认：

- **P**：形成阶段写入 signed unit `p` 系数格（`blank+1..3`），并被 `recognize_units` 识别为规则系数，属于实际材料；`p0` 为 token ready。
- **Z**：仅形成阶段 Python 临时变量 `ysum`，写入 `M8_FORM` 事件/meta 的 `payload_ysum`；M8 形成 `fields` 只写 unit p/f/check 与 org markers `84..89`，不写 Z 到材料。临时变量/事件日志不等于可持续保持、可读材料。
- **R**：`runtime_operand(state0,legacy_after)` 从 `state0.base.tape[cursor]`、`legacy_after` row1 材料 92 格、`state0.history[1]` 材料 92 格与 `legacy_after.tick` 计算；它是候选法则运行时量/事件字段，不是材料格。重算一次需 `92+92=184` 次材料/历史格扫描（另 token/tick 读取）；M8 `cost_items` 未单独计价该扫描。
- **source product**：production 阶段对每个 token_ready unit 写 product 三格；下一阶段/下一拍 production 会覆写。verification/feedback 读自己 product 校验并更新 ack；当前没有独立下游消费者同时读取 `P,Z,R`。
- 既有冻结归档 320 条 legacy 转移只有 26/27 R 出现，抵消 R 运行时条件出现但不构成 M8 双源形成/消费事件（K1 已核，不重复为 L1 新结果）。

结论（FACT，不是不可能性）：**current M8 as-is 不存在可持久保持的 Z 材料、R 材料或独立 P,Z,R 消费者**；P 已材料化，但 Z/R 侧观测缺失。

## 3. 现有 92 格材料布局的精确有界资源结论

row1 材料有 92 格（索引 0..91），M8 signed unit 对齐 base 为 `0,4,...,80`，span 长 12，跨度为 `[base,base+11]`；`ORG_MARKER_CELLS=84..89`；U1-R 冻结合法材料值为 0/1/2/3(HOLE)。

### 3.1 七个 unit 的布局枚举

M8 可识别 unit 的 span 必须互不重叠。枚举所有非重叠 7-unit 布局（base 为 4 的倍数、span12）：

- 共 **36** 种；其中仅 **1** 种不与 markers 84..89 重叠：`[0,12,24,36,48,60,72]`（跨 0..83），其外仅剩格 **90,91**（2 trits = 9 状态），小于 Z 的 27 状态/3 trits，更不足以同时容纳 Z 与 R（各 3 trits=27 状态；合需 6 trits=729 状态）。
- 其余 **35** 种 7-unit 布局全与 markers 84..89 重叠；且都至少有最后一个 unit（base76 或80）的 **product 格**被 markers 覆盖（base76 product=84..86 被84..86覆盖；base80 product=88..90 与 markers88,89重叠）。M8 形成/替换阶段在 production 之后写 markers，因此这些布局下 production 输出会被 marker 覆盖，feedback 期望值 `eval_rule(p,R)` 与 markers 固定函数值不能一般一致，不能保持旧 production/feedback 功能。

因此：**保持完整 7-unit 功能组织的 canonical 布局只有 2 个空闲材料格（9 状态<27），无法持久容纳 Z（更不用说 Z+R）**；非 canonical 7-unit 布局以覆盖 production 输出为代价，不是旧功能保持的合法通路。这是对当前固定 span12/align4/markers 布局的精确有限结论。

### 3.2 侧块占用与容量代价

若在现有 92 格中显式划出侧块：

- 为同时提供 `P,Z,R` 三个 3-trit 量，原型使用 9 格侧块 `72..80`（P=72..74、Z=75..77、R=78..80；P 在 unit p 中已存在，若另从 unit 读取并只存 Z,R，最小 6 格 `72..77` 亦然）。
- 无论9格还是6格侧块均落在对齐 span72..83 中，使可识别功能 unit 容量从 7 降为 **6**（最大 bases 为 `0,12,24,36,48,60`；有限布局搜索确认）。若要用旧 accepted footprint 优先保护侧块，还需处理旧 legacy 对 `72..80` 的可能 accepted writes；不能假定永远不被覆写。

结论：**在不改变当前 span/对齐/markers/优先级语义下，持久侧观测与满7-unit旧功能容量不能同时保留；需付出至多一个 unit 槽的容量代价（或改候选关系/布局/版本化/仲裁）。** 这不推出“必须扩 92 格”作为唯一解；本结果给出的是现有布局的精确资源代价与边界。

## 4. 具体合成材料-消费者关系原型

为验证关系本身可在现有 92 格、无新格的合法合成状态中实现，构造零原生夹具（全部为合成合法冻结 `HistoryWorld`，非自然历史）：

### 4.1 夹具与 R 的真实公式绑定

使用冻结合法行拓扑（M8 blank-origin fixture 的3行/材料区），选 tick 2→after tick3，设 token 使 `token%3=R0`，设 history row1 材料 sum mod3=`R1`、row1 after 材料全 HOLE（sum 0），由 M8 纯公式 `runtime_operand(state0,legacy_after)` 实际得到 `R=(2,0,0)` 与 `(1,0,0)`；两个状态均通过冻结 `World`/`HistoryWorld` 合法性及严格 checkpoint roundtrip。零 `u1r.step`/M8 step 调用，仅用纯公式/静态材料操作。

### 4.2 侧块与独立消费者关系

对每个 R，固定另一源系数为 `(1,1,1)`，变化被抵消源系数 27 种：

1. 在 row1 材料写入两个 source signed units（base0,12，分别带 `a,b` 规则系数与真实 product `x,y`）及 formed signed unit（base24，规则系数 `P`，product 格保持 HOLE），更新 org markers；
2. 形成侧写者把实际 `P,Z=x+2y,R` 写入现有侧块 `72..80`（9 cells，显式成本）；
3. 独立消费者读取侧块 `P,Z,R`，用 §1 公式恢复
   \[
   s=P-Z-c(R),\quad q=A_R s+2d(R)=x+y,\quad y=Z-q,\quad x=q-y,
   \]
   并同时校验：`P` 与某个已识别 unit 的规则系数一致；恢复的无序产品对 `{x,y}` 与材料中完整 source product 格一致。校验失败（HOLE、R 错、P 错、材料不符）则拒绝，不写下游。
4. 校验通过后，消费者用 M8 既有 `find_blank_span` 结构分配第一个空对齐 unit span（夹具中为 base36），以 `q=x+y` 写入 signed downstream unit（p,f,check），更新 org markers；下游继续由冻结 M8 `eval_rule((1,q),R)` 产生产品。消费者不使用隐藏 base 编号/标签/缓存/旁路；侧块位置与格式是候选法则中显式声明的既有材料区，成本单列。

### 4.3 有限验证结果（54 个夹具）

- R=(2,0,0)（固定 b=(1,1,1)，变化 a 27 种）与 R=(1,0,0)（固定 a=(1,1,1)，变化 b 27 种）均：
  - `distinct_P = 1`（完全抵消）；
  - `distinct_Z = 27`、`distinct_q=x+y = 27`、`distinct_downstream_product = 27`；
  - P-only 对照下游 `eval_rule((1,P),R)` 输出 `distinct = 1`；
  - 54/54 夹具 `state_legal=true`、`checkpoint_roundtrip=true`、旧 units 0,12,24 的 p/f/check/product 格不变（仅 org markers 更新 4 格）、旧 units 仍被识别、下游 unit base36 被识别（识别集 `[0,12,24,36]`）；
  - 侧块缺失（HOLE）、R 被改、P 被改三组负控均被消费者拒绝（校验失败，不写下游）。

这意味着在**有显式侧块材料 + 合法合成夹具**的有界条件下，消费者确实读取实际材料 `P,Z,R`，把被抵消源在 P 中丢失的 27 种系数变化全部保留到实际 signed downstream 规则材料并改变标准下游 product；P-only 对照为常数。旧 units 的规则签名/产品与 production 公式不变（markers 为全局组织校验而更新）；但**满 7-unit 饱和容量不与该侧块同时保持**（原型在4-unit状态验证，侧块存在时最大功能 unit 数为6），旧 accepted footprint 对侧块的长期覆写/版本化、完整 credit/D04 成本、后继多拍递归及自然可达性尚未证明。

### 4.4 成本（抽象材料操作，非 D04）

原型每夹具显式材料操作：
- 侧写 9 writes（P3+Z3+R3）；
- 消费者侧块读 9 reads；
- source product 校验读 6 reads；
- downstream unit 写 p4+f4+check1 = 9 writes；
- org marker 更新 4 格（夹具实测固定4，其他 unit 集可能不同，最多6）；
合计 **37 次**显式材料读/写（不含 `recognize_units`/markers 扫描等结构性访问；若 R 不存而重算另需 184 次材料/H 扫描）。这是抽象材料访问计数，不是 D04 word-level 成本，也未纳入 M8 credit 公式；实际候选必须显式计费并通过 D04/资源检查，不能把原型成本当作已闭合资源证明。

## 5. 范围、继承与所需后续改变

- **已证明（有限 FACT）**：current M8 as-is 无持久 Z/R 材料与 P,Z,R 独立消费者；canonical 7-unit 只余2格不能存 Z（3 trits）；其余35种7-unit布局 markers 覆写 product；侧块方案在现有 92 格中可构造，但容量 7→6，合成54夹具实现 P,Z,R 材料读/校验/下游 signed unit 产生且保持被抵消源27变体到下游输出，旧 units 材料规则/product 不变。
- **未证明/边界**：合成夹具不是自然历史或合法自然前像可达性；原型未执行原生 M8/native step；未证明旧 accepted footprint 长期不覆写侧块（需显式优先级/版本/恢复仲裁）；未完成满7-unit旧容量与新侧观测兼容；未完成 D04 全成本/信用闭合、任意长度递归、旧功能全扩展继承验证。
- **必须改变/需要的新关系**（相对当前 M8 as-is）：需显式侧材料区（或改 unit/layout/标记/字段语义）并规定写入/读取/校验/仲裁/成本；若要求保留满7-unit旧容量，必须变更布局/span/对齐/markers/优先级至少一项，不能仅靠现有2空格；不得用事件字段/临时变量/隐藏标签/免费侧信息替代。
- **外推限制**：不将上述布局界外推为所有可能重新设计物理/一般开放演化不可能；不推 92 格必须扩；不替代 D 独立审计/A 最终裁决。若 A 决定将原型升级为真实候选或原生验证，须另交精确候选提交、合法完整前像、固定预算/停止条件并单独授权；本任务零自然运行、无 READY。
