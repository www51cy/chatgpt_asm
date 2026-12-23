# ASM 项目科研推演网络（PROJECT_MAP · 审阅草稿 v0.3）

> **对象契约**：类型=科研推演导航（审阅草稿）；初衷=保持从唯一初始初衷到当前的真实科研生长逻辑；职责=根问题、重大节点、E/D/I/N 关系与逻辑断点；边界=不记录日常流水、不替代 CURRENT 裁决或原始证据；维护/验收见 [GOVERNANCE.md](GOVERNANCE.md#root-object-contract)。

> 科学初衷 → 问题展开 → 证据/反证 → 构造约束 → 实际继承 → 后继问题。
>
> 整理日期：2026-12-22；2026-12-23 派生修订（BR-W 内部组合链与证据边界）。这是派生导航，不是新的章程、科研裁决、运行协议或机器科学验收。唯一当前裁决仍为 [CURRENT](CURRENT.md)，遵循 [CHARTER](CHARTER.md)、[AGENTS](AGENTS.md)、[GOVERNANCE](GOVERNANCE.md)；旧文件的历史状态不得覆盖最新裁决。

## 0. 如何读这张地图

本地图的「因果」首先是**科研问题为何产生、结果为何改变下一选择的推演关系**，不是声称不同实验的状态天然连接。区分四种边：

- **E（展开）**：父问题逻辑上产生子问题；此推演分类是本稿整理，不等于当年就有同名节点。
- **D（裁决）**：原件明确说因某发现、缺口或反证采取下一行动；有历史决定或交接依据。
- **I（继承）**：同一原件、源码、数学或真实前像实际成为下一构造/验收输入；须指出传递物，不能只引用报告。
- **N（自然历程）**：仅在同一冻结法则、同一完整起点及连续真实演化内成立；不同候选/干预臂/切点不连 N 边。

先读下文科研发生史，再查附录登记；维护时以 [GOVERNANCE 的地图初衷](GOVERNANCE.md#root-object-contract) 为准。每条新研究的初衷应由可辨认的前期事实、反证或未解问题产生；无法确认发生关系就保留断点。节点是科学问题而非人员、文件或任务编号。结果状态沿用仓库原裁决；REPORTED 表示历史线索，OPEN 表示不能确认。以下标示的「实测」「独立审计」均指**所链接原件的记录**，不是本轮重新运行机器。阅读文本规格、源代码、结果 JSON、矩阵 CSV、清单和既有审计不等价于逐原始压缩段重算；本轮零新增机器拍。


## 1. 唯一根：为何要建立这台机器？

**ROOT**。从固定基础元法则出发，考察机器能否自行形成、保持、复用和重组实际有效的加工机制，使历史加工改变后继生成条件，最终达到开放进化。规则降为内容，最终研究规则的规则；不给机器预装演化方向或目标功能，不把外部工程人员形成的成果当机器的内生积累。

- 最早能直接读取的仓库章程：[v0.1，97043546，2026-12-07](https://github.com/www51cy/chatgpt_asm/blob/970435465a0422643b663fc0fdfc96d4f3b22540/CHARTER.md)；其[同提交 CURRENT](https://github.com/www51cy/chatgpt_asm/blob/970435465a0422643b663fc0fdfc96d4f3b22540/CURRENT.md)已记载第九阶段攻关及早先 U1、L567、NL54 依赖，故**这不是项目最早实验的时间起点**。
- [v0.2，65bdb05f](https://github.com/www51cy/chatgpt_asm/blob/65bdb05f3ec9e588afcc73c017df8f38ad43d903/CHARTER.md)进一步明确工程优先、真实机器为中心、后验数学反馈工程；不是突然放弃数学。
- [v0.3，b034fe9c](https://github.com/www51cy/chatgpt_asm/blob/b034fe9cf4708bb62629f38e46c55a79dc405cdd/CHARTER.md)与[开放边界定向增补](design/D01_D02_OPEN_ENVIRONMENT_AMENDMENT.md)澄清：完整外部输入能力必须保留，内容可以持续进入或按冻结协议缺席，时间/工作/资源分别记账。内生世界充分形成后可以不依赖每拍外部内容，但不等于脱离全部物理资源或重复自循环。此为委方明确的目标修订，非已经观察到内生世界。

### 科研不是从现成架构开始的

下面按已能回查的研究发生过程阅读。前段有实质档案断裂，不能将后来的科学阶梯、D01–D09 或现在的 92 格反推成最初方案。每个转折的重点是前一步实际发生了什么、事实为何提出新问题、哪些构造/认识进入下一轮；不将所有问题假定为唯一必然的后继。

```mermaid
flowchart TD
 R["唯一初始初衷（ROOT）"]
 R -. "首次立项原件待查：GAP-01" .-> Z["H01：Z3/729共同数学起点"]
 Z --> W["BR-W：最小历史可分辨构件"]
 Z -. "外部史料 REPORTED" .-> A["ASM：独立研究线"]
 A -. "早期ISA设计原件缺失：GAP-11" .-> H["U1：48内容＋44程序统一地址"]
 W -. "参考资产，非继承或当前授权" .-> REF["未来迭代可检验的结构参考"]
 H --> B["H02：恢复G14-J/U1，L567独立对照"]
 B --> O["H03：真实执行、观察和恢复"]
 B --> F["H04：材料保持不等于功能保持"]
 O --> M["H05/H06：未来状态闭包、关系和生产组织"]
 F --> M
 M --> P["H07/H08/H09：整合真实端口、资源、旧新功能"]
 P --> X["H10：局部阳性不能保证整机保持，§230反证"]
 X --> D["D01–D09：先前事实综合为详细设计"]
 D --> L["L01–L03：长程计算与权威历史工程"]
 L --> N["N01：I08独立自然轨迹"]
 N --> E["W11：资源、执行恢复仍不能产生后生首填；EOF消亡"]
 E --> U["U01–U08：实际前像转成关系、整机与历史；旧能力丢失反证"]
 D --> U
 U --> C["U09：保37增2，限定工程PASS"]
 C --> K["U10：69 offer 超固定信用，反证后停止"]
```

这是研究发生过程的概览；实线为正文所述研究问题展开或实际证据反馈，**不是**一条机器N自然历史。虚线表示尚未确认的历史发生关系或仅供未来验证的参考；详细分支、回流、反证、边型和原件见下文及附录。

## 2. 阶段一：先查明这台机器实际做了什么，以及何谓有效机制

### 2.1 恢复历史基础与选择研究基座（H01 → H02；Q1–Q3）

| 节点 / 父问题 | 当时初衷、结果、分支及回流 | 原件及边界 |
|---|---|---|
| H01 / ROOT | 历史中探索局部代数、状态决定读取、内容与拓扑反馈、规则材料遗传及生产。先有历史研究，后有本仓库科学体系；不能把其起因、具体顺序、版本亲子关系凭现有标题补齐。 | [CURRENT §3](CURRENT.md)；[早期固定入口](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md)。G14-H/H5/H6/H7、G14-V2-R、M6c16-A、B26T–29T、B56T–60T、M52/M53、CEG、RC15/16 均按原记载边界，部分 REPORTED。 |
| H02 / H01 | 先恢复实际机器版本与运行语义，才能判断科学证据属于谁。原 v0.2 仍以 L567 为优先自然基座，U1 负责计算结构审查；2026-12-07 裁决 U1 为唯一主动研究基座，停止无科学增量的双基座统一 CLI/CSV/检查点调度，L567 独立冻结为对照。不是 L567 被删除，也不是 U1 是其已认证自然后代。 | [旧CURRENT 顶部明确裁决](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md)、[基座身份](bases/README.md)、[E1源码审计](engineering/audits/U1_E1_SOURCE_AUDIT.md)。U1 G14J historical-bootstrap-path-b，source pin 510d1520f；L567/D222/G1-C4 另立 profile。D02 记载两者共享历史局部律/状态/池；固定树比较核实两者 constants、fairpool、input_domain、isa、law、node、pool、state 八个同名历史核心模块 Git Blob 一致，但 L567 G1 与 U1 BootstrapPool 的门写、控制、资源配置不同。共享源码不证明版本发生顺序或自然祖先关系。 |

### 2.1.1 最小单元到 92 格：已证结构与尚未确认的发生史（H01）

**问题与构造的关系表：从差异核心到 92 格（首行为跨支线 E 型解释，不是历史 D/I 边）**

早期设计选择及其触发关系均按 A 的外部考古 REPORTED；现存 BR-W 只能说明其自身边界，不能证明该边界实际触发了 ASM 45 格设计。后续各行的工程理由是待原件复核的历史线索。表中历史名称「45 态」「48 态」等指材料三进制位数，不指状态空间大小。

| 前序事实/反证（来源） | 不能继续的因果缺口 | 设计回应 | 数量为何如此 | 结果与边界 |
|---|---|---|---|---|
| BR-W 差异见证：真实分叉+汇合后两历史状态可分辨；B-box 下 `n=2` 无见证、`n=3` 有见证（[SPEC](bases/MINIMAL_UNIT/SPEC.md)） | 只有单个局部状态与一次读出，不能容纳多材料/工作区/控制与可执行程序；无法检验历史能否进入后继加工 | ASM 独立线建立可执行状态机：CHAR-1 `C21+W21+R+M+a=45`；另一个 `sector45` 分支 `3×(7+7)+3T=45`（外部源 `urd_lab/asm`，REPORTED） | 直接保留 UTF-8 字节整数时需要 21 个三进制位（不是 Unicode 标量独立编码的最小位数；稠密编码只需 13 位），其宽字符作用是后成解释（`3^20=3,486,784,401 < 4,103,061,439 < 3^21`）；两套 21 位阵列+3 控制位，或三节 7+7+3 路由位，都是设计分配 | 只说明有限可执行载体，不等于记忆/功能积累；两分支不混成一条自然谱系 |
| 45 态结构已能执行字符输入/工作/控制，但规则仍不是可写状态（`CHAR1_DETAILED_DESIGN.md`、`sector45.py`） | 规则不能由机器自身历史加工、保持、再消费；无法落实“规则成为内容” | B54–B58 加 3 个规则位：`45+3=48`（B53T–B58T 审计，REPORTED） | 已有 3 个局部节，每节 1 个规则 trit；这是研究者设计新增，不是数学必然或演化产物 | 48 态可写规则带出现有限传播，但审计确认无 R→R 直接复制、无独立实例/后继；科学墙仍在 |
| 48 态仍不能执行一段机器程序并复制自身程序材料（B61T/B62T，REPORTED） | 没有程序带，无法把“构造/复制/封存”作为可执行内容；也没有可遗传程序材料 | B62T 加 12 个程序位：`48+12=60`，6 条 2-trit 指令（ALLOC/READ/WRITE/NEXT/SEAL/HALT） | 6 类基本操作各 2 trit；复制循环覆盖 0..59，含程序自身 12 格 | 程序可自复制，但构造期 ASM 时钟暂停，无同钟并发/资源竞争/状态条件控制 |
| B63–B70 加并发、TTL、容量与检测后，暴露 6 指令 ISA 边界：无状态谓词分支、通用 arg、自写/提交回滚（B70T 审计，REPORTED） | 程序不能根据可读状态条件跳转或按通用参数写程序带，检测—提交—回滚只能外部做 | B71T 重设计 ISA：`K=9, W=4, N=48+9×4=84`；9 类 opcode 含 TEST/JZ/JMP、WRITE self/child，通用 arg 0..8（B71T 源码自述 `engineered general branching VM`，REPORTED） | 9 个 opcode 需要 2 trit（`3^2=9`），arg 0..8 需要 2 trit，故每条 4 trit；9 个槽位刚好容纳分支测试程序 | 获得通用状态条件控制和自写能力；仍缺任意格间接寻址/逐格代码写来源，B71T 未独立审计 |
| B71T 可分支自写，但程序不能通用寻址任意格并追溯代码写入来源（B72T 源码，REPORTED） | 无法源定向修复任意代码格、无法以指针测试状态/程序格并记录代码来源 | B72T 重设计 ISA：`K=11, W=4, N=48+11×4=92`；增加间接指针、指针处 TEST 和通用修复-复制程序（B72T 源码自述 `Engineered ISA, no spontaneous origin claim`） | 所记载的参考程序使用 11 个指令槽实现 TEST/PTR/WRITE self/JMP/PTRREST/ALLOC/READ/WRITE child/NEXT/SEAL/HALT；`11×4=44` 程序位 + `48` 内容位 = `92`；48 内容保持原局部律作用域，44 程序单独可读写 | B74T 继承 B72T 92 位并冻结；B71T–B73T 原始包/独立审计未入本仓，当前仅外部会话转录 REPORTED；不是自然演化，也不能证明 11/44 是最小唯一解 |

**表的功能解释（历史因果仍待原件）**：按现有外部记录，92 格的工程布局是围绕“差异可保存/读出 → 规则成为可写状态 → 程序可复制/条件控制 → 通用寻址与来源记录”这些前序缺口逐次增加的**研究者工程 ISA 设计**，不是从最小单元自然演化出来的唯一结构。B71T–B73T 原始包与独立审计缺失前，连续谱系结论停在 GAP-11。

**最早初衷如何收缩到最小单元（历史线索 + 已复算事实）**。[外部谱系核查](design/MINIMAL_UNIT_TO_92.md)保留 2026-09-07 的原始问题记录、D3/D24–D30 排除链、D282 意图重锚 H→Q→future realizability→H' 与 L4-B 线索，均为 REPORTED；原始立项、逐轮裁决和 §145–149 原文未取得（GAP-01/11）。其可检验的后继问题是：历史若要影响未来，必须先有可区分的差异，怎样排除只记最后事件的伪记忆？[BR-W 工程规格](bases/MINIMAL_UNIT/SPEC.md)正式将此写成分叉/汇合后的历史可分辨谓词；[来源](bases/MINIMAL_UNIT/PROVENANCE.md)、[Cell规格](bases/MINIMAL_UNIT/docs/CELL_SPEC_v1.0.md)和[源码](bases/MINIMAL_UNIT/brw/cell.py)可核验三态、二元输入、729规则对及36双置换强规则。[前次独立审计](science/PROJECT_GOVERNANCE/GROWTH_V03_AUDIT.md)36文件Blob、35项SHA、17项自检、124项脚本检查、8项独立见证复算通过：B-box下通过A1+N1′的11个二状态候选基底无见证、三状态两步有见证、放宽密度后二状态有40对。它只证明给定谓词及边界下的工程能力，不证明自然记忆、生产、递归积累或一般不可能性。

**实际分叉及下一问题**。外部谱系核查记载 ASM 首提交 2ae6159ee（2026-11-09）共享 Z3/729 但不导入 BR-W，后续多单元、递归及 UTF-8 研究另立（REPORTED）。这里存在共同数学参考，而非已证代码继承；最小单元源码不能推出 U1 92格或自然后代。上表保存 45→48→60→84→92 的具体功能缺口及设计回应；B71–B73 原始包、规则带与源提交审计仍缺。各外部路径、提交号、原始转录、L5 再入限定边界详见 [谱系核查原件](design/MINIMAL_UNIT_TO_92.md)，不在地图复制。早期历史因果不得因构造理由合理而升级为事实。

**早期探索的不同方向（REPORTED；不排序）**。[CURRENT §3](CURRENT.md) 记载 G14-H/H5/H6/H7、G14-V2-R、M6c16-A 研究局部代数、状态决定读取、历史进入加工及动力学等价；B26T–29T 探索45态可写T和内容/拓扑反馈，隔离后拓扑差异不独立保持；B56T–60T 探索48态规则带候选及人为复制的有限传递。M52/M53 有资源增加不保证发展、访问失联等线索。由这些线索可提出回查问题：为什么单有材料和拓扑差异不足以保持后继能力？但未取得足够原件确认哪一次试验直接产生下一次、45态如何转到48态或其是否为同一分支。CEG/RC、L567等历史也不能因编号或任务名相邻就认作谱系。

**本仓可核实的完整机器结构**。[E1 源码审计](engineering/audits/U1_E1_SOURCE_AUDIT.md) 记录对 G14-J historical-bootstrap-path-b 源码、M6c16-A 和 G14-V2-R 归档的验证：96个共有源文件字节相同；M6c16-A 数学试验仅覆盖48三进制内容格，不覆盖整机ISA、门提交、TTL和保护，不能把它误当作历史上更早的48格完整机器。已恢复的 G14-J 完整单元为：

- 48个内容格 = 3段×14普通内容格 + 3选择格 T + 3规则格 r；
- 44个程序格 = 11个指令字×4个三进制格；
- 两者共同组成92格，程序材料能被真实执行；T3归档根的44程序格初始为零；通用内容驱动门会以48格状态参与计算，写入92格地址域。

每一14格局部节为7格cell和7格neighbourhood，三个T选择供体/路由，三个规则格随状态更新。后来的[widened律源码](bases/U1/G14J/source/asm_core/law.py) 让三节分别读取7位三进制窗口（共21位），因此覆盖完整UTF-8标量整数域；历史律只读低七位，不能倒称完整宽字符能力是最初三节布局的已证动机。[原始程序带常量](bases/U1/G14J/source/asm_core/_bootstrap/constants.py) 明确布局来自 archived rule tape，[ISA源码](bases/U1/G14J/source/asm_core/_bootstrap/isa.py) 确认两组三进制位分别编码 op 与 arg；11条指令是实际归档容量，不是数学最小性定理。三段局部状态、选择/规则材料以及程序执行被统一为92地址，并由D04继承为参考布局。具体证据与约束见 [MINIMAL_UNIT_TO_92](design/MINIMAL_UNIT_TO_92.md) 与 [U1下次迭代原则](design/U1_NEXT_ITERATION_PRINCIPLES.md)。

这些是可回查的布局/行为事实与后来的功能说明，**不是**“为何最初选14、3、11或44”的历史证明。当前[D02物理](design/D02_PHYSICS.md)也明确48+44、节点数、固定地址和三段几何并非需求公理；不可把当前结构当根本初衷或替它补造早期动机。GAP-11 专门保存这一缺口。[E1审计](engineering/audits/U1_E1_SOURCE_AUDIT.md)所列 NorthStar Recovery Pack、G14-H/H5/H6/H7、M6c16-A、G14-V2-R 是回查原始模型与决定的入口，尚未在本轮恢复其全部原件。

**92格机器之后产生的真实新问题**：E1恢复了92格矩阵、真实执行阶段、运行时与关系/账本；归档 T3 首生及指定检查点恢复获得限定核验。这使研究能够问“原程序/内容被填写后是否真的由后继消费、参与下一次生产”，而非只问填了多少格。H02选择U1为主动基座、L567冻结为独立对照的裁决先保证机器身份明确；随后 H03 的观察恢复工作和 H04 的实际功能判别形成两条互补支线。此处仍不主张92格是由 L567 自然演化而来的。

### 2.1.2 BR-W 最小单元内部科研链与组合能力边界（2026-12-23 派生修订）

本节补入 `bases/MINIMAL_UNIT/MANIFEST.md` 记录的最小单元内部研究链，作为 H01 的历史资产与逻辑分组；它不把 BR-W 画成 U1 的自然祖先，也不把 MANIFEST 摘要升级为本轮独立复算事实。`DOCUMENTED` 仅表示当前仓库快照有可读规格/代码/测试；`REPORTED` 表示只有 MANIFEST 记录、对应原件/脚本/审计未随快照收入仓库。

| 科研资产 | MANIFEST 记载的研究问题/结果 | 当前仓库证据状态与边界 |
|---|---|---|
| BRW1 最小单元代数与历史差异 | Z3/729 规则对、36 条强规则、差异见证；参考 Cell 的有限历史保持/读出 | `SPEC.md`、`CELL_SPEC_v1.0.md`、代码与测试在快照；限参考 Formation/数学能力，不主张自然记忆或载体 |
| BRW2 组合代数与网络 Formation | ⊕/⊗ 基础组合、网络聚合/anchor/seed 动态赋值 | `SUBSTRATE_COMPOSITION_SPEC_v1.1.md`、`NETWORK_FORMATION_v0.1/0.2/0.3.md` 在快照；Formation-only，未物化整机 |
| BRW3 行为分型与时序刻画 | 36 强规则形成行为分型、单器件时序行为资料 | 时序规格在快照可读；完整行为分型探针/审计原件未入快照，相关计数按 MANIFEST REPORTED |
| BRW4 任务诱导组合 | 任务判据、分区互补性、任务特异配对，不是单纯容量增加 | 原件已恢复至 `artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/docs/TASK_INDUCED_MINIMAL_COMPOSITION_v0.1.md`；任务数值未本轮独立重算 |
| BRW5 计算单元闭包与 2-node 能力边界 | 联合能力 672 对；L=4 全部二元函数 65,536、2-node 可解 5,390、不可解 60,146 | 原件已恢复至 `artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/docs/COMPUTATIONAL_UNIT_CLOSURE_PROBE_v0.1.md`；独立重算确认 L3 50/256/0、L4 52/5390/60146、B1 配对 672（见恢复包结果 JSON）；仅为结构必要性材料 |
| BRW6 子令集与程序组合 | 26 类子令；程序组合终态 26/26、严格贯穿 20/26 | 原件与审计已恢复至 `artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/docs/PROGRAM_COMPOSITION_FORMATION_v0.1.md`；多跳程序组合数值未本轮独立重放 |

**边界与断点**：以上为有限域 Formation/任务证据，未证明自写回、生产、递归积累、自然选择或开放进化；BR-W 与 U1/L567 仅为共同数学起点或工程参考，不是已证谱系。历史 STOP-G 与范围限制继续有效，不因补图或恢复文档而自动解除。核心原件已恢复到 `artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/` 并做有限计数复核；仍缺历史探针脚本、未全量独立重放，且“组合能力到机器内生形成/消费/重组”的桥接仍登记为 GAP-12/GAP-13；在具体命题预注册前不执行新机器/Formation/自然计算。

### 2.2 四个相互反馈的研究问题

| 节点 / 来源 | 为什么展开 | 实际资产、反证与去向 |
|---|---|---|
| H03 观察/恢复 / H02（E） | 不知道真实执行链、完整状态及断点是否等价，就无法作可靠因果比较。 | [E1–E5S](engineering/README.md)：92 格=48内容+44程序的只读矩阵、完整运行/关系/账本、JSON及CSV检查点、实际阶段观察与增量记录。E5 160000拍原profile见真实门写/复活与TTL释放，观察配对；非通用MRO验证。E5S4 长历史增长，E5S5/S6 外置历史需未来闭包。回流 H05、D04和D05，不作自然演化证据。 |
| H04 继承/功能因果 / H02（E） | 历史生产、程序差异和跨代读写能否证明实际功能保留？ | [NL54-R](artifacts/NL54R/REPORT.md)复算310万自然拍、133出生、一致的27读写链；源出生值连续保持0/27；49次无改值读取实际曾同值重写。P11非加性和背景依赖；整格必要与首次READ值必要分离。 [R2](artifacts/NL54R2/REPORT.md)实际内容→状态律→门→JUMP PC 局部中介，撤销局部变化不必消除生产。故需要区别材料、版本、功能、总效应。 |
| H05 历史进入未来有效状态 / H03,H04（E） | 既要保留真正影响未来的历史，又不能让观察账本变成物理；出生后父代仍可能写子，不能只在出生时判功能身份。 | [R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md)、[R5B交接](artifacts/NL54R5B/HANDOFF.md)记录21臂240072拍、材料总作用限定阳性、指定READ单独生产效应限定阴性；联合端口未证，停止UID41局部路线。继而[R6审计](science/NL54R6/AUDIT.md)检验生产周期关系生命周期，派生恢复历史不能冒充原NL53身份。 [未来闭包数学](mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)及[详细裁决](decisions/U1_FUTURE_STATE_CLOSURE.md)：充分投影、可达性、父代生后写、允许输入语言与输出契约；局部条件定理非全域闭包。 |
| H06 关系与组织 / H04,H05（E） | 如果材料值不是机制，什么才构成可生产、可再次形成的加工组织？ | [E5-S9](artifacts/E5S9/REPORT.md)关系经材料激活、新关系再影响门和加工，仍无持续递归生产；T3诊断非默认自然轨迹。 [B组织发展原则](mathematics/U1_ORGANIZATION_DEVELOPMENT_PRINCIPLES.md)把真实读、写、生成、组合端口与共同可达作为约束，区别关系图与物理消费者。后续实际候选验收以原生事件/矩阵/检查点为输入。 |

历史控制支线（H03→H06）：§52 人工槽合同不等于自然；§53 E6 实际164/81 fetch超额、checker FAIL，§54 GATE-FIX 门禁仍FAIL；§55/56 WN1两版均BLOCKED（不是自然阴性）。§57转有限数学而非再次修门禁；§58将先验消重、真实消费者、事实反馈工程、一次授权有界停止登记为 RM1–RM4。 [AGENTS历史协议](AGENTS.md)、[CURRENT §2–6](CURRENT.md)、[详细裁决](decisions/U1_FUTURE_STATE_CLOSURE.md)。这是管理/工程方法的纠偏，不是机器自身积累。

### 2.3 从局部作用到整体生产：为何不断出现新构造？（H06→H07→H08→H09）

下列分组依实际问题与关键决定组织，不将每个小节当独立实验；全部节号入口见 [D08历史资产索引](design/D08_EVIDENCE_INDEX.md)、[完整前期锚点](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md)及[§1–57历史页](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md)。

| 节点（来源） | 科学目的而非任务名 | 关键结果与对下一构造的约束 |
|---|---|---|
| H07（H06，§60–132） | 将关系生成、保留、调度、供值及生产组合为真实端口，验证旧生产能否兼容新增组织。 | §60工程有限PASS、自然继承FAIL；§62/63自写组合自然入口BLOCKED；§66–74接力及双消费者、§75起候选试验、§76–96组织联合和出生兼容。 [§94裁决](decisions/U1_BIRTH_COMPATIBILITY_GATE_SCREEN.md)明确门提案、程序变化、取指、消费须分账。 [§98裁决](decisions/U1_RULE_CARRY_SCIENTIFIC_POSITION.md)跨代规则材料能改变后继执行，但未证明生产功能。§99–132生产覆盖、来源、控制、资源、事务组合的具体结果见CURRENT同号；不能把同类材料接力组成9b。 |
| H08（H07，§133–176） | 将已有效的局部构造整体放进固定原始开局，让新旧生产组织真正共存、再生产；发现资源与消费的循环依赖。 | §133候选26246拍七原生出生、308程序格真实来源，整合原有生产不等于新独立功能积累。§138同历史供[§153](CURRENT.md)重建6→7→8→9组织链，9a有限见证；后继不消费。§146–149尝试驻留回收与材料边，真供值落到缺席子体，74/74写软失败，[§150](decisions/U1_RESIDENT_SUCCESSOR_ADMISSION_150.md)关闭此族并要求真实写端、目标端口、消费者。§154将资源Q、历史贡献H、程序交付G_P分解；[§155](artifacts/U1_FUTURE_STATE_CLOSURE/recursive_delivery_work/RESULT155.md)实际从真实末写编译步长51、首交6程序格但不出生。§157完成92格；§159真实写端跨代表达；§160实际NO_RESOURCE_HANDOFF：先有子才可认证、先认证才可释放，关闭。§161重新整合原始开局，[§163](artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/RESULT163.md)事实26246拍与两反事实证明步长撤销无出生、关闭路由仍出生但后继WRITE表达5→0。两者不是同一功能。 |
| H08b（H08 的进一步检验，§165–176） | 在相同自然候选内验证后续实际再消费、资源交接、生产角色共同可达。 | [§171原始开局](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/RESULT171.md)及[谱系数据](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/lineage171.json)：同一固定候选 8→9→10→12→13，步长51→47→85→31前三个实际用于后继生产，四角色真实表达；最后61次ALLOC全拒绝，31未消费。这是同一固定候选内部连续的历史记录；§170干预是构造输入，不属于该自然历程。地图不在不同问题节点间补造 N 边。§172资源开放时已失去写端，§173终点90/92未出生；故资源、供值、完成不能孤立调。§174–176零拍提取角色/来源约束，不冒充新整机验收。 |
| H09（H08，§177–216） | 从已见真实材料贡献推进到旧功能与新功能因果并存、后代自身生成新的规则。 | §177–191多次材料跨覆盖、联合供值/匹配消费、新关系重表达及环境对照，局部因果阳性而整机继承有阴性（部分原件未齐）。§192–194匹配撤销、同历史出生交互+1；[§195](artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/RESULT195.md)14出生保持、后代比较影响真实写出并再授予，但16/44出生程序改变、旧后续分配/消费丢失，拒绝候选，不能以出生替代旧功能。§197–200比较新形成与兼容，§200原始68488拍14出生及旧账本保持、替代分支0消费，保留作为独立对照并关闭异址触发/同义码/指定地址修补。§201–216回归原生程序自写、生成器而非专用解释器；局部形成/共同生产反事实阳性，持续再表达未证。 |
| H10（H09，§217–230） | 为什么大量局部有效候选仍不能形成继承发展的整体？从真实生产与失败回提数学。 | §217将真实同源供值映射成 m=Ar (GF(3))，固定归属下秩/同组差限制，不是动态可达性；§218–222跨历史因果综合反证静态角色、数值模型并区分竞争、消费；§223–226祖先组合授予/反馈/联合还原产生有限作用，但未来有效组织保持失败；§227固定独立资源域无接口反证（资源可分区不等于组织可分解），§228固定单标量精确保旧输出与新值表达冲突；§229/230共同响应候选，§230原始开局完整49152/68488拍，旧出生11→6、仅2完整匹配，新增响应无跨代再形成，进程中止且封存前缀已有保持反证，关闭剩余额度。均见[前期固定CURRENT](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md)。 |

**H10→D01–D09（整理为E；历史裁决见原件）**：项目负责人批准将§1–230作为需求探索与科研资产，转系统详细设计，不是重开第二个研究目标。当前欠缺不是更多同类局部证明，而是同一固定机器中的形成、有效消费、旧新共同生产和持续递归。证据范围仍9a有界，9b/10未过；不可把上述多版本及多臂拼接为同一自然谱系。

## 3. 阶段二：把科学事实转成一致的物理、数学、机器及验收

**D01–D09不是九条平行研究主线。** 它们在 ROOT/Q1–Q6 下是一条综合工程反馈链。设计以前期资产为约束、实际实施反向检验设计，不能用后续候选的工程PASS倒填设计及科学门。

| 节点 / 依赖 | 初衷、明确输入与产物 | 现有边界 |
|---|---|---|
| D01 / ROOT,H10 | [需求](design/D01_REQUIREMENTS.md)：17项R、目的/非目标/科学验收；开放增补将外部内容与资源分开。 | 基线接受，增补独立复审待。 |
| D02 / D01,H02,H10 | [物理](design/D02_PHYSICS.md)：实际U1/L567/§200/230身份；开放条件、三态物质、时间、转换及资源。宽字符法继承，完整Unicode 1,112,064标量；不以截断替代。 | 基线接受，有界代数分离与全域编码不是每条自然轨迹分离证明。 |
| D03 / D02,H05,H06,H10 | [数学合同](design/D03_MATHEMATICS.md)：状态、实际关系、历史贡献、因果与递归验收；条件证明及反证。 | 21项修订回归，有验收假阳性纠偏；不得用证书名字替代实际来源。 |
| D04 / D02,D03,H03,H10 | [整机规范](design/D04_CURRENT_SPEC.md)、[架构演进](design/D04_ARCHITECTURE.md)：实际§200原始根、宽字符、生命周期、GATE、资源及执行。空程序无法靠自身已有WRITE启动，恢复普通内容驱动材料的通用门写；AGE释放及程序实际变化恢复执行；共享加工端口、统一阶段、有限临时空间。不保护指定UID/格/功能。 | 历史v0.1–v0.3与v0.4须分开；设计及参考机只有有限独立接受，完整成本/合法Q等义务未整体关闭。 |
| D05 / D04,H03,H05 | [统一接口](design/D05_INTERFACE.md)：权威计算/观察独立确认，发布、回收、可信恢复；以完整未来相关状态接续，不把观察当物理。 | 详细设计与实际局部实现不等于独立外部部署、全程生产及所有故障验收。 |
| D06/D07 / D03,D04,D05,Q3–Q6 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md)：自然生产链、角色、来源与消费、旧新联合贡献及递归扩张；分别判生产成功、功能保持、真正积累。 | 验收设计形成，科学门不能由工程或合成通过替代。 |
| D08 / H10,D01（后续各设计补充） | [追溯索引](design/D08_EVIDENCE_INDEX.md)：230节定位、真实Blob、需求→设计→实现→验收；[整体门](design/D04_SYSTEM_ACCEPTANCE_MATRIX.json)。 | 原索引230节中228标题定位、2编号候选路径定位、157节带编号资产；INDEX_ONLY_NOT_AUDITED，非科研历史的完整推演或逐项验收。 |
| D09 / D01–D08 | [集成设计](design/D09_INTEGRATION_DESIGN.md)：8模块、四次交付、验收分配。 [D三项增量复审](science/D04_ARCHITECTURE/REVIEW_SYSTEM_INCREMENT.md)绑定be71a85f，缺证误通过、合法状态/成本细化、观察恢复问题的限定设计阻断解除，允许A进入交付1。 | 既有实施有限结果保留；G1–G6、I1/I2/S门未整体关闭。 |

### 3.1 D09长程工程支线（D09→L01→L02→L03）

**为什么这条支线存在？** 若机器不能在资源限定、权威历史和可信恢复下真实连续计算，任何递归研究都被宿主和证据边界截断，而不是由机器科学事实裁决。四次集成交付后，新问题实际由多槽、多拍、性能、历史增长与中断产生：

| 节点 | 结果导致的下一问题与实际继承 |
|---|---|
| L01 / D09 | [D09交付索引](artifacts/README.md)：四次限定装配后单槽/单拍不足；M1合成三槽四拍68单元，继承权威观察。M2常驻以同M1原68单元、227操作和140回执对照，95.576→13.394秒，[M2原件](artifacts/D09_M2/RESULT.md)；完整发布尾恢复等故障推动M2-T/T2及M3增量认证；保留原物理和权威身份。 |
| L02 / L01 | M3同域认证限定接受→M4固定64拍→M5固定128拍，[M5交接](artifacts/D09_M5_ORIGIN128/HANDOFF.md)绑定080a0adf限定接受；停止重复128拍。实际历史与存储膨胀促成[M6集约历史](artifacts/D09_M6_PACK16/README.md)，继承M5终点、16拍/组密封、原件逻辑关联不变；密封字节身份不能由逻辑预知，转M7动态发布、活动尾恢复。 |
| L03 / L02 | [M7动态发布交接](artifacts/D09_M7_DYNAMIC_PUBLICATION/HANDOFF.md)、[M7-T接续](artifacts/D09_M7_TAIL_ADMISSION_PREREG/HANDOFF.md)：独立权威、发布回收、实际中断及活动尾接续须保持同根与原回执；恢复故障不能换身份或回退补跑。经过I06/I07/I08与F4限域合成验收，[I08预注册](artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/RESULT.md)继承D04 479B核心状态、3×512B驻留历史及新根；初时runner限4352而阻断自然推进，[派生运行器冻结](artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/RESULT.md)零自然拍，经后续授权才启自然历程。 |

L01–L03回流到 Q3–Q5的是**可执行、可观察、可复算的实验能力**，不把M2性能、M5单元数、M7发布恢复当作机器自然机制。M2–M7子分支的完整失败/恢复序链可从各HANDOFF/AUDIT继续展开，本稿未认证每份外置包。

### 3.2 I08 原始开局自然研究（N01，来源 L03 + D04/D06）

**初衷**：统一固定物理从原始开局而非选定后继、修改检查点启动；观察自然生产、后续功能表达、资源与寿命下的再次生产。I08有独立冻结身份，不能与§171、§200和U1-R拼成同一 N 边。

[N01 全轨迹交接](artifacts/D09_I08_ORIGIN144/HANDOFF.md) → W01–W17/EOF（同一冻结根/词带/身份及连续发布前锚的节点内部自然历程；不在研究问题之间登记 N 边）：

| 自然历程中的问题 | 记录的事实、反证及因此产生的后续问题 |
|---|---|
| 首次组织能否出现？ | 首生2242拍；真实首填与出生体取指及自改，后续须问是否持续使用与实际参与生产。 |
| W02–W06：后生是否保持、改造及消费程序？ | 真实自改READ曾复用；W03同值WRITE非材料新增；W06控制变化造成重复调度，虽有实际控制作用，不等于生产性递归。 |
| W05–W10：是否只是资源阻碍？ | 出生体多次ALLOC前像容量满；W10创始40000拍到期，待生子78/92随其释放，已出生后继保留；40885拍后继真正分配新子0/92。自然资源机会成立，下一问题是是否有真实写端和供值。 |
| W11：释放资源+执行恢复是否足够？ | [实际联合反证](artifacts/D09_I08_ORIGIN144/science_inheritance/W11_POSTALLOC_DECISION.md)、[机器结果](artifacts/D09_I08_ORIGIN144/science_inheritance/W11_POSTALLOC_VERIFIED.json)：实际40885至42242拍的新子合法存在，15次后生取指均HALT，14次由真实GATE恢复，而子始终0/92。A∧E∧R不充分推出生产性首填（限定该实际历程，非全域不可能）。 |
| W12–EOF：环境内容是否可重新恢复组织？ | 42242拍发生自然消亡，之后持续26246拍/446175空驻留记录至EOF；固定空驻留集合不变量，不是整个状态停止或所有机器必消亡。全史68488拍、1164297原子单元、4281原始段；累计1出生、170首填、17514后生取指、1266成功WRITE；无第二代完整出生或生产性首填。[EOF验收](artifacts/D09_I08_ORIGIN144/science_inheritance/EOF_FINAL_ACCEPTANCE.json)、[276格终点矩阵](artifacts/D09_I08_ORIGIN144/science_inheritance/EOF_TERMINAL_MATRIX.csv)。 |

D 于2026-12-22给出[EOF独立审计](science/D09_I08_ORIGIN144_EOF/AUDIT.md)：本地136 PASS、0 FAIL，外部出处40 LIMITED、8项归档异常不改变本地结论；A接受**限定结项**，不重跑、不补跑、不拼接、不重新打开自然运行授权。这条自然支线关闭是有效科学进展：资源可用、执行恢复和程序变化并不保证后继生产，须研究旧功能保持及内生重新表达。该反证不要求人为加资源、改HALT或保护指定地址。

## 4. 阶段三：关系驱动候选 U1-R——反证如何转成实际机器？

### U01 / N01（I）及 D02/D03/D04（E）

不是从头设计一个任意关系图，也不是冻结物理直接升级。以上一轨迹的真实材料、合法绑定、控制与供值失败为输入，研究能否让关系由普通材料内生成立且被真实加工消费。依据[U1-R R0来源锁](artifacts/U1_R_R0/source_pins.json)，实际取 I08 的W11数据提交493d6e8015536c65fffbd2505391e71cd0be3d91及20段5440记录（含原成功操作与停产前像），不重跑I08。**这条边是 I，不是 N。**

| 节点 / 父 | 展开初衷 | 原件实证、拒绝条件与下一边 |
|---|---|---|
| U02 R0 / U01 | 将数据操作改写为从真实材料推导的关系，核对实际原语、真实守卫及作用。 | [R0交接](artifacts/U1_R_R0/HANDOFF.md)、[原始结果](artifacts/U1_R_R0/result.json)：82旧单关系投影及7软失败核验，273变化WRITE；读写冲突一概拒绝导致旧首填0/2，停产前像4/15首填。保留原语，拒绝保守冲突策略作为整机。 |
| U03 R1 / U02 | 读同快照、同值写并集、异值竞争整事务拒绝，使可并行关系不被误排斥。 | [R1实算](artifacts/U1_R_R1/RESULT.md)：97切点×3轮=291；旧首填2/2、W11 15/15，但每个只有一格增长，完整槽投影仅15/82，p0/r0共享竞争。实际前轮自产地址/供值回置改变后轮首填。保留组合数学，拒绝目前完整控制替代。 |
| U04 G0 / U03,D04 | 局部原语不是整机；统一状态边界、真实输入/AGE/GATE、资源、关系。 | [G0协议](artifacts/U1_R_G0/HANDOFF.md)、[结果](artifacts/U1_R_G0/RESULT.md)：INPUT/GATE/AGE相位投影及实际两次释放复核；20历史FINISH前像×两profile×8=320工程拍。compat 11程序窗、unified 23材料窗；后者旧终点LIVE总数9的对照变为0（跨独立窗口汇总），取消PC/扩大解释域不自动提高持续加工。非完整D04等价。 |
| U05 G0A / U04 | 明确状态、物理、关系、资源、整机转换与观察非干扰；减少结构混乱而不偷改法则。 | [ARCH0交接](artifacts/U1_R_ARCH0/HANDOFF.md)、[继承](bases/U1-R/INHERITANCE.md)；同物理分解、320记录回归。结构整合不是科学进步。 |
| U06 G1 / U05 | 全窗无条件扫描已被反证；使前拍真实材料差异成为下拍关系成立条件。 | [G1实算](artifacts/U1_R_G1/RESULT.md)：历史H为上一轮关系推导前槽投影，当前X为INPUT/AGE/GATE后状态，非空写关系按读支撑与X/H差分交集激活，H'=X，入完整检查点。320拍、320历史置同干预、46合法回置，供值回置改变首填。统一窗仍无LIVE，旧首填有丢失，历史激活不是充分条件。 |
| U07 UNIFIED / U02–U06,D09 | 委方要求统一一台整机，在同一核直接继承原语、组合、相位、H与权威连续性，而不是并行造R2/G2。 | [唯一交接](artifacts/U1_R_UNIFIED/HANDOFF.md)、[当前单一源码](bases/U1-R/README.md)：唯一 `u1r.step`/`World`，原G0/G1各320拍、366因果、548宽字符、独立根320回归保持。旧目录已删除、[固定删除前提交](https://github.com/www51cy/chatgpt_asm/tree/38577b24f293277aa5e8b9b217251dde58411b5c/bases/U1-R)可恢复。物理和观察/收据/存储身份分列。归档能力实际继承，不自动确认旧journal。 |
| U08 现行内核纠偏 / U07 | 既保留原数据路径及运行身份，又让真实新形成的关系得到公平竞争、消费和实际生产。 | [closure](artifacts/U1_R_UNIFIED/CLOSURE_RESULT.md)：双端口直接替换旧首填19→13，丢7签名，拒绝；[remaining](artifacts/U1_R_UNIFIED/REMAINING_RESULT.md)接入既有SHA48算术ROM并验证，单独读端激活19/19旧首填保持但统一LIVE仍0，仅实际改值竞争丢旧签名；[anchor](artifacts/U1_R_UNIFIED/ANCHOR_RESULT.md)原字保持LIVE0→10但丢3旧签名，拒绝。工程侧可信动态锚、真实事件流、独立本地权威重演/归档恢复等实际回归保留；完整D05外部部署未验收。 |
| U09 formation_trial / U08,D04 | 从真实丢失的三首填前像，而非目标地址，提取解码保持、真实GATE来源形成、完整请求先竞争及STOPPED→LIVE资格。 | [形成结果](artifacts/U1_R_UNIFIED/FORMATION_RESULT.md)、[实际集成JSON](artifacts/U1_R_UNIFIED/formation_integration_result.json)、[因果原件](artifacts/U1_R_UNIFIED/formation_causality_result.json)：七负臂拒绝，固定候选40×8旧保19增1；留出20段的后切点保18增1。共享内核私有试验共600拍保37增2、两组统一LIVE0→2；两新增首填真实来源撤除/供值修改/恢复。来自同一原生段不同切点，不是独立自然谱系。 [独立D审计](science/U1_R_UNIFIED/FORMATION_AUDIT.md)绑定6aba104a，23/23清单项吻合、默认step语义保持，限定PASS。 |
| U10 / U09（当前坐标，成本尝试停止） | 验证候选是否能在固定合法物理、控制及资源内保持旧功能与新形成资格。 | [成本反证](artifacts/U1_R_UNIFIED/FORMATION_COST_RESULT.md)：69 offer 需求55847 > GRANT53248，实际拒绝；600/280/320旧回归保持。不声称成本/Q闭合；完整微动作与scratch精化、独立谱系前像仍待证。停止并交A裁决，不替换公开法则、不启动自然运行。 |

### 4.1 统一候选的实际继承落点（跨层核查；并非每行都是登记 I 边）

| 上游资产 | 已有具体落点 | 还不等于什么 |
|---|---|---|
| 冻结U1/§200/D04宽字符及内容形成、AGE | [现行物理](bases/U1-R/PHYSICS.md)、[共享转换源码](bases/U1-R/src/u1r/transition.py)，G0相位回归和B01–B09实际SHA48 ROM核对 | 完整旧ISA控制等价、所有全域成本已证 |
| R0真实读写与R1同快照组合 | [关系实现](bases/U1-R/src/u1r/relations.py)，保留实际读足迹与合成守卫 | 所有控制和独立绑定已形成 |
| G1差分历史；未来闭包作为研究约束 | [U1-R数学](bases/U1-R/MATHEMATICS.md)，H进入World/checkpoint、关系前件相交及匹配回置 | 完整未来等价或自然出现H新功能 |
| D05/I08实际历史与回执教训 | 单一内核连续性/外部journal，真实事件、动态锚、恢复与归档回归（U08） | 物理成本下降、完整外部独立权威、长程自然验收 |
| I08后生停产反证 + U08保持反证 | U09 真实形成资格及竞争先行，保37旧首填、两新增因果首填 | 不同机制身份、跨代共同生产、第二递归周期或开放演化 |

源码入口唯一不代表所有科学义务已完成。R0/R1/G0/G0A/G1 删除的是当前重复实现，不删除历史反证；其历史相位/结果和复算源身份必须从对应提交恢复。

### U09 的结果怎样产生 U10，以及 U10 的实际反证

U08 已出现反证：简单替换读写路径和仅保持原字活性可能丢失真实旧首填；单独读端激活虽保19/19却未改善统一LIVE。U09 因此从三个丢失的首填前像提取形成资格，而不是指定下一次试验的目标地址。结果是在600工程拍中保留37个旧首填并增加2个，有实际来源撤除、供值修改和恢复见证；但两个新增来自同一原生段的不同切点。独立D仅签限定工程PASS，且128/offer仍是费用抽象，不是真实完整控制和资源成本，完整Q及独立谱系前像未闭合。由此才提出 U10 的新问题：**在保持已验证旧加工行为和新形成资格的同时，这个构造能否在完整合法资源/控制状态下真实成立，而非依靠抽象额度？** 若不能成立，是候选的有意义反证；不能凭旧首填或工程活性宣布自然能力积累。独立谱系前像仍待证，新自然运行并未授权。依据[形成结果](artifacts/U1_R_UNIFIED/FORMATION_RESULT.md)、[独立审计](science/U1_R_UNIFIED/FORMATION_AUDIT.md)、[CURRENT](CURRENT.md)。

U10 已实际触及该问题的反证：合法三 LIVE、全零92格、unified、U+0000 输入产生69 offer；base45920、fixed612、compare9315，所需55847 > 固定53248，实际 CREDIT_REJECT，超过2599。去掉128/offer预留只需47015，测试阈值55846/55847分别拒绝/提交，明确隔离抽象预留边界；旧600/280/320回归保持。这否定当前费用核算的全合法域相容性，不证明固定信用下任何实际精化都不可能。A 裁决 STOP_AT_COUNTEREXAMPLE，保留完整Q、消费及独立谱系前像 OPEN，不提高GRANT、不修改公开法则、不启动自然运行。[成本结果](artifacts/U1_R_UNIFIED/FORMATION_COST_RESULT.md)、[实际JSON](artifacts/U1_R_UNIFIED/formation_cost_result.json)、[最新交接](artifacts/U1_R_UNIFIED/HANDOFF.md)。

### 4.2 基础组合综合节点 S01（2026-12-23）

S01 为 OPEN 综合节点：其综合对象、约束与待预注册的 Q-GAP13-5 详见 [A 综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md)；其直接证据索引为 [BRW1–BRW6 资产链](bases/MINIMAL_UNIT/MANIFEST.md)、[R5B](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md)、[未来闭包](mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)、[§159](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_writer_handoff/RESULT159.md)、[§178](artifacts/U1_FUTURE_STATE_CLOSURE/productive_contribution_carry/RESULT178.md)、[§180](artifacts/U1_FUTURE_STATE_CLOSURE/product_feedback_consumer/RESULT180.md)、[Q-GAP13-4a](artifacts/U1_R_UNIFIED/gap13_361_367/RESULT.md)、[Q-GAP13-5a 单关系核验](artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/RESULT.md)、[Q-GAP13-5a 集合级组合 v2](artifacts/U1_R_UNIFIED/gap13_5a_combination_sets/RESULT.md)、[四层组合综合](decisions/A_Q_GAP13_5A_AUDIT_AND_LAYERED_SYNTHESIS.md)、[AUD-73—77 审查及集合综合](decisions/A_Q_GAP13_5A_AUDIT73_77_AND_SET_COMBINATION.md)、[AUD-78—82 输出/替代/合法域综合](decisions/A_Q_GAP13_5A_AUDIT78_82_AND_COMBINATION_OUTPUT.md)、[基础组合综合及 P1 预注册](decisions/A_Q_GAP13_5_BASE_COMBINATION_SYNTHESIS_PREREG.md) 与 [AUD-88—93 与 BC-1 构造约束](decisions/A_Q_GAP13_5_BASE_COMBINATION_CONSTRUCTION.md)。新增综合约束：贡献层用 **C0—C3**（接受；独立状态贡献（关系整行与字段 p 分列，且以合法 \(A_Q(S)\) 为前提）；后继加工条件贡献；功能/组织贡献），与组合来源 L0—L3 分开；F1 仅逐字段值域并集不产新值（不排除多字段整体组合创新），F2 后继条件经合法状态/history delta 等路径，F3 同 union writes 下 accepted 关系身份/多重性被后继完整状态擦除（18 keep-one 同状态见证）。support family 修正为子集成员 \(K\in\mathcal S_f(R)\)，非法子集单列不作阴性；互补核心最小区分替代供值/冗余。固定 64 条中单关系严格 C1=11、集合级替代供值=18（140 keep-one臂一致）、no-op=35；3 条局部状态输出差、1 条首填终值差（6137，R0/首填 `[1,4,1]` vs `[1,4,0]`），无功能互补核心/旧F保持/C3。P1 已因 AUD-91/92/93 暂停撤回首填因果/功能/构造主张（不申请执行）；AUD-94—98 修正：F3 仅同完整状态未来等价/信息擦除，不推出必须新增状态或现有 92 格无法内隐组合；support family/最小支持核心属分析层，不预装为机器状态；非空互补要求存在合法可比较臂，非法子集单列；旧 F 具体化为工程回归 + Q-GAP13-2a 1040 状态×12 探针旧 K/Y/D 域（定义见 [AUD-94—98 修正](decisions/A_Q_GAP13_5_F3_SCOPE_AND_BC_DIRECTIONS.md) 与 [MC-1 最小单元构造](decisions/A_Q_GAP13_5_MINIMAL_UNIT_CONSTRUCTION_MC1.md)、[MC-1 结果](artifacts/U1_R_UNIFIED/base_combination_construction/RESULT.md)、[MC-2 原生反馈](decisions/A_Q_GAP13_5_MC2_NATIVE_FEEDBACK.md)、[MC-2 结果](artifacts/U1_R_UNIFIED/native_feedback_mc2/RESULT.md)、[MC-2→U1-R桥接](decisions/A_Q_GAP13_5_MC2_U1R_PHYSICAL_BRIDGE.md)、[桥接结果](artifacts/U1_R_UNIFIED/u1r_bridge/RESULT.md)、[SC-1构造](decisions/A_Q_GAP13_5_SEQUENTIAL_CARRY_SC1.md)、[SC-1结果](artifacts/U1_R_UNIFIED/sequential_carry_sc1/RESULT.md)、[CF-1构造](decisions/A_Q_GAP13_5_COMPOSITION_FORMING_CF1.md)、[CF-1结果](artifacts/U1_R_UNIFIED/composition_forming_cf1/RESULT.md)）。基础研究按 A 状态内隐组合/B 组合规律调整/C 仅经必要性证明的状态承载扩展三方向并列审查，不预设实现或增加状态；均未实现/运行。MC-1 有限数学构造已实际生成：从 T8@L4 穷举 C_min=4 推导至少 2 个 3 态最小单元（单强单元 0/36，两单元联合容量 9），36² 规则对中 96 可行（72 保留旧 T1 端口），显式规则对/解码/16词见证实现，可达8联合状态且不存关系/支持身份；仅有限数学构造，非 U1-R 候选/自然证据。 MC-2 已构造联合状态原生反馈：同一9状态两单元，转移内计算 D=[(h1,h2)=(2,1)] 并据此对后继状态施加耦合 K（交换(0,0)/(0,2)），无新增状态、无外部解码器驱动；9/9可达，L4 16词 T1/T8 保持16/16，轨迹在0111/1101分歧，1011 形成 D→D 再入循环并可重复消费；MC-1 JSON补齐96/72规则对清单。仍仅有限数学构造，AUD-107 U1-R 物理映射未建；未改U1-R/未运行。 已将 MC-2 要求与 U1-R 实际物理做只读映射：`gate_one` SHA48条件写/归档active gate（G1 22/form46 old≠new）、`derive`多字段守卫与条件写、`_compose_derived`冲突/no-op合并、`evolve_history` history=X/delta/reads∩delta 反馈、`input_one`固定1283-op微程序；确认原生条件写/合并/历史反馈原语类存在，但无任意S3置换映射、无K同构/无MC-2嵌入；形成 U1R-BRIDGE-1 版本化候选/有限命题入口，不硬编码D/K、不先增状态。 SC-1 已实际构造 Carry(C,U,tap)：像素级内部 tap 进入新单元而不改旧投影；MC-2 pair→c3(D)→c4(h3)两级：容量27/81、可达18/36，旧T1/T8 L4 16/16保持，关tap对照归零，1001轨迹D→h3→h4；作为下一步 U1R-BRIDGE-1 的数学组合算子，未映射U1-R/未运行。 CF-1 进一步把组合关系本身状态化：r由pair加工结果D写入并跨拍保留，route=r_old∧D使形成与消费分拍；状态54/自然可达26/no-form9/preformed18，旧T1/T8 16/16、pair投影52/52，L4五词形成r而h3仍0，011只形成r不路由、预置r同词得h3=1、011000再次D经r使h3=1/no-form为0；仅加r状态位、不增第五单元。SC-1 AUD-121非零初态对照修复。仍为有限数学构造，未映射U1-R/未运行。节点只登记关系，不复制 CURRENT/HANDOFF/裁决全文；不证明新机制、自然谱系或运行授权。

## 5. 当前科学位置与为何是这一步

- 1–6：历史局部形成/加工/遗传/联合证据；7–8：有界因果作用及生产性复用，不能升为同一自然历史的全局因果闭合。
- 9a：已有同历史有限生产组织递归见证与有限因果贡献；I08独立自然轨迹消亡反证保留。U1-R formation 的工程阳性及 U10 成本反证均不改变科学坐标。
- 9b：**未通过**。尚无同一固定自然历史中可辨别的旧A保持且参与新B形成、A/B共同真实生产、后继再保留和形成不同贡献的持续证书。
- 10：**未通过**；开放进化及内生世界是研究目标。不得用出生量、活跃数、同值保持、缓存/工程扩展、更多人工组织替代。

当前唯一地图坐标仍为 U10（CURRENT_MAP_NODE 保持，且是唯一 IN_PROGRESS 节点），但 2026-12-23 A 方向澄清明确：U10 的成本/Q 问题是当前必要工程约束，不是唯一长期科研前沿；本次成本尝试已停止在合法反例，不表示继续执行已获授权。H01 下新登记的 BRW1–BRW6 是 OPEN/REPORTED 的历史组合资产链，最小单元组合方向在完成必要原件核对和精确预注册前不构成新任务或机器/自然授权。GAP-12/13 保存原件缺口与组合能力到内生加工的断点；独立谱系前像仍待证，新自然运行未授权。

## 5.1 后形成的全局问题坐标（回顾性整理）

这些 Q1–Q6 帮助把当前事实放回科学阶梯，不是项目开始时已经决定的六条研究任务；E 边说明逻辑依赖，不声称原始历史依它们的顺序发生。D01–D09 也只在 H10 后形成综合设计，区别于早期探索。

六个问题的初衷、逻辑依赖与对应阶梯统一登记在下方节点 Q1–Q6，不再维护第二份相同表格。

## 6. 逻辑断点（请审查，不用虚构历史填满图）

<!-- MAP_GAPS_BEGIN -->
| ID | 哪条边未完全确认 | 缺什么 / 如何消除不确定性 |
|---|---|---|
| GAP-01 | ROOT → H01 最早研究缘起 | v0.1已处于阶段9；仓库章程不能证明项目最早初衷的演变。外部源记忆提供 2026-09-07 原始问题、D3/D24–D30→D282 排除链、2026-09-10 D282 意图重锚与 L4-B 线索（REPORTED；原始 D 线各件未入本仓，§145–149 未完整保留）。更早原始立项与逐轮裁决原件仍缺，不能把源记忆回顾当作已独立复核的完整起点。 |
| GAP-02 | G14/B/M/CEG/RC等历史支线间真实来路与回流 | CURRENT §3为部分原件未复得的历史线索；尤其45态、48态候选及CEG/L567/U1边界。原始报告、输入、代码及干预证据不足不能把早期主线排序为事实。 |
| GAP-03 | L567 → U1 历史机器能力发展 | 已确认主动基座变更裁决而非科学自然继承；需更早D222/D225及U1精确构造比较才能确认具体能力传递。L567保留独立对照，禁止人为画成自然父子。 |
| GAP-04 | §1–230 每一重大分支的父节点、实际采用及淘汰归因 | D08 230行是定位非逐条审计；167、196仅编号资产定位；§181–191及其他某些原件缺档/部分验收状态须按原件复核。§60–132等本稿按问题归组，不声称恢复每一节的独立历史动机。需按实际依赖拆分有决策价值的分叉；不是重新跑230个实验。 |
| GAP-05 | §200/§230等历史对照 → D04的逐项实际选择 | [D08索引](design/D08_EVIDENCE_INDEX.md)及D02/D04规定了具体源码和证据输入；§229/230补档Blob一致不等于逐原件独立复算。须按实际D08设计决定及所需原始件验证每个跨层转换；当前未重新解压远端所有账本。 |
| GAP-06 | D09全部子里程碑与外部部署 → I08权威连续性 | 已有主要交付、M2/M5/M6/M7及I08交接；本稿未逐件验收所有外置CORE、全部M7子阶段、I06/I07迁移及实际受审提交差异。保留既有局部接受与未关闭I门，不给全链PASS。 |
| GAP-07 | I08 EOF外部出处及归档身份 | D独立本地136 PASS 与外部40 LIMITED、8异常原样保留；需按AUDIT指定artifact ZIP、run/observer commit/source head/D_SUBMISSION字节核验，不能用本稿消除。无需重跑自然机器。 |
| GAP-08 | 既有设计 → U1-R完整物理与功能继承 | G0/G1当前遗留P1/R1、BRANCH/JUMP替代、真实全部消费足迹、完整D04成本/Q（U10合法69 offer反证已确认，实际微动作界未证）、D05独立部署与全自然可达仍OPEN。用实际接口与原件细化，不能以源码整合为通过。 |
| GAP-09 | formation_trial → 普遍机制积累及新自然准入 | 600拍两个新增首填同原生段不同切点；缺独立谱系前像、自然起点、真实旧新功能共同生产和第二次递归的验收。筛选JSON component_id旧输入绑定注记及HANDOFF时序为审计保留边界。固定候选不得重新挑点追指标。 |
| GAP-10 | 9b → 10 终点 | 无证明；即使未来得到有限9b阳性，持续发展、可能性空间与开放环境条件仍需单独验收。 |

| GAP-11 | 共同数学起点、ASM独立线及92格布局的真实发生关系 | BR-W构件及U1布局可核验；45→48→60→84→92构造理由见§2.1.1及[谱系核查](design/MINIMAL_UNIT_TO_92.md)，仅REPORTED。需补最早立项、D282 §145–149、B71–B73原始包与独立审计、B72/B74规则带及源历史提交，验证三节/七位/十一字/四位的实际选择与传递。保留不连续、非最小唯一解及非自然祖先边界；不阻断独立已证的冻结U1/D04基线。 |

| GAP-12 | BR-W 最小单元内部组合/行为/程序链原件的仓库完整性 | 核心六份文档及四个源中仍存在的 regen/审计脚本已从源提交逐字节恢复到 `artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/`（SHA256/SOURCE_PINS/RESTORE 记录）；仍缺历史 `/tmp` 探针脚本（列名保留，不伪造），其余历史计数未全部独立重放。GAP-12 收窄但未完全闭合；不得把恢复文本当全部独立审计通过。 |
| GAP-13 | BR-W 外部定义/Formation 组合能力 → U1-R 机器内生形成、消费与重组 | BR-W组合仅有限Formation证据；Q-GAP13-1固定归档0见证；Q-GAP13-2a完整状态观察仅作基线；Q-GAP13-3a元素级K/Y差集0（89包含/3损失，2246所有权竞争非基础律错误）；Q-GAP13-4上一拍加工结果改变下一拍关系集合（176/800 offered、161/800 activated），14首填见证归档；Q-GAP13-4a在361—367窗口分层剥离P0影响地址推进(6→1)、R0影响值序列(000111→111111)，材料剥离为定义负控，combo==all仅摘要相等；混合反事实观察，不证明新机制/组合新增/旧功能/持久组织/递归/自然。局部拆解路线收口；GAP-13 OPEN，须回R5B/F/S/未来闭包/BR-W提出具体组织命题，预注册+D准入前不计算。 |
<!-- MAP_GAPS_END -->

## 7. 地图维护

统一规范、维护触发及验收见 [GOVERNANCE 根对象契约](GOVERNANCE.md#root-object-contract)。不在此重复规范。

## 8. 地图版本与证据边界

v0.2 的原始读取、20段/5440行来源核验、EOF矩阵及审查范围保留在[上一版地图及维护记录](https://github.com/www51cy/chatgpt_asm/blob/548a649b21b193d598204484faf772ab8c64599f/PROJECT_MAP.md)；v0.3 的历史追溯、最小单元实测、路径与冻结源码身份核验见[前次独立审计](science/PROJECT_GOVERNANCE/GROWTH_V03_AUDIT.md)和[本次调整前快照](https://github.com/www51cy/chatgpt_asm/blob/06079e132ffa9f492b8632bd9ee92e8958a0a351/PROJECT_MAP.md)。本次仅核对文档、关键证据与最新成本反证，零新增目标机器拍；没有重复旧复算、恢复未知外部源或完成独立冷启动验收。历史验收状态不自动继承。

2026-12-23 本次派生修订以 `bb737a36` 为快照：补入 H01→BRW1–BRW6 的历史科研链、GAP-12/13 和 U10 非唯一主线的说明；未恢复缺失原件、未独立复算历史计数、零新增机器/自然拍，所有既有 GAP 保留，BR-W 与 U1 的未证关系保持 OPEN/REPORTED。

2026-12-23 GAP-12 恢复修订以 `36146ebc` 为快照：将必要 BR-W 文档和四个源存脚本恢复到 `artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/`，以独立脚本复核闭包计数（L3/L4 及 B1 配对），GAP-12 收窄未闭合；零新增机器/自然拍，既有证据边界与 STOP-G 保留。

2026-12-23 Q-GAP13-1 固定归档扫描以 `6307f1b3` 为快照：在 G1/formation 固定归档共239个有 activated 事件、11257 关系对中按 AUD-01/02/03/04 扫描，pair-only单格效果见证0（阴性）；仅更新GAP-13证据与当前说明，零新机器/自然拍，其他组合定义/合成律/自然桥接仍 OPEN。

2026-12-23 Q-GAP13-2a 修订以 `f2496af8` 为快照：按 AUD-01—05 分开G1/formation原生律、完整一步观测及活动/生产分类，固定归档1040状态×12探针计算，得到1028个类；完整观察含状态身份，不能作为有效功能等价或功能反证；12个size2对经v2验证仅credit不同且原始字节相等；GAP-13 OPEN，零新机器/自然拍。

2026-12-23 功能身份综合裁决以 `ce3ea6f5` 为快照：结束完整状态观察分区路线，记录旧 credit 不参与下一步成本的条件推论（保留身份/GRANT/Q），转入既有 R5B/未来闭包/BR-W分区/§159/§178/§180 证据综合；新命题预注册与独立 D 准入前不执行计算，零新机器/自然拍。

2026-12-23 形式综合框架以 `aca340f3` 为快照：定义能力签名F（固定b/W/Y的新生产输出）与历史贡献S（自然/对照有序对照+内生因果归因），列出U1→U1-R端口映射义务与AUD-14—17；Q-GAP13-3待具体预注册/D准入，零新机器/自然拍。

2026-12-23 Q-GAP13-3 组合规范以 `93910f87` 为快照：修订 Cap 为(K,Y)、加入执行结果域D、S与因果证书Cert_h分离，定义组合关系来源L0—L3与条件C1—C5；尚无有限实例/预注册/D准入，零新机器/自然拍。

2026-12-23 Q-GAP13-3a 归档搜索以 `660c2bd6` 为快照：两actor组件92对，联合独有K/Y=0、保留两单89/丢失3；无持久relation/组织ID，L2/L3再入无对象可核；GAP-13 OPEN，不扩大同搜索，零新机器/自然拍。

2026-12-23 Q-GAP13-3a 修正以 `1b8903ed` 为快照：元素级K/Y差集非C1功能判据；3损失事件完整见证与`-O` guard归档；暂停同类搜索、不先建显式组织ID；GAP-13 OPEN，零新机器/自然拍。

2026-12-23 Q-GAP13-4 以 `ff6819c7` 为快照：固定归档800相邻事件对中撤销上一拍关系写入使下一拍offered/activated关系集合分别改变176/161；仅单步局部条件证据，非C1/旧功能/持久组织；GAP-13 OPEN，零新机器/自然拍。

2026-12-23 Q-GAP13-4a 以 `006b9140` 为快照：361—367固定窗口分层剥离P0/R0/材料显示局部指针/供值/材料分工，combo==all；非新机制/递归/自然，GAP-13 OPEN，零新机器/自然拍。

2026-12-23 Q-GAP13-4a 边界修正以 `4bd1899d` 为快照：脚本强制输入SHA/精确窗口/完整actual校验；材料负控、混合观察与摘要相等边界记录；局部拆解路线收口，GAP-13 OPEN，零新机器/自然拍。

2026-12-23 S01 综合节点以 `b26226b1` 为快照：按 MAP 三核心回溯—综合—推演形成基础组合约束及Q-GAP13-5预注册目标，新增BRW4/BRW5/U09/U10→S01逻辑E边；未执行新计算，GAP-13 OPEN。

2026-12-23 S01 四层综合更新以 `5e51ad11` 为快照：Q-GAP13-5a 固定64见证经单关系/字段与 R4 重算核验，11条单关系链、53条排除；在 S01 维护 L0—L3 接受/合成状态/后继加工/功能组织区分及证据边界，不新增节点/边，GAP-13 OPEN。

2026-12-23 S01 集合组合更新以 `d3a1c264` 为快照：贡献层改名 C0—C3 以避开组合来源 L0—L3；固定64条中18条多writer组为集合级共同供值（单成员移除0状态差异、整组移除改变p/rows并杀t+2读取、keep-one成员全部恢复实际事件），11条单关系、35条no-op；不新增节点/边，GAP-13 OPEN。

2026-12-23 S01 替代/输出/合法域更新以 `d2b4570f` 为快照：集合 v2 严格门仍18/18（mismatch0），全部140 keep-one 臂与实际完整事件一致；18中3条局部状态输出差、1条局部首填材料值差（formation holdout 6137 363→365）；明确替代供值≠互补能力、固定资源边界及合法域 A_Q(S) 前置；无新节点/边，GAP-13 OPEN。

2026-12-23 S01 基础组合综合与 P1 预注册以 `5118874c` 为快照：停止归档审计修订循环；形式化 F1/F2、C0—C3、support family/互补最小核心与资源固定边界；提出首填差未来 K/Y/D 具体命题 P1（固定种子、12-token长度2输入、2拍、显式端口、负控与停止条件），待独立 D 准入、未执行；无新节点/边，GAP-13 OPEN。

2026-12-23 S01 math/BC-1 修正以 `b9dbdc52` 为快照：按 AUD-88—93 修正 support family/非法子集、F1作用域与 F2边界，新增 F3 同 union writes 下 accepted 关系身份/多重性擦除；暂停/撤回 P1 的首填因果/功能/构造申请；提出 BC-1 基础组合构造约束（同 U1-R谱系、旧F、持久支持/组织状态、任务特异核心大小≥2、资源/Q/检查点/观察/停止），未实现未运行；无新节点/边，GAP-13 OPEN。

2026-12-23 S01 F3作用域与A/B/C方向修正以 `83990e34` 为快照：接受 AUD-94—98，F3 仅状态擦除/同态未来等价，不推出必须新增组织状态；support family 属分析层不预装；非空互补最小合法判据与旧 F 保持域具体化；BC 研究改状态内隐/组合律调整/必要状态承载三方向并列，未实现未运行；无新节点/边，GAP-13 OPEN。

2026-12-23 S01 MC-1 有限构造以 `02fa167c` 为快照：实际穷举 T8@L4 C_min=4，推导两最小单元/联合容量9；96/1296可行对，显式规则对/解码/16词见证、旧端口保持、8可达状态、无身份/支持字段；仅数学构造，未映射U1-R/未运行；无新节点/边，GAP-13 OPEN。

2026-12-23 S01 MC-2 原生反馈构造以 `90a0439b` 为快照：同9态联合状态，转移内消费 D=(2,1) 并耦合 K 交换(0,0)/(0,2)，无新增状态/外部解码器；16词 T1/T8保持，0111/1101轨迹差，1011 D→D循环；MC-1 JSON补96/72规则对清单；无U1-R映射/运行，无新节点/边，GAP-13 OPEN。

2026-12-23 S01 MC-2→U1-R桥接以 `fdbf2d8f` 为快照：只读源码/归档映射确认原生gate/derive条件写、冲突/no-op合并、history=X/delta反馈、固定1283-op输入；无任意S3/K同构/嵌入；形成U1R-BRIDGE-1（不硬编码D/K，固定W/K/Y/D、旧F、资源/Q/观察、独立D准入）；无新节点/边，GAP-13 OPEN。

2026-12-23 S01 SC-1 Carry构造以 `72fa2793` 为快照：构造Carry(C,U,tap)并两级实例化（MC-2 pair→c3 tap D→c4 tap h3），容量27/81、可达18/36，旧T1/T8 L4 16/16、投影36/72保持、关tap归零、1001嵌套携带D→h3→h4；MC2/bridge输入读前SHA预校验；有限数学，无U1-R映射/运行，无新节点/边，GAP-13 OPEN。

2026-12-23 S01 CF-1 组合关系形成以 `0140347f` 为快照：state bit r由pair结果D写入并跨拍保留，route=r_old∧D；54状态/自然26可达/no-form9/preformed18，旧T1/T8 16/16、pair投影52/52，L4形成r五词h3仍0、011形成不路由 vs 预置r得h3=1、011000第二D路由h3=1/no-form0；SC-1非零初态control修正；有限数学无U1-R映射/运行，无新节点/边，GAP-13 OPEN。

## 9. 附录：可机器检查的节点和边登记

<!-- MAP_META: version=0.3; status=DRAFT; owner=A; snapshot=0140347f5605d2bf875f9f06f5a6f1fbc38480d4 -->

本地图唯一版本基线为 MAP_META 中的 snapshot（编制时的完整仓库 commit）；上文历史出处仅说明原稿来源，不参与版本判定。

前一版本[已审阅 v0.2 地图](https://github.com/www51cy/chatgpt_asm/blob/548a649b21b193d598204484faf772ab8c64599f/PROJECT_MAP.md)保留原验收标记；本次为实质修订草稿，不继承其验收状态。

登记是节点身份、问题、边及状态的唯一结构化索引；上文保留原件对应的细节与历史断点。OPEN 表示该问题尚未整体接受，不等于授权执行；DOCUMENTED 表示有文献/原件链接而非本轮独立复算。去向由出边计算，叶节点的停止/未决原因见边界；仅 U10 是当前坐标（由 CURRENT 标记确认），其本次费用精化已停止在反证。E 边仅表示整理者的问题展开；不能据此声称历史裁决/实际能力继承。N01 与 H08b 内部自然链保留在正文，不将不同候选连为 N 边。原 v0.1 完整快照：[原地图](https://github.com/www51cy/chatgpt_asm/blob/43ea7d92955b08b186c6642116537ce26c48cb1e/PROJECT_MAP.md)。

<!-- MAP_NODES_BEGIN -->
| ID | 初衷 | 输入/继承 | 结果与边界/退出原因 | 状态 | 证据等级 | 证据 |
| --- | --- | --- | --- | --- | --- | --- |
| ROOT | 固定元法则下开放进化 | 根本科学初衷 | 目标未验收 | OPEN | DOCUMENTED | [章程](CHARTER.md) |
| Q1 | 历史怎样成为可加工的物质？ | 若没有可保存、可变及可读的状态，过去无法影响未来加工。 | 科学阶梯 1–2 | OPEN | DOCUMENTED | [章程](CHARTER.md) |
| Q2 | 内容怎样成为实际加工机制？ | 值或程序字存在，不代表真实执行；须识别消费者、真实控制与生成条件。 | 科学阶梯 2–3 | OPEN | DOCUMENTED | [章程](CHARTER.md) |
| Q3 | 机制怎样参与后继形成并跨代保持？ | 遗传材料不等于遗传功能；需要实际继承、再表达、生产贡献。 | 科学阶梯 4–5 | OPEN | DOCUMENTED | [章程](CHARTER.md) |
| Q4 | 多机制怎样形成同一生产组织？ | 局部阳性相加不保证共同可达；需控制、供值、目标、资源时序共同成立。 | 科学阶梯 6–8 | OPEN | DOCUMENTED | [章程](CHARTER.md) |
| Q5 | 旧机制与新机制怎样持续递归积累？ | 仅一次联合生产或同类接力可能是替换，不是积累；需要同一自然历史内旧功能保留、新功能形成与再下一周期实际消费。 | 科学阶梯 9（9a有界；9b未过） | OPEN | DOCUMENTED | [章程](CHARTER.md) |
| Q6 | 新组织能否持续改变后续可能性空间？ | 有限递归发展是开放进化的必要研究前提，但不能据此直接认定开放进化。 | 科学阶梯 10 | NOT_REACHED | DOCUMENTED | [章程](CHARTER.md) |
| H01 | 历史差异怎样保存并可读出？可加工整机还需什么结构？ | BR-W谓词与数学事实；ASM共同数学起点及规则带来历REPORTED | BR-W限工程能力；U1的92格布局可在冻结源核验；源仓库提交号/日期及原始选择裁决为REPORTED/待查；GAP-01/GAP-02/GAP-11 | OPEN | REPORTED | [最小单元](bases/MINIMAL_UNIT/PROVENANCE.md)、[谱系核查](design/MINIMAL_UNIT_TO_92.md) |
| BRW1 | 最小单元怎样保存并读出历史差异？ | BR-W 参考快照的 Z3/729 规则与强规则代数 | 有限参考工程/数学能力；非 U1 祖先或自然记忆证明；原件/测试在快照 | OPEN | DOCUMENTED | [SPEC](bases/MINIMAL_UNIT/SPEC.md)、[CELL](bases/MINIMAL_UNIT/docs/CELL_SPEC_v1.0.md) |
| BRW2 | 最小单元怎样组合出基础关系与网络条件？ | BRW1 的 Cell/规则代数；⊕、⊗、aggregation、anchor、seed | Formation-only 规格已在快照；未物化整机，边界为设计/受限组合 | OPEN | DOCUMENTED | [组合规格](bases/MINIMAL_UNIT/docs/SUBSTRATE_COMPOSITION_SPEC_v1.1.md)、[网络v0.3](bases/MINIMAL_UNIT/docs/NETWORK_FORMATION_v0.3.md) |
| BRW3 | 强 Cell 的行为/时序身份如何区分？ | BRW1 的强规则及当前时序规格 | 时序资料在快照；完整行为分型原件仅 MANIFEST 记录，待恢复 | OPEN | REPORTED | [时序](bases/MINIMAL_UNIT/docs/TEMPORAL_BEHAVIOR_v0.1.md)、[MANIFEST](bases/MINIMAL_UNIT/MANIFEST.md) |
| BRW4 | 组合能否按任务产生单构件不具备的能力？ | BRW2 组合条件；任务判据与分区互补性 | 原件已恢复；任务数值未本轮独立重算 | OPEN | DOCUMENTED | [原件](artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/docs/TASK_INDUCED_MINIMAL_COMPOSITION_v0.1.md) |
| BRW5 | 组合能力的边界在哪里，哪些函数不可由2-node实现？ | BRW4 任务诱导组合；2-node ⊕ 共享词能力边界 | 原件已恢复；独立复算确认 L3 50/256/0、L4 52/5390/60146、B1 配对672；其余未复核 | OPEN | DOCUMENTED | [原件](artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/docs/COMPUTATIONAL_UNIT_CLOSURE_PROBE_v0.1.md)、[复算](artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/closure_verification_result.json) |
| BRW6 | 子令与程序组合能形成何种多跳能力？ | BRW2 的 PairChannel/组合结构；26类子令、程序组合 | 原件与审计已恢复；多跳程序组合数值未本轮独立重放 | OPEN | DOCUMENTED | [原件](artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/docs/PROGRAM_COMPOSITION_FORMATION_v0.1.md)、[审计](artifacts/MINIMAL_UNIT_COMPOSITION_RESTORE/docs/PROGRAM_COMPOSITION_AUDIT_v0.1.md) |
| H02 | 确定实际基座与语义 | 历史机器版本与主动基座选择 | U1冻结/L567独立；非自然后代 | OPEN | DOCUMENTED | [旧CURRENT 顶部明确裁决](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md) |
| H03 | 真实观察与恢复 | E1–E5S观察链 | 矩阵及检查点；非自然证据 | OPEN | DOCUMENTED | [E1–E5S](engineering/README.md) |
| H04 | 继承是否保持实际功能 | 历史读写及匹配干预 | 材料与功能有别 | OPEN | DOCUMENTED | [NL54-R](artifacts/NL54R/REPORT.md) |
| H05 | 历史如何进入未来状态 | 真实状态及父代生后写 | 条件闭包，非全域 | OPEN | DOCUMENTED | [R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md) |
| H06 | 真实关系能否形成生产组织 | 材料激活及真实消费 | 局部关系并非持续递归 | OPEN | DOCUMENTED | [E5-S9](artifacts/E5S9/REPORT.md) |
| H07 | 联合端口保持旧生产 | §60–132 | 人工组合不等于自然继承 | OPEN | DOCUMENTED | [§94裁决](decisions/U1_BIRTH_COMPATIBILITY_GATE_SCREEN.md) |
| H08 | 原始开局的共同生产 | §133–176 | 资源/消费循环反证 | OPEN | DOCUMENTED | [§153](CURRENT.md) |
| H08b | 同候选后续实际消费 | §171固定候选 | 最后一步31未消费；有限自然链 | ACCEPTED_LIMITED | DOCUMENTED | [§171原始开局](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/RESULT171.md) |
| H09 | 旧新功能因果并存 | §177–216 | §195旧功能丢失；候选拒绝 | OPEN | DOCUMENTED | [§195](artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/RESULT195.md) |
| H10 | 局部有效为何不能整体继承 | §217–230 | §230保持反证；转综合设计 | OPEN | DOCUMENTED | [前期固定CURRENT](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md) |
| D01 | 根本需求与验收 | 前期证据与章程 | 基线接受；增补待复审 | ACCEPTED_LIMITED | DOCUMENTED | [需求](design/D01_REQUIREMENTS.md) |
| D02 | 统一基础物理 | 实际机器及开放条件 | 基线接受；非全域自然证明 | ACCEPTED_LIMITED | DOCUMENTED | [物理](design/D02_PHYSICS.md) |
| D03 | 数学合同 | 后验数学及反证 | 完整复审仍待 | OPEN | DOCUMENTED | [数学合同](design/D03_MATHEMATICS.md) |
| D04 | 整体机器构造 | 宽字符、GATE、AGE、执行 | 完整成本与Q未关闭 | OPEN | DOCUMENTED | [整机规范](design/D04_CURRENT_SPEC.md) |
| D05 | 统一计算接口 | 真实历史、权威观察与恢复 | 完整独立部署未验收 | OPEN | DOCUMENTED | [统一接口](design/D05_INTERFACE.md) |
| D06 | 自然组织与谱系验收 | 生产链角色及消费 | 设计非科学验收 | OPEN | DOCUMENTED | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D07 | 递归积累与开放进化验收 | 旧新联合贡献及递归扩张 | 科学门未过 | NOT_REACHED | DOCUMENTED | [D06/D07](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D08 | 资产追溯 | 230节索引及设计关系 | 仅索引，非完整审计 | OPEN | DOCUMENTED | [追溯索引](design/D08_EVIDENCE_INDEX.md) |
| D09 | 整机集成 | D01–D08设计 | 有限实施，整体门未过 | OPEN | DOCUMENTED | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| L01 | 多槽及权威计算 | M1/M2比较 | 局部工程接受 | ACCEPTED_LIMITED | DOCUMENTED | [M2](artifacts/D09_M2/RESULT.md) |
| L02 | 较长真实计算与集约历史 | M5终点、16拍密封 | 动态身份仍需处理 | ACCEPTED_LIMITED | DOCUMENTED | [M5交接](artifacts/D09_M5_ORIGIN128/HANDOFF.md) |
| L03 | 活动尾与可信接续 | M7与I08预注册 | 需固定自然开局授权 | ACCEPTED_LIMITED | DOCUMENTED | [M7动态发布交接](artifacts/D09_M7_DYNAMIC_PUBLICATION/HANDOFF.md) |
| N01 | 固定自然开局能否持续生产 | I08 W01–W17/EOF | 自然消亡；限定结项，不重跑；GAP-07 | ACCEPTED_LIMITED | DOCUMENTED | [独立D](science/D09_I08_ORIGIN144_EOF/AUDIT.md) |
| U01 | 关系驱动继承研究 | W11真实停产前像 | 独立候选，非自然后代 | OPEN | DOCUMENTED | [来源锁](artifacts/U1_R_R0/source_pins.json) |
| U02 | 实际关系原语 | R0守卫及读写 | 保留原语，拒绝保守策略 | OPEN | DOCUMENTED | [R0交接](artifacts/U1_R_R0/HANDOFF.md) |
| U03 | 关系组合 | R1同快照竞争 | 保留组合数学，拒绝完整控制替换 | OPEN | DOCUMENTED | [R1实算](artifacts/U1_R_R1/RESULT.md) |
| U04 | 关系进入整机 | G0统一相位 | unified LIVE为0 | OPEN | DOCUMENTED | [G0协议](artifacts/U1_R_G0/HANDOFF.md) |
| U05 | 整机构造分解 | G0A状态与观察 | 结构不等于科学增量 | OPEN | DOCUMENTED | [ARCH0交接](artifacts/U1_R_ARCH0/HANDOFF.md) |
| U06 | 历史差分进入激活 | G1实际材料差分 | 仍无LIVE且丢旧首填 | OPEN | DOCUMENTED | [G1实算](artifacts/U1_R_G1/RESULT.md) |
| U07 | 统一单一内核 | R0/R1/G0/G0A/G1 | 实际回归保留，旧journal不自动迁移 | OPEN | DOCUMENTED | [唯一交接](artifacts/U1_R_UNIFIED/HANDOFF.md) |
| U08 | 保旧功能并公平竞争 | 真实首填丢失反证 | 三类替换拒绝；工程回归保留 | OPEN | DOCUMENTED | [closure](artifacts/U1_R_UNIFIED/CLOSURE_RESULT.md) |
| U09 | 形成资格与竞争先行 | 真实丢失前像 | D限定工程PASS，非自然谱系 | ACCEPTED_LIMITED | DOCUMENTED | [D独立审计](science/U1_R_UNIFIED/FORMATION_AUDIT.md) |
| U10 | 真实形成资格能否在固定合法控制与资源下成立？ | U09保37增2限定工程PASS，费用抽象且非独立谱系 | 69 offer需求55847>53248，CREDIT_REJECT；本次尝试停止；完整微动作/Q、独立前像OPEN；保留当前坐标，不授权执行 | IN_PROGRESS | DOCUMENTED | [成本反证](artifacts/U1_R_UNIFIED/FORMATION_COST_RESULT.md)、[CURRENT](CURRENT.md) |
| S01 | 如何把既有最小单元组合能力、功能身份、历史消费证据与 U1-R 物理统一为可实现的基础组合约束？ | H01/BRW1–BRW6、U09/U10、SR-01、Q-GAP13-1—4b/5a/6、NL54-R5B、未来闭包、§159/§178/§180 | 已综合能力K/Y/D、历史贡献S+Cert_h；来源 L0—L3 与贡献层 C0—C3 分开（合法 A_Q 前置）：固定64条中单关系严格 C1=11、集合级替代供值=18（140 keep-one 臂一致）、no-op=35；3条局部输出差、1条首填终值差（6137 R0/首填 1 vs 0），无功能互补核心/旧F保持/C3；F1单字段值域约束、F2条件性历史路径、F3仅同完整状态未来等价/union writes擦除accepted身份（非能力不可能）；support family修正 K∈S_f、非法子集单列；非空互补需合法可比较臂；P1暂停撤回；BC研究改 A状态内隐/B组合律调整/C经证明必要的状态承载扩展，不预设支持状态；旧F含工程回归+Q-GAP13-2a 1040×12 K/Y/D域；MC-1 已由 T8@L4 C_min=4 推导两单元×3态=9联合态，96/1296可行对、72保留旧T1端口、显式16词见证、8可达状态、不存支持身份；MC-2 同9态转移内 D=(2,1) 耦合K交换(0,0)/(0,2)，无新增态/外部解码器，16词T1/T8保持、0111/1101轨迹差、1011 D再入循环；MC-1 JSON补齐96/72清单；MC-2→U1-R只读映射确认原生gate/derive条件写、冲突/no-op合并、history=X/delta反馈与固定1283-op输入，但无任意S3/K同构/嵌入证明；形成U1R-BRIDGE-1闸（候选/有限命题+D准入，不硬编码D/K）；SC-1 Carry两级pair→c3(D)→c4(h3)：27/81容量、18/36可达，旧T1/T8 16/16保持、关tap归零、1001 D→h3→h4（AUD-121非零初态control已修）；CF-1关系状态r由加工D写入保留、route=r_old∧D跨拍消费：54/26可达/no-form9/preformed18，旧端口16/16、pair投影52/52、L4形成r五词h3仍0、011只形成r、预置r同词h3=1、011000再D得h3=1/no-form0；均有限数学/只读映射，未改U1-R/未运行；GAP-13 OPEN | OPEN | DOCUMENTED | [综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md)、[R5B](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md)、[未来闭包](mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)、[§159](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_writer_handoff/RESULT159.md)、[§178](artifacts/U1_FUTURE_STATE_CLOSURE/productive_contribution_carry/RESULT178.md)、[§180](artifacts/U1_FUTURE_STATE_CLOSURE/product_feedback_consumer/RESULT180.md)、[Q-GAP13-4a](artifacts/U1_R_UNIFIED/gap13_361_367/RESULT.md)、[Q-GAP13-5a 单关系](artifacts/U1_R_UNIFIED/gap13_5a_chain_causal_check/RESULT.md)、[Q-GAP13-5a 集合组合](artifacts/U1_R_UNIFIED/gap13_5a_combination_sets/RESULT.md)、[四层综合](decisions/A_Q_GAP13_5A_AUDIT_AND_LAYERED_SYNTHESIS.md)、[AUD-73—77 集合综合](decisions/A_Q_GAP13_5A_AUDIT73_77_AND_SET_COMBINATION.md)、[AUD-78—82 输出综合](decisions/A_Q_GAP13_5A_AUDIT78_82_AND_COMBINATION_OUTPUT.md)、[基础组合综合/P1预注册](decisions/A_Q_GAP13_5_BASE_COMBINATION_SYNTHESIS_PREREG.md)、[AUD-88—93/BC-1](decisions/A_Q_GAP13_5_BASE_COMBINATION_CONSTRUCTION.md)、[AUD-94—98/F3与A-B-C方向](decisions/A_Q_GAP13_5_F3_SCOPE_AND_BC_DIRECTIONS.md)、[MC-1构造](decisions/A_Q_GAP13_5_MINIMAL_UNIT_CONSTRUCTION_MC1.md)、[MC-1结果](artifacts/U1_R_UNIFIED/base_combination_construction/RESULT.md)、[MC-2构造](decisions/A_Q_GAP13_5_MC2_NATIVE_FEEDBACK.md)、[MC-2结果](artifacts/U1_R_UNIFIED/native_feedback_mc2/RESULT.md)、[MC-2→U1-R桥接](decisions/A_Q_GAP13_5_MC2_U1R_PHYSICAL_BRIDGE.md)、[桥接结果](artifacts/U1_R_UNIFIED/u1r_bridge/RESULT.md)、[SC-1构造](decisions/A_Q_GAP13_5_SEQUENTIAL_CARRY_SC1.md)、[SC-1结果](artifacts/U1_R_UNIFIED/sequential_carry_sc1/RESULT.md)、[CF-1构造](decisions/A_Q_GAP13_5_COMPOSITION_FORMING_CF1.md)、[CF-1结果](artifacts/U1_R_UNIFIED/composition_forming_cf1/RESULT.md) |
<!-- MAP_NODES_END -->

<!-- MAP_EDGES_BEGIN -->
| 父 | 子 | 类型 | 触发/传递物 | 证据 |
| --- | --- | --- | --- | --- |
| ROOT | Q1 | E | 历史要改变未来，首先需要可留存、可区分并可读的状态 | [章程](CHARTER.md) |
| Q1 | Q2 | E | 能区分的历史材料仍不等于产生实际加工效果，须定位真实消费者 | [章程](CHARTER.md) |
| Q2 | Q3 | E | 实际加工一次不等于后继能够继承和再表达 | [章程](CHARTER.md) |
| Q3 | Q4 | E | 单一机制的后继传递不证明多机制能共同生产 | [章程](CHARTER.md) |
| Q4 | Q5 | E | 一次联合生产不足以证明旧新贡献可以反复形成与消费 | [章程](CHARTER.md) |
| Q5 | Q6 | E | 有限递归见证不证明持续扩展后续可能性 | [章程](CHARTER.md) |
| ROOT | H01 | E | 历史必须可分辨才能研究其对未来的作用；BR-W隔绝仅记最后事件的伪记忆，最初立项因果仍GAP-01 | [BR-W规格](bases/MINIMAL_UNIT/SPEC.md) |
| H01 | H02 | E | 恢复基座身份，GAP-03 | [旧CURRENT 顶部明确裁决](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md) |
| H01 | BRW1 | E | 从历史差异基础进入 BR-W 最小单元代数与参考 Cell | [SPEC](bases/MINIMAL_UNIT/SPEC.md) |
| BRW1 | BRW2 | E | 单元代数之后提出 ⊕/⊗ 与网络聚合/anchor/seed 组合问题 | [组合规格](bases/MINIMAL_UNIT/docs/SUBSTRATE_COMPOSITION_SPEC_v1.1.md) |
| BRW1 | BRW3 | E | 单体行为需按强规则与时序身份区分 | [时序](bases/MINIMAL_UNIT/docs/TEMPORAL_BEHAVIOR_v0.1.md) |
| BRW2 | BRW4 | E | 组合关系须接受任务判据，区分容量增加与分区互补 | [MANIFEST](bases/MINIMAL_UNIT/MANIFEST.md) |
| BRW2 | BRW6 | E | PairChannel/组合结构进一步提出子令与多跳程序组合问题 | [PairChannel](bases/MINIMAL_UNIT/docs/PAIR_CHANNEL_FORMATION_v0.1.md) |
| BRW4 | BRW5 | E | 任务诱导组合的全函数边界提出2-node不可解结构必要性问题 | [MANIFEST](bases/MINIMAL_UNIT/MANIFEST.md) |
| H02 | H03 | E | 实际语义需要观察恢复 | [E1–E5S](engineering/README.md) |
| H02 | H04 | E | 实际读写需要功能判别 | [NL54-R](artifacts/NL54R/REPORT.md) |
| H03 | H05 | E | 完整状态与观察区别 | [R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md) |
| H04 | H05 | E | 材料与功能区别 | [R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md) |
| H04 | H06 | E | 关系与功能 | [E5-S9](artifacts/E5S9/REPORT.md) |
| H05 | H06 | E | 未来有效状态与共同可达 | [E5-S9](artifacts/E5S9/REPORT.md) |
| H06 | H07 | E | 局部关系有效却未证明共同生产；转为真实端口与兼容约束（GAP-04） | [§94裁决](decisions/U1_BIRTH_COMPATIBILITY_GATE_SCREEN.md) |
| H07 | H08 | E | 局部候选与人工组合不能证明原始开局共同形成；转整机联合验证（GAP-04） | [§153](CURRENT.md) |
| H08 | H08b | E | 原始开局已有关系贡献，但资源交接与再消费仍不足（GAP-04） | [§171原始开局](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/RESULT171.md) |
| H08 | H09 | E | 前序联合生产尚未分离旧功能保持与新功能实际贡献（GAP-04） | [§195](artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/RESULT195.md) |
| H09 | H10 | E | §195出生保持却丢旧分配/消费，局部共同作用不足以保证整机继承（GAP-04） | [前期固定CURRENT](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md) |
| ROOT | D01 | E | 需求起源 | [需求](design/D01_REQUIREMENTS.md) |
| H10 | D01 | E | §1–230转为需求探索和科研资产 | [前期裁决](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md) |
| D01 | D02 | E | 需求声明固定元法则及开放边界，须转换成明确物理约束 | [物理](design/D02_PHYSICS.md) |
| H02 | D02 | E | 冻结U1/L567不同运行语义与共同核心需要显式物理版本分账 | [物理](design/D02_PHYSICS.md) |
| H10 | D02 | E | 多候选局部成功与整机失败暴露状态/资源/固定物理统一的必要性（GAP-05） | [物理](design/D02_PHYSICS.md) |
| D02 | D03 | E | 物理状态及转移约束需要可计算的合法域、因果及闭包合同 | [数学合同](design/D03_MATHEMATICS.md) |
| H05 | D03 | E | 出生后父写与未来有效状态闭包要求区分实际历史及观察 | [数学合同](design/D03_MATHEMATICS.md) |
| H06 | D03 | E | 材料/关系真实读写与共同作用需要数学关系及反证定义 | [数学合同](design/D03_MATHEMATICS.md) |
| H10 | D03 | E | 静态角色与数值模型反证需要区分真实贡献、竞争及可达闭包 | [数学合同](design/D03_MATHEMATICS.md) |
| D02 | D04 | E | 根据材料、固定时间及资源约束构造真实可执行状态转换 | [整机规范](design/D04_CURRENT_SPEC.md) |
| D03 | D04 | E | 把状态/转移/守卫数学落实到具体读写、成本、合法Q和提交 | [整机规范](design/D04_CURRENT_SPEC.md) |
| H03 | D04 | E | 完整状态、阶段观察及恢复鉴别要求整机明确状态和执行边界 | [整机规范](design/D04_CURRENT_SPEC.md) |
| H10 | D04 | E | §230整机保持反证要求综合已有能力，不再仅拼接局部阳性（GAP-05） | [整机规范](design/D04_CURRENT_SPEC.md) |
| D04 | D05 | E | 规范整机状态与阶段提交还须独立确认、持久化及同根恢复 | [统一接口](design/D05_INTERFACE.md) |
| H03 | D05 | E | 历史观察及接续能力须转化为不进入物理的权威接口 | [统一接口](design/D05_INTERFACE.md) |
| H05 | D05 | E | 未来相关状态和纯观察历史需分账以保证恢复等价 | [统一接口](design/D05_INTERFACE.md) |
| D03 | D06 | E | 将真实消费者、因果贡献与可达条件转为自然生产验收关系 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D04 | D06 | E | 自然验收须绑定实际合法物理、资源及原根输入 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D05 | D06 | E | 真实连续事件及状态证据是确认产生、消费与后继的工程基础 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q3 | D06 | E | 仅材料相同或出生不足以确认后继持续表达及生产贡献 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q4 | D06 | E | 生产组织的多角色共同作用必须基于同一真实历史 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D06 | D07 | E | 有界真实组织与谱系证据才能进一步检验递归与开放性 | [D06/D07](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q5 | D07 | E | 区分旧新机制共同积累与替换，要求重复实际消费及再形成 | [D06/D07](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q6 | D07 | E | 有限递归不能自动推出开放性，需要单独的增长与反证验收 | [D06/D07](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| H10 | D08 | E | 历史230节跨候选、多臂及缺档需要定位真实资产与失败边界 | [追溯索引](design/D08_EVIDENCE_INDEX.md) |
| D01 | D08 | E | 17项需求必须绑定前序实际来源、适用边界和后继验收 | [追溯索引](design/D08_EVIDENCE_INDEX.md) |
| D01 | D09 | E | 集成不能只跑得动，必须承接需求与非目标 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D02 | D09 | E | 集成的材料、阶段、合法域和资源仍受固定物理约束 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D03 | D09 | E | 实际实现必须符合数学守卫、读写与合法转移 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D04 | D09 | E | 装配具体计算内核、状态codec及原根配置 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D05 | D09 | E | 装配权威确认、日志、归档与可恢复接口 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D06 | D09 | E | 向自然生产验收提供真实同根状态与事件，而非放行科学门 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D07 | D09 | E | 递归积累及开放性仍由科研验收独立判定 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D08 | D09 | E | 集成版本、来源、实现差异及回归必须可追溯 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D09 | L01 | E | 长程计算需求 | [M2](artifacts/D09_M2/RESULT.md) |
| L01 | L02 | E | M2后续里程碑至M5固定128拍；完整传递链见GAP-06 | [M5交接](artifacts/D09_M5_ORIGIN128/HANDOFF.md) |
| L02 | L03 | E | 密封身份与活动尾需求 | [M7动态发布交接](artifacts/D09_M7_DYNAMIC_PUBLICATION/HANDOFF.md) |
| D04 | N01 | E | 固定物理设计 | [独立D](science/D09_I08_ORIGIN144_EOF/AUDIT.md) |
| D06 | N01 | E | 自然验收问题 | [独立D](science/D09_I08_ORIGIN144_EOF/AUDIT.md) |
| L03 | N01 | E | I08原始开局准入 | [独立D](science/D09_I08_ORIGIN144_EOF/AUDIT.md) |
| N01 | U01 | I | W11提交493d6e8015536c65fffbd2505391e71cd0be3d91，20段5440记录 | [R0来源锁](artifacts/U1_R_R0/source_pins.json) |
| D02 | U01 | E | 既有设计约束 | [来源锁](artifacts/U1_R_R0/source_pins.json) |
| D03 | U01 | E | 既有设计约束 | [来源锁](artifacts/U1_R_R0/source_pins.json) |
| D04 | U01 | E | 既有设计约束 | [来源锁](artifacts/U1_R_R0/source_pins.json) |
| U01 | U02 | E | W11虽有分配和恢复仍无后生首填；以实际材料和绑定重推原语并核守卫 | [R0交接](artifacts/U1_R_R0/HANDOFF.md) |
| U02 | U03 | E | R0保守冲突策略丢2/2旧首填，须使同快照可兼容关系不被误拒 | [R1实算](artifacts/U1_R_R1/RESULT.md) |
| U03 | U04 | E | R1原语组合保2/2但完整槽投影仅15/82，须放入同一状态、生命周期及控制边界 | [G0协议](artifacts/U1_R_G0/HANDOFF.md) |
| D04 | U04 | E | 继承宽输入微程序、SHA48、AGE、资源及合法驻留约束，不把局部调度称整机 | [G0协议](artifacts/U1_R_G0/HANDOFF.md) |
| U04 | U05 | E | G0单文件混合物理、状态、关系、观察；同物理分解以核验非干扰 | [ARCH0交接](artifacts/U1_R_ARCH0/HANDOFF.md) |
| U05 | U06 | E | 无条件材料扫描统一窗终点无LIVE；使真实前拍状态差分参与关系成立 | [G1实算](artifacts/U1_R_G1/RESULT.md) |
| U02 | U07 | I | R0 decoder与实际读写足迹 | [单一整机验收](artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) |
| U03 | U07 | I | R1同快照并集 | [单一整机验收](artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) |
| U04 | U07 | I | G0统一物理相位 | [单一整机验收](artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) |
| U05 | U07 | I | G0A共享核心与非干扰观察 | [单一整机验收](artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) |
| U06 | U07 | I | G1 H激活、World及旧检查点格式 | [单一整机验收](artifacts/U1_R_UNIFIED/SINGLE_ENGINE_RESULT.md) |
| D09 | U07 | E | 既有长程计算与权威接口约束 | [唯一交接](artifacts/U1_R_UNIFIED/HANDOFF.md) |
| U07 | U08 | E | 保持旧能力并推进公平竞争 | [closure](artifacts/U1_R_UNIFIED/CLOSURE_RESULT.md) |
| U08 | U09 | I | 丢失三首填真实前像用于形成资格构造 | [形成结果](artifacts/U1_R_UNIFIED/FORMATION_RESULT.md) |
| D04 | U09 | E | 完整物理约束 | [D独立审计](science/U1_R_UNIFIED/FORMATION_AUDIT.md) |
| U09 | U10 | D | 保37增2但128/offer为抽象费用、完整Q和独立前像未闭合；D限工程PASS，仅允许精化 | [独立D](science/U1_R_UNIFIED/FORMATION_AUDIT.md) |
| BRW4 | S01 | E | 任务诱导组合的有限能力约束进入基础组合综合问题 | [综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md) |
| BRW5 | S01 | E | 2-node任务能力边界与不可解结构约束进入基础组合综合问题 | [综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md) |
| U09 | S01 | E | 形成资格、真实前像与D限定工程证据需要统一功能身份与构造约束 | [综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md) |
| U10 | S01 | E | 固定资源/Q反证与已有局部机制证据要求新候选具体预注册 | [综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md) |
<!-- MAP_EDGES_END -->
