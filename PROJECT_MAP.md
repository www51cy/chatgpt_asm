# ASM 项目科研推演网络（PROJECT_MAP · 审阅草稿 v0.9）

> **对象契约**：类型=科研推演导航（审阅草稿）；初衷=保持从唯一初始初衷到当前的真实科研生长逻辑；职责=根问题、重大节点、E/D/I/N 关系与逻辑断点；边界=不记录日常流水、不替代 CURRENT 裁决或原始证据；维护/验收见 [GOVERNANCE.md](GOVERNANCE.md#root-object-contract)。

> 科学初衷 → 问题展开 → 证据/反证 → 构造约束 → 实际继承 → 后继问题。
>
> 整理日期：2026-12-22；2026-12-23 派生修订（科研推演与证据边界）。这是派生导航，不是新的章程、科研裁决、运行协议或机器科学验收。唯一当前裁决仍为 [CURRENT](CURRENT.md)，遵循 [CHARTER](CHARTER.md)、[AGENTS](AGENTS.md)、[GOVERNANCE](GOVERNANCE.md)；旧文件的历史状态不得覆盖最新裁决。

## 0. 如何读这张地图

本地图的「因果」首先是**科研问题为何产生、结果为何改变下一选择的推演关系**，不是声称不同实验的状态天然连接。区分四种边：

- **E（展开）**：父问题逻辑上产生子问题；此推演分类是本稿整理，不等于当年就有同名节点。
- **D（裁决）**：原件明确说因某发现、缺口或反证采取下一行动；有历史决定或交接依据。
- **I（继承）**：同一原件、源码、数学或真实前像实际成为下一构造/验收输入；须指出传递物，不能只引用报告。
- **N（自然历程）**：仅在同一冻结法则、同一完整起点及连续真实演化内成立；不同候选/干预臂/切点不连 N 边。

先读下文科研发生史，再查附录登记；维护时以 [GOVERNANCE 的地图初衷](GOVERNANCE.md#root-object-contract) 为准。每条新研究的初衷应由可辨认的前期事实、反证或未解问题产生；无法确认发生关系就保留断点。节点是科学问题而非人员、文件或任务编号。结果状态沿用仓库原裁决；REPORTED 表示历史线索，OPEN 表示问题尚未整体接受。以下标示的「实测」「独立审计」均指**所链接原件的记录**，不是本轮重新运行机器。阅读文本规格、源代码、结果 JSON、矩阵 CSV、清单和既有审计不等价于逐原始压缩段重算；本轮零新增机器拍。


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
 C --> S
 K --> S["S01：基础组合综合；CLR-1/CB-1有限实测"]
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
| U10 / U09（历史资源/Q反证；当前坐标已转 S01） | 验证候选是否能在固定合法物理、控制及资源内保持旧功能与新形成资格。 | [成本反证](artifacts/U1_R_UNIFIED/FORMATION_COST_RESULT.md)：69 offer 需求55847 > GRANT53248，实际拒绝；600/280/320旧回归保持。不声称成本/Q闭合；完整微动作与scratch精化、独立谱系前像仍待证。停止并交A裁决，不替换公开法则、不启动自然运行。 |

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

### 4.2 基础组合综合节点 S01

**为何展开**：BRW4/BRW5 的有限任务互补性不能推出机器内生组合；U09 的形成资格阳性与 U10 的资源反证表明局部成功不足以保证整机继承。R5B、未来闭包及 §159/178/180 要求区分材料、真实消费者、功能贡献与再生产。[综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md)

**认识如何改变构造**：

- 归档因果核验区分单关系、替代供值与同值写入：64条中11单关系、18集合替代供值、35 no-op；未证功能互补核心。F3只证明相同完整状态的未来等价，不推出必须增加组织字段。P1撤回，支持集合留在分析层；旧功能须按真实加工与生产验收。[集合综合](decisions/A_Q_GAP13_5A_AUDIT73_77_AND_SET_COMBINATION.md) · [F3边界](decisions/A_Q_GAP13_5_F3_SCOPE_AND_BC_DIRECTIONS.md)
- MC-1/MC-2 表明有限任务互补及内部反馈可构造；SC-1/CF-1 区分跨拍形成与消费；UC-1 饱和律丢失翻转，v2恢复26可达态的共轭，但不证明物理成本下降或自然机制形成。由此要求把关系作用落实为普通材料、实际读写与固定物理，不预装任务专用D/K/tap。[MC-1](artifacts/U1_R_UNIFIED/base_combination_construction/RESULT.md) · [MC-2](artifacts/U1_R_UNIFIED/native_feedback_mc2/RESULT.md) · [SC-1](artifacts/U1_R_UNIFIED/sequential_carry_sc1/RESULT.md) · [CF-1](artifacts/U1_R_UNIFIED/composition_forming_cf1/RESULT.md) · [UC-1修正](decisions/A_Q_GAP13_5_UC1_LOSSLESS_AND_U1R_TRANSFER.md)
- RM-1仅为冻结物理的预置工程夹具，不能回答新组合规律问题，停止修补且未执行。CLR-1据此转向实际历史更新律：稳定槽未被接受读取的材料差异可跨拍保留，回到基线或生命周期重置可消失；读清不等于功能消费。保持92格、固定GRANT与旧入口，独立候选身份；+276为抽象成本而非完整精化。[RM-1纠偏](decisions/A_Q_GAP13_5_RM1_PRINCIPLES_AND_EXECUTION_REVISION.md) · [CLR-1构造](decisions/A_Q_GAP13_5_CLR1_BASE_COMBINATION_CANDIDATE.md)
- **实际能力增量**：固定21次转移中，T5双WRITE冲突后，仅CLR-1保留A.cell0差异；B到期释放后双方offered相同，候选读取交集为[0,9]、旧机为空，候选真实写0→2而旧机无写入。证明有限延迟加工贡献，而非新WRITE机制自然形成。完整T5后继检查点已从原事件image恢复，可作为后续构造输入；无观察状态仅有派生等价记录。[实算裁决](decisions/A_Q_GAP13_5_CLR1_SMALL21_EXECUTION.md) · [证据补档](decisions/A_Q_GAP13_5_CLR1_EVIDENCE_ARCHIVE_AUDIT182_186.md) · [后继检查点](artifacts/U1_R_UNIFIED/latent_history_combination_v1/small_validation_21_t5_final_checkpoint.json)

**实际检验与后继问题**：T5直接续算2次实际执行（`PASS_LIFECYCLE_BOUNDARY_2`）显示AGE先释放A、offered/accepted空、A.cell0=3(HOLE)、终态H=X且cursor=3=|tape|（下一正常拍EOF）；该夹具负向结项，不外推所有CLR-1产物或开放进化。T8固定25,880次旧域筛查一次执行（结果SHA `4dbc3693…`）：G1 4,320对严格K/Y/行/status差异0（history-only3,905）；formation 8,160对严格差异593、行差469、accepted差593（history-only6,835），但formation对照含formation_trial额外许可/128费用，不能单独归因CLR-1；仅20个严格样例逐项保留，余573只存汇总，一次性授权已消耗不可重跑。由此下一主问题不是CLR-2/3局部修补或延长历史保持，而是综合§159/178/180、R5B与上述正反证据：在固定物理和有限生命周期内，有效加工结果如何趁驻留存续进入后继组织并被真实消费，形成可继续发展且保持旧有效性的基础组合规律。按AUD-209新增同包U1-R-CB-1并按AUD-210—215修订v2：仅92材料格(M..BORN-1)的distinct异值冲突按sum(V) mod3合成，非材料字段保留冻结冲突拒绝并整条拒绝冲突关系；事件分participating/原始writes/attempted/committed/必要贡献者；成本分requested/charged/compare/composition；预注册6合法种子含C({1,2})=0及onlyA/B负控、非材料冲突对照；保留非结合/无递归/无旧F声称，有限代数枚举81个三态集合律：Z3 sum非结合；结合且n元一致的9律为6全序半格（无novel pair）与3 V半格（选bottom才novel），故Z3非由3值域唯一导出。CB-1 v3进一步处理AUD-216—219：仅0/1/2材料冲突可组合，含HOLE/非三元冲突整条拒绝；attempted/committed语义与单窗口负控精确隔离；历史压缩/非结合/局部必要非全局必要均明示。CB-1 v4修复AUD225/226：保留raw offered全集、事件before采用CB1World身份；新增S_successor_chain两拍链（{1,2}→0历史delta使A READ写R0 2→0，legacy停滞）与固定16次预算执行器，仍HOLD待D，不选V半格、不增CB-2；旧F/完整下游生产/完整成本未验。该构造把综合转为可审查源码增量，尚未执行或批准。产物复用、完整旧F保持、机制重组、递归及自然均未证；GAP-13保持OPEN，此处不授予运行权。[T8实算裁决](decisions/A_T8_ACTUAL_RESULT_AND_NEXT.md) · [T8结果](artifacts/U1_R_UNIFIED/latent_history_combination_v1/t8_old_f_result.json) · [生命周期实测裁决](decisions/A_CLR1_AUD194_196_FIX_AND_LIFECYCLE_RESULT.md) · [修订前地图](https://github.com/www51cy/chatgpt_asm/blob/20834adc770d090def3aa100525619b7708a6c4d/PROJECT_MAP.md)。


### 4.2.1 最新综合（AUD621—752；2026-12-25，v0.6 草稿修订）

**推理/反馈链与证据边界**：实际归档 fixed8/continuous8/widechar6/US1 与继承纯闭包给出UH2实现语义（限UH2，不外推US1/legacy）：有效读取=declared+actor E+材料写目标对齐窗口；历史delta只清COMMITTED参与关系；材料冲突用对齐表词，非材料冲突整写者拒绝。由此派生条件后继与token49控制：P0改变既重定向supply读/材料WRITE target（field12→13）又改变有效激活域（addr48 effective支持含delta15），但声明/有效支持差异与条件后继非实际commit。B（declared-only）在fixed table trigger与widechar ming损失exact projection/history，不必然功能损失；C（min-value）被continuous target12归档2拒绝；per-key候选被合法原子ALLOC反例拒绝（103-key union产生非法unfinished owner且Q invalid仍清history，native整写者空union合法）；factorization仅条件代数引理（credit/Q/COMMIT清除修正后7+4回归47 eligible/36 bundles/11 fewer/66 checks，无资源收益、无持久索引、非完整transition）；容量包络由resources.py得3 active present residual6440/69=93.333仅条件预算界。候选D（relation-word冲突表）在fixed field10与continuous field12归档冲突均给0 vs A/归档2；但此单写者词索引障碍继承自AUD483-488 W1七冲突已排除族（lexicographic为子集），两项检查是继承佐证而非新结构障碍；选词成本/有效上下文读与history未证，仅拒绝exact inheritance非普遍viability。CAND-CTX-FORM-1仅为baseline consolidation非独立候选，无超越A的判别见证。

**继承物与约束链接**：实际继承对象为冻结`bases/U1-R/src/u1r/{state,physics,relations,resources,combination_v1}.py`、归档fixed8/continuous8/widechar6/US1结果、继承纯闭包`bounded_finite_closure.py`、AUD483-488 W1/FCCL-1负约束与U10信用/Q成本反证。BR-W作为参考资产（非已证ASM祖先）要求历史可分辨；H04要求区分材料与功能；H05要求历史真实进入未来状态；H10要求局部阳性不保证整机保持；U10提供固定GRANT/Q约束；D01–07提供需求/物理/数学合同/验收与递归门。下一构造须从ROOT与Q3–Q5推出可检验要求：既有有效生产组织在固定资源内保持可用，并实际参与形成另一有效组织，区分保持与替换；先对归档正/反证据评估再选择构造，不强制仅为新颖而不同。记录事前理由与实际继承物；不得把事后关联当地图事前指导，不添加逐日审计节点，也不继续例行MAP文字修订；下一研究须实际使用地图，并由独立无聊天记忆接续/维护演练验收，本会话有先前上下文不能认证memory-free。当前无新候选准入、无原生运行授权；此v0.6草稿待D独立语义复核及无聊天记忆接续/维护演练后再议ACCEPTED。

## 5. 当前科学位置与为何是这一步

- 1–6：历史局部形成/加工/遗传/联合证据；7–8：有界因果作用及生产性复用，不能升为同一自然历史的全局因果闭合。
- 9a：已有同历史有限生产组织递归见证与有限因果贡献；I08独立自然轨迹消亡反证保留。U1-R formation 的工程阳性及 U10 成本反证均不改变科学坐标。
- 9b：**未通过**。尚无同一固定自然历史中可辨别的旧A保持且参与新B形成、A/B共同真实生产、后继再保留和形成不同贡献的持续证书。
- 10：**未通过**；开放进化及内生世界是研究目标。不得用出生量、活跃数、同值保持、缓存/工程扩展、更多人工组织替代。

2026-12-31 A 路线纠偏：R22固定SMC域阴性无新增机器能力，停止同结构默认重复验证，开启 M1 综合全部 U1/L567/U1-R/UH-2/历史资产、反推基础组合数学并构造独立继承性新整机候选（M1不授权自然运行，仍以实际机器能力增量验收）；S01仍为当前基础组合综合主节点，M1为当前路线义务，旧阴性/资产保留。当前唯一地图坐标为 S01（CURRENT_MAP_NODE 与 PROJECT_MAP 唯一 IN_PROGRESS 节点同步；MAP_META 仅绑定版本/snapshot，不承载坐标）；按 A 裁决，U10 由 IN_PROGRESS 转 OPEN，保留为必要资源/Q约束与成本反证，不删除、不关闭。H01 下登记的 BRW1–BRW6 仍是 OPEN/REPORTED 的历史组合资产链，最小单元组合方向在完成必要原件核对和精确预注册前不构成新任务或机器/自然授权。GAP-12/13 保存原件缺口与组合能力到内生加工的断点。S01 已取得 CLR-1 有限延迟写入实证与 CB-1 固定16次有限组合/后继消费实测（§4.2）；旧 F、产物复用、机制重组、递归及自然未证；独立谱系前像仍待证，新自然运行未授权。 2026-12-31 A 后续整合：M1-FFFM 预置握手、M2-IFM 公共材料复制形成、M3-UNIFIED 固定算子非复制形成均未通过整机科学验收，已关闭各自默认路线并保留有限工程资产及反证；D M3 独立审计揭示不同加工单位普通生产冲突需人工关源及真实旧已提交写被后置层覆盖，触发 A 开启 M4 `M4_JOINT_COMMITTED_PRODUCTION_COMPOSITION_AND_UNSUPERVISED_MECHANISM_COEXISTENCE` 零原生构造，聚焦同一端到端提交下的旧新生产对账、无人工干预多机制共存/转换与运行时功能性；S01 仍为唯一当前坐标，未新增自然运行或改变9a/9b/10阶梯。 2026-12-31 A 后续整合：D M4独立审计确认有限固定通道共存/条件形成与9变化值旧写保持，但反证同值旧accepted WRITE 6/9被值差保护覆盖、混合来源通道误归因、普通组合代数退化及预设组织；A关闭M4-v1默认路线并开启M5 `M5_ACCEPTED_WRITE_FOOTPRINT_VERSIONED_MATERIAL_AND_STATE_DERIVED_COMPOSITION` 零原生构造，要求实际接受写足迹统一提交/版本化材料来源与状态历史派生组织，不扩角色/通道/窗口或重复27；S01仍唯一当前坐标，9a/9b/10及自然运行状态不变。 2026-12-31 A 后续整合：D M5独立审计确认实际accepted写足迹/同值版本/混合库存拒绝/动态位置/参数规则族等有限资产，同时反证普通INIT无预授权GENESIS/SINGLE_KEY入口不可达、旧核心写/SEAL后仍用旧前像资格、7/7语义非法版本被恢复且伪造未来版本无生产获反馈；A关闭M5-v1默认路线并暂停连续局部版本迭代，开启M6 `M6_ENDOGENOUS_MATERIAL_TO_ORGANIZATION_ENTRY_UNIFIED_SUBJECT_VERSION_SEMANTICS_AND_INTERNAL_RULE_FORMATION` 零原生基础构造（普通材料内生组织入口、统一主体版本生命周期语义、严格版本域/生产证书、内部规则递归形成）；继续不加种子/角色/槽/窗口或自然运行，S01唯一当前坐标与9a/9b/10状态不变。 2026-12-31 A 后续整合：D M6独立审计确认普通INIT旧填充入口与有限三拍局部递归，但反证8写者容量破坏合法旧机9/10/11共同生产、MAX_SEQ=4096累计版本寿命上限、语义错误/标签交换可伪授权历史来源；A关闭M6-v1并停止局部修补循环，开启M7 `M7_WHOLE_MACHINE_COMMON_STATE_IDENTITY_RESOURCE_LAW_AND_ORIGINAL_MATERIAL_ORGANIZATION_RECONSTRUCTION` 零原生基础重构（全旧域能力保持、历史长度无关有限资源闭包、真实因果来源准入、普通原始材料形成并持续保持/更新有效组织）；不靠扩阈值/加标签/重复旧夹具，S01唯一坐标与9a/9b/10及自然运行状态不变。 2026-12-31 A 后续整合：D M7独立审计确认全旧域容量恢复、无累计序号、全空白子体旧写形成等有限增量，但反证形成使用缓存事件而非当前材料、填最后空格使7/7组织失活且出生/饱和/替换缺口、无标签方案不证明历史形成来源；A关闭M7-v1并禁止局部补丁增量，开启M8 `M8_MINIMAL_UNIT_WHOLE_COMPOSITION_LAW_MATERIAL_FUNCTION_LIFECYCLE_AND_CAUSAL_IDENTITY_RECONSTRUCTION` 零原生基础重构（材料即功能载体直接消费、统一生命周期、因果身份与资源闭包），不靠加条件/洞门/角色槽窗/重复旧9拍，S01唯一当前坐标及9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D M8独立审计确认局部直接材料读取/填满与出生保持/饱和替换有限正，但反证固定marker全局关断、多源零权重、固定rows[1]主体与替换非功能保持；A关闭M8-v1、不开启M9局部修补，开启F1 `F1_MINIMAL_UNIT_UNIFIED_PHYSICS_COMPOSITION_AXIOMATIC_FOUNDATION` 零原生数学/形式化基础任务（统一物理对象、资格局部性、全源非退化组合、主体/生命周期对称、功能保持/递归、因果/资源闭包；不实现整机候选）；S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D J1独立审计确认J1仅已知L3容量应用，新发现M8实际条件域及非零权来源贡献抵消(R=2,0,0/1,0,0)，归档双源覆盖仅1项R=2,2,0；A结束信息容量路线，开启K1 `K1_CONTRIBUTION_PRESERVING_RECOMBINATION_REALIZABILITY_AND_CONSUMER_CAUSALITY` 零原生贡献保持组合/真实消费者因果构造或严格条件反证；不自动M9/H2/扩格/调权/自然，S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D H1独立审计限定接受精确轨迹条件引理/四层约束并给出精确4,347关系键，纠正固定原语有限≠机器不能内生新机制；A撤回H1过宽推论、明确必须保持/允许发展，关闭抽象反证阶段，开启J1 `J1_SPECIFIC_COMPOSITION_RELATION_CONSTRUCTIVE_REACHABILITY_AND_EXTENDED_CAPABILITY_INHERITANCE` 零原生具体关系可达性构造或严格反证；不自动H2/M9/扩92格/自然，S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D G1独立审计限定接受规范capsule/priority闭合共轭映射资产，反证归档重复样本可伪造覆盖与恢复域宽松可变list等；A关闭G1路线、禁止G2旧T包装，开启H1 `H1_MINIMAL_UNIT_COMPOSITION_STRUCTURE_DERIVATION_AND_ENDOGENOUS_RELATION_CONSTRUCTION` 零原生具体构造/严格反证（从M1–M8推导最小单元组合结构、内生新加工关系、真实消费者/后继生产改变、闭合模拟旧能力、严格状态归档域）；不自动M9/不扩格/不重复旧夹具，S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D F2独立审计限定接受继承语义与真实冻结S3槽子群仅恒等，反证F2原单空位例错误、单步投影不足、历史共同合法域/证据门漏洞；A保持M9/自然暂停、停止抽象定义循环，开启G1 `G1_CROSS_STRUCTURE_COMPOSITION_CONSTRUCTION_AND_CLOSED_DYNAMIC_SIMULATION` 零原生具体跨结构组合构造与闭合动态模拟验证(非M9准入)；以证明/反证决定是否调整92格结构，不预设格数/不重复槽实验，S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D F1独立审计发现全槽置换等变与冻结ALLOC精确继承结构冲突(40881槽0/置换仍槽0)、修正历史鸽巢/多源独立/资源计数/checker fail-open；A裁决E1下ALLOC顺序不可变、E2/E3可显式调度映射但不得混称，机器构造保持暂停，开启F2 `F2_INHERITANCE_EQUIVALENCE_SEMANTICS_AND_ALLOCATION_SCHEDULING_RECONCILIATION` 零原生数学/形式化基础任务(E1/E2/E3继承等价、调度关系、未来历史右同余、多源/资源界、fail-closed验收)；不自动M9/不重复M8夹具，S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D K1独立审计有限接受K1固定证据零新步条件反证/归档缺口/工程修复并新发现M8已有中间量Z=x+2y使固定R下(P,Z)与(P,x,y)产品值信息等价（19683/19683产品对恢复、1458单源切片单射、最坏侧观测下界27、联合核(v,-v)A_R v=0、联合状态27/81/243/729、纤维27/9/3/1），同时限定Z尚非已安装可读保持材料、R非免费、无真实消费者/后继功能；A更正R=0 P状态数27，收口K1（不再重复P-only/27R枚举/容量/门禁轮），开启L1 `L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION_AND_DOWNSTREAM_FUNCTION` 零原生真实材料/状态可行性检查与(P,Z,R)真实消费者-后继功能构造或精确资源/物理反证；不自动M9/H2/扩92格/加槽/标签/免费侧信息/自然，S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D L1独立审计限定接受54合成局部规则关系与固定布局几何界，实测D-L1-01去9格侧块直接产品读者与侧块54/54非侧92格及1458/1458纯公式输出一致（侧块必要性未证、无须7→6容量牺牲；不声称满7单位分配新单位/跨拍直接读者），D-L1-02仅改R 1404中48错接受/45变输出（完整族8112中299/271）、206错P 4接受，D-L1-03下游product材料54/54仍HOLE/第三通道54/54拒/成本至少39，D-L1-04 L1入口未校验自身实际归档；A收口L1（不再寻侧块空间/重复54夹具/源在场副本），保留D直接读者强基线与K1聚合数学，开启N1 `N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS_AND_SUCCESSOR_REUSE` 零原生源产品覆写/替换/释放或来源失活后历史贡献真实保持与后继复用（R/来源/生产版本认证、真实下游材料写入、旧功能/成本/归档门禁内嵌；不预设扩92格/槽/标签/免费历史/旁路，不自动M9/H2/自然），S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D N1独立审计限定接受54合成聚合q=x+2y材料写入/feedback与全27后来R 1458/1458合成写入（输出1/3/9/27对应R 1/2/6/18），但实测反证历史连续性（54/54 release H仍含两源span、下游checkpoint初态≠释放后、27/54 tick不晚于释放、人工重建pair非G1转移边）、被动库存（来源not_ready 54/54仍形成）、R歧义468（同产品值反例）、旧P碰撞核心（52/54 q≠旧P；满秩抵消R每q纤维27旧P，a=b=000/001得同q000旧P异，合成完整最终checkpoint逐字节同）、R=0不敏感与成本/主入口缺archive异常；A收口N1单一聚合路线（不再27/729/q-only/人工重建冒充连续），开启O1 `O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_PRESERVATION_IN_LEGAL_PRODUCTION` 零原生在同一完整合法生产状态/过程同时保持旧M8 P有效功能与新q独立贡献（先定未来功能等价类非全历史身份；绑定完整base/H/cursor/tick/credit/合法阶段窗口/ready accepted production/旧footprint仲裁；处理每q纤维27旧P完整checkpoint碰撞；具体关系或严格有界反证；不预设扩92格/槽/标签/免费旁路/不自动M9/H2/自然），S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：采纳D O1开启核验O1_OPENING_CONTRACT_VERIFIED_NO_DELIVERY（无O1交付/无能力增量，O1零原生研究继续），接受D从固定M8九步工程链提取旧P归档基准：step3 P=(0,2,2),R=(2,2,0),x=(2,2,1),y=(1,1,1),q=(1,1,0)；后续6关联记录旧P输出vs q假设步4/7 R211 102/001、5/8 R222 202/121、6/9 R210 202/022（6/6不同、3条件非独立实验/非替换轨迹），全部后续形成base24产品第3位权重3 mod3=0证明真实生产/读取/反馈/入来源列≠非零有效因果贡献（他路径未排除）；A将旧P归档功能输出保持、真实消费者非零判别因果控制与去除新贡献损失、完整状态/连续性/旧footprint/成本未来闭包并入O1验收约束；不新增授权/自然/READY/阶段，S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D O1独立审计限定接受合成局部联合W=P+2Q消费者（D复算729/729材料级、27 checkpoint、旧P102/202/202、consumer100/121/211、q恢复729、61 pins）但反证固定H释放（18/27 R变、旧P/W输出18变、R211→201旧P102→202 W100→001）、资格/绑定/旧footprint（全HOLE输入产品被接受、替代q000材料未绑定状态、受保护markers84/86/87/89被改）、主入口缺归档仍FileNotFoundError；A撤回O1同历史连续性/合法生产/主入口修复宣称，收口O1合成路线（不再纯合成排列/q-only/代数/容量/weight/旧9拍），开启P1 `P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER_QUALIFICATION_AND_FOOTPRINT_ARBITRATION` 零原生单一合法生产边联合W消费者资格/实际来源绑定/旧写入仲裁/固定上下文无补偿构造或严格反证/单边固定预算原生测试预注册包（主入口本身归档结构化FAIL、保留旧P功能等价与新q独立因果、不预设扩92格/槽/标签/免费历史/不自动M9/H2/自然），S01唯一坐标与9a/9b/10/自然状态不变。 2026-12-31 A 后续整合：D P1独立审计限定接受固定归档缺口（320/280合法前态/仅1 after+1pre unit/0两个合格生产单元/D M8链无完整state）、固定前态SHA7bc61ec7/73 pins/主入口missing/first-row有限修复/保护格原子STOP提案，但以阻断反证拒绝当前P1执行器原生准入：D-P1-01仅字符串授权无持久consumed-before-step claim/mock两次均COMPLETED/候选未先全pin且重读前态；D-P1-02 W在写产品前仅由P/Q系数算、非当前accepted stage实际产品读取、feedback自比同公式、无blocked-source负控；D-P1-03 COMPLETED缺q敏感/recognized/restore/旧accepted/完整ledger、mock空accepted与不敏感R000仍完成、未导出完整bytes/legacy ledger/仲裁、28唯一格非28赋值且未扣候选credit；A拒绝当前版本原生运行/预算未消费，开启P1-v2 `P1V2_SINGLE_LEGAL_EDGE_ONE_SHOT_EXECUTOR_AND_ACCEPTED_PRODUCTION_CONSUMER_CORRECTION` 零原生最小纠偏（持久消耗前receipt/唯一id/commit/前态/pins绑定与异常持久失效；Stage1实际accepted production写材料+ledger、Stage2实际读取生产材料、blocked-source负控；完整前后bytes/ledger/仲裁/资源credit扣减/不敏感STOP；主入口单buffer防TOCTOU；不增合成夹具/不重复O1/不通用门禁/不自行u1r.step/不READY；纠偏后D准入复审+另请一次原生授权），S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D P1-v2独立审计限定接受零原生工程纠偏（88 pins/84 manifest、本地同root重复防护、正常五件evidence可恢复、33赋值/28唯一格/credit扣减、分阶段实际产品读取V关系、控制流/单buffer归档门）但阻断准入：D-P1V2-01 84 pins无bases/U1-R路径、冻结物理源码/微ROM未外部受审SHA绑定、sentinel无受审commit/host/authority；D-P1V2-02 step异常实际1报0、post-step异常丢边界bytes、final receipt追加失败仍COMPLETED；D-P1V2-03 V=A_R W非旧W，V=W规则1/27、输出2/27、删Y26/27、Q系数0改24/27，产品贡献≠机制系数功能保持；A按先前停止条件正式关闭当前P1-v2执行器原生准入路线为BLOCKED_NEGATIVE_EXECUTOR_ROUTE_CLOSED，不批准398c5468原生/live sentinel/预算，不自动第三轮修补/不追加新任务/授权/通用门禁，保留全部资产与反证；未来若无新的显式用户/A科学任务与硬约束则无自动后继，S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：依据用户明确授权开启P1-v3 `P1V3_EXACT_FROZEN_PHYSICAL_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE` 零原生窄范围最小纠偏，仅处理D-P1V2-01冻结U1-R物理源码/微程序/受审commit/host/authority精确身份绑定和D-P1V2-02异常attempted/completed、post-step完整边界bytes保留导出、legacy checkpoint导出异常fail-closed、final receipt追加失败非COMPLETED；不授权u1r.step/自然/预算/真实live sentinel或claim；不新增合成夹具/不重复O1/P1数学或原归档扫描/不建通用门禁平台；纠偏后交D独立准入复审并须用户再次明确授权才可申请有界原生测试；S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D P1-v3独立审计限定接受精确身份绑定（冻结源18/微程序2/loaded pins9/前态一致，110 pins/106 runtime entries，错误commit/host/placeholder/frozen expected全拒）与四类命名异常回归修复（step attempts1/completions0、post-step保留pre/legacy/obs、legacy checkpoint异常STOP、final receipt异常STOP；normal mock/Stage1/Stage2/credit保持），但D-P1V3-01独立注入result.json写失败显示最终receipt先于结果导出并已签COMPLETED、inner异常被吞，磁盘无result.json仍返回P1V3_COMPLETED且receipt末行COMPLETED/errors空（一次性消费/重复拒绝正确）；A按停止条件最终关闭当前执行器路线 `P1V3_BLOCKED_NEGATIVE_EXECUTOR_ROUTE_CLOSED_FINAL`：edb61fda不准入原生/不创建live sentinel或claim/无预算/不自动P1-v4/不追加新任务授权/不扩门禁或合成代数；保留全部有限资产与反证；无自然/M9/H2/READY/Stage9/10/D04，当前无自动后继，未来需用户提出新显式科学任务或明确窄范围授权再立项，S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：接受D对P1-v3路线最终关闭的增量核验（远端main=84329496无新提交，五文件一致，D原件哈希4/4，冻结物理/旧证据未改，无新运行器/实验/预算，next_task=null，无新requirement/授权）；确认P1-v3结果写入失败假成功仅为执行器证据提交工程反证，非最小单元组合理论/机器不能形成新有效机制的科学反证，旧新机制共同真实生产/内生重组递归/Stage9/10仍未证实；接受科学方向应重审机器基础组合规律而非继续执行器修补；当前无用户明确新科学任务/窄范围授权，A不自动立项/不追加requirement/不批准原生/预算，待明确授权后再开（不预设扩92格/槽/标签/免费侧信息、不以历史身份认证替代功能继承、原生测试另行授权），S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：接受D最终关闭核验 `VERIFIED_CLOSED_NO_NEW_SCIENTIFIC_INCREMENT`，停止重复性关闭审计循环，P1-v3执行器路线闭环保留；依据D建议与用户下一步裁决开启T1 `T1_MINIMAL_UNIT_BASE_COMPOSITION_LAW_FOR_MECHANISM_FORMATION_RETENTION_REUSE_RECOMBINATION_AND_RECURSION` 零原生（B数学+C/Codex，非执行器/门禁/合成夹具/旧代数/原生预算，无M9/H2/READY/Stage9/10/D04）：从M1–P1v3有限正反证反推并形式刻画最小单元基础组合结构（材料/主体/历史版本、机制形成/生产/独立消费、组合重组算子、生命周期/资源/观察）对机制内生形成、旧功能保持、源变化贡献复用、旧新共同生产不替换、递归积累的必要充分条件或严格有界不可能/最小基础改变；明确功能等价非全历史身份，92格等仅固定有界事实；输出结构定理/预测，若仅重复旧反证则NO_NEW_INCREMENT/NEGATIVE暂停，S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D T1独立审计限定接受修正必要结构约束（核判据`ker(F)⊆E`必要充分/商映射需`E⊆ker(F)`/共同未来动作右同余/单射≠旧功能保持；可访问保留路径必要非充分；联合商容量必要界；功能等价与历史身份分离），但以D-T1-01反证T1实际组合算子`(o,n)∘(p,q)=(o,q)`为矩形带幂等结合任意长仅留首o末n：81双组合54改变旧功能、729三元组486覆盖上一轮新贡献、链(0,0)→(0,1)→(0,2)中间丢失/27历史仅3终点纤维9；不接受递归积累充分定理/五性质完整见证；A判定T1结构构造NEGATIVE并暂停默认迭代 `T1_NEGATIVE_RECURSIVE_ACCUMULATION_WITNESS_STRUCTURAL_ROUTE_PAUSED`，保留修正必要约束与D反例；不自动T2/P1-v4/门禁/合成夹具/旧代数/自然，不追加任务/授权/预算；无新机器能力/Stage9/10；未来新问题须以完整未来功能商与真实合法载体/消费为准并跟踪发展中的M_{t+1}=C(M_t,N_t)，待用户明确新科学任务另行立项，S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：接受D T1最终核验（458a6a7b无新远端提交，五文件/四原件一致，无新任务授权），修正A T1裁决非阻断表述：`ker(F)⊆E`正确为`F(x)=F(y)⇒xEy`（相同F不得对应不同E类；不同F可同类/不同类），原公式与反例不变；T1保持NEGATIVE暂停、不自动T2/P1-v4；采纳D方向不再抽象加条件而回到U1/U1-R真实历史原件，开启U1H1 `U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS_FORENSICS` 零原生（B数学取证+C/Codex原始证据，无预算/READY/M9/H2/Stage9/10/D04）：选具体真实历史有效机制+后继生产实例，固定CSV/矩阵/账本/检查点/增量核验（不调用u1r.step/不重跑/不合成），定位形成/后继使用/具体物理转换或状态改变导致积累丧失，对照D-T1-01与核/路径/容量必要约束，从真实历史导出最小结构/关系/消费者约束与可证伪预测；不增合成夹具/抽象枚举/旧代数/执行器门禁，原件不足则NO_NEW_INCREMENT/NEGATIVE暂停，待D独立审计/A最终裁决，S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D U1H1独立审计限定接受两条真实历史链并纠正：A中P0=17在4450–4456七后态仍保持(G1 H亦17)，丧失是可执行资格/窗口消费非数值抹除，G0/G1在P0/child首填差异非完整等价，无独立HALT反事实不称永久；B中356后H仍留2，357 delta[1,9]:2→1为WRITE@56唯一激活字段并同值写1(360再现)，撤回U1H1“覆写即完全丧失/无读路径”广义结论，R0 355已变1；仅证历史差分激活/同值接受，未证旧值2对后继不同产物独立因果/机制保持；明确L1材料保持/L2历史保持/L3历史消费/L4机制积累，U1H1触及L3、L3→L4为关键断点；A开启U1H2 `U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_TO_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY` 零原生（B/C/Codex，无预算/READY/M9/H2/Stage9/10/D04）：从固定真实历史找L3激活→不同新生产产物→后继合法读取/消费/机制re-entry实例或精确缺口，形式化L3→L4必要结构条件与可证伪预测，不以同值激活/旧值恢复/增寿命/保护所有值/扩格冒充积累；不新合成/抽象枚举/旧代数/执行器门禁，证据不足则NO_NEW_INCREMENT/NEGATIVE暂停，待D独立审计/A最终裁决，S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D U1H2独立审计限定接受38081 compat 2244–2248历史门控资格改变与自身输出再激活（2244→2248 C1–C4有限L4入口）并纠正统计/报告：15为来源写者记录非关系级读，去重21字段→读边/10唯源字段/14目标旧读/7非目标旧读2字段；41 distinct-new事件7窗口末删失/34可查/27下一pre保值/7不保值；B355仅@56写child2无@80、cause[0,4]0→2/[0,66]0→2；2242 5条cause均[0,9]1→2；G0/G1 child 44格程序窗全pre/after相同，G0 2241已SEAL且P0→7、G1 2245才SEAL且P0→3，无外部消费者；强L4/内生机制形成/Stage9未证，保持强L4阴性暂停（C1–C4为有限域入口非一般充分定理，C5不普遍要求外部消费者或否定旧原语新组织，M/N/C与引理限固定合法域）。A与C能力互补未结合，禁止拼接不同历史作能力证书；A开启U1H3 `U1H3_HISTORICAL_PRODUCT_TO_EXECUTABLE_FUNCTIONAL_ORGANIZATION_AND_INHERITANCE` 零原生（B/C/Codex，无预算/READY/M9/H2/Stage9/10/D04）：固定完整同一合法原始历史先列原件/SHA/自然工程身份/覆盖，优先完整原始出生/后继执行历史及已有派生结果（不重复G0/G1计数/旧代数/执行器门禁），检索/验证产物形成/改变后继可执行功能组织并被后继消费保持且保留旧功能，形式化同历史功能组织/继承条件或有界反例/精确缺口与预测；无合格原件/无实例且无严格结构进展则NO_NEW_INCREMENT/NEGATIVE暂停，D独立审计/A最终裁决；S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D U1H3独立审计限定接受（15/15 pins、6/6 §200原件、68488状态/136976 attempt/34877 trace/14 BIRTH/0 alternate、1003/1003 program先写匹配；checker/结果一致、0原生），保留三项科研资产：14/14子体空ALLOC→父体44格程序写入→执行；UID6→7、UID7→8 pc5同字`[0,2,0,2]`WRITE(2,0)各45次跨代生产复用；UID9异址cell49=2→出生pc0→25794自写content0 2→0、后代10/11。纠正UID7 pc0四写均等父同址(仅1/46异于父同址)，非新READ创造而为历史复制+父gate后变；父继续执行不等于旧功能保持(UID6生7后provenance/selfwrite0等)；OFR改为有限实际WRITE生产复用；N1–N6仅本样本筛查非充分定理；M/N/C仅分账记号。强L4/新旧共同有效生产/最小物理内生重组未证，run200多层工程候选非自然最小U1-R不得与G0/G1拼接，Stage9/10未通过；保留三资产供基础组合规律重审，暂停强L4/Stage9自动迭代、不开启新任务（`U1H3_LIMITED_ACCEPTANCE_STRONG_L4_ROUTE_PAUSED_NO_NEW_TASK`），不重复§200/一般代数/执行器/合成/原生，未来仅凭新固定最小/自然原件或用户明确新任务授权再启；S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续闭环：接受D U1H3最终裁决增量核验（远端main=7cd84de3，D较550b2e8e无新提交/无重复审计记录：A裁决/CURRENT/HANDOFF/PROJECT_MAP/manifest一致、D原件4/4 SHA与逐字节4/4一致、Requirements46→46、next_task=null、无新授权、冻结/旧证据未改），确认A已采纳D全部纠正并保留三项资产；旧新有效机制共同生产/最小物理内生机制重组/强L4未证实，Stage9/10未通过；路线保持`U1H3_LIMITED_ACCEPTANCE_STRONG_L4_ROUTE_PAUSED_NO_NEW_TASK`，不重复§200/一般代数/执行器/合成/原生/新任务/新requirement；三项资产留作未来同一最小组合物理统一程序形成、生产继承与异址组合的基础结构问题科研资产。U1H3审计与裁决闭环完成并关闭重复性审计/裁决循环；未来仅凭用户明确新实质科学任务或新固定原始科学证据按§58五问另立裁决；S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续纠偏与开题：接受用户“执行 STOP≠科学 STOP”与commit 3b863ce1零步实际取证（UID8→9 25580 READ90=2→25581 WRITE child90=2→coverage route target49唯一hole49/父rule cell45=1→25582 WRITE child49=2；pure next_empty rule0/1/2(stride1/3/5)均49/3/3，异址目标由唯一空格+既有覆盖层强制，未证新自主寻址；冻结U1-R READ/WRITE同pre_rel共享P0/R0、WRITE不改P0、NEXT0/SET0独立供址，旧覆盖自动推进不可由单条现行WRITE直接继承）。保留U1H3限定接受/D纠正/闭环及强L4/Stage9未证，解除U1H3“不开启新任务”暂停，开启U1H4 `U1H4_PRODUCT_DRIVEN_SUCCESSOR_PROCESSING_RELATION_FORMATION_AND_INHERITANCE_COMPOSITION`（B/C/Codex，有界固定输入独立候选构造与工程计算、D独立审计/A最终裁决）：同一U1-R固定最小组合物理同一连续合法历史检验真实产物同时供值与形成后继供址/选择/规则条件并实际消费产生可区分有效生产后果、旧生产保持、后代通用继续；优先READ/WRITE/SET0/NEXT0/ALLOC/SEAL等现有原语，若不可表达给出具体合法状态/读写竞争生命周期失效边与最小通用物理变化，不加专用条件/目标保护/覆盖扫描/TTL/-HALT/标签/合成公式/执行器门禁；验收同域同起点连续工程链+匹配反事实及旧新生产共同实际发生；仅授权固定已提交合法前像上有界预注册工程转移/反事实计算，不授权新自然原始开局/自然/云/无界搜索扩窗/预算/READY/M9/H2/Stage9/10/D04，不改冻结/旧证据/A文件，不建并行当前整机；失败交付精确断点或NO_NEW_INCREMENT/NEGATIVE/EVIDENCE_GAP；S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D U1H4独立审计限定接受WPC-1局部真实生产供址因果（opening240 355拍旧WRITE child[1,9]=2+候选P0=2 vs control0 P0=0；356拍actual用P0=2写child[1,11]=1新首填保留old child[1,9]=2 vs control/baseline child[1,9]=1覆盖无首填）与组合冲突反例；纠正供值/供址耦合≠新材料载体（同一R0=2分别写child/P0，无child[1,9]→P0读取边，356 consumed不含child[1,9]）、保留旧材料≠保持旧功能（356实际READ@48/72与LOAD@84因[0,4]冲突均拒绝仅WRITE@56接受；旧链未保持/无后继消费/无共同生产）、control0零增量仍非中性（264/288/296 8/24拍状态偏离冻结基线；296新增[0,2]冲突拒绝SET0@0/44与三条WRITE共五条；288冲突集同仍拒绝有效WRITE）；接受预注册同提交/多轮纠错重跑/runner标签/成本未精化等证据纠正，不接受runner阳性标签或完整旧新共同生产。开启U1H5 `U1H5_PRODUCT_READABLE_ADDRESSING_JOINT_PRODUCTION_AND_FUNCTION_COMPATIBILITY`（B/C/Codex，D独立审计/A最终裁决）：从局部阳性+冲突反例反推最小组合规律，不调P0公式/不扩U1H4/不修执行器；要求真实产物材料被后继合法relation实际读取并改变供址/选择/加工结果（有reads/consumed/值因果），旧有效关系仍接受并产旧后果、新旧生产同历史共同发生、有限后继消费/生产；材料反事实改/撤真实产物保留合法前像/输入/旧关系非仅令公式增量0；显式成本分账；先单独提交U1H5预注册之后才可执行任何U1H5机器转移，结果后提交，禁止事后改契约/判据/调参/扩窗/隐藏重跑，出错/负结果原样停回A；不改冻结/旧证据/A文件，无自然原始开局/自然/云/无界搜索，无同链且无严格断点/最小通用候选则NO_NEW_INCREMENT/NEGATIVE或EVIDENCE_GAP；强L4/Stage9/10未证；S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D U1H5独立审计限定接受RT-1同拍材料传播/资格提前有限工程增量（opening257 2244第二轮SEAL@88真读consumed child[1,9]=0，withheld恢复2则无第二轮SEAL；2245父7非SEAL关系保留/子6接受；预注册15a80e83、18/18、6/6baseline、234/80 offered核验）并纠正：SEAL第一轮已offered同word/kind/writes，值2/0均合法，变化仅新增diff_material_reads资格谓词提前执行非材料值决定新加工语义/新机制；G1原idx260 tick2245已SEAL、idx261 tick2246子体同六指令/44格相同；opening288真读[1,27]=2但R0早为2，三拍actual=withheld状态/首填/封存全同，同值accept伪阳性撤回标签，2例严格科学阳性=0；旧优先规则为外加仲裁非内生兼容，withheld-base digest3拍因抽象成本不同，C3不可改判，第二轮成本抽象未精化，无自然/Stage。保留同拍材料传播/提前资格/withheld反事实/局部旧关系资产；开启U1H6 `U1H6_PRODUCT_VALUE_DETERMINED_PROCESSING_MAPPING_AND_JOINT_FUNCTION_COMPATIBILITY`（B/C/Codex，独立候选/固定输入有界工程计算，D独立审计/A最终裁决）：不调RT-1时序/不改C2-C3追阳性/不扩U1H5/不重复同SEAL链/不修执行器；让实际材料具体值/结构决定后继加工映射/目标/可执行词并被真实消费产生v1≠v2不同有效后果，非仅资格开关/同值/cost；不靠固定旧优先冻结旧接受，通用冲突/Q下旧关系仍接受产旧生产、旧新共同发生、后继有限消费/生产，显式成本分账；先单独提交U1H6预注册之后才可机器转移，结果后提交，运行前failclosed核验含自身/候选/runner哈希；禁止事后改契约/判据/参数/扩窗/隐藏重跑，错/负原样停回A；不改冻结/旧证据/A文件，无自然/云/无界搜索/预算/READY/M9/H2/Stage9/10/D04，固定已提交合法状态/tape，无同链且无严格断点/最小通用候选则NO_NEW_INCREMENT/NEGATIVE或EVIDENCE_GAP；S01唯一坐标与9a/9b/10/自然状态不变。 2027-01-01 A 后续整合：D U1H6独立审计限定接受MAV-1固定视图值映射与后继材料差有限工程增量（4450 actual/variant同前像/首轮3旧WRITE；源值2/0选地址2/0重派生READ@64/68/72写R0=0 vs2；4451 R0差延续；4452同WRITE@56写普通材料[1,56]=0 vs1），同时纠正：12/12映射关系冻结consumed不含新源字段、源由候选包装读取并附加、最终提交源均2/P0均18、选值仅在临时视图，固定规则≠机器内生机制；4451新激活READ/LOAD@84与旧LOAD@76提议R0冲突，[1,4]冲突拒绝五条致旧LOAD功能丧失，同拍旧关系保留≠跨拍旧功能保持；映射消费首轮rows1存在生产者被拒而消费者悬空的来源闭包结构风险；C1另有契约target92+selected与runner9+selected不一致，C3-C5不得事后只选step0改判，严格NO_POSITIVE维持，预注册独立提交/fail-closed pins为实质改进。保留视图值映射/后继材料差、4451旧功能冲突反证、视图/提交态分层、悬空来源风险及U1H2-U1H5资产；开启U1H7 `U1H7_MATERIAL_EXECUTABLE_MAPPING_CAUSAL_CLOSURE_AND_CROSS_TICK_OLD_FUNCTION_RETENTION`（B/C/Codex，D独立审计/A最终裁决）：综合U1H4-U1H6资产与反证，要求普通材料自身形成的可执行组织被真实机器读者解释并决定后继加工映射（非外部固定公式/临时视图覆盖），同一原子提交满足生产-消费因果闭包（消费者产物须有最终提交来源，生产者被拒不得接受消费者），同一连续合法历史跨拍保持旧有效功能并以消费者/生产后果验证旧新共同生产与有限后继；不能同时满足则给精确断点与最小通用改变；优先零机器转移分析，如需有界工程转移先单独提交预注册并fail-closed核验pins，执行后无改判据/扩窗/重跑，错/负原样停回A，不重跑U1H6/不加固定公式/不扩样本/不修执行器/不自然，冻结基座与旧证据不改，当前无U1H7成果。 2027-01-01 A 后续整合：D U1H7独立审计限定接受值来源负证据与有根来源缺口（受审cbdfb3d8/输入596ed3ec；664 reads中4事件15缺口涉及12消费者，actual6/variant9；12临时P0/3variant step3源[1,56]；纠正step0P0=18源[1,27]=2、step3P0=30(pre47)源[1,56]=2、12/12冻结derive实消费目标材料不直接消费源；悬空P/Q/C仅关系级负控；D同X0两关系P读R0=1写[1,27]=2与C读[1,27]=2写R0=1互证，值支持缺口0但根可达0，证明值支持/固定点≠有根因果闭包、同值异源不可替代；U1H6 compat三臂四拍44程序格差异0、[1,56]内容偏移47非程序，未证新可执行组织）；U1H7无新机器能力，不把旧证据再分析当进步。开启U1H8 `U1H8_MATERIAL_RULE_ROOTED_CAUSAL_COMPOSITION_AND_JOINT_FUNCTION_CONSTRUCTION`（B/C/Codex，D独立审计/A最终裁决）：不再以定义/判据/文档/审计报告为终点，实际候选构造+固定已提交合法输入有界执行（先单独提交预注册并fail-closed核验pins含自身/候选/runner期望哈希，执行后禁改判据/扩窗/重跑）或对具体候选类的严格结构反证；普通材料真实组织/版本自身成为可执行关系/加工规则由真实读者消费（原生材料词/SET0偏移0..4/LOAD/READ/WRITE优先，最小通用扩展须声明最小性，禁外部固定公式/专用地址目标/侧表/视图注入冒充）；同提交有根因果组合（合法前像/已提交版本或有生成次序/作用域/成本的中间信号，根可达，拒绝循环互证/生产者被拒悬空/同值异源替代并传播）；同连续历史跨拍旧有效功能继续实际生产、新功能形成有限后继（不固定旧优先/不隐藏冲突，继承4451旧LOAD反证）；无同历史能力且无严格反证则NO_NEW_INCREMENT/NEGATIVE/EVIDENCE_GAP停回A；不重跑旧矩阵/不扩U1H5-U1H6/不重复MAV-1/不修执行器/不抽象旧代数/不合成/不自然，冻结基座与旧证据不改，当前无U1H8成果。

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
| GAP-13 | BR-W 外部定义/Formation 组合能力 → U1-R 机器内生形成、消费与重组 | 归档局部因果与有限数学不证明内生组织；CLR-1已实测21次有限延迟WRITE与完整后继检查点；生命周期2次实测确认该夹具直接续算阴性（AGE释放、终态EOF）；T8 25,880次固定旧域筛查已一次性执行：G1 4320对严格差异0、formation 8160对严格差异593（formation_trial许可/128费用混淆），仅20严格样例逐项留存，余573为汇总不可补跑。旧F完整保持、跨生命周期继承、产物复用、重组及递归未证；OPEN，下一综合不得靠CLR-2/3局部修补或人工延寿，须另行预注册+D准入+用户授权。 |
<!-- MAP_GAPS_END -->

## 7. 地图维护

统一规范、维护触发及验收见 [GOVERNANCE 根对象契约](GOVERNANCE.md#root-object-contract)。不在此重复规范。

## 8. 地图版本与证据边界

历史维护流水及每次证据修订保留在[修订前完整地图](https://github.com/www51cy/chatgpt_asm/blob/20834adc770d090def3aa100525619b7708a6c4d/PROJECT_MAP.md)及 Git 历史，不在活地图重复追加。早期独立核验见[历史审计](science/PROJECT_GOVERNANCE/GROWTH_V03_AUDIT.md)。经 A 独立审查后有限采纳导航语义/冗余修订并修正图边与当前坐标：同提交同步 CURRENT_MAP_NODE=S01、MAP S01=IN_PROGRESS、U10=OPEN（保留资源/Q约束）；未新增机器转移、未关闭GAP、未改变科学裁决。仓库根检查通过；独立 D 语义复核及无聊天记忆新会话验收仍未完成。v0.5 纳入T8一次性25,880次与T5生命周期2次实测综合（AUD-201—207），保持48节点/89边/GAP-13 OPEN，不新增未证关系边；最终状态以T8_EXECUTION_FINAL_STATUS.json/结果为准，历史阻塞状态保留。

## 9. 附录：可机器检查的节点和边登记

<!-- MAP_META: version=0.9; status=DRAFT; owner=A; snapshot=64d159a9d34bccec59ddaa77b12403ec101c12fa -->

本地图唯一版本基线为 MAP_META 中的 snapshot（编制时的完整仓库 commit）；上文历史出处仅说明原稿来源，不参与版本判定。

前一版本[已审阅 v0.2 地图](https://github.com/www51cy/chatgpt_asm/blob/548a649b21b193d598204484faf772ab8c64599f/PROJECT_MAP.md)保留原验收标记；本次为实质修订草稿，不继承其验收状态。

登记是节点身份、问题、边及状态的唯一结构化索引；上文保留原件对应的细节与历史断点。OPEN 表示该问题尚未整体接受，不等于授权执行；DOCUMENTED 表示有文献/原件链接而非本轮独立复算。去向由出边计算，叶节点的停止/未决原因见边界；仅 S01 是当前坐标（由 CURRENT 标记确认）；U10 为 OPEN 资源/Q约束与成本反证保留。E 边仅表示整理者的问题展开；不能据此声称历史裁决/实际能力继承。N01 与 H08b 内部自然链保留在正文，不将不同候选连为 N 边。原 v0.1 完整快照：[原地图](https://github.com/www51cy/chatgpt_asm/blob/43ea7d92955b08b186c6642116537ce26c48cb1e/PROJECT_MAP.md)。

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
| U10 | 真实形成资格能否在固定合法控制与资源下成立？ | U09保37增2限定工程PASS，费用抽象且非独立谱系 | 69 offer需求55847>53248，CREDIT_REJECT；本次尝试停止；完整微动作/Q、独立前像OPEN；保留为资源/Q约束与成本反证，不授权执行 | OPEN | DOCUMENTED | [成本反证](artifacts/U1_R_UNIFIED/FORMATION_COST_RESULT.md)、[CURRENT](CURRENT.md) |
| S01 | 如何把最小单元组合、功能身份与历史消费落实为真实基础组合规律？ | BRW4/BRW5、U09/U10；R5B、未来闭包、§159/178/180 | 归档替代供值不等于互补；F3不要求新增状态；MC—UC为有限数学，RM-1冻结未执行；CLR-1固定21次实算确认延迟历史激活产生独立WRITE；T5直接续算2次实测阴性并至EOF；T8一次性25,880次旧域筛查显示G1严格差异0/formation严格差异593且与formation_trial费用许可混淆，仅20样例留存。CB-1 v4固定16次实算PASS_CB1_VALIDATION_16：单种子候选{0,2}→2/{1,2}→0等及controls/非材料拒绝合预注册，后继链s1组合写cell0 2→0、s2历史delta激活A READ读0写R0 2→0，legacy停滞；仅固定16次有限工程实测，旧F/完整下游/成本/自然未证；事后独立审计AUD232-237有限接受并结项，AUD235更正本轮D凭证为A转录而非独立D事前签发，后续禁止A自转D准入；事后审计AUD238-243接受原件/地图保持并启动统一基础组合综合（零转移），更正否定口径（未找到=OPEN、具体反例=NEGATIVE、明确类穷尽=有界否定、全体不可能须一般证明），将92/3槽/derive等视为当前实现而非唯一基础；首批排除单一固定三元值运算作为统一律与模块拼接，工作假设为内容规则支配的局部关系/贡献组合（HYPOTHESIS未验证）；下一实质交付须为同谱系可执行候选+预注册或具体否定证据，禁止多轮纯合同修订。已交付同U1-R包版本化候选UB-1（材料定义窗口组合v1，零转移）：材料冲突读对齐四格窗口普通材料表，无主机算术/选择器，unified内容窗口可形成关系，7种子静态预检含普通写表改变下拍组合结果链；仅HYPOTHESIS，待独立D运行前准入+用户授权执行固定16次。事后审计AUD249-253限定接受并明确16次范围不证表变化独立激活/严格单变量隔离/历史顺序来源保留；AUD252零转移核验原生合法derive路径不可达（live目标三元表恒三元，pending/free无三元异值冲突），源码/预注册/执行器精确版本不变，仍无D准入/用户授权、零执行。AUD252独立复核定限PASS且AUD254证明边界接受。独立D准入/用户授权入库后本地依赖完整，已按one-shot实际执行固定16次PASS_UB1_VALIDATION_16：16事件全COMMIT/11checks真，表控制{0,1}→2/1、{0,2}索引1→1、单写/非材料/unified内容兼容，链step1写表cell0 1→2解cell1→1、step2表变[2,1,0,0]同冲突→2，legacy停滞0；仅固定16次有限工程实测，不证表独立激活(AUD249)/单变量隔离(AUD250)/顺序来源保留(AUD251)/旧F/下游/D04/递归。事后审计AUD255-259有限接受结项；综合II约束：组合条件材料须原生进入relation reads/reads∩delta/成本，贡献历史不能无证明set压缩，四格窗口/固定索引/92格/3槽为候选接口非基础公理；下一可反驳命题=仅条件材料历史变化经同一原生激活律改变后继加工；AUD261纠正不将reads∩delta当唯一公理、AUD262有效历史等价、AUD263扩展至形成/复用/重组。已构造同U1-R版本化协议候选US-1（unified全92材料窗为规则、依赖分离read/trigger/write、无新主机公式/表模块），4种子静态预检含两普通写共同形成新WRITE规则并触发后继cell6 0→2、单贡献负控无新规则及compat对照；固定14次门控待独立D/用户；仅HYPOTHESIS未执行。事后审计AUD266-271：修正runner字段accepted/cost/read_keys（runner deb72916，源码01d88beb/预注册050314e4未改，零执行）；接受US-1与冻结unified物理投影等价，仅为协议验证非新基础物理；负控非严格单变量隔离；unified全窗扫描+9216/拍，加工范围由外部全窗扫描决定问题OPEN；未继承CLR1/CB1/UB1能力，统一综合未完成，不建US2/US3。AUD273关系类型修复：runner改读绑定prereg期望（单源，无WRITE_CHILD硬编码），新runner f517abab；零转移一致性预检PASS_RUNNER_PREREG_CONSISTENT（14预测步/全部kind=WRITE/compare_step全过）。独立D准入/用户授权入库后已one-shot执行固定14次PASS_US1_VALIDATION_14：14事件全COMMIT/10checks真，recombine_both候选两写共同形成新WRITE规则并写cell6 0→2(3WRITE)，legacy compat无变化、onlyB/C无新规则；仅为既有冻结unified物理能力验证非新基础物理。事后审计AUD281-287有限接受并结项，实际成本候选269518/legacy204997/差64521；综合III工作假设H-U：单一有限材料—规则改写结构统一材料/规则/条件/贡献/历史，依赖可分离、有效历史行为等价、资源按实际匹配改写；四类证据不拼成自然轨迹，同物理共同成立/自然/递归OPEN；不建US2/US3。已交付H-U初始原型UR-1但审计AUD295-303揭示：规则预装嵌套、初始递归产物闭包限制（不可生成闭包外新规则）、容量/信用/多重集/资源缺陷；已撤回8次执行（0/8），保留为负资产。已构造UH-1整合候选但审计AUD309-317揭示混用profile、历史无后继消费、表条件不入原生依赖、set压缩与三机制非共同Φ；撤回5次（0/5），保留原型负资产；已作Φ数学推导并计算部分赋值/依赖-历史代数；审计AUD340-347确认历史条件/消费身份/截断/F未材料化缺陷，UH-2前8次one-shot实算PASS结项；已新增不改源码的连续内生因果实验（机器step1写表条件产生step2历史delta触发冲突+单字段C.R0对照、内建持久一次性claim），连续新8次实算PASS并事后审计AUD398-402接受；AUD403-406更正功能分析：A raw1未实现/B raw2实现/结果2=B raw2/C同值写为事实，但A/B/C功能贡献与下游复用OPEN，数值新颖非充分/必要；按五层观察推进统一固定元规则+最小单元格+宽字符/实际后继复用/组织内生研究；已零转移计算冻结input律对内部48trit的宽字符变换（A/0/中/B改变24/27/26/28格，序列非交换），宽字符6次实算PASS并事后审计AUD420-429接受；同快照历史归一化反事实显示保留坐标重叠读取非必要条件（A eligible2→2/明3→3决策不变；AUD432更正：即时处理投影同而完整归档预测摘要不同，不称全状态/未来有效等价），局部无判别未来reader，保留有界阴性；AUD430-434接受后完成零转移统一基础组合综合（只读UH2三运行22调用/CB1/UB1/US1/CLR1归档，内容载体、表组合、窗口激活与有限记账为FACT，历史使用BOUNDED NEGATIVE，功能贡献/下游/共同Φ/自然OPEN）；返回统一最小单元/宽字符综合，旧预算禁重跑。AUD435-440接受后修复库存schema/严格校验与材料域9..100，并零转移完成显式最小单元组合备选数学比较（27二元律/81四格表；归档7表6不同op全非结合且固定标量律反例；1-4格/逐格/全局/部分赋值权衡；宽字符表耦合与历史/功能身份区分），不选必然格数、不建候选/预算。补全确认7次组合全为二元冲突费用8/索引0-2，三写者未实测，观测表(1,2,0)至少3格且三写者闭合需4格；历史保留坐标A为7窗28潜在目标、明9窗36字段但可达性OPEN，归一化阴性仅快照局部。AUD441-446更正受限律类/值集≠写者/4格条件并移除覆盖冗余分支；零转移729状态模型定义观察相对未来行为等价与同余，4见证显示局部投影非同余、历史可见性依输入词表、同delta不同历史值可行为等价、死状态输出观察不可区分；备选按因果表达力27/9/1（独立三异值81）/普通改写/资源合法性比较。AUD447-452归档delta-only压缩抽象反例并转原生比较：pre_rel重算7/7表提交一致；冻结276材料格内独立逐格表需828/1104不可能，3格不对齐原生4格窗且缺三异值，当前4格窗共享载体复现7/7，全局共享容量可行但多冲突OPEN，历史压缩原生未证。AUD453-458更正扫描与容量语义并严格计数；普通内容定上下文新比较：C0固定窗7/7，C1三格内容地址穷举92^3全0(最高6/7)，C2冲突值奇偶窗7/7与C0归档不可区分、有效表4格/槽但含宿主奇偶选择器且字段窗未测/三异值/多冲突OPEN。AUD459-464更正为查表备选非整机：C2 lookup-only在字段窗≠奇偶窗有隐藏4格未清除/未计费，并入读取产生资格-选窗循环或需新V_offer律，7/7属回溯拟合不晋升；C1 schema修正；110 preview网格判别冲突0有界缺席。AUD465-470更正C1/C2/C0措辞、归档三写者抽象无不动点循环3↔7，补预览ledger/依赖SHA，并按AUD470返回普通内容关系组合结构：81材料词目录、归档40 offered/9词kind零失配、204材料写98字段/2落在词窗（AUD474注：204中15值变189同值；2窗重叠均同值；63词为opcode类支持非合法关系）。AUD471-476追踪4条实际两拍链(fixed规则词改变→新offered关系→写15；continuous机器delta/表窗→冲突写12；UB1独立；no_table即时同值负控)，仅两拍有限。AUD477-482修tw[1]/完整签名/选中表项/严格阶段断言；W1写者规则词上下文min/max 0/7 vs C0 7/7构成有界障碍；坐标装配实际fixed链旧词[2,2,0,0]→两格改[0,2,0,1] WRITE arg1→新关系写[0,15]；UH2正链激活/reads/cleared/费用闭合核对。AUD483-488加强W1单写者项7/7互等≠结果、修正口径；按AUD488停止任意选择器排除，推导显式有限域共同内容组合律FCCL-1并验证C0 7/7、11/11费用公式、坐标装配、负见证与BI-a..d障碍；形式化非新源码/执行/共同Φ/自然。AUD489-494更正为受限描述性规范：字段专属域/固定tape有界tick、HOLE≠ABSENT、COMMIT条件费用与CREDIT_REJECT排除compare/composition、patch保持假设、非普遍循环；补有界归档精化24激活/11清除/40解码0失配、11费用、7表/7W1，仍非一般精化定理。AUD495-500修正4^(2*C*92)=4^552投影界、有限子集非闭包、独立delta/24激活精确/11清除/40分档解码0失配；新值-only二元函数穷举19683/729/27全0匹配（同有序对(0,1)结果1与2），同写值异上下文判别见证，GCR-1候选原语以C0复现7/7+坐标装配，非共同Φ/native精化。AUD501-506强见证同目标/写者三元组结果1/2、GCR去硬编码/排序/schema更正；定义执行受限step-package可执行原语ECP-1，C0与P均7/7表/11/11调用吻合，合成判别预测C0无提交vs P写[0,18]=2清[0,9]；P纯原语预测非机器运行/可达/完整合法。AUD507-512修ECP-1拒绝后陈旧查表(存活值重算)、P非三元值3回退、envelope抛错、CREDIT_REJECT rows/history保留、返回rows_out/history_out/rejected/blocked、selector未计费/legality未检查边界与严格ID/类型/基数/budget校验；归档7/7表与11/11调用仍吻合；P固定奇偶非内生、合成非原生可达。AUD513-518修ECP-1迭代最大移除拒绝闭包(256表字0 HOLE/48存活无效)、字段范围/材料写0..3/重复/陈旧读/offered≤69/读写≤306/budget校验、selector实际扫描计数、早期envelope、512历史不变量；构造合法World仅prepare零转移原生预览见证：C0无提交vs P写[1,18]=2清[1,9]，构造状态非归档可达/未step。AUD519-524补闭包144提交/112无提交/208一轮/48两轮/0非法、同时最大移除非最大可行子集；selector测试目标窗2精确4/6；selector工作一次遍历全部offered写条目(P=4328/C0=0，naive两遍805008)未计费；原生预览补完整prepare账本/直接derive重算一致/CHILD标签/实际费用。AUD525-530补selector helper与原语10/10等价；工作量C0/P总检查均4328(naive两遍805008/4328=186仅聚合检查减少)未计费；ineligible offered写者因果负控(结果1→2)属P声明语义；账本补initial_rows/word-kind/原语后继/native_step_successor=null；P仅判别工程控制不晋升共同律。AUD531-536补同值第三提议/等表项控制；结束常规ECP补丁；既有原生关系连续链写[0,11]0→2控制下一拍冲突表项字段11=2写[0,12]0→2(compare45/comp8/总40717)，fixed链改规则词形成新关系写[0,15]=2；无需新原语/候选。AUD537-542补fixed断言/连续负控/条件查表边界；下游审计：fixed call0创建[0,12]=1在call1被读/同值写/delta消费保持，最终[0,12]=2与[0,15]=2无后续调用；base_after≠history_after若下一拍会成为delta但无归档下一拍；缺失同种子第三拍依赖。AUD543-548修身份/接受消费/端点历史/端点词；精确端点prepare-only预览连续[0,12]=2与fixed[0,15]=2进入delta与依赖但C0只同值写changed=[]，无生产性新内容/关系；端点词op7不支持。AUD549-554修prepare-only边界/身份value-epoch-status/完整端点账本/native纯组合等价true/触发-供值-选择器角色；条件局部耗尽成立(rows/history=pre_rel→下一delta/资格空)非第四拍/全局吸收；材料保持≠功能保持≠递归积累；固定律无外部内容变化端点无新依赖路径。AUD555-560扩native纯组合等价范围、补条件耗尽仅无新外部输入不足/规则可用性≠资格/ABA反例；机制比较M1普通关系写内部实际新路径，M2宽输入外部资源(offered0/3/2,input0/24/22)，M3 GATE归档0事件/40活跃槽trigger_false0，M4 AGE0释放。AUD561-566修provenance/ABA/每归档19/40/0/0/宽输入accepted0/3/2/104写非变化/外部token≠结果函数；继承验证E5原始资产18文件(tick106 gate写0→1恢复、TTL64270)独立D04谱系；M1动态/谓词分离；有界可执行比较。AUD567-572修provenance实际中间写+消费物理阶段/E5严格manifest-phase/激活分离maintained-newly/productive OPEN非值变化/外部token≠结果函数；有界可执行机制模型含共享状态/谓词/4判别反例/见证不合并UH2-E5谱系。AUD573-578拒旧productive假YES改OPEN；实现有界有限闭包(delta由base/history、内容derive、纯physics INPUT/AGE/GATE、resources费用、合法commit/历史后继)，11归档UH2候选调用逐项一致；fixed端点配对干预delta(0,15)去除合格1→0/提交清除消失词仍可用。AUD579-584修productive归属/任意干预UNATTRIBUTED、Domain/World/HistoryWorld/tick-cursor-credit检查、默认native_one_pass精确拒绝语义与iterative独立变体、四写者fixture native抛错vs iterative空union COMMIT、配对干预同material输出、13次模型后继评估边界。AUD585-590规范化对象/prepare-commit信用顺序/分支测试/归属实际状态差异；条件定理256表字192三有效81全三元子集闭域111无效pair(48 pair0)充分非原生必要；停止模型修补转内容组织/可达性。AUD591-596接受条件原生证明(不同值材料冲突只在S2/3三元表/次级HOLE原生不可能/one-pass-iterative阻塞集条件重合非完整等价)、修iterative清delta回归；表分析81合法三元表仅3常量多值不变/含singleton0、归档7表全三元多值不变0、宽输入静态改表窗但组合0；区分合法性/输出不变/功能身份/可达性。AUD597-602表字pre_rel 7/7、4输出不在原值集/3一保持/14限制3保持11改变、条件singleton定理、功能身份条件未来可用；替代供值：同调用无替代raw，UB1表上下文变化输出1→2组织替代，US1需两贡献；功能等价OPEN。AUD603-608供值offered/participating分离/US1词控制更正(onlyB child-unavailable无offered/onlyC op8/控相同)；WRITE词奇4自写偶5子写，同类读键/写映射/费用同但词/读值/图像/后继词单元不同；局部函数≠完整后继/观测/行为等价。AUD609-614 D 27/27读/有效读/写吻合；激活改effective reads；delta17/共同历史delta59-60反例；原生竞争READ[0,1,0,0] P0=50区分odd variants；归档fixed call1 variant投影去word/read同而exact state异；观测相对非布尔普遍。AUD615-620独立delta(base9,12/variant9,11)；full stage baseline匹配归档、variant同费用写但cleared/rows/history异；patch后baseline下一offer WRITE arg1、variant[0,2,1,1] arg4 child无offer；投影现值相等不保前向同余。AUD621-626修费用信用顺序/pre-step token/源哈希；四odd args delta/next args/changes1,2,2,1；arg7正例next offer vs arg3负例无；条件定理最后trit覆写1保持self iff中trit偶。AUD627-632修helper费用/support；四variant第二阶段delta/actors/同值写/清留/306字段/EOF条件耗尽eligible0；产品使能fixed新关系/continuous上下文/US1联合/wide外部/E5谱系vs局部耗尽；停止odd/even普查。AUD633-638修continuous身份/context-only、fixed accepted15、US1目标15、wide跨拍UNKNOWN；条件激活极小性fixed冗余(空0/单3/双3)/continuous必要充分；材料形成两改必要(恢复9→op8、恢复12→even child CHILD0)；区分形成/激活/上下文/提交。AUD639-644四层可执行模型/固定谓词显式/连续真值推导/US1 target15特异/child推导/支持子集独立eff∩delta并跑纯模型；四归档调用全匹配；3×2(v,d)：all3 eligible iff d1、out12=v iff d1、novelty d1且v≠0、exact2 d1且v2、v0d1同值target+target11变化、v1d1输出1；六例COMMIT/40709/40717/Q合法；actor0 addr0 op7不支持；条件数学非原生复放。AUD645-650修输入合法性强制/q拒绝q_checked false/请求扣费compare分离/支持raw后算/8 u1r模块哈希/rows_out与accepted身份归档全等（四调用通过）；条件递推d1：stage2三例eligible3表2=2，v0/v1新target12后stage3清delta12、v2同值，全收敛rows/history11=2,12=2；d0不活跃；无新读者/目标；累积费用超GRANT为充足信用条件；实际端点= v2d1 stage1但planned2耗尽/credit不足，递推未归档未授权；既有fixed/US1 both新actor0 addr0写15新目标15，连续cond上下文无新读者，no_table_write/onlyB/C无。AUD651-656纠正信用错误：原生每拍raw/req vs GRANT、后继GRANT-charged，call0/1剩12539/12531且call1 charged40717>12539仍COMMIT；stage2 req40717≤GRANT通过，非信用/Eof阻塞而是授权耗尽。分离读者位点坐标/目标/值/激活/来源：fixed/US1 both新读者位点+目标15，连续cond无新位点/目标/值；递推reader/target派生。组织依赖：fixed/US1产物9,12改word op8→op2 self WRITE形成新读者+目标15；连续产物11改word表项0→2激活既有目标12无新位点/目标。AUD657-662修word连续性/反事实与观测分离/自写parity/激活identity/派生区分；US1 controls word both/onlyB/onlyC及仅both新读者+target15；谓词分离P9&P12形成、fixed激活冗余/US1新读者双键、连续delta11+v2 exact2、上下文输出无新位点且结构非充分需观测commit+provenance；整合OCC-C1..C5与material/activation/supply/commit/future reader显式依赖；端点15/12同事件无归档未来读者（UNOBSERVED非不可能，不拼接归档，不预装递推）。AUD663-668纠正US1/UH2激活子集（US1 0/2/2/3，UH2 0/3/3/3；D9 OR D12，形成P9 AND P12，US1/UH2非同一定律）；OCC改有界见证/证据准则（C4材料改变非普遍必需，C5证据边界，不称五普遍律）；冻结相位纯closure（仅加hook+只读phase view，JSON哈希不变）从fixed/continuous端点15/12得一步既有读者读取清除同值写路径，后继delta空，随后cursor=tape3/tick3为外部停止条件非结构阻塞；AUD669-674区分支持/供给（fixed旧目标读+R0值2，continuous目标窗口支持选中field11值2，非直接供给/不证新供给路径），完整reader/target-value映射相等，pre_rel比较，局部静止非全局吸收；81三元词指令/表双重角色，op7[2,1,2,2]指令不支持但表index2=2；81局部零delta纯closure探针36结构distinct reader+新target/13 reader既有/14支持无distinct/18仅表，op7单cell8中2形成distinct reader+target；探针构造非内源可达，外部输入/gate与内生产物分离；US1不同律/widechar/gate独立不拼接。AUD675-680按addr0新关系重算81词：36新pair/4既有pair/9空写ALLOC/14无关系(9 SEAL/5 even WRITE)/18不支持仅表，6/40同值；READ/LOAD同读坐标/R0写但fields9/10读值异；gate事件[0,78,0,0]同值无材料改变（内部固定物理非外部源）；Q直接st.legal；prefix(2,1)不变量：关系写域11/12不交prefix9/10，支持需改9/10，不变阶段/same offered下relation-only步保持prefix，外部输入/内部GATE/新关系为可能破坏来源，非全局阻塞。AUD681-686修READ_0_1_2_2/E5标签；端点69词66 op7+3 WRITE addr48；九后缀fields11/12同三写映射，72子集只写11/12无prefix/family违规；SHA48 ROM 11×3889=42779，trigger匹配仅02 gate fires同值无材料改变；加强ABSENT/TTL前闭包保族（tick/cursor/history/credit不称不变量，扩展ABSENT假设非授权）；widechar输入ROM反事实：8 token×3 actor匹配D，四前缀破坏[0,49,66,20013]，65/26126不破坏prefix但新材料路径，ABSENT基线无新关系；AUD687-692 subset异常0；token49 LOAD arg8 eligible但R0冲突blocked不参与/不贡献，union写P0=4与11/12=2，paired history actual/pre-input13 vs zero0，结果word仍[2,0,2,2]且cursor3=tape长度无未来步；材料/控制写与accepted/selected supply/causal output归因分离；prefix_after注明pre_rel after input/age/gate；不拼接widechar历史。AUD693-698子集干预（去(0,0)同union；去(0,36)R0=2两提供者；去(0,0),(0,24)R0=1，非原生状态/费用复放）；accepted协议13 vs participants4/blocked9/union值提供者分离；历史delta12非必要（pre-input support{10}仍13）；当前value12供给与历史delta区分；addr24同值提供者读product12拒绝新LOAD生产性继承；P0 3→4条件新增field13读（条件移位非观测执行/不扩tape）；EOF未来读者UNAVAILABLE/UNOBSERVED非否定功能证明。AUD699-704条件后继union（tick3/cursor3/82delta/假设ABSENT仅费用）：declared支持匹配D（addr48{2}），native effective target-window给addr48额外delta15→{2,15}；全union [P0=5,field13=1]，R0 blocked，credit40920≤GRANT；history-only P0归一化declared移除0,8,48，native移除0,8保留48 via15仍union13=1；P0值恢复3改变targeting（读12/WRITE12/NEXT0 P0=4），hist4仅激活；控制值targeting与历史激活区分；P0非材料trit；无内生递归累积证明。AUD705-710 D撤回AUD702 addr48声明；100/100支持列表、四例费用256/256/255/255与req40920/40920/40919/40919、eligible11/9/8/11、participants2/1/0/2、union匹配；WRITE48有效支持P0=4{2,15}/norm{15}/restored3hist3空/hist4{2}，delta15单独足够，value13 2→1；helper ABSENT仅费用/无物理阶段/history clearing/full state，conditional union非actual commit/credit-Q前patch，四例legal/within credit但非通用完整转移；统一组织依赖模型六层综合按继承能力/资源边界/可证伪可达性非cell count，不预装评估器；局部P0研究CLOSED_AT_BOUNDED_WITNESS。AUD711-716修token65来源/US1竞争/可证伪性；可执行外部依赖映射7 held-out调用全匹配；SC1-5反例；A/B结构比较（fixed A0/3/3/3 vs B0/2/2/3；normalized P0=4 WRITE48 A{15}/13=1 vs B空；compare A256/256/255/255 vs B247/247/246/246；B eligible11/8/8/11；A匹配frozen effective reads）；无cell-count/评估器/P0扩展/原生。AUD717-722复用归档验证非盲held-out（raw committed7/7，eligible0/2/1/0/0/3/2，union sizes0/1/1/0/0/104/104，210 pairs）；B契约激活排除epoch/compare含epoch，epoch-only A13/B0/B+E13；B四例union/req40911/40911/40910/40910/legal/credit全；七快照B committed6/7/history5/7/Qcredit7/7/能力损失2；SC1-3修正；结构C min-value材料冲突连续target12表2 vs C1被归档证伪，token49 successor无target12冲突。AUD723-728修正epoch（B移除隐式E保留显式epoch读；七快照B0/2/2/2/0/1/1 total8；A直接13，D报10；后继A13/B2/B+E13）；B costs/savings与history细节；C仅否定连续target12 exact inheritance非普遍 viability且显式费用；ABC负控关闭；候选CAND-CTX-CAP-1显式law+7/4零转移回归与A一致、当前maps未区分、未准入。AUD729-734确认epoch A13/B8（撤回AUD725 A10算术错误）；候选11maps无判别、七无冲突、四后继各3 R0冲突零mixed关系、无gain/saving；合法原子ALLOC反例（两live epoch1 parents+free slot2 epoch0；各103写；冲突(2,6)PARENT513/515；per-key union103 keys非法unfinished owner且Q invalid仍返回union/清history；native whole-writer空union合法）；候选缺nonternary/HOLE/stale/credit预检/原子history语义；per-key候选拒绝准入，返回context formation/bounded scanning结构瓶颈。AUD735-740候选拒绝确认无普适不可能；ALLOC比较器仅2 eligible address0；native保留两delta候选清两delta；ALLOC reads109/compare5060/requested39068 credit内Q非法；扫描23vs11差9216；46 offers两组23 distinct read windows dedup失provenance；有界精确因子化7+4回归全等A、无持久索引/无节省/GATE-AGE重算、仅工程等价无新物理能力；容量下上下文形成总结。AUD741-746聚合47/36/11/66；条件代数引理；factorized_stage修正credit/Q/COMMIT清理；ALLOC全46扫描eligible2无减少，group197 potential非actual、native清none、撤回过清；因子化关闭无收益无新能力；候选CAND-CTX-FORM-1 consolidates既有上下文形成无超越A见证；不扩P0/原生。AUD747-752因子化限制记录；D748聚合确认；CAND-CTX-FORM-1分类baseline consolidation非独立候选；容量包络abs/present bases/residuals、3 active avg6440/69=93.333条件界；候选CAND-CTX-ADDR-1 relation-word表在两归档冲突（fixed field10/continuous field12）均结果0 vs A2被拒，有界计算非不可能；不重标A/不扩P0/原生。81律审计Z3非结合/3 V半格需选bottom；完整旧F、跨生命周期继承、产物复用、重组、递归及自然未证，GAP-13 OPEN；详见§4.2；当前 IN_PROGRESS 坐标，整体问题仍OPEN（节点状态≠问题关闭） | IN_PROGRESS | DOCUMENTED | [综合裁决](decisions/A_BASIS_COMPOSITION_SYNTHESIS.md)、[CLR1实算](decisions/A_Q_GAP13_5_CLR1_SMALL21_EXECUTION.md)、[T8实算](decisions/A_T8_ACTUAL_RESULT_AND_NEXT.md)、[生命周期实测](decisions/A_CLR1_AUD194_196_FIX_AND_LIFECYCLE_RESULT.md)、[CB-1构造](decisions/A_AUD208_FIX_AND_CB1_CONSTRUCTION.md)、[CB-1 16次实测](decisions/A_CB1_V4_AUD227_231_FIX_AND_16_RESULT.md)、[CB-1事后审计与下一步](decisions/A_CB1_V4_16_POST_AUDIT_ACCEPTANCE_AND_NEXT.md)、[AUD238-243与统一综合启动](decisions/A_CB1_POST_AUDIT_238_243_AND_UNIFIED_SYNTHESIS_START.md)、[UB-1实际构造](decisions/A_UB1_UNIFIED_BASIS_ACTUAL_CONSTRUCTION.md)、[UB-1 AUD249-253与可达性](decisions/A_UB1_AUD249_253_SCOPE_AND_REACHABILITY.md)、[UB-1 AUD252复核与执行阻塞](decisions/A_UB1_AUD254_ACCEPTANCE_AND_EXECUTION_BLOCKED.md)、[UB-1 16次实测](decisions/A_UB1_16_ACTUAL_RESULT.md)、[UB-1事后审计与综合II](decisions/A_UB1_POST_AUDIT_255_259_AND_SYNTHESIS_II.md)、[US-1统一基底构造](decisions/A_US1_UNIFIED_SUBSTRATE_CONSTRUCTION.md)、[US-1 AUD266-271处置](decisions/A_US1_AUD266_271_RUNNER_FIX_AND_REPOSITION.md)、[US-1 AUD272-276一致性](decisions/A_US1_AUD272_276_RUNNER_PREREG_CONSISTENCY.md)、[US-1 14次实测](decisions/A_US1_14_ACTUAL_RESULT.md)、[US-1事后审计与综合III](decisions/A_US1_POST_AUDIT_281_287_AND_SYNTHESIS_III.md)、[UR-1统一改写原型](decisions/A_UR1_UNIFIED_REWRITE_CONSTRUCTION.md)、[UR-1撤回与最小装配约束](decisions/A_UR1_AUD295_303_WITHDRAWAL_AND_MINIMAL_ASSEMBLY.md)、[UH-1统一lineage候选](decisions/A_UH1_UNIFIED_LINEAGE_CONSTRUCTION.md)、[UH-1 AUD309-317与共同基础Φ](decisions/A_UH1_AUD309_317_COMMON_BASE_REQUIREMENT.md)、[Φ数学推导](decisions/A_PHI_MATHEMATICAL_DERIVATION.md)、[部分赋值组合代数计算](decisions/A_PARTIAL_ASSIGNMENT_COMBINATION_ALGEBRA.md)、[依赖-历史代数](decisions/A_DEPENDENCY_HISTORY_ALGEBRA.md)、[代数Errata与构造要求](decisions/A_DEPENDENCY_HISTORY_AUD339_347_ERRATA_AND_NEXT.md)、[UH-2固定Unified有效读取](decisions/A_UH2_FIXED_UNIFIED_EFFECTIVE_READS.md)、[UH-2 8次实测](decisions/A_UH2_8_ACTUAL_RESULT.md)、[连续内生实验](decisions/A_UH2_CONTINUOUS_ENDOGENOUS_EXPERIMENT.md)、[连续实验事后审计与功能分析](decisions/A_UH2_CONTINUOUS_POST_AUDIT_398_402_AND_NEXT.md)、[AUD403-406功能判据更正](decisions/A_UH2_FUNCTIONAL_AUDIT_403_406_CORRECTION.md)、[宽字符统一内容综合](decisions/A_CELL_WIDECHAR_UNIFIED_CONTENT_SYNTHESIS.md)、[宽字符UH2预注册](decisions/A_UH2_WIDECHAR_EXPERIMENT_PREREG.md)、[宽字符AUD411-415更正与复算](decisions/A_UH2_WIDECHAR_SURVEY_CORRECTION_AND_RECOMPUTE.md)、[AUD430-434更正与统一综合](decisions/A_UH2_AUD430_434_CORRECTION_AND_UNIFIED_SYNTHESIS.md)、[AUD435-440库存修复与最小单元备选](decisions/A_UH2_AUD435_440_INVENTORY_FIX_AND_MINIMAL_CELL_ALTERNATIVES.md)、[最小单元补全与历史覆盖](decisions/A_UH2_MINIMAL_CELL_COMPLETION_AND_HISTORY_COVERAGE.md)、[AUD441-446更正与行为等价](decisions/A_UH2_AUD441_446_CORRECTIONS_AND_BEHAVIORAL_EQUIVALENCE.md)、[AUD447-452原生组合比较](decisions/A_UH2_AUD447_452_NATIVE_COMBINATION_BOUNDED_IMPOSSIBILITY.md)、[AUD453-458语义更正与内容上下文备选](decisions/A_UH2_AUD453_458_NATIVE_SEMANTICS_AND_CONTENT_CONTEXT_ALTERNATIVES.md)、[AUD459-464依赖闭合](decisions/A_UH2_AUD459_464_CONTEXT_DEPENDENCY_CLOSURE.md)、[AUD465-470无不动点与关系结构](decisions/A_UH2_AUD465_470_NO_FIXED_POINT_AND_RELATION_STRUCTURE.md)、[AUD471-476因果链追踪](decisions/A_UH2_AUD471_476_CAUSAL_CHAIN_TRACE.md)、[AUD477-482端点组合备选](decisions/A_UH2_AUD477_482_ENDPOINT_COMBINATION_ALTERNATIVES.md)、[AUD483-488共同内容组合律FCCL-1](decisions/A_UH2_AUD483_488_COMMON_CONTENT_COMBINATION_LAW.md)、[AUD489-494 FCCL-1域更正与有界精化](decisions/A_UH2_AUD489_494_FCCL1_DOMAIN_CORRECTION_AND_BOUNDED_REFINEMENT.md)、[AUD495-500值-only不可能与GCR-1](decisions/A_UH2_AUD495_500_VALUE_ONLY_IMPOSSIBILITY_AND_CONTEXTUAL_PRIMITIVE.md)、[AUD501-506可执行原语ECP-1](decisions/A_UH2_AUD501_506_EXECUTABLE_COMMON_PRIMITIVE_ECP1.md)、[AUD507-512 ECP-1反例修复](decisions/A_UH2_AUD507_512_ECP1_COUNTEREXAMPLE_FIXES.md)、[AUD513-518 ECP-1闭合与原生预览](decisions/A_UH2_AUD513_518_ECP1_CLOSURE_AND_NATIVE_PREVIEW_WITNESS.md)、[AUD519-524 ECP-1计数与预览账本](decisions/A_UH2_AUD519_524_ECP1_SELECTOR_ACCOUNTING_AND_FULL_PREVIEW_LEDGER.md)、[AUD525-530 ECP-1工作量与因果负控](decisions/A_UH2_AUD525_530_ECP1_WORK_ACCOUNTING_AND_CAUSAL_CONTROL.md)、[AUD531-536内容控制上下文](decisions/A_UH2_AUD531_536_CONTENT_FORMED_CONTEXT_CONTROL.md)、[AUD537-542下游产品消费审计](decisions/A_UH2_AUD537_542_DOWNSTREAM_PRODUCT_CONSUMPTION.md)、[AUD543-548端点依赖预览](decisions/A_UH2_AUD543_548_ENDPOINT_DEPENDENCY_PREVIEW.md)、[AUD549-554局部耗尽与依赖路径](decisions/A_UH2_AUD549_554_LOCAL_EXHAUSTION_AND_DEPENDENCY_PATH.md)、[AUD555-560依赖路径机制比较](decisions/A_UH2_AUD555_560_DEPENDENCY_PATH_MECHANISMS.md)、[AUD561-566有界机制比较与E5继承](decisions/A_UH2_AUD561_566_BOUNDED_MECHANISM_COMPARISON_AND_E5_INHERITANCE.md)、[AUD567-572有界机制模型](decisions/A_UH2_AUD567_572_BOUNDED_MECHANISM_MODEL.md)、[AUD573-578有界有限闭包](decisions/A_UH2_AUD573_578_BOUNDED_FINITE_CLOSURE.md)、[AUD579-584有限闭包分歧与归属](decisions/A_UH2_AUD579_584_FINITE_CLOSURE_DIVERGENCE_AND_ATTRIBUTION.md)、[AUD585-590表域定理与信用顺序](decisions/A_UH2_AUD585_590_CREDIT_ORDERING_AND_TABLE_DOMAIN_THEOREM.md)、[AUD591-596原生表域与表保持](decisions/A_UH2_AUD591_596_NATIVE_TABLE_DOMAIN_AND_FUNCTIONAL_PRESERVATION.md)、[AUD597-602替代供值与功能等价](decisions/A_UH2_AUD597_602_ALTERNATIVE_SUPPLY_AND_FUNCTIONAL_EQUIVALENCE.md)、[AUD603-608 WRITE词行为等价](decisions/A_UH2_AUD603_608_WRITE_WORD_BEHAVIOR_EQUIVALENCE.md)、[AUD609-614原生读取者判别](decisions/A_UH2_AUD609_614_NATIVE_READER_DISCRIMINATION_AND_PROJECTION.md)、[AUD615-620独立delta与下一上下文类](decisions/A_UH2_AUD615_620_INDEPENDENT_DELTA_AND_NEXT_CONTEXT_CLASS.md)、[AUD621-626 odd-arg保持与阶段修正](decisions/A_UH2_AUD621_626_ODD_ARG_PRESERVATION_AND_STAGE_FIXES.md)、[AUD627-632条件耗尽与产品使能](decisions/A_UH2_AUD627_632_NEXT_STAGE_EXHAUSTION_AND_PRODUCT_ENABLING.md)、[AUD633-638产品使能与极小性](decisions/A_UH2_AUD633_638_PRODUCT_ENABLING_AND_ACTIVATION_MINIMALITY.md)、[AUD639-644四层可执行与3×2条件](decisions/A_UH2_AUD639_644_FOUR_LAYER_EXECUTABLE_AND_CONDITIONAL_GRID.md)、[AUD645-650条件递推与既有链](decisions/A_UH2_AUD645_650_CONDITIONAL_RECURRENCE_AND_EXISTING_CHAINS.md)、[AUD651-656信用纠正与组织依赖](decisions/A_UH2_AUD651_656_CREDIT_RULE_READER_SUPPLY_SEPARATION_AND_ORGANIZATION.md)、[AUD657-662连续性与组织约束](decisions/A_UH2_AUD657_662_CONTINUITY_OBSERVED_EFFECT_AND_ORGANIZATION_CONSTRAINTS.md)、[AUD663-668激活OR与端点闭包](decisions/A_UH2_AUD663_668_ACTIVATION_OR_AND_ENDPOINT_CLOSURE.md)、[AUD669-674支持供给与普通内容角色](decisions/A_UH2_AUD669_674_SUPPORT_SUPPLY_AND_ORDINARY_CONTENT_ROLE.md)、[AUD675-680局部结构与prefix不变量](decisions/A_UH2_AUD675_680_LOCAL_STRUCTURE_AND_PREFIX_INVARIANT.md)、[AUD681-686门ROM与widechar前缀](decisions/A_UH2_AUD681_686_GATE_ROM_NINE_SUFFIX_AND_WIDECHAR_PREFIX.md)、[AUD687-692八token ROM与token49见证](decisions/A_UH2_AUD687_692_WIDECHAR_ROM_AND_TOKEN49_WITNESS.md)、[AUD693-698 token49子集与归因](decisions/A_UH2_AUD693_698_TOKEN49_SUBSETS_ATTRIBUTION_AND_CONTROL_SHIFT.md)、[AUD699-704条件后继与P0干预](decisions/A_UH2_AUD699_704_CONDITIONAL_SUCCESSOR_UNION_AND_P0_INTERVENTIONS.md)、[AUD705-710有效支持与统一模型](decisions/A_UH2_AUD705_710_EFFECTIVE_SUPPORT_BOUNDARY_AND_UNIFIED_MODEL.md)、[AUD711-716外部模型与结构比较](decisions/A_UH2_AUD711_716_EXTERNAL_MODEL_VALIDATION_AND_STRUCTURES.md)、[AUD717-722 B全例与结构C](decisions/A_UH2_AUD717_722_B_FULL_EPOCH_AND_STRUCTURE_C.md)、[AUD723-728 epoch/C/候选](decisions/A_UH2_AUD723_728_EPOCH_FIX_C_SCOPE_AND_CANDIDATE.md)、[AUD729-734原子ALLOC反例与候选拒绝](decisions/A_UH2_AUD729_734_ATOMIC_ALLOC_COUNTEREXAMPLE_AND_CANDIDATE_REJECTION.md)、[AUD735-740 ALLOC会计与因子化](decisions/A_UH2_AUD735_740_ALLOC_ACCOUNTING_AND_BOUNDED_FACTORIZATION.md)、[AUD741-746因子化引理与上下文候选](decisions/A_UH2_AUD741_746_FACTORIZATION_LEMMA_AND_CONTEXT_CANDIDATE.md)、[AUD747-752容量与寻址候选D](decisions/A_UH2_AUD747_752_CAPACITY_ENVELOPE_AND_CONTEXT_ADDRESS_CANDIDATE.md)、[AUD753-758 W1继承/寻址修正/MAP综合](decisions/A_UH2_AUD753_758_W1_INHERITED_CONTEXT_ADDRESS_AND_MAP_SYNTHESIS.md)。最新综合：effective target-window/atomic whole-writer/ALLOC原子反例/factorization条件引理无收益/capacity envelope6440/69/CAND-CTX-ADDR-1 exact inheritance拒绝；W1单写者词障碍继承自AUD483-488七冲突，非新障碍；CAND-CTX-FORM-1为baseline consolidation；约束链接BR-W（参考非已证祖先）/H04/H05/H10/U10/D01-07；B损失exact projection/history非必然功能；UH2语义限UH2；下一要求从ROOT/Q3-Q5推出既有组织保持且实际参与另一有效组织形成并区分保持/替换，先评估归档正反证据；无新节点边/无新候选准入/无原生运行。2026-12-31 A R20–R22 SMC路线阴性结项与重大路线纠偏：R20/R21局部联合生产与材料反馈有真实科学增量，R22固定域完整功能阴性无新增经验证机器能力；停止SMC/旧结构默认重复实验与更严验收复验，保留旧资产/反证/冻结原件；开启M1全资产综合、基础组合数学反推与独立继承性新整机构造阶段（非R23同结构复验，见[A裁决](decisions/A_UH2_ORIGIN200_R22_NEGATIVE_ADJUDICATION_AND_M1_MACHINE_SYNTHESIS.md)），以机器实际新增能力与旧能力保持验收，未授权自然运行/READY/Stage9/10。2026-12-31 A 接受 D M1 独立审计：M1-FFFM 仅有限预置回执握手工程/失败约束资产，公共产出反馈/无预置新单位形成/同机继承未成立，关闭其默认扩张路线；开启 M2 独立材料产出消费、无预置第二单位形成与同机 U1-R 继承结构构造（非M1优化），详见[A裁决](decisions/A_M1_FFFM_AUDIT_ADJUDICATION_AND_M2_STRUCTURAL_CONSTRUCTION.md)，无自然运行授权。2026-12-31 A 接受 D M2 独立审计：M2公共材料因果/空白复制形成局部有限接受，active 320历史前像251失败、仅7精确，同机继承未过；关闭M2-v1默认路线，开启M3统一active合法主体继承与功能形成/重组构造（非M2补丁），详见[A裁决](decisions/A_M2_IFM_AUDIT_ADJUDICATION_AND_M3_UNIFIED_ACTIVE_INHERITANCE.md)，无自然运行授权。 |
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
