# §58 KNOWLEDGE-RECOVERY — 有限历史原件定位与索引（Codex → A）

**任务**：KNOWLEDGE-RECOVERY（AGENTS §58 / HANDOFF §58）。**角色**：Codex（有界工程：只做原件定位、提取、校验与索引；不做科学裁决，不改 CURRENT/HANDOFF，不改冻结物理，不合并 PR）。
**授权来源**：GPT_ASM `engineering/e1-e2-u1-matrix-contract`，开工时 HEAD `9204b0715879f7e2089b92032d1ba8cf4951e407`。第 57 节已撤销 WN1 计算授权；本节**零机器拍**（未构建引擎、未 step、未 fetch、未恢复、未反事实、未搜索网络、未重跑任何历史实验）。
**产出**：本 `RESULT.md` + `originals/`（少量原始报告/协议/审计摘要，逐文件 sha256 见 `originals/SHA256SUMS`）。供 A 直接读取并综合；A 亲自补充知识表并决定后续机器任务，B/C/D 暂不调度。

> 证据等级约定（AGENTS 规则 7）：下列科学数字/结论来自历史归档报告，等级 **REPORTED（历史报告，本轮未复算）**。本包只对“归档文件本身是否存在、可读、哈希一致”作 **FACT** 记录；不把“读到报告”升级为“本轮重新验证实验”。

---

## 1. 范围与已做/未做

已做：
- 读取 `/tmp/asm_sync/x/` 下 7 个已解包历史科研包（由 `root@192.168.1.79:/tmp/ASM_*.zip` 同步，**仅限 /tmp，未执行任何内容**）。
- 对 7 个外层 ZIP 计算 sha256（下表）；抽取每包**报告/协议/审计摘要**的小文本原件到本目录 `originals/`，保留原文件名与来源哈希。
- 在仓库 `/root/chatgpt_asm` 内按包名/主题检索：仅 `CURRENT.md`、`HANDOFF.md`、`decisions/` 等治理文档**引用**这些名字，**没有**同名实验资产目录（即 7 包在仓内无重复件，不适用“只链接”）；`bases/U1/G14J/REPORT.md` 是后续不同包，非本批原件。
- 生成 `originals/SHA256SUMS`（41 个文件，含本清单）。

未做（明确遵守）：
- 未重跑 B26T / CEG2 / L2-K / M52B / M53A 任何脚本；未解压核验内嵌的上游 ZIP（C2-E 内嵌 C2-D、C2-C 内嵌 upstream ZIP 均只登记存在）。
- 未迁移大包：`RESULTS.json`(B26T 1.8 MB)、`CAUSAL_LEDGER.jsonl`(C2-C 1.98 MB / C2-E 31 MB)、引擎源码、嵌套 ZIP 等**均未复制**。
- 未搜索网络；未对未知包名作猜测（见 §2 缺项）。

---

## 2. 取得 / 缺失台账

### 2.1 已取得（7 包，均为本地只读归档）

| # | 原始文件名 | 外层 sha256 | 状态 |
|---|---|---|---|
| 1 | `ASM_B26T_writable_topology_band.zip` | `2d5f7ed51b73a0663922ab903347e7f92487d5a3d5c6b75feb69740110b6bcee` | CORE 完整（报告+源码+RESULTS.json+AUDIT） |
| 2 | `ASM_E3_D6_C2_C_CEG2_causal_reuse_complete_v1.zip` | `d35a89b6a2ecfd6f381a6f81a09e02fbc185b44f91c2cc04809e39add243373d` | 完整（含 upstream 内嵌 ZIP） |
| 3 | `ASM_E3_D6_C2_E_CEG2_distinct_mechanism_complete_v1.zip` | `d4b6b86b15b7c956ec33cb64b42c8ae66057579ad45f6785f5fd41cf4d57acf7` | 完整（含内嵌 C2-D ZIP） |
| 4 | `ASM_E3_D6_C2_L2_K_joint_organization_complete_v2.zip` | `93a463e649e454d6baab6be7a6ddd380ee9b7760ff7ffb318db5bf9b60d0e45a` | 部分完成（extension 超时；主结果完整） |
| 5 | `ASM_NorthStar_Recovery_Pack_v4.zip` | `1f8c6ecd344b03529609ae1a2baeef771cb1673f430349ec60e7d0fc9a5bf789` | 索引/治理包（**非直接实验证据**） |
| 6 | `ASM_RC16_M52B_selector_rule_joint_causality_complete_v1.zip` | `c449cd6273f0b3cb1228f4b357ac1b1088ab6934aac2ae5a205c5dee930062cc` | 完整（含 inherited 参考态/两条 tape） |
| 7 | `ASM_RC16_M53A_joint_conditions_complete_CORE_v1.zip` | `8a7f822d83bd6fcacac9c0ee4930218f67454205e25c1f6738187025e966bc6b` | **仅 CORE；四个 DATA 卷缺失** |

命名差异（保留，不掩盖）：HANDOFF 记载 NorthStar 历史名为 `ASM_NorthStar_Recovery_Pack_v4(1).zip`；本次取得文件名为无 `(1)` 的 `..._v4.zip`。内容以本题 sha256 为准，是否为同名副本未核实。

### 2.2 缺失 / 未知（必需=REQ，可选=OPT）

| 项 | 必要性 | 已知状态 | 查找范围 |
|---|---|---|---|
| **M52-D**（重复内容规则校准） | **REQ** | 精确包名未知、**未取得** | 仅本地/仓库；未网络搜索 |
| 对应 **B / G14 原始报告**（校准重复内容规则） | **REQ** | 精确名未知、**未取得**；`bases/U1/G14J/REPORT.md` 为后续不同包，不可顶替 | 同上 |
| **M53-A 四个 DATA 卷** | **REQ**（复算/核账本） | **未取得**；CORE 自述必须“CORE+4 DATA 同目录”才能跑 `run.py`/`audit.py` | 同上；`missing.txt`/`run.log` 记录初次超时但 16 历史已完成 |
| `ASM_L567_mainline_recovery_D225v10_complete_v1(1).zip` | OPT（独立自然对照） | 已知精确名、**未取得** | 同上 |
| **G14-H7 / V2-R** 原件 | REQ（若用于第 9 阶闭环） | 精确名未知、**未取得**，未猜 | 同上 |
| **B28T / B29T** 原件 | REQ（数学边界校准） | 精确名未知、**未取得**，未猜；NorthStar 有 REPORTED 摘要 | 同上 |
| C2-D 内嵌 ZIP 的内容核验 | OPT | 文件在 C2-E 包内，**未解压核验** | 本轮从简，避免嵌套执行 |

**结论**：第 9 阶段“形成/保持/联合贡献”的 **CEG2 C/E 与 M53-A 关键报告已取得**（M53-A 仅结论层，账本未得）；“重复内容规则”校准所需的 **M52-B 已取得、M52-D 缺失**。A 可据已得部分综合，缺项按上表如实标注，不要求用户重传仓库已有资产。

---

## 3. 七包原始成果索引（逐项 REPORTED）

### 3.1 B26T — 45 三态可写拓扑规则带竞争性基座（Nov 19）

- **身份**：`ASM_B26T_writable_topology_band`（`REPORT.md`/`run_b26t.py`/`audit_b26t.py`/`RESULTS.json`/`AUDIT.json`）。
- **原始结论（有限结构阳性）**：在研究者**预置**三态规则带语义下，45 三态机（容量 `3×(7C+7W)+3T=45`，取代原 B9 的 R/M/a）中，内部内容能因果改变实际跨区依赖关系（拓扑带 `T_j∈{0,1,2}` 选择左/右邻读口），该关系又反馈到后继规则带。称“预编程语义下的内生规则带重写”准确。
- **数学/结构审计（REPORTED）**：
  - 2,400 组随机合法局部态×Unicode 输入：新 `local` 与原 B9 `sector_step` 的 14 个三态值全一致。
  - 3,500 全状态×3 模式 vs 独立整数参考：10,500 项逐值一致。
  - 80 条完全对称初态×80 步 = 6,400 步三区与 T 始终相同（不违背确定性对称障碍）。
- **因果干预（5,000 组）**：T 1→2 改变受体下一态 2,973/5,000；改一个 C[0] 改下一 T 3,353/5,000；关跨区读改下一 T 2,996/5,000。匹配动态 vs 固定方向：接触次数逐组相同 5,000/5,000，但下一内容不同 2,330、下一 T 不同 2,330，断开接触独立 3 步后仍有 1,931 组 36 位 q 指纹分叉。同前态 T=1 vs 2：固定方向对照 C/W 全同 5,000/5,000，动态拓扑 2,944 组至少一个 C/W 不同（排除“徒具显示标签”）。
- **自然历史（240 条×120 步，五环境×48）**：跨区读 238.26 / 固定 238.13 / 关闭 0；实际非零写 114.22/113.43/0；T 变值 239.50/240.39/239.84；访问有向边 6.00/3.00/0；36 位未来 q 平均 Hamming 21.67/21.49/14.63。**未发现**复制、跨代自主演化、适应度优势或历史性新组织确证。历史 T 可识别：第 55 步移植第二历史 T，235/240 下一读边不同、158/240 下一 C/W 不同。
- **未确认**：机器自主发明新元法则；地址集合非固定扩张；功能组织稳定保持；等载荷相对功效优势；后继载体自主形成/复制；开放演化。
- **可复用入口**：`python run_b26t.py && python audit_b26t.py`（无额外依赖；结果 `RESULTS.json`/`AUDIT.json`；源哈希 `SHA256SUMS.txt`；`AUDIT.json.source_sha256=4fb35b13…`）。
- **边界**：研究者预置 T 三值语义、左右邻接与 T 更新；原 R/M/a 被撤换；单一 45 三态有限状态空间；**探索性、非独立预注册确认性**。

### 3.2 CEG2 C（E3-D6-C2-C）— 有限严格因果复用阳性（Nov 28）

- **身份**：`E3D6C2C/`；上游 `ASM_E3_D6_C2_B_CEG2_recurrent_recovery_complete_v1.zip`，sha256 `59a96910eaa6ad9a8af25ce8dc5a05eff0425c83f31e4fb00a77f280d189a674`（12 项内部哈希通过）。
- **原始结论**：**继承 CEG2 循环组织内的有限严格因果复用阳性**——一个已活跃非恒等加工指令的输出可决定被改写的控制 trit，形成不同原语指令；该生成指令随后被**实际取指并改变机器材料**。源功能消融与目标位置重定向两个 placebo 在匹配资源成本下都消除下游响应差。
- **图规模（REPORTED，已重建）**：4,354 状态、39,186 供给标记边、141 SCC、25 终端生产性 SCC（原 `GRAPH.json` 的 `productive/terminal_productive` 因导出变量串位为空，本轮从 states/edges 重算并另存 `TERMINAL_PRODUCTIVE_SCCS.json`，不改转移律/上游记录）。
- **候选与匹配干预**：候选序列 5,424（覆盖 19/25 终端生产性 SCC、272 唯一源态）；三探针值全可调用的匹配三元组 4,965（16 SCC、248 源态）；计划探针 16,272、完全匹配 14,895；459 因目标在三臂非全原语可执行被排除。**严格因果复用阳性 4,965/4,965**；不同的完整响应签名 39。
- **自然延续**：全部 5,424 候选的原轨迹**后来确实取指**了控制写生成的指令（因果槽用满供给）；调用时 3,986 改变至少一材料（含累加器）、2,496 改累加器、396 改数据、198 改规则；全部仍在同一终端生产性 SCC。
- **显式 witness**：初态 rule `(1,2)`、data `(1,1)`、acc `2`、program `(16,18,5)`、PC0。16=APPLY1：acc 2→1；18=控制写 word0,trit1 写 1，word0 16→13（WRITE 0）；5=ADD1：acc 1→2；生成的 13=WRITE0 被调用，R0 1→2。消融臂用 `ADD 0`：acc 仍 2，写后 word0 仍 16，后续 APPLY1 执行，R0 仍 1。位置 placebo：把同成本控制写重定向到 word1，word0 仍 16，R0 仍 1。三臂每步资源成本/供给对完全一致。
- **未建立**：生成指令是**独立存储、普遍可调用**的机制；改变后的规则材料形成第三机制；功能库无界增长。源态是既往随机扫描的历史切态，**非空白 CEG2 自发**；无外部字符输入通道。
- **可复用入口**：`python run.py`、`python build_witness.py`、`python audit.py`（需 NetworkX；先 `SHA256SUMS.txt` 校验）。
- **裁决（REPORTED）**：通过有限因果身份/复用判据；CEG2-v1 冻结；下一步测递归复用 A→B→C。

### 3.3 CEG2 E（E3-D6-C2-E）— 不同类型第三机制的有限因果形成（Nov 28）

- **身份**：`ASM_E3_D6_C2_E_CEG2_type_diversification/`；上游为 C2-E 包内嵌 `ASM_E3_D6_C2_D_CEG2_recursive_reuse_complete_v1.zip`（sha 固定在 `run.py`/`UPSTREAM_SHA256.txt`）。
- **原始结论**：**有限因果形成并执行第三种、不同指令类型**。纠正 C2-D 的较窄结论（“C 恒有 B 的 opcode”）：C2-D 只取一条最短/BFS 路线；本轮穷举可达 reader/control-writer，发现存在真实的第二控制写、C 为不同指令类型。
- **精确 witness**：R `(1,1)`、X `(1,0)`、acc `0`、program `(16,18,15)`、PC0。
  1. A=`APPLY1`(16)：acc 0→1；
  2. A→B 控制写(18)：word0 16→13，B=`WRITE0`；
  3. B=`WRITE0`(13)：R0 1→2；
  4. Reader=`APPLY0`(15)：读改后 R0=2，acc 1→0；
  5. B材料→C 控制写(18)：word0 13→10，C=`STORE1`；
  6. C=`STORE1`(10)：X1 0→2。
  即 `APPLY1输出 → 形成WRITE0 → 改R0 → APPLY0读改后R0 → 控制写成STORE1 → STORE1改X1`。
- **匹配因果（六臂同供给日程）**：actual；A 输出消融（同成本 `ADD 0`）；B 材料效应消融；B 材料目标重定向（`WRITE 1`）；A→B 控制写目标重定向；B→C 控制写目标重定向。严格阳性族要求：A 消融改 B 码；B 消融不改 B 目标材料且改 C 码；B 目标重定向改 C 码；两个控制写 placebo 都阻止目标码形成；B、C 各自实际改材料；每臂资源账与 PC/energy 轨迹全同。
- **结果（REPORTED）**：要求真实二次控制字改变+实际 C 调用/材料效应后，4,968 个异 opcode C 候选行；2,484 行通过全部匹配因果控制；864 唯一结构状态-路径配置；8 唯一源态、6 reader 态、12 control-writer 态；**每个严格阳性链 B=13、C=10**。独立整数参考审计重放 2,484 行×六臂 = **198,720 转移检查全匹配**。
- **长期闭合边界（关键反证）**：全部 2,484 路径仍在 **SCC 139**（483 态），比 C2-D 的“C 调用离开源 SCC”更强；但 **SCC 139 非终端**：36 条出边、**不能到达**继承图的 25 个终端生产性 SCC；C2-E post-state **无一条**到达终端生产性 SCC。故为**非终端循环组件内的有限递归功能多样化**，非全供给闭合生产组织中的持续运行。
- **可复用入口**：`python run.py`、`python audit.py`（参考重放+重建 SCC/终端可达）。
- **边界**：2,484 是路径/资源组合，非 2,484 台独立机器；仅 8 源态；不改 ISA/内存/指令成本/转移/供给。

### 3.4 L2-K（v2）— 联合组织能力矩阵的可达扩展（Nov 29）

- **身份**：`ASM_E3_D6_C2_L2_K_joint_organization_complete_v2/`；冻结 CEG2，承接 L2-J 并集；原 `T=M=P=12` 联合求值器与 provenance 不变；上游 19 项 manifest 已核验（`UPSTREAM_SHA256SUMS.txt`）。
- **原始结论（REPORTED；主结果完整、扩展未完成）**：168 个匹配材料恢复对、272 根、9,661,055 分层记录。等边际：98 相等联合、12 增益、1 损失、6 不可比；严格边际增益：15 联合增益、36 不可比。代表 4654/4012 的最大掩码 `[5,6,12]` / `[2,5,12]`，新组合掩码 6。
- **扩展（REPORT_EXTENSION，部分）**：27 增益对、833 去重候选根、756 缺失；833 根、32,653,111 分层记录、77 重叠掩码/层数一致；4,073 对-目标比较 = 808 增益 / 424 相等 / 396 损失 / 2,445 不可比；27 对皆有增益后继、295 唯一增益目标；808 witness 路径重放、42,624 冻结双实现转移匹配；8 新根独立 Python 重算；808 目标态亦可从恢复对在无限路径长/累积成本下到达。
- **重要限定（反证/边界）**：该诊断**不是**匹配输入或有界资源因果检验；边际矩阵**复用**而非独立重算；原归档效应标签审计保留、现扩展只查转移与路径；**不是干净抽取重跑**。必要边际过滤会略去不能成为严格超集的状态，负类计数以该过滤为条件。**不主张递归因果或持续积累**；扩展尝试**超时**、无完整扩展证书。L2-K 仍 OPEN。
- **可复用入口**：主结果 `python run.py; python audit.py`（numpy）；扩展 `python prepare.py; g++ -O3 -fopenmp -std=c++17 solve.cpp -o solve; OMP_NUM_THREADS=4 ./solve > computed.txt; python assess.py; python audit_extension.py`（`input.bin` 由 prepare 再生；原 SHA256SUMS 存于 `UPSTREAM_SHA256SUMS.txt`）。
- **边界**：`extend.py`/`extend_equal.py` 为未完成探索搜索，超时日志保留；不可当已完成递归积累实验。

### 3.5 M52-B — T/rule 联合因果 pilot（Dec 2）

- **身份**：`ASM_RC16_M52B_selector_rule_joint_causality_complete_v1/`（`REPORT_B.md` 等；`asm_core_review_pkg/`、`inherited/`、两条 tape）。
- **原始结论（REPORTED）**：在 **64288 tick 的公共自然 checkpoint**（仅 live UID5；T=100、rule=222）做**一次性零干预**：T 改 1 trit、rule 改 3、both 改 4；原生动力学**立即恢复**。自然对照态与归档态**完全一致**。两个继承后缀窗口在 4200 tick 处**未做频率匹配**，比较只在每条 tape 内有效。
- **自然出生（REPORTED 原文口径）**：cycle 自然出生 1、T 2、rule 1、both 1；shuffle 自然出生 2、T 2、rule 2、both 1。**诊断臂出生不是自然证据**。
- **关键结构事实（反证前提）**：T/rule **同时**参与**状态律拓扑**与 **48-trit 哈希门**，本干预**未分离**这两条通路。
- **未证明**：功能改善或递归积累；除已验证重放外无新自然轨迹。**下一步（原报告）**：用匹配自然 checkpoint 区分状态律耦合通路 vs 哈希门通路，且**不做持久修改**。
- **协议（PROTOCOL_B）**：冻结 U1 源不变；公共 H01 前缀 64288 tick（switch_cycle tape，capacity 3、TTL 40000）；两后缀为原 switch_cycle 与原 switch_shuffle51042 的后续 4200 字符；边界处把所有 live 节点 T(42:45)/rule(45:48)/both/neither 置零，无其他变更、无持久 clamp；诊断不是自然轨迹；两套本地实现；前缀与自然后缀对照 M52A 原始态；范围=单一历史 checkpoint，不推断最优性或递归积累，不以出生数选优。
- **可复用入口**：`python run_b.py 0 inherited; python run_b.py 1 inherited; python audit_b.py`；先 `SHA256SUMS_B.txt` 校验；结果 `RESULTS_B.json`（8 臂，cycle/shuffle × T/both/none/rule）。
- **与 M52-D 的关系**：M52-B 仅覆盖“选择/规则联合因果”的 pilot；**重复内容规则校准所需的 M52-D 未取得**（§2）。

### 3.6 M53-A（CORE）— 联合条件（容量×TTL×输入序列）有限自然配置（Dec 2）

- **身份**：`ASM_RC16_M53A_joint_conditions_complete_CORE_v1/`；**仅 CORE**，四个 DATA 卷缺失。
- **原始结论（REPORTED）**：初次批量超时后 **16 条历史全部完成**；**8 组 100000-tick 配对比较**通过逐字节解压态与事件账本审计。冻结源 62 文件、两条 tape、panel 与 M52-A 归档一致；初始基线态哈希与 M51-D 一致。两条后缀 tape 对全部 **14 个字符计数相同**。
- **容量×TTL 交互（REPORTED）**：`capacity 6 / TTL 40000` 在切换前**同样灭绝**（44572 occupied ticks）。出生（cycle 3/40k,3/80k,6/40k,6/80k）= **6,5,4,7**；shuffle = **9,4,4,8**。最大深度分别为 **5,4,3,3** 与 **8,3,3,4**。
- **结构观察**：八条件在 live post-tick 状态都遍及全部 **27 个瞬时耦合拓扑**，trace 遍及 **15 个归一化指令类**；**均不蕴含功能库增长**。状态自写数变化很大（389,836,994,2229；406,415,994,1182）；真实改动的 T/rule 写入分别为（10,67,371,178；12,48,371,167）。所有条件至少一个“重复生产非 founder”，shuffle 6/80k 有两个；**共享前史不是独立证据**。满占用含 pending 仍显著，但**不是能量预算**；复制覆盖有时下降，**不是新继承的证明**。
- **裁决（REPORTED）**：**无“保留的生产性递归积累”的直接证据**；同 founder、限时程、共享引擎；不对最优容量/寿命/能量充分性作一般断言。下一步：整体考察资源/寿命/组织交互与结构边界，**不调出生数**，基座冻结，**不升级阶梯**。
- **可复用入口（受限）**：README 要求“**CORE+四 DATA 解压到同目录**”，再 `xargs -a jobs.txt -n4 -P1 python run.py`、`python audit.py`。**因 DATA 卷缺失，本轮无法复算/核账本**；`missing.txt`/`run.log` 记录初次超时但 16 历史已完成。`U1_PANEL.json`（H01–H04，cut 58186、budget 100000）与 `BASELINE.json`（源/态 sha）可读。

### 3.7 NorthStar v4 — 恢复索引与治理包（Nov 30，**非直接实验证据**）

- **身份/定位**：`ASM_NorthStar_Recovery_Pack_v4/`（22 文件）。自述：截至 2026-11-30 的“恢复索引与科研治理包”，**不复制原始实验数据、不替代原始归档、不证明摘要数字均经本轮复算**。**必须与直接实验原件分账**。
- **北极星与阶梯（REPORTED）**：总目标=同一冻结基座、同一自然谱系中，历史形成的有效机制能实际执行并产生任务级可区分功能、其加工结果因果参与后继机制形成、新机制再执行再参与、并跨生命周期传递/表达，在真实资源账本下持续生产、自然改变可达生成空间。最高待过关口=**第九阶“持续递归机制积累”**（未通过）；**第十阶“开放演化”**（未通过）。
- **本批恢复的关键结论（REPORTED，取自 `11_`/`13_`/`18_`）**：
  - **B39T 有限域 L4 通过**：单次外部历史输入差异在相同未来输入下改变真实 READS/WRITES 关系及写入后材料值（Dynamic 15,360/15,360 配对轨迹至少一次实际写入效应差异；长程 5,898,240 共同未来步入账）。**不证明**任务功能优势、机制复制、递归积累或开放演化。
  - **CEG2 C2-E**：不同类型第三机制形成的严格局部因果阳性（见 §3.3）；**断点**：C2-F 显示 post-C 态冻结 CEG2 图中唯一读 X1 的 `LOAD1` 从未在程序中出现，X1→LOAD1 后继路线穷尽阻断（182 可达态/1,560 保持边/78 改 X1 边，无 LOAD1）；C2-G 人工注入 reader 只是构造充分性，非自然形成。
  - **D127 自然六代**：TTL564 P2-T 影子配置、单 D108 founder、768 条预冻结三脉冲历史、1800 tick，观察单池六代自然 BIRTH；55 条结果盲选→52 个不同新原生态；5 个干预见证改 BIRTH 计数。**边界**：非 TTL340 严格 P1、单 founder、外部脉冲、出生数≠功能优势。
  - **D225-v11I**：184 个自然单次生产后代；552 个单字符替代中 154 再次 ALLOC，但**无新分配子代写入、无第二次出生**。
  - **数学边界**：B28T 证三分区循环重标号 C3 为严格转移同余、15-trit 同步对角子空间严格不变，并**否决有限 q/拓扑摘要的闭合充分性**；B32T 唯一终端 SCC 3,745,477（15-trit 对角空间）；B33T {甲乙丙} 8,176,410（56.9828%）；B34T {甲乙丙丁} 10,356,327（72.1750%）。均限于指定有限输入字母表的对角子空间，**不证明**完整 45-trit 非对角闭合、任意 Unicode 或自主组织。
  - **D7-J**：预装四环位点/三标记/时钟/局部邻接/XOR 接触/独立供给；18,432 态、36,864 边、3,072 条 12 步历史、16,212 人工切点反事实；Dynamic 下 5,460 次来源依赖路由变化、3,180 次同目标输出变化。**局部来源依赖**，非新有效机制；Dynamic/Fixed 总消耗不同（15,876 vs 15,312），非能量匹配优劣；**不纳入正式基座**。
- **L567 源码与 EGC1 关系（`16_`，REPORTED）**：L567 每节点 92 trit（`mem[0:48]` 状态区、`mem[48:92]` 44-trit 程序区、11 条 4-trit 指令；`isa.py` 从 `mem[48+4*pc:52+4*pc]` 取指；`WRITE self` 可写回程序区；`ALLOC/BIRTH` 建并封存 92-trit 子代）。故 L567 **早已具备**可写程序内容→实际取指→跨代携带路径；EGC1 是独立工程诊断（多预分配记录/外部端口/预定调用调度），**不替换 L567、不批准新基座、不称 L567 首次获得可写程序原语**。
- **当前科研经理裁决（`17_`，REPORTED）**：L567 优先且冻结；不换基座、不启新架构；第九/十阶均未通过；下一步优先 L567 全程序来源—功能身份审查→D128（资源匹配的任务级功能与历史因果，出生数只作次要结果）。
- **可复用入口**：本包是索引；实际实验入口见各原包。`05_档案登记总表.csv`（133 条）、`14_/20_` 清单给出原始包名与重复关系，可作定位索引（本仓未复制 CSV，仅 md 摘取）。

---

## 4. 跨包关键因果反证与“不可拼接”清单（供 A 综合）

以下为各包**自身**给出的边界/反证（REPORTED），是本批最有价值的“避免重复与避免夸大”材料：

1. **B26T**：内容能改拓扑带并形成闭环，但**不等于**自主发明元法则、功能组织稳定保持、等载荷优势、载体自主复制或开放演化；T 翻转次数**不是**验收指标（`off` 对照也大量翻转）。
2. **CEG2 C**：有限因果复用阳性成立；但生成指令**不是**独立存储、普遍可调用的机制，源态是历史切态、非空白自发，无外部字符通道。
3. **CEG2 E**：不同类型第三机制形成成立，但全部落在**非终端 SCC 139**，**到不了** 25 个终端生产性 SCC ⇒ 非全供给闭合的持续运行；仅 8 源态、2,484 是路径/资源组合。
4. **CEG2 C2-F/G（NorthStar 摘要）**：C 产物 X1 在冻结图中**无 LOAD1 读回**；人工注入 reader 只是**构造充分性**，非自然路径解决。
5. **L2-K**：联合能力矩阵的**可达扩展**是诊断，**不是**匹配输入/有界资源因果检验；边际矩阵复用未独立重算；扩展超时无完整证书；**不主张递归因果或持续积累**。
6. **M52-B**：一次性零干预可改 T/rule 且原生动力学恢复；但 T/rule **同时**在状态律拓扑与 48-trit 哈希门中，本干预**未分离**通路；两条后缀**未频率匹配**（仅 tape 内有效）；诊断出生非自然证据；无功能改善/递归积累证明。
7. **M53-A**：容量/TTL/序列的有限自然配置完成并两两账本审计；**无保留的生产性递归积累直接证据**；“满占用”非能量预算、“复制覆盖下降”非新继承；共享前史非独立样本；同 founder、限时程。
8. **NorthStar**：B39T 只到有限域 L4；D127 六代是 TTL564 影子、单 founder、外部脉冲；D225-v11I 无第二次出生；B33/B34 数学只覆盖对角子空间；D7-J 预装架构、不纳入基座。**不同基座/实验/世界的阳性不得拼成一条虚假因果链**。

> 综合含义（**结构性提示，不作裁决**）：现有证据已分别建立“历史改后继加工条件”（B39T L4）、“既有功能参与另一机制形成”（CEG2 C）、“不同类型第三机制形成”（CEG2 E）三条**关键因果边**；但**同一冻结基座、同一自然谱系**中“加工结果→后继机制→再形成→资源闭合持续生产→跨生命周期表达”的**联合命题**仍未在任一包中通过。A 的知识表应把这三条边与联合缺口分开登记。

---

## 5. 可复用程序入口汇总（复算所需，本轮未执行）

| 包 | 入口 | 依赖/注意 |
|---|---|---|
| B26T | `python run_b26t.py && python audit_b26t.py` | 仅标准库；结果 `RESULTS.json`/`AUDIT.json` |
| CEG2 C | `python run.py; python build_witness.py; python audit.py` | NetworkX；先校验 `SHA256SUMS.txt` |
| CEG2 E | `python run.py; python audit.py` | 需内嵌 C2-D 上游 ZIP（已在包内） |
| L2-K | `python run.py; python audit.py`；扩展另见 §3.4 | numpy；扩展需 g++/OpenMP；超时日志保留 |
| M52-B | `python run_b.py 0 inherited; python run_b.py 1 inherited; python audit_b.py` | 先校验 `SHA256SUMS_B.txt`；两 tape 在包内 |
| M53-A | `xargs -a jobs.txt -n4 -P1 python run.py; python audit.py` | **必需 CORE+四 DATA 同目录；DATA 缺失，本轮不可跑** |
| NorthStar | 无实验入口（索引/治理） | 用 `05_/14_/20_` 清单定位原包 |

---

## 6. `originals/` 摘取清单（少量原文，保留原名/hash/来源）

`originals/` 共 41 个文件（284 KB），逐文件 sha256 见 `originals/SHA256SUMS`（`sha256sum -c` 全 OK）。均为**小文本报告/协议/审计摘要**，未复制大 `RESULTS.json`、`CAUSAL_LEDGER.jsonl`、引擎源码或嵌套 ZIP。子目录与来源 ZIP 对应：

| 子目录 | 来源 ZIP（sha256） | 摘取文件 |
|---|---|---|
| `B26T/` | B26T（`2d5f7ed5…`） | REPORT.md, README.md, AUDIT.json, SHA256SUMS.txt |
| `CEG2_C/` | C2-C（`d35a89b6…`） | REPORT.md, PROTOCOL.md, UPSTREAM_REPORT.md, MANIFEST.md, AUDIT.json |
| `CEG2_E/` | C2-E（`d4b6b86b…`） | REPORT.md, PROTOCOL.md, MANIFEST.md, AUDIT.json |
| `L2_K/` | L2-K v2（`93a463e6…`） | REPORT.md, REPORT_EXTENSION.md, PROTOCOL.md, README.md, AUDIT.json |
| `M52B/` | M52-B（`c449cd62…`） | REPORT_B.md, PROTOCOL_B.md, README_B.md, RESULTS_B.json |
| `M53A_CORE/` | M53-A CORE（`8a7f822d…`） | REPORT.md, README.md, PROTOCOL.md, AUDIT.json, BASELINE.json, missing.txt |
| `NorthStar_v4/` | NorthStar v4（`1f8c6ecd…`） | README_先读我.md + 01/02/03/04/06/09/10/11/13/16/17/18 结论与裁决 |

许可：均为本项目历史科研归档内部件，随本仓存储；保留原始文件名与来源哈希，未改内容。

---

## 7. 诚实边界（保持 OPEN）

- 本件是**索引与最小原文摘取**，**不是**对历史实验的复算或再认证；所有科学数字为 REPORTED。
- 未构建/加载引擎，未 step/fetch/恢复/反事实，未重跑任何历史程序；未搜索网络；未解压核验嵌套上游 ZIP。
- **M52-D 缺失**（重复内容规则校准不完整）；**M53-A 仅 CORE**（DATA 卷缺失，账本不可核）；B/G14、G14-H7/V2-R、B28T/B29T 精确名未知且未取得，未猜造。
- NorthStar 是**索引/治理包，非直接证据**，已与直接原件分账。
- 不修改 CURRENT/HANDOFF；不合并 PR；不启动 WN1；不开发新平台；不写重复分析报告。
- A 据本件综合后自行决定“一个真正新增的机器发展任务”；本件不预设该决定。

---

## 8. 复算 / 校验（只读，零机器拍）

```bash
cd /root/chatgpt_asm/artifacts/U1_FUTURE_STATE_CLOSURE/knowledge_recovery/originals
sha256sum -c SHA256SUMS                              # 41 文件，逐项 OK
# 外层 7 ZIP（源归档，位于 /tmp/asm_sync，未入库）：
cd /tmp/asm_sync && sha256sum \
  ASM_B26T_writable_topology_band.zip \
  ASM_E3_D6_C2_C_CEG2_causal_reuse_complete_v1.zip \
  ASM_E3_D6_C2_E_CEG2_distinct_mechanism_complete_v1.zip \
  ASM_E3_D6_C2_L2_K_joint_organization_complete_v2.zip \
  ASM_NorthStar_Recovery_Pack_v4.zip \
  ASM_RC16_M52B_selector_rule_joint_causality_complete_v1.zip \
  ASM_RC16_M53A_joint_conditions_complete_CORE_v1.zip
# 期望值与 §2.1 表逐字一致；任一不符即视为归档身份变化。
```
