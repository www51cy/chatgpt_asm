# D01—D05 整体详细设计验收与生产必要时序（A）

> **2026-12-22 A 状态说明** 本文及 `D04_SYSTEM_ACCEPTANCE_MATRIX.json` 是 2026-12-15 整体送审基线快照（`DESIGN_INTEGRATED_NOT_ACCEPTED`，G1—G6 为 OPEN）。后续 D 对 D-SYS-01—03 的限定详细设计 PASS 与 A 接受记录在 [REVIEW_SYSTEM_INCREMENT](../science/D04_ARCHITECTURE/REVIEW_SYSTEM_INCREMENT.md) 及 `CURRENT.md` 2026-12-15 条目；矩阵是 `D08_SYSTEM_REVISION.json` 38 件历史绑定文件之一，保持原样不追溯改写。实现/科学门 I1/I2/S1—S3、D09 正式实施与自然运行授权仍以 CURRENT 为准。`D04_CURRENT_SPEC.md` 标题中的“整合稿，待设计审查”同为该送审时点措辞，故不改绑定文件原文。
2026-12-15，输入 fb479fff4b86d39126bc278fe2c0c4c6109bb46d；[预注册](D04_SYSTEM_ACCEPTANCE_PROTOCOL.md) 104ae5418bb795ef7cef9dd65223a5c70b2ea765。继承现行D01—D04合同、原始开局、字控制268a4482、原日志6afba19e、版本和流式接口。冻结U1/L567及§200不变。当前为详细设计，不重新实验、零机器单元/restore/fetch/科研CI。

## 实际整合
python bridge39.py doctor PASS（Python3.13.5）；status FILES_VERIFIED固定旧f62ee4bb698e51177af943b6ddbf11b273d8d708。实际重算532文件Git Blob、长度与SHA256零差异；最新输入树d17359c0d00c87a16823335317ff9eee64b320d2对旧树仅17项设计接口/入口新增或改动，无原引擎、数学或历史CSV依赖变动。对本地上一轮edges.json核对最新远端Blob c98480bb7f67206f183ee940e2f0f9b7457b010a。未重新传输、非最新整树FILES_VERIFIED；现场治理读远端最新版。
[程序](verify_d04_system_acceptance.py) 实际Python本地运行；初次R标题解析使用ASCII括号失败，改为匹配真实中文括号；一次sed误替换导致语法错误后修正，最终输出全通过。源Blob54dc9325a204f59f94554a409745026cc9cc9c5b，SHA256 a02229755470cc9a1b21984e42590d26783a64c4f10866a679b2ec4a66173ffe；[实际结果](verified_d04_system_acceptance.json) Blob14e05d12ac9c196bd9157b09872526e2d584f7bd，SHA256 bb7028be440260b6deaaaa1e3be0c98bce3e5cc38006c7af5f067b87ddebaa4a。实际读现行17 R、12 P、10 M、18 A、6 Q，共63项，R/P/M/A跨层引用496条无未知/重复目标，R/P/M均有下游引用；Q单独验收，不计496条。21个候选源逐个SHA及引擎/日志身份一致；387位/槽+2665位全局=三槽3826位，81编码9类，所有243容量合同及已报字控制上界算术一致；最小余量8656（合同包络）/14409（字控制模型）。这是静态引用/身份/算术，不能等同全路径Q、物理成本、自然可达性或63项独立PASS。旧D04正文323位、哨兵等为历史版本，现行v0.4合同与后来修订优先。
[整体验收矩阵](D04_SYSTEM_ACCEPTANCE_MATRIX.json)逐条绑定六项设计关口G1—G6、两项实施关口I1/I2及三项科学关口S1—S3，所有仍OPEN或NOT_REACHED。A形成矩阵并核对全部63项身份与关口有效性，不自报D独立复审。D01 v1.2/D02 v1.1独立接受基线；开放环境增补尚待独立复审，原合同Blob保持。D03 v1.1六修订待复审。D04全字动作、临时存活/Q和未来读者闭包尚未闭合。D05在线确认与续算合同待完整设计审查，真实集成/掉电等另分实施义务。D06/D07验收候选见后，不把后续自然实验结果列为完成详细设计所需的既成事实。

## M05/M06 新必要条件：完整空分配生产时序
适用固定D04 v0.4/word抽象物理及其实现精化条件：ALLOC生成92 HOLE的PENDING，唯一互指owner；INPUT/GATE/peer READ/WRITE均不向PENDING提供材料，只有owner child WRITE三条合法路由，每次仅以p0或p1写一格，不改变owner指针；每个原活跃owner每拍至多一个ISA槽，ALLOC/SEAL独立指令；owner的ptr更新只由九种op3指令改变。实际阅读d04_isa_rom.js（21源之一），其中两ptr局部更新、三child route、满92格独立SEAL与合同一致；不是完整ROM所有路径证明。
设分配拍a，待封存孔集H，m=|H|，d=|H∩{p0,p1}|（在计数开始边界）。设首次覆盖目标孔的指针值历史并集U；每个指针更新最多加入一个不在旧双指针集合中的新地址，更不会向U增加两个。COPY10/COPY01/SWAP增加0。实际枚举92²对指针状态，对SET0/SET1保守允许所有92目标，其余7种各8464，共1616624种抽象更新零反例；这是上界覆盖，SET值的实际内容可达域未证明。写入m个独立孔至少m条WRITE；使全部m地址曾由指针指向至少max(0,m−d)条非WRITE指针更新；SEAL独立1条。因此剩余至少 m+max(0,m−d)+1 个owner ISA槽（m=0为1）。空分配时m=92、d≤2，所以a之后至少183拍才可能SEAL；若两个初始ptr相同则至少184。每个角色可以有额外READ/LOAD、控制、同值重写、等待、失败及资源冲突，只能推迟。此为必要条件，不是紧下界/充分路径/自然生产证明。owner born=b，AGE在ISA前，当t−b≥40000释放并级联待封存体，故成功封存需t≤b+39999；必要a≤b+39816（同ptr时更严），以及窗口最后入拍T满足a+183≤T。对原始词带T=68487，最乐观末次可完成分配a≤68304。有限时钟饱和/EOF更可能提前终止。禁止把必要界写成物理新拒绝守卫或按此调TTL/指针；用作外部验收与定位不可行前缀。
实际消费§200已核验d04_origin_lineage.csv，15分配、14完整出生，历史分配至出生374—21657拍，全部超过新必要界；按历史owner birth映射计算15个相对余量均正，但旧机有不同物理、不能因此宣称新机可达或旧§200是新机路径。原UID15仅2格，不能凭有余量宣布它一定成功。保留§227共享路径/短交接约束、§228固定标量路径反证，未重跑旧账本。
实际消费d04_consumption.csv末拍三配对，0/2的两格分类结果[0,HOLE] vs [HOLE,1]；0/1相同[0,HOLE]；2/3相同[HOLE,1]。不对HOLE/地址作数值效益差。与最新64284版本记录、4预填封存/0完整自主生产一致；不升级共同保持或递归。前230节需求与实际结果继承为约束，不展开第二轮局部研究。

## 裁决与下一步
形成[D06/D07验收详细设计候选](D06_D07_ACCEPTANCE_DESIGN.md)，定义自然完整生产、材料来源、功能签名、合法反事实、T3-R连续保持和两次严格扩张、ABSENT/EOF/资源分账。具体角色域与干预、实际运行预算需另行正式预注册；未实现自动功能/因果监测器，版本边不能冒充完整依赖图。当前只完成整合的机器可读关口与可复算物理必要界，未完成独立审计、详细设计冻结或新机器验收。下一步由A综合收口G1—G6，先让D对同一固定数学修订、环境增补及实际字控制/Q完整复审；不再重复既有小样本，必要时仅针对明确反例修订。D05明确在线接口设计，再由D09实现与测试；自然运行另行批准。9a有界，9b/10未通过。
复算（经Bridge核验的仓库根，指定新输出目录，先复制原结果edges.json）：
    mkdir -p /tmp/d04-system-check
    cp design/version_edges/edges.json /tmp/d04-system-check/edges.json
    python design/verify_d04_system_acceptance.py . /tmp/d04-system-check > /tmp/d04-system-check/result.json
    cmp /tmp/d04-system-check/result.json design/verified_d04_system_acceptance.json
派生contract_index.json本地生成，SHA256 e9b72330a8a2cbe9580932d3d79621507b0448ef739ea67f30a6c8f8d25d23bf；无需重复入库。

## 跨层设计分配与评审对象（2026-12-15，A）

本轮固定输入 17c2745cb46989293e0a5691bbc2458d3056da60，实际读取D01、D02、D03合同、D04规格及生命周期、现行word/codec/journal、D05接口、D06/D07与D09。新增[D08系统分配表](D08_SYSTEM_ALLOCATION.csv)，17 R+12 P+10 M每项一行，绑定原source Blob、规格、实现责任、验收及剩余边界；与既有矩阵逐ID对齐，18 A/6 Q原记录不改。原有496跨层引用、算术和夹具结果不重复验证，也不因本表重计。设计增量：D04六逻辑视图/物理端口及有限边界；D05真实微动作观察原件与原events分离、证据对应/去重/覆盖及CSV矩阵；D06/D07生产事实与组织功能和递归分开、声明连续边界；D09具体责任。选择原子提交单元为首版保持证书域，细粒度主张需真实细粒度观察，D独立审查适用性。保留G1—G6、I1/I2、S1—S3原义务和状态，设计完整性待独立审查。零新增机器单元、恢复、取指、科研CI；未作动力学验证或部署。下一步针对设计审查的明确缺项修订而非重新展开局部研究；正式实施另裁决。


## 整体设计审查收口裁决（A，2026-12-15）

固定输入 df4668c9e393e0f35f9bd6097f55836cfbc156c6。A核对远端HEAD与Draft PR #1、D01—D09现行规格及已有独立审查；无新的D整体独立复审。实际读取 d04_word_journal.js Blob e49730cce75c04715067500e649535fbb790bc61、d04_resume.js 326fff190477c619b57fd129e718f8172a01b18b、d04_word_guard.js c8c4f9fe4f08dbe1e7ec779cefdf57ce4fbc56a7、d04_stream_archive.py 3eac197ae42981f0a41c4f96e384819ddadede09、D04_ORIGIN、D06/D07及D09。发现具体实现规格缺口：advance返回本地摘要而非完整回执，Segment.publish要求候选manifest而非自动权威，历史回执跨回收的取回及真实权威事务未具体化；旧journal只接可信ADMIT根，匹配反事实需要独立根构造而非任意拍内恢复；观察必需证据的继续计算条件需明确。现已修订D05 §8、D06/D07末节、D09 §8，保持原机器、源文件、合同JSON及历史原件不变。

**A决定停止无具体缺口的详细设计扩展，提交同一整体设计供D独立审查。** 不以A的审查代替D，不要求D先进行全自然运行。G1—G6原义务全部保留：D以本次提交后的真实HEAD和规范源为唯一受审对象，判断每项设计是否足够明确、自洽、依据充分，现有条件证明是否支持设计前提，以及实施/科学义务的分配是否合理；对实质冲突/反例给精确规格位置、必要修订和受影响门，已有证据足够则接受其限定域。若需将某项G义务落实为实现符合性验收，必须明确依据及I1/I2承接，不能自动豁免。D独立结果归 science/D04_ARCHITECTURE/REVIEW_SYSTEM_DESIGN.md，不修改CURRENT/HANDOFF。A根据真实D结果决定整体详细设计是否接受及是否授权D09正式实施；不得在未审结果前无限追加新的验证报告。

本轮是设计规格完善及A送审裁决，非新实验、独立审查或实施完成；0新机器单元、restore、fetch、CI。科学9a有界，9b/10未通过。
