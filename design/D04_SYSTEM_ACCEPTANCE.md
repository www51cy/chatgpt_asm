# D01—D05 整体详细设计验收与生产必要时序（A）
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