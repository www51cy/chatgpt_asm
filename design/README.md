# ASM 系统详细设计入口

**2026-12-22 A 入口状态** 本页是系统详细设计目录导航；最新实际状态、开放项与任务以 [CURRENT](../CURRENT.md) 为准。下面保留 2026-12-15 起的目录与历史裁决记录，其中“最新裁决/CI暂停”等为当时状态，不再作为当前状态；当前自动验证见 `.github/workflows/engineering-verify.yml`。

**U1 下次迭代约束与最小单元谱系（2026-12-21 形成，2026-12-22 恢复至 main）**：[U1 下次迭代原则](U1_NEXT_ITERATION_PRINCIPLES.md) · [最小单元到 92 格谱系](MINIMAL_UNIT_TO_92.md) · [最小单元参考快照](../bases/MINIMAL_UNIT/PROVENANCE.md)。92 格/48+44/PC/三槽/TTL/243 容量为版本化工程结构；下次迭代保留原则，不修改冻结 U1，不启动新运行。

**2026-12-15 A 历史裁决** [D独立增量审查](../science/D04_ARCHITECTURE/REVIEW_SYSTEM_INCREMENT.md)三项设计阻断解除，接受be71a85f及38件绑定的限定设计。[D09交付1](../artifacts/D09_DELIVERY1/README.md)已实施合成工程回归，243槽1217单元字节一致，原始根零推进。下一交付I-04/05独立权威及恢复，I1/I2未整体通过。CI暂停，未授权自然实验，9a有界，9b/10未通过。以下旧状态以本条为准。

**2026-12-15 A 前轮历史裁决** [整体设计三项修订及增量复审](SYSTEM_REVISION_RECHECK.md) · [生效文件](D08_SYSTEM_REVISION.json)。a5f23f3d经理复算通过已知反例，来源缺证OPEN且0轮，Q+排除预置待封存控制，观察确认与恢复共用守卫。268a4482及6afba19e不变。D独立增量签批待，整体暂不冻结，D09正式实施和自然运行未授权，CI暂停，9a有界。以下旧状态说明以本次修订为准。

**当前阶段：系统详细设计。以D01—D09为工作主线，以§1—230前期需求探索、科学事实、数学、有效机器能力和失败反证为设计输入。** 前期固定锚点 `f4b511f7e3dd1eaa820c8d292637683b47c02d24`；冻结U1、L567及§200对照保持。230节不等于230个独立完整实验。本目录回答系统如何构造与实施，而不是按轮次积累实验报告；最新科研裁决仍以 [CURRENT](../CURRENT.md) 和 [HANDOFF](../artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md) 为准。

## 1. 九项设计交付（主线）

|设计|现行规格入口|应交付的内容|当前设计状态及下一交付|
|---|---|---|---|
|D01 项目根本需求|[需求v1.2](D01_REQUIREMENTS.md)＋[开放增补](D01_D02_OPEN_ENVIRONMENT_AMENDMENT.md)|R01—R17、目标与非目标、约束/能力/科学验收分层|基线D通过/A接受；增补获有限认可，G1完整复审待；保留已审Blob，明确增补优先|
|D02 基础物理|[物理v1.1](D02_PHYSICS.md)、[合同](D02_PHYSICS_CONTRACT.json)＋开放增补|P01—P12、物质、固定/动态边界、时间、资源、交互、开放环境|基线已接受；增补及具体候选符合性待对应审查/实施，不重做基础物理|
|D03 基础数学|[数学v1.1](D03_MATHEMATICS.md)、[合同](D03_MATHEMATICS_CONTRACT.json)|M01—M10、T1—T5及适用域、可执行数学、与D04/D06/D07映射|六项修订和21项回归已形成；G2独立复审待；按实际冲突定向修订|
|D04 机器整体构造|[现行整机详细规格](D04_CURRENT_SPEC.md)、[架构v0.4](D04_ARCHITECTURE.md)|状态布局、组成部件、实际端口、微程序、阶段调度、材料及资源生命周期、装配和边界|统一候选及细化规格已形成；本轮整合为一个现行规格入口，G3独立复审、最终接受待；不再以局部证明数量推进设计|
|D05 统一计算接口|[完整接口设计](D05_INTERFACE.md)|configure/advance/双确认/归档/回收/recover/observe/finish、身份、错误、资源及因果输出规格|已形成详细设计；§6补齐首版运行控制、类型化接口与观察数据结构，G4独立复审待；权威部署及实际故障测试属于D09实施|
|D06 自然组织与谱系|[D06验收设计](D06_D07_ACCEPTANCE_DESIGN.md#d06-自然生产与组织形成)|自然生产链、来源与消费、角色发现、合法配对及失败判据|与D07共用规范文件，已形成候选；G5审查和实际协议/实现待，不提前跑自然实验|
|D07 递归积累与开放进化|[D07验收设计](D06_D07_ACCEPTANCE_DESIGN.md#d07-保持联合与递归)|保持/共同作用/两次严格扩张、外部环境与有限性、OPEN/FAIL/PASS边界|已形成候选，G5审查待；真实科学验收为后续S门，不以设计证明开放进化|
|D08 科研资产追溯|[证据索引](D08_EVIDENCE_INDEX.md)、[需求追溯](D08_TRACEABILITY.csv)、[目录用途清单](D08_DESIGN_INVENTORY.md)|需求→来源→设计决定→实现→验收的双向链|已有230节定位及R/P/M/A追溯，新增[D05—D09设计选择追溯](D08_D05_D09_DECISIONS.csv)，新增[39项R/P/M系统分配](D08_SYSTEM_ALLOCATION.csv)，逐项对应规格/实现/验收；G6最终整合待|
|D09 系统集成实施|[集成与继承实施设计](D09_INTEGRATION_DESIGN.md)|部件装配、实施顺序、接口、回归/故障测试、整机前检与验收交付|实施设计草案§6细化8模块装配及4次集成交付；未批准正式实施或自然运行|

## 2. 规格版本与证据的使用

- D01 v1.2/D02 v1.1原基线保持，[独立复审](../science/D01_D02_DESIGN/REVIEW_V12_V11.md)为PASS_DESIGN_BASELINE_ONLY；[开放增补](D01_D02_OPEN_ENVIRONMENT_AMENDMENT.md)仅替换明确列出的条款，G1不自动PASS。
- D03以v1.1、[审计响应](D03_AUDIT_RESPONSE.md)及[收据身份纠偏](D03_GATE_RECHECK.md)为现行修订；[原独立审计](../science/D03_MATHEMATICS/AUDIT.md)六项义务与复审状态保留。
- D04以[现行整合规格](D04_CURRENT_SPEC.md)导航，底层以[结构合同](D04_ARCHITECTURE_CONTRACT.json)、[生命周期](D04_GENERATION_LIFECYCLE_CONTRACT.json)、[环境控制](D04_ENVIRONMENT_CONTROL_CONTRACT.json)、[输入微程序](D04_MICROPROGRAM_CONTRACT.json)、[SHA48微程序](D04_SHA48_MICROPROGRAM.json)及[字控制细化](D04_WORD.md)共同约束。旧版布局、哨兵和命名成本不得混用。实际候选固定268a4482，日志6afba19e。冲突须显式裁决，不能靠最新报告覆盖无关规范。
- D05现行接口使用[字日志](D04_WORD_JOURNAL.md)、[流式归档](D04_STREAM_ARCHIVE.md)、[版本边](D04_VERSION_EDGES.md)的已有成果。D06/D07消费D05外部观察，不改变物理。
- D08除初始索引外保留[D02](D08_D02_DECISIONS.csv)、[D03](D08_D03_DECISIONS.csv)、[D04](D08_D04_DECISIONS.csv)设计决定追溯；前期[固定总页](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/CURRENT.md)及[固定交接](https://github.com/www51cy/chatgpt_asm/blob/f4b511f7e3dd1eaa820c8d292637683b47c02d24/artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md)。历史缺档和反证按原证据等级保留，不为填索引重跑历史。

原目录198个文件按主体规格、现行细化、综合验收、参考实现、追溯、过程记录、验证协议、复算程序、证据试具分开导航，详见[用途清单](D08_DESIGN_INVENTORY.md)。原路径、源码、协议、原始账本和复算程序全部保留，不物理搬迁。研究时间序列已在Git与CURRENT保存，不再在本入口累计。

## 3. 设计完成与后续验收的关系

[整体设计验收矩阵](D04_SYSTEM_ACCEPTANCE_MATRIX.json)保留G1—G6（设计）、I1/I2（实施）、S1—S3（科学）的原状态及义务，不通过整理目录而升级或取消。设计规格明确、相互一致、依据充分、实现责任与验收判据可用时，才提交独立设计审查。设计级未决结构选择/接口矛盾须在本阶段解决；已经规定、但必须由真实实现/运行才能检验的义务应分配到D09和科学验收。凡需调整既有G门义务，A须明确逐项理由和后续验收归属，经D审查，不能借本次梳理自动豁免。设计接受不等于实施通过，更不等于机器科学通过。

## 4. 工作方式（纠偏）

每轮从明确的设计交付缺口开始：读取真实HEAD、AGENTS、README、CHARTER、CURRENT、HANDOFF、对应规格及必要前期原件；综合已有结果形成结构、参数、接口、流程、资源、失败条件、实现分配和验收。已有证据足够就直接设计；仅在设计决定无法成立时进行有边界的必要验证，预先明确结果会改变哪个设计决定，验证后立即回到规格更新。禁止把余额、地址、日志或存活证明的数量增长当详细设计主线。不要重复本轮及前轮已完成的局部验证，不新增平行管理平台。每轮以具体设计内容的形成/修订及跨层一致性为交付，保留未知与独立复审，不假称完成。

下一项工作：A已完成整体送审收口（见[D04_SYSTEM_ACCEPTANCE](D04_SYSTEM_ACCEPTANCE.md)末节），D按本次固定HEAD开展整体独立设计审查，成果归 science/D04_ARCHITECTURE/REVIEW_SYSTEM_DESIGN.md；A按真实审查缺项修订或接受设计，不再机械扩展局部验证。正式D09实施另行裁决。

**权限与科学边界：** 未授权新机器单元、restore、fetch、自然运行或科研CI；D04尚未最终冻结，G1—G6未关闭，I/S未升级。9a有界、9b/10未通过。本次只整理设计及形成实施设计草案。
