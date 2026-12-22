# ASM 项目科研推演网络（PROJECT_MAP · 审阅草稿 v0.3）

> **对象契约**：类型=科研推演导航（审阅草稿）；初衷=保持从唯一初始初衷到当前的真实科研生长逻辑；职责=根问题、重大节点、E/D/I/N 关系与逻辑断点；边界=不记录日常流水、不替代 CURRENT 裁决或原始证据；维护/验收见 [GOVERNANCE.md](GOVERNANCE.md#root-object-contract)。

> 科学初衷 → 问题展开 → 证据/反证 → 构造约束 → 实际继承 → 后继问题。
>
> 整理日期：2026-12-22。原 v0.1 的证据来源快照（历史出处，非本地图版本基线）：[main@84c5542960dedba9e1a873968984fcb8bd06f2a0](https://github.com/www51cy/chatgpt_asm/tree/84c5542960dedba9e1a873968984fcb8bd06f2a0)。这是派生导航，不是新的章程、科研裁决、运行协议或机器科学验收。唯一当前裁决仍为 [CURRENT](CURRENT.md)，遵循 [CHARTER](CHARTER.md)、[AGENTS](AGENTS.md)、[GOVERNANCE](GOVERNANCE.md)；旧文件的历史状态不得覆盖最新裁决。

## 0. 如何读这张地图

本地图的「因果」首先是**科研问题为何产生、结果为何改变下一选择的推演关系**，不是声称不同实验的状态天然连接。区分四种边：

- **E（展开）**：父问题逻辑上产生子问题；此推演分类是本稿整理，不等于当年就有同名节点。
- **D（裁决）**：原件明确说因某发现、缺口或反证采取下一行动；有历史决定或交接依据。
- **I（继承）**：同一原件、源码、数学或真实前像实际成为下一构造/验收输入；须指出传递物，不能只引用报告。
- **N（自然历程）**：仅在同一冻结法则、同一完整起点及连续真实演化内成立；不同候选/干预臂/切点不连 N 边。

先读下文科研发生史，再查附录登记。每条新研究的初衷应由可辨认的前期事实、反证或未解问题产生；无法确认发生关系就保留断点。节点是科学问题而非人员、文件或任务编号。结果状态沿用仓库原裁决；REPORTED 表示历史线索，OPEN 表示不能确认。以下标示的「实测」「独立审计」均指**所链接原件的记录**，不是本轮重新运行机器。阅读文本规格、源代码、结果 JSON、矩阵 CSV、清单和既有审计不等价于逐原始压缩段重算；本轮零新增机器拍。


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
 Z --> A["ASM：独立多单元、递归与输入研究"]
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
 N --> E["资源可用、恢复存在仍无新首填，最终消亡"]
 E --> U["U01–U08：实际前像转成关系、整机与历史；旧能力丢失反证"]
 D --> U
 U --> C["U09：保37增2，限定工程PASS"]
 C --> K["U10：抽象费用/合法Q/独立前像尚未闭合"]
```

这是研究发生过程的概览；实线为正文所述研究问题展开或实际证据反馈，**不是**一条机器N自然历史。虚线为不可确认的早期发生关系；详细分支、回流、反证、边型和原件见下文及附录。

## 2. 阶段一：先查明这台机器实际做了什么，以及何谓有效机制

### 2.1 恢复历史基础与选择研究基座（H01 → H02；Q1–Q3）

| 节点 / 父问题 | 当时初衷、结果、分支及回流 | 原件及边界 |
|---|---|---|
| H01 / ROOT | 历史中探索局部代数、状态决定读取、内容与拓扑反馈、规则材料遗传及生产。先有历史研究，后有本仓库科学体系；不能把其起因、具体顺序、版本亲子关系凭现有标题补齐。 | [CURRENT §3](CURRENT.md)；[早期固定入口](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md)。G14-H/H5/H6/H7、G14-V2-R、M6c16-A、B26T–29T、B56T–60T、M52/M53、CEG、RC15/16 均按原记载边界，部分 REPORTED。 |
| H02 / H01 | 先恢复实际机器版本与运行语义，才能判断科学证据属于谁。原 v0.2 仍以 L567 为优先自然基座，U1 负责计算结构审查；2026-12-07 裁决 U1 为唯一主动研究基座，停止无科学增量的双基座统一 CLI/CSV/检查点调度，L567 独立冻结为对照。不是 L567 被删除，也不是 U1 是其已认证自然后代。 | [旧CURRENT 顶部明确裁决](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md)、[基座身份](bases/README.md)、[E1源码审计](engineering/audits/U1_E1_SOURCE_AUDIT.md)。U1 G14J historical-bootstrap-path-b，source pin 510d1520f；L567/D222/G1-C4 另立 profile。D02 记载两者共享历史局部律/状态/池；固定树比较核实两者 constants、fairpool、input_domain、isa、law、node、pool、state 八个同名历史核心模块 Git Blob 一致，但 L567 G1 与 U1 BootstrapPool 的门写、控制、资源配置不同。共享源码不证明版本发生顺序或自然祖先关系。 |

### 2.1.1 最小单元到 92 格：已证结构与尚未恢复的发生史（H01）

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

**最小单元诞生之前：更早主问题与意图收缩（REPORTED 考古）**。外部源工作区 `instructkr-claude-code` 的更早记忆记录（非本仓冻结原件，状态 REPORTED）显示：`project_d282_main_trunk.md`（内容 2026-09-07）把原始问题写为“自运行、无预指定方向的系统能否让历史改变未来产生差异的条件，并令该历史后果继续进入后续历史”；`project_master_intent_chain_history_as_cause.md`（2026-10-13，源仓库提交 `fe4412139`）给出 `G_t → H_{t+1} → M_{t+1} → G_{t+2}` 主科学链及 D282 之前的排除链：D3（差异获跨代身份）→ D24–D26（性状进化转向差异生成机制）→ D27（选择可改变生成器状态，但外部选择器/局部 L6-weak）→ D28–D30（内生组织改变价值/可达性 ≠ 选择规律内生 ≠ winner selection）→ D282（拆分可识别自由度）。**所以 D282 不是起点**；这些早期 D 线的原始件与逐字因果未在本仓取得，八步排除是源记忆的回顾整理（REPORTED，不当作唯一线性发生史）。2026-09-10 的 D282 意图重锚（不是最初文档）是 `H → Q → future realizability → H'`，即历史改变未来可实现性，且禁止“为得到 L5 而设计 L5”；2026-09-21/22 的 D282 L4 前沿记录把问题收缩到分叉/汇合历史可分辨的 BR-W 谓词；2026-10-05 源仓库提交 `af66fa90d` 才把该谓词实现为独立最小记忆构件（`bases/MINIMAL_UNIT/SPEC.md` 引用该记忆 §145–149，但该节逐字原文未保留）。**前序 D 线实验/排除提炼出的核心基础是“差异”**：历史要在后续起作用，必须先留下可区分差异并被读出；若差异不能保存或不可分辨，后续读取/消费/生产/再形成都失去对象。这是从前期失败与排除后验提炼的判据，不是先验公理，也不锁定唯一实现。BR-W 把该差异要求具体化为分叉/汇合历史可分辨谓词；最小性是相对 BR-W 谓词、B-box 约束、模型类和窗口的结论（`n=2` 无见证、`n=3` 有见证；放宽密度后 `n=2` 有 40 对）。未来仍可重新提炼其他结构以服务初始初衷，但必须显式标为假设并以事实、反事实和因果证据验证。2026-11-09 ASM 首提交 `2ae6159ee` 又以相同 Z3/729 起点独立起线，明确不导入 BR-W；本仓将其作为两条并行研究线，而不是代码祖先。**我们继承的是问题收缩、任务绑定最小性、Z3/729 数学起点、反例边界与可复算参考（收入 `bases/MINIMAL_UNIT/`）；不继承它为 U1/L567 冻结物理或自然谱系，也不声称 92 格由 BR-W 代码演化。** **代码/实验核验补充（外部源目录，REPORTED）**：实查 `urd_lab/brw/brw/runtime.py`、`channel.py`、`selfcheck.py` 只见外部事件更新、读出和两相位初始注入，不含自写回/跨单元消费/繁殖；原目录后续 `tmp/l5_reentry_*` 是另立三池冻结世界实验，正式结果仅为 `L5RC-FORM-REENTRY-CHAIN-SUPPORTED-LIMITED`（两轮/一次撤词/九单元，明确不读作自主规则发明或 L4/L5 闭合）；`urd_lab/asm` 的 E000 实际代码与 `results/E000/summary.json` 只证明 27/729/36 与 3,645 条同步乘积记录，不证明消费/再形成/自然选择。因此“最小单元证成差异保存/读出、不自动证成下游”有实际代码与结果支撑，而非仅转述结论；未逐件复核的原目录 1400+ 文档仍不宣称已审。这些外部记忆路径、代码与结果均按 REPORTED；如需完整恢复，仍需源仓库对象及较早裁决原件。

**最早初衷 → 最小计算单元（ROOT/H01）**。最初立项逐轮记录仍缺（GAP-01），但已经找回了一个具体且有规格、源码及测试的历史研究入口：[MINIMAL_UNIT 原件来源](bases/MINIMAL_UNIT/PROVENANCE.md) 和 [BR-W 工程规格](bases/MINIMAL_UNIT/SPEC.md)。2026-10-05 的规格记载，D282 L4-B 的问题是把真实分叉后仍存活、同末事件且汇合的两条历史区分开来；其工程化目标是构造一个独立、零依赖、可复算的最小记忆构件，而非预装完整演化目标。在 B-box 稀疏约束下，通过 A1+N1′ 的 11 个二状态候选基底均无 BR-W 见证，三状态、两步窗口出现见证；放宽密度后二状态已有40个见证对。这个事实说明最小性取决于物理约束，不能从局部记忆能力直接推出自然选择、递归积累或开放进化。

**共同数学起点与实际分叉**。[Cell 规格](bases/MINIMAL_UNIT/docs/CELL_SPEC_v1.0.md) 和 [cell.py](bases/MINIMAL_UNIT/brw/cell.py) 以三态 (H=Z3) 和二元输入为基础，每个输入对应27种映射，规则对共有729种，其中双置换强规则36种。[PROVENANCE](bases/MINIMAL_UNIT/PROVENANCE.md) 记载源码快照来自源提交 c7dd2af89，2026-12-21 包内自检17/17通过，2026-12-22 恢复至本仓库；该自检只覆盖L1–L3包内能力，未收录的1400+历史文档不视为已取得。根据[A 的谱系核查](design/MINIMAL_UNIT_TO_92.md)，源仓库记载 2026-11-09 ASM 首提交 2ae6159ee 采用同一 Z3/729 数学起点，却明确为不导入BR-W的独立研究工程，随后研究多单元乘积、递归、UTF-8输入与验证。**两者是共享数学起点的研究支线，不是BR-W源码直接演化为ASM**。这里的外部源仓库提交号、日期及“不导入BR-W”条款为 **REPORTED（A 原件记载；本轮未取得源仓库历史对象）**；本地 `bases/MINIMAL_UNIT` 的数学与自检事实和冻结 U1 源码可另行核验。

**实际整机构造为何需要内容与程序同时存在**。A 的谱系核查记载 2026-11-21 ASM VM 的两个源仓库提交 23b883b0c（输入域与48-trit局部律）及 e8013c1a2（ISA、节点、池与生命周期），并说明92格由归档规则带转录的局部律与程序带合并而来；**这两个源仓库提交号与日期为 REPORTED，本轮未取得源仓库历史对象**。但按 `urd_lab/asm` 源码、审计与另一会话转录中的 B71/B72 源码可还原：ASM 起点只有3态729；`CHAR-1`/`sector45` 为45态；B54–B58 的48态是研究者新加3规则位的设计物（审计明言“48态是设计物，不是演化物”）；B62T扩展为 N=60（48内容+12程序trit、6条2-trit指令）；B71T 是研究者重设计的 `engineered general branching VM`（`K=9,W=4,N=84`，4-trit指令：2-trit op覆盖9类+2-trit arg，新增 TEST/JZ/JMP 等，回应6指令无条件控制边界）；B72T 是 `engineered ISA`（`K=11,W=4,N=92`，新增间接指针/指针TEST，预置11个指令槽×4=44程序trit的通用修复-复制程序）；B74T继承 B72T 92格并加 SEAL 幂等补丁。**因此60→92不是自然演化，而是B71/B72的研究者ISA设计扩展；44/11×4的工程理由已可从外部转录源码 REPORTED 说明。** 但 B71T–B73T 未独立审计，原始包、`source/b74_unique_base.py` 及规则带原件未入本仓；在补回并独立复核前，92格只能按已给定设计分支/冻结工程基座处理，相关连续谱系结论停在 GAP-11。可直接核验的是冻结 U1 副本中的48+44=92布局、程序常量与ISA实现（见下）。将真实执行机制也作为同一可寻址、可读写、可继承的材料，是落实“规则等于内容”的工程构造；这一功能理由与当年具体为何选定3节、7位、11条指令的原始裁决分开，后者仍属GAP-11。

**早期探索的不同方向（REPORTED；不排序）**。[CURRENT §3](CURRENT.md) 记载 G14-H/H5/H6/H7、G14-V2-R、M6c16-A 研究局部代数、状态决定读取、历史进入加工及动力学等价；B26T–29T 探索45态可写T和内容/拓扑反馈，隔离后拓扑差异不独立保持；B56T–60T 探索48态规则带候选及人为复制的有限传递。M52/M53 有资源增加不保证发展、访问失联等线索。由这些线索可提出回查问题：为什么单有材料和拓扑差异不足以保持后继能力？但未取得足够原件确认哪一次试验直接产生下一次、45态如何转到48态或其是否为同一分支。CEG/RC、L567等历史也不能因编号或任务名相邻就认作谱系。

**最早可核实的完整机器结构**。[E1 源码审计](engineering/audits/U1_E1_SOURCE_AUDIT.md) 记录对 G14-J historical-bootstrap-path-b 源码、M6c16-A 和 G14-V2-R 归档的验证：96个共有源文件字节相同；M6c16-A 数学试验仅覆盖48三进制内容格，不覆盖整机ISA、门提交、TTL和保护，不能把它误当作历史上更早的48格完整机器。已恢复的 G14-J 完整单元为：

- 48个内容格 = 3段×14普通内容格 + 3选择格 T + 3规则格 r；
- 44个程序格 = 11个指令字×4个三进制格；
- 两者共同组成92格，程序材料能被真实执行；T3归档根的44程序格初始为零；通用内容驱动门会以48格状态参与计算，写入92格地址域。

每一14格局部节为7格cell和7格neighbourhood，三个T选择供体/路由，三个规则格随状态更新。后来的[widened律源码](bases/U1/G14J/source/asm_core/law.py) 让三节分别读取7位三进制窗口（共21位），因此覆盖完整UTF-8标量整数域；历史律只读低七位，不能倒称完整宽字符能力是最初三节布局的已证动机。[原始程序带常量](bases/U1/G14J/source/asm_core/_bootstrap/constants.py) 明确布局来自 archived rule tape，[ISA源码](bases/U1/G14J/source/asm_core/_bootstrap/isa.py) 确认两组三进制位分别编码 op 与 arg；11条指令是实际归档容量，不是数学最小性定理。三段局部状态、选择/规则材料以及程序执行被统一为92地址，并由D04继承为参考布局。具体证据与约束见 [MINIMAL_UNIT_TO_92](design/MINIMAL_UNIT_TO_92.md) 与 [U1下次迭代原则](design/U1_NEXT_ITERATION_PRINCIPLES.md)。

这些是可回查的布局/行为事实与后来的功能说明，**不是**“为何最初选14、3、11或44”的历史证明。当前[D02物理](design/D02_PHYSICS.md)也明确48+44、节点数、固定地址和三段几何并非需求公理；不可把当前结构当根本初衷或替它补造早期动机。GAP-11 专门保存这一缺口。[E1审计](engineering/audits/U1_E1_SOURCE_AUDIT.md)所列 NorthStar Recovery Pack、G14-H/H5/H6/H7、M6c16-A、G14-V2-R 是回查原始模型与决定的入口，尚未在本轮恢复其全部原件。

**92格机器之后产生的真实新问题**：E1恢复了92格矩阵、真实执行阶段、运行时与关系/账本；归档 T3 首生及指定检查点恢复获得限定核验。这使研究能够问“原程序/内容被填写后是否真的由后继消费、参与下一次生产”，而非只问填了多少格。H02选择U1为主动基座、L567冻结为独立对照的裁决先保证机器身份明确；随后 H03 的观察恢复工作和 H04 的实际功能判别形成两条互补支线。此处仍不主张92格是由 L567 自然演化而来的。

### 2.2 三条相互反馈的真实科研支线

| 节点 / 来源 | 为什么展开 | 实际资产、反证与去向 |
|---|---|---|
| H03 观察/恢复 / H02（D/I） | 不知道真实执行链、完整状态及断点是否等价，就无法作可靠因果比较。 | [E1–E5S](engineering/README.md)：92 格=48内容+44程序的只读矩阵、完整运行/关系/账本、JSON及CSV检查点、实际阶段观察与增量记录。E5 160000拍原profile见真实门写/复活与TTL释放，观察配对；非通用MRO验证。E5S4 长历史增长，E5S5/S6 外置历史需未来闭包。回流 H05、D04和D05，不作自然演化证据。 |
| H04 继承/功能因果 / H02（D/I） | 历史生产、程序差异和跨代读写能否证明实际功能保留？ | [NL54-R](artifacts/NL54R/REPORT.md)复算310万自然拍、133出生、一致的27读写链；源出生值连续保持0/27；49次无改值读取实际曾同值重写。P11非加性和背景依赖；整格必要与首次READ值必要分离。 [R2](artifacts/NL54R2/REPORT.md)实际内容→状态律→门→JUMP PC 局部中介，撤销局部变化不必消除生产。故需要区别材料、版本、功能、总效应。 |
| H05 历史进入未来有效状态 / H03,H04（E/I） | 既要保留真正影响未来的历史，又不能让观察账本变成物理；出生后父代仍可能写子，不能只在出生时判功能身份。 | [R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md)、[R5B交接](artifacts/NL54R5B/HANDOFF.md)记录21臂240072拍、材料总作用限定阳性、指定READ单独生产效应限定阴性；联合端口未证，停止UID41局部路线。继而[R6审计](science/NL54R6/AUDIT.md)检验生产周期关系生命周期，派生恢复历史不能冒充原NL53身份。 [未来闭包数学](mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)及[详细裁决](decisions/U1_FUTURE_STATE_CLOSURE.md)：充分投影、可达性、父代生后写、允许输入语言与输出契约；局部条件定理非全域闭包。 |
| H06 关系与组织 / H04,H05（E/I） | 如果材料值不是机制，什么才构成可生产、可再次形成的加工组织？ | [E5-S9](artifacts/E5S9/REPORT.md)关系经材料激活、新关系再影响门和加工，仍无持续递归生产；T3诊断非默认自然轨迹。 [B组织发展原则](mathematics/U1_ORGANIZATION_DEVELOPMENT_PRINCIPLES.md)把真实读、写、生成、组合端口与共同可达作为约束，区别关系图与物理消费者。后续实际候选验收以原生事件/矩阵/检查点为输入。 |

历史控制支线（H03→H06）：§52 人工槽合同不等于自然；§53 E6 实际164/81 fetch超额、checker FAIL，§54 GATE-FIX 门禁仍FAIL；§55/56 WN1两版均BLOCKED（不是自然阴性）。§57转有限数学而非再次修门禁；§58将先验消重、真实消费者、事实反馈工程、一次授权有界停止登记为 RM1–RM4。 [AGENTS历史协议](AGENTS.md)、[CURRENT §2–6](CURRENT.md)、[详细裁决](decisions/U1_FUTURE_STATE_CLOSURE.md)。这是管理/工程方法的纠偏，不是机器自身积累。

### 2.3 从局部作用到整体生产：为何不断出现新构造？（H06→H07→H08→H09）

下列分组依实际问题与关键决定组织，不将每个小节当独立实验；全部节号入口见 [D08历史资产索引](design/D08_EVIDENCE_INDEX.md)、[完整前期锚点](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md)及[§1–57历史页](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md)。

| 节点（来源） | 科学目的而非任务名 | 关键结果与对下一构造的约束 |
|---|---|---|
| H07（H06，§60–132） | 将关系生成、保留、调度、供值及生产组合为真实端口，验证旧生产能否兼容新增组织。 | §60工程有限PASS、自然继承FAIL；§62/63自写组合自然入口BLOCKED；§66–74接力及双消费者、§75起候选试验、§76–96组织联合和出生兼容。 [§94裁决](decisions/U1_BIRTH_COMPATIBILITY_GATE_SCREEN.md)明确门提案、程序变化、取指、消费须分账。 [§98裁决](decisions/U1_RULE_CARRY_SCIENTIFIC_POSITION.md)跨代规则材料能改变后继执行，但未证明生产功能。§99–132生产覆盖、来源、控制、资源、事务组合的具体结果见CURRENT同号；不能把同类材料接力组成9b。 |
| H08（H07，§133–176） | 将已有效的局部构造整体放进固定原始开局，让新旧生产组织真正共存、再生产；发现资源与消费的循环依赖。 | §133候选26246拍七原生出生、308程序格真实来源，整合原有生产不等于新独立功能积累。§138同历史供[§153](CURRENT.md)重建6→7→8→9组织链，9a有限见证；后继不消费。§146–149尝试驻留回收与材料边，真供值落到缺席子体，74/74写软失败，[§150](decisions/U1_RESIDENT_SUCCESSOR_ADMISSION_150.md)关闭此族并要求真实写端、目标端口、消费者。§154将资源Q、历史贡献H、程序交付G_P分解；[§155](artifacts/U1_FUTURE_STATE_CLOSURE/recursive_delivery_work/RESULT155.md)实际从真实末写编译步长51、首交6程序格但不出生。§157完成92格；§159真实写端跨代表达；§160实际NO_RESOURCE_HANDOFF：先有子才可认证、先认证才可释放，关闭。§161重新整合原始开局，[§163](artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/RESULT163.md)事实26246拍与两反事实证明步长撤销无出生、关闭路由仍出生但后继WRITE表达5→0。两者不是同一功能。 |
| H08b（H08 的进一步检验，§165–176） | 在相同自然候选内验证后续实际再消费、资源交接、生产角色共同可达。 | [§171原始开局](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/RESULT171.md)及[谱系数据](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/lineage171.json)：同一固定候选 8→9→10→12→13，步长51→47→85→31前三个实际用于后继生产，四角色真实表达；最后61次ALLOC全拒绝，31未消费。**此链可标 N**，其余§170干预只作 I。§172资源开放时已失去写端，§173终点90/92未出生；故资源、供值、完成不能孤立调。§174–176零拍提取角色/来源约束，不冒充新整机验收。 |
| H09（H08，§177–216） | 从已见真实材料贡献推进到旧功能与新功能因果并存、后代自身生成新的规则。 | §177–191多次材料跨覆盖、联合供值/匹配消费、新关系重表达及环境对照，局部因果阳性而整机继承有阴性（部分原件未齐）。§192–194匹配撤销、同历史出生交互+1；[§195](artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/RESULT195.md)14出生保持、后代比较影响真实写出并再授予，但16/44出生程序改变、旧后续分配/消费丢失，拒绝候选，不能以出生替代旧功能。§197–200比较新形成与兼容，§200原始68488拍14出生及旧账本保持、替代分支0消费，保留作为独立对照并关闭异址触发/同义码/指定地址修补。§201–216回归原生程序自写、生成器而非专用解释器；局部形成/共同生产反事实阳性，持续再表达未证。 |
| H10（H09，§217–230） | 为什么大量局部有效候选仍不能形成继承发展的整体？从真实生产与失败回提数学。 | §217将真实同源供值映射成 m=Ar (GF(3))，固定归属下秩/同组差限制，不是动态可达性；§218–222跨历史因果综合反证静态角色、数值模型并区分竞争、消费；§223–226祖先组合授予/反馈/联合还原产生有限作用，但未来有效组织保持失败；§227固定独立资源域无接口反证（资源可分区不等于组织可分解），§228固定单标量精确保旧输出与新值表达冲突；§229/230共同响应候选，§230原始开局完整49152/68488拍，旧出生11→6、仅2完整匹配，新增响应无跨代再形成，进程中止且封存前缀已有保持反证，关闭剩余额度。均见[前期固定CURRENT](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md)。 |

**H10→D01–09（D/I）**：项目负责人批准将§1–230作为需求探索与科研资产，转系统详细设计，不是重开第二个研究目标。当前欠缺不是更多同类局部证明，而是同一固定机器中的形成、有效消费、旧新共同生产和持续递归。证据范围仍9a有界，9b/10未过；不可把上述多版本及多臂拼接为同一自然谱系。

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
| D08 / 所有节点 | [追溯索引](design/D08_EVIDENCE_INDEX.md)：230节定位、真实Blob、需求→设计→实现→验收；[整体门](design/D04_SYSTEM_ACCEPTANCE_MATRIX.json)。 | 原索引230节中228标题定位、2编号候选路径定位、157节带编号资产；INDEX_ONLY_NOT_AUDITED，非科研历史的完整推演或逐项验收。 |
| D09 / D01–D08 | [集成设计](design/D09_INTEGRATION_DESIGN.md)：8模块、四次交付、验收分配。 [D三项增量复审](science/D04_ARCHITECTURE/REVIEW_SYSTEM_INCREMENT.md)绑定be71a85f，缺证误通过、合法状态/成本细化、观察恢复问题的限定设计阻断解除，允许A进入交付1。 | 既有实施有限结果保留；G1–G6、I1/I2/S门未整体关闭。 |

### 3.1 D09长程工程支线（D05→L01→L02→L03）

**为什么这条支线存在？** 若机器不能在资源限定、权威历史和可信恢复下真实连续计算，任何递归研究都被宿主和证据边界截断，而不是由机器科学事实裁决。四次集成交付后，新问题实际由多槽、多拍、性能、历史增长与中断产生：

| 节点 | 结果导致的下一问题与实际继承 |
|---|---|
| L01 / D09 | [D09交付索引](artifacts/README.md)：四次限定装配后单槽/单拍不足；M1合成三槽四拍68单元，继承权威观察。M2常驻以同M1原68单元、227操作和140回执对照，95.576→13.394秒，[M2原件](artifacts/D09_M2/RESULT.md)；完整发布尾恢复等故障推动M2-T/T2及M3增量认证；保留原物理和权威身份。 |
| L02 / L01 | M3同域认证限定接受→M4固定64拍→M5固定128拍，[M5交接](artifacts/D09_M5_ORIGIN128/HANDOFF.md)绑定080a0adf限定接受；停止重复128拍。实际历史与存储膨胀促成[M6集约历史](artifacts/D09_M6_PACK16/README.md)，继承M5终点、16拍/组密封、原件逻辑关联不变；密封字节身份不能由逻辑预知，转M7动态发布、活动尾恢复。 |
| L03 / L02 | [M7动态发布交接](artifacts/D09_M7_DYNAMIC_PUBLICATION/HANDOFF.md)、[M7-T接续](artifacts/D09_M7_TAIL_ADMISSION_PREREG/HANDOFF.md)：独立权威、发布回收、实际中断及活动尾接续须保持同根与原回执；恢复故障不能换身份或回退补跑。经过I06/I07/I08与F4限域合成验收，[I08预注册](artifacts/D09_I08_ORIGIN144_NATURAL_PREREG/RESULT.md)继承D04 479B核心状态、3×512B驻留历史及新根；初时runner限4352而阻断自然推进，[派生运行器冻结](artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE/RESULT.md)零自然拍，经后续授权才启自然历程。 |

L01–L03回流到 Q3–Q5的是**可执行、可观察、可复算的实验能力**，不把M2性能、M5单元数、M7发布恢复当作机器自然机制。M2–M7子分支的完整失败/恢复序链可从各HANDOFF/AUDIT继续展开，本稿未认证每份外置包。

### 3.2 I08 原始开局自然研究（N01，来源 L03 + D04/D06）

**初衷**：统一固定物理从原始开局而非选定后继、修改检查点启动；观察自然生产、后续功能表达、资源与寿命下的再次生产。I08有独立冻结身份，不能与§171、§200和U1-R拼成同一 N 边。

[N01 全轨迹交接](artifacts/D09_I08_ORIGIN144/HANDOFF.md) → W01–W17/EOF（同一连续 N 边；各窗口同冻结根/词带/身份及连续发布前锚）：

| 自然历程中的问题 | 记录的事实、反证及因此产生的后续问题 |
|---|---|
| 首次组织能否出现？ | 首生2242拍；真实首填与出生体取指及自改，后续须问是否持续使用与实际参与生产。 |
| W02–W06：后生是否保持、改造及消费程序？ | 真实自改READ曾复用；W03同值WRITE非材料新增；W06控制变化造成重复调度，虽有实际控制作用，不等于生产性递归。 |
| W05–W10：是否只是资源阻碍？ | 出生体多次ALLOC前像容量满；W10创始40000拍到期，待生子78/92随其释放，已出生后继保留；40885拍后继真正分配新子0/92。自然资源机会成立，下一问题是是否有真实写端和供值。 |
| W11：释放资源+执行恢复是否足够？ | [实际联合反证](artifacts/D09_I08_ORIGIN144/science_inheritance/W11_POSTALLOC_DECISION.md)、[机器结果](artifacts/D09_I08_ORIGIN144/science_inheritance/W11_POSTALLOC_VERIFIED.json)：实际40885至42242拍的新子合法存在，15次后生取指均HALT，14次由真实GATE恢复，而子始终0/92。A∧E∧R不充分推出生产性首填（限定该实际历程，非全域不可能）。 |
| W12–EOF：环境内容是否可重新恢复组织？ | 42242拍发生自然消亡，之后持续26246拍/446175空驻留记录至EOF；固定空驻留集合不变量，不是整个状态停止或所有机器必消亡。全史68488拍、1164297原子单元、4281原始段；累计1出生、170首填、17514后生取指、1266成功WRITE；无第二代完整出生或生产性首填。[EOF验收](artifacts/D09_I08_ORIGIN144/science_inheritance/EOF_FINAL_ACCEPTANCE.json)、[276格终点矩阵](artifacts/D09_I08_ORIGIN144/science_inheritance/EOF_TERMINAL_MATRIX.csv)。 |

D 于2026-12-22给出[EOF独立审计](science/D09_I08_ORIGIN144_EOF/AUDIT.md)：本地136 PASS、0 FAIL，外部出处40 LIMITED、8项归档异常不改变本地结论；A接受**限定结项**，不重跑、不补跑、不拼接、不重新打开自然运行授权。这条自然支线关闭是有效科学进展：资源可用、执行恢复和程序变化并不保证后继生产，须研究旧功能保持及内生重新表达。该反证不要求人为加资源、改HALT或保护指定地址。

## 4. 阶段三：关系驱动候选 U1-R——反证如何转成实际机器？

### U01 / N01 + D02/D03/D04（D/I）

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
| U10 / U09（当前） | 从候选的抽象费用升级为真实完整物理费用，合法域/资源/独立样本验收后才决定正式法则。 | [CURRENT最新裁决](CURRENT.md)。固定候选不再逐窗手调；128/offer是抽象预留，需精化推导/解码/GATE资格/竞争/合成Q/scratch最坏上界，固定GRANT=53248、拒绝/冲突计费与独立边界负控；完整Q/消费、独立谱系前像OPEN；不得替换公开法则、不得启动新自然运行。 |

### 4.1 统一候选实际继承什么？（I 边简表）

| 上游资产 | 已有具体落点 | 还不等于什么 |
|---|---|---|
| 冻结U1/§200/D04宽字符及内容形成、AGE | [现行物理](bases/U1-R/PHYSICS.md)、[共享转换源码](bases/U1-R/src/u1r/transition.py)，G0相位回归和B01–B09实际SHA48 ROM核对 | 完整旧ISA控制等价、所有全域成本已证 |
| R0真实读写与R1同快照组合 | [关系实现](bases/U1-R/src/u1r/relations.py)，保留实际读足迹与合成守卫 | 所有控制和独立绑定已形成 |
| G1差分历史与未来闭包数学 | [U1-R数学](bases/U1-R/MATHEMATICS.md)，H进入World/checkpoint、关系前件相交及匹配回置 | 完整未来等价或自然出现H新功能 |
| D05/I08实际历史与回执教训 | 单一内核连续性/外部journal，真实事件、动态锚、恢复与归档回归（U08） | 物理成本下降、完整外部独立权威、长程自然验收 |
| I08后生停产反证 + U08保持反证 | U09 真实形成资格及竞争先行，保37旧首填、两新增因果首填 | 不同机制身份、跨代共同生产、第二递归周期或开放演化 |

源码入口唯一不代表所有科学义务已完成。R0/R1/G0/G0A/G1 删除的是当前重复实现，不删除历史反证；其历史相位/结果和复算源身份必须从对应提交恢复。

### U09 的结果为什么产生 U10，而不是直接开始新的自然运行

U08 已经出现反证：简单替换读写路径、只增加激活或保持原字活性均可能丢失真实旧首填。U09 因此从三个丢失的首填前像提取形成资格，而不是指定下一次试验的目标地址。结果是在600工程拍中保留37个旧首填并增加2个，有实际来源撤除、供值修改和恢复见证；但两个新增来自同一原生段的不同切点。独立D仅签限定工程PASS，且128/offer仍是费用抽象，不是真实完整控制和资源成本，完整Q及独立谱系前像未闭合。由此才提出 U10 的新问题：**在保持已验证旧加工行为和新形成资格的同时，这个构造能否在完整合法资源/控制状态下真实成立，而非依靠抽象额度？** 若不能成立，是候选的有意义反证；不能凭旧首填或工程活性宣布自然能力积累。独立谱系前像仍待证，新自然运行并未授权。依据[形成结果](artifacts/U1_R_UNIFIED/FORMATION_RESULT.md)、[独立审计](science/U1_R_UNIFIED/FORMATION_AUDIT.md)、[CURRENT](CURRENT.md)。

## 5. 当前科学位置与为何是这一步

- 1–6：历史局部形成/加工/遗传/联合证据；7–8：有界因果作用及生产性复用，不能升为同一自然历史的全局因果闭合。
- 9a：已有同历史有限生产组织递归见证与有限因果贡献；I08独立自然轨迹消亡反证保留。U1-R formation 的工程阳性尚不改变科学坐标。
- 9b：**未通过**。尚无同一固定自然历史中可辨别的旧A保持且参与新B形成、A/B共同真实生产、后继再保留和形成不同贡献的持续证书。
- 10：**未通过**；开放进化及内生世界是研究目标。不得用出生量、活跃数、同值保持、缓存/工程扩展、更多人工组织替代。

当前唯一推进任务是 U10。其科学理由来自Q5：不先证明候选的合法资源/控制/Q、旧功能与新贡献，就无法判断后续自然变化是内生机制、额外物理能力还是测量错误。成本/Q/独立前像及相关D复审完成后，才由A另裁是否固定候选和允许新自然谱系；新谱系未授权，旧I08关闭。并无默认开新任务或扩大预算。

## 5.1 后形成的全局问题坐标（回顾性整理）

这些 Q1–Q6 帮助把当前事实放回科学阶梯，不是项目开始时已经决定的六条研究任务；E 边说明逻辑依赖，不声称原始历史依它们的顺序发生。D01–D09 也只在 H10 后形成综合设计，区别于早期探索。

| 问题 | 为什么必须回答 | 科学阶梯 |
|---|---|---|
| Q1 历史怎样成为可加工的物质？ | 若没有可保存、可变及可读的状态，过去无法影响未来加工。 | 1–2 |
| Q2 内容怎样成为实际加工机制？ | 值或程序字存在，不代表真实执行；须识别消费者、真实控制与生成条件。 | 2–3 |
| Q3 机制怎样参与后继形成并跨代保持？ | 遗传材料不等于遗传功能；需要实际继承、再表达、生产贡献。 | 4–5 |
| Q4 多机制怎样形成同一生产组织？ | 局部阳性相加不保证共同可达；需控制、供值、目标、资源时序共同成立。 | 6–8 |
| Q5 旧机制与新机制怎样持续递归积累？ | 仅一次联合生产或同类接力可能是替换，不是积累；需要同一自然历史内旧功能保留、新功能形成与再下一周期实际消费。 | 9 |
| Q6 新组织能否持续改变后续可能性空间？ | 有限递归发展是开放进化的必要研究前提，但不能据此直接认定开放进化。 | 10 |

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
| GAP-08 | 既有设计 → U1-R完整物理与功能继承 | G0/G1当前遗留P1/R1、BRANCH/JUMP替代、真实全部消费足迹、完整D04成本/Q、D05独立部署与全自然可达仍OPEN。用实际接口与原件细化，不能以源码整合为通过。 |
| GAP-09 | formation_trial → 普遍机制积累及新自然准入 | 600拍两个新增首填同原生段不同切点；缺独立谱系前像、自然起点、真实旧新功能共同生产和第二次递归的验收。筛选JSON component_id旧输入绑定注记及HANDOFF时序为审计保留边界。固定候选不得重新挑点追指标。 |
| GAP-10 | 9b → 10 终点 | 无证明；即使未来得到有限9b阳性，持续发展、可能性空间与开放环境条件仍需单独验收。 |

| GAP-11 | 最小单元共同数学起点 → ASM独立线 → U1的92格布局：实际发生史（部分恢复，60→92 断口明确） | [最小单元](bases/MINIMAL_UNIT/PROVENANCE.md)、[谱系核查](design/MINIMAL_UNIT_TO_92.md)、最小单元原件确认BR-W三态/729，ASM独立性为REPORTED；冻结U1源码确认48=3×(7+7)+3T+3r、44=11×4及92格统一地址；widened的21位窗口为后成的功能解释。外部源记忆提供 D282 意图收缩→L4-B/BR-W 的 REPORTED 线索，但 §145–149 逐字原文未保留。**代码/审计追溯：3态729（E000）→45态CHAR-1/sector45→48态（B54–B58，研究者加3规则位，非演化）→60态（B62T，+12程序trit/6条2-trit指令）→84态B71T（研究者ISA重设计：9槽×4trit，9类op+通用arg，加TEST/JZ/JMP）→92态B72T（研究者ISA：11槽×4=44程序trit，加间接指针/指针TEST及11槽修复复制程序）—均非自然演化；B71/B72源码理由仅由外部会话转录 REPORTED 保存，B71T–B73T未独立审计、原始包/规则带原件未入本仓。** 仍缺最早立项试验、3节/7位/11字/4位原始选择裁决与源历史提交独立复核。BR-W不是U1代码或自然祖先；只有依赖该早期连续谱系的历史结论保持未证；不阻断使用独立已证的冻结 U1/D04 基线。 |

<!-- MAP_GAPS_END -->

## 7. 地图维护

统一规范、维护触发及验收见 [GOVERNANCE 根对象契约](GOVERNANCE.md#root-object-contract)。不在此重复规范。

## 8. v0.2 原稿证据覆盖说明（保留历史核验范围）

直接读取了固定HEAD的README、CHARTER、AGENTS、CURRENT、GOVERNANCE及目录入口、decisions现存8份非README裁决、三版章程/旧CURRENT、关键HANDOFF、D01–D09设计及数学文档、代表性科学RESULT和AUDIT、原始结果JSON/矩阵CSV/清单、U1-R关系与转换源码。以其真实内容重建关键科研节点关系。本轮对 U01 实际重新取得 R0/source_pins.json 指定数据提交的全部20个原始gzip对象，独立计算20/20 SHA256和大小一致，总压缩字节1,008,898，5,440行JSON逐行索引连续、run一致、5,420段内相邻 after/before 相等。仅验证该来源子集而非全史状态摘要/物理重演。另读取EOF终点CSV，276个唯一(slot,cell)均为W11/EOF状态0、值3(HOLE)、changed=0；核对EOF最终JSON与W11反证JSON的数字，并读取D独立审计结果。文中72个不同仓库内路径均从固定HEAD成功读取。指定历史提交及原件链接用于进一步审查；未下载全部项目的原始gzip、全部历史包、运行器或外部Actions产物，也未复算动力学。部分旧HANDOFF链接因统一仓库整理已指向已删除源码或历史分支，以已登记的固定历史提交回查，不修改原件补链。本稿主张的只是有依据的科研路线重建，**没有新的事实验收或阶段升级**。


v0.3 本次是历史表达修订，不重复主张上述 v0.2 的实际复算。本轮回读当前固定HEAD的地图、章程、CURRENT早期历史、E1源码审计、D02物理、治理规范及前版验收与冷启动证据；未取得更早原始试验包或新增机器计算。GAP-11 为从原有 GAP-01/02 中显式分离的结构发生史缺口。本次追加回读恢复至main的MINIMAL_UNIT规格、来源、cell/witness/selfcheck源码、U1冻结状态/局部律及程序常量/ISA和A谱系核查；已有数学与结构来历部分恢复，未重新运行自检、未取源仓库1400余历史文档。前版冷启动允许读整个仓库，测试了任务接续和结构维护，并未单独测试地图能否让新读者复述实际科研发生史。该项待新版本独立复核，不否定 v0.2 已记录的维护验收。

## 9. 附录：可机器检查的节点和边登记

<!-- MAP_META: version=0.3; status=DRAFT; owner=A; snapshot=f6937718f0d94aef2f50f65442afaa9a9521aa18 -->

本地图唯一版本基线为 MAP_META 中的 snapshot（编制时的完整仓库 commit）；上文历史出处仅说明原稿来源，不参与版本判定。

前一版本[已审阅 v0.2 地图](https://github.com/www51cy/chatgpt_asm/blob/548a649b21b193d598204484faf772ab8c64599f/PROJECT_MAP.md)保留原验收标记；本次为实质修订草稿，不继承其验收状态。

登记是节点身份、问题、边及状态的唯一结构化索引；下文保留原件对应的细节与历史断点。OPEN 表示该问题尚未整体接受，不等于授权执行；DOCUMENTED 表示有文献/原件链接而非本轮独立复算。去向由出边计算，叶节点的停止/未决原因见边界；仅 U10 是当前任务（由 CURRENT 标记确认）。E 边仅表示整理者的问题展开；不能据此声称历史裁决/实际能力继承。N01 与 H08b 内部自然链保留在正文，不将不同候选连为 N 边。原 v0.1 完整快照：[原地图](https://github.com/www51cy/chatgpt_asm/blob/43ea7d92955b08b186c6642116537ce26c48cb1e/PROJECT_MAP.md)。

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
| H01 | 最小历史可分辨单元如何发展为可加工的整机材料？ | BR-W和ASM共享Z3/729；ASM独立研究与归档规则带 | BR-W限工程能力；U1的92格布局可在冻结源核验；源仓库提交号/日期及原始选择裁决为REPORTED/待查；GAP-01/GAP-02/GAP-11 | OPEN | REPORTED | [最小单元](bases/MINIMAL_UNIT/PROVENANCE.md)、[谱系核查](design/MINIMAL_UNIT_TO_92.md) |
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
| U10 | 真实形成资格能否在完整合法控制与资源下成立？ | formation保37增2但仅限定工程PASS，费用抽象且非独立谱系 | 128/offer抽象；完整Q、独立前像OPEN；无新自然授权 | IN_PROGRESS | DOCUMENTED | [CURRENT](CURRENT.md) |
<!-- MAP_NODES_END -->

<!-- MAP_EDGES_BEGIN -->
| 父 | 子 | 类型 | 触发/传递物 | 证据 |
| --- | --- | --- | --- | --- |
| ROOT | Q1 | E | 科学问题展开 | [章程](CHARTER.md) |
| Q1 | Q2 | E | 科学问题展开 | [章程](CHARTER.md) |
| Q2 | Q3 | E | 科学问题展开 | [章程](CHARTER.md) |
| Q3 | Q4 | E | 科学问题展开 | [章程](CHARTER.md) |
| Q4 | Q5 | E | 科学问题展开 | [章程](CHARTER.md) |
| Q5 | Q6 | E | 科学问题展开 | [章程](CHARTER.md) |
| ROOT | H01 | E | 历史必须可分辨才能研究其对未来的作用；BR-W隔绝仅记最后事件的伪记忆，最初立项因果仍GAP-01 | [BR-W规格](bases/MINIMAL_UNIT/SPEC.md) |
| H01 | H02 | E | 恢复基座身份，GAP-03 | [旧CURRENT 顶部明确裁决](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md) |
| H02 | H03 | E | 实际语义需要观察恢复 | [E1–E5S](engineering/README.md) |
| H02 | H04 | E | 实际读写需要功能判别 | [NL54-R](artifacts/NL54R/REPORT.md) |
| H03 | H05 | E | 完整状态与观察区别 | [R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md) |
| H04 | H05 | E | 材料与功能区别 | [R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md) |
| H04 | H06 | E | 关系与功能 | [E5-S9](artifacts/E5S9/REPORT.md) |
| H05 | H06 | E | 未来有效状态与共同可达 | [E5-S9](artifacts/E5S9/REPORT.md) |
| H06 | H07 | E | 按问题归组；具体历史归因见GAP-04 | [§94裁决](decisions/U1_BIRTH_COMPATIBILITY_GATE_SCREEN.md) |
| H07 | H08 | E | 按问题归组；具体历史归因见GAP-04 | [§153](CURRENT.md) |
| H08 | H08b | E | 按问题归组；具体历史归因见GAP-04 | [§171原始开局](artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/RESULT171.md) |
| H08 | H09 | E | 按问题归组；具体历史归因见GAP-04 | [§195](artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/RESULT195.md) |
| H09 | H10 | E | 按问题归组；具体历史归因见GAP-04 | [前期固定CURRENT](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md) |
| ROOT | D01 | E | 需求起源 | [需求](design/D01_REQUIREMENTS.md) |
| H10 | D01 | E | §1–230转为需求探索和科研资产 | [前期裁决](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md) |
| D01 | D02 | E | 设计问题/资产依赖；逐项传递需原件核对 | [物理](design/D02_PHYSICS.md) |
| H02 | D02 | E | 设计问题/资产依赖；逐项传递需原件核对 | [物理](design/D02_PHYSICS.md) |
| H10 | D02 | E | 设计问题/资产依赖；逐项传递需原件核对 | [物理](design/D02_PHYSICS.md) |
| D02 | D03 | E | 设计问题/资产依赖；逐项传递需原件核对 | [数学合同](design/D03_MATHEMATICS.md) |
| H05 | D03 | E | 设计问题/资产依赖；逐项传递需原件核对 | [数学合同](design/D03_MATHEMATICS.md) |
| H06 | D03 | E | 设计问题/资产依赖；逐项传递需原件核对 | [数学合同](design/D03_MATHEMATICS.md) |
| H10 | D03 | E | 设计问题/资产依赖；逐项传递需原件核对 | [数学合同](design/D03_MATHEMATICS.md) |
| D02 | D04 | E | 设计问题/资产依赖；逐项传递需原件核对 | [整机规范](design/D04_CURRENT_SPEC.md) |
| D03 | D04 | E | 设计问题/资产依赖；逐项传递需原件核对 | [整机规范](design/D04_CURRENT_SPEC.md) |
| H03 | D04 | E | 设计问题/资产依赖；逐项传递需原件核对 | [整机规范](design/D04_CURRENT_SPEC.md) |
| H10 | D04 | E | 设计问题/资产依赖；逐项传递需原件核对 | [整机规范](design/D04_CURRENT_SPEC.md) |
| D04 | D05 | E | 设计问题/资产依赖；逐项传递需原件核对 | [统一接口](design/D05_INTERFACE.md) |
| H03 | D05 | E | 设计问题/资产依赖；逐项传递需原件核对 | [统一接口](design/D05_INTERFACE.md) |
| H05 | D05 | E | 设计问题/资产依赖；逐项传递需原件核对 | [统一接口](design/D05_INTERFACE.md) |
| D03 | D06 | E | 设计问题/资产依赖；逐项传递需原件核对 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D04 | D06 | E | 设计问题/资产依赖；逐项传递需原件核对 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D05 | D06 | E | 设计问题/资产依赖；逐项传递需原件核对 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q3 | D06 | E | 设计问题/资产依赖；逐项传递需原件核对 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q4 | D06 | E | 设计问题/资产依赖；逐项传递需原件核对 | [科学验收](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| D06 | D07 | E | 设计问题/资产依赖；逐项传递需原件核对 | [D06/D07](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q5 | D07 | E | 设计问题/资产依赖；逐项传递需原件核对 | [D06/D07](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| Q6 | D07 | E | 设计问题/资产依赖；逐项传递需原件核对 | [D06/D07](design/D06_D07_ACCEPTANCE_DESIGN.md) |
| H10 | D08 | E | 设计问题/资产依赖；逐项传递需原件核对 | [追溯索引](design/D08_EVIDENCE_INDEX.md) |
| D01 | D08 | E | 设计问题/资产依赖；逐项传递需原件核对 | [追溯索引](design/D08_EVIDENCE_INDEX.md) |
| D01 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D02 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D03 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D04 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D05 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D06 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D07 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
| D08 | D09 | E | 集成设计依赖 | [集成设计](design/D09_INTEGRATION_DESIGN.md) |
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
| U01 | U02 | E | 问题展开；继承具体范围见正文与证据 | [R0交接](artifacts/U1_R_R0/HANDOFF.md) |
| U02 | U03 | E | 问题展开；继承具体范围见正文与证据 | [R1实算](artifacts/U1_R_R1/RESULT.md) |
| U03 | U04 | E | 问题展开；继承具体范围见正文与证据 | [G0协议](artifacts/U1_R_G0/HANDOFF.md) |
| D04 | U04 | E | 问题展开；继承具体范围见正文与证据 | [G0协议](artifacts/U1_R_G0/HANDOFF.md) |
| U04 | U05 | E | 问题展开；继承具体范围见正文与证据 | [ARCH0交接](artifacts/U1_R_ARCH0/HANDOFF.md) |
| U05 | U06 | E | 问题展开；继承具体范围见正文与证据 | [G1实算](artifacts/U1_R_G1/RESULT.md) |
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
<!-- MAP_EDGES_END -->
