# ASM 科研总路线与累积知识（CURRENT）
更新：2026-12-09 · §59。唯一当前科学认识与任务入口；完整历史见[§1—57旧CURRENT固定版本](https://github.com/www51cy/chatgpt_asm/blob/e9c01e569ca978ab448579cbac22a5015d9c500c/CURRENT.md)、[详细裁决](decisions/U1_FUTURE_STATE_CLOSURE.md)、[执行约束](AGENTS.md)、[章程](CHARTER.md)。工作分支 engineering/e1-e2-u1-matrix-contract，Draft PR #1 未合并。旧CURRENT 88276字符保留在Git，不再把历史流水账当当前状态。以下是A实际可得范围的首次综合，非全历史重新认证。

## 1. 北极星、当前能力与坐标
固定元法则、持续输入与资源，规则等于内容；机器自己形成、保持、复用、重组有效加工方式，改变后继生成条件，最终开放进化。先机器后谱系；工程构造→真实计算→科学→数学→继承性工程发展。U1 G14J historical-bootstrap-path-b（source pin 510d1520f）唯一主动冻结基座；L567/D222/G1-C4独立冻结归档、仅明确假设对照。不跨基座/profile拼接，不将冻结视为永远正确。
|阶梯|当前证据|
|---|---|
|1 历史形成；2 历史加工；3 内生机制形成|历史局部证据|
|4 跨代遗传；5 功能参与后继形成；6 联合加工|历史局部证据，身份及因果边界分别保留|
|7 历史改变生成机会；8 生产性复用与因果闭合|限定因果阳性，非同一自然链全局闭合|
|9 持续递归机制积累|9a 自然生产独立复算、有限因果贡献；9b 未通过|
|10 开放进化|未证|
工程完整机器、指定profile观察/恢复有限验收；组织生成物理、可扩展物理未验收。

## 2. 按科学问题组织的可继承知识（来源是版本化证据，不是统一因果链）
|问题|继承的有效认识及证据|反证/仍未解决|
|---|---|---|
|K1 内容能否决定加工及后继规则|冻结[state.py](bases/U1/G14J/source/asm_core/_bootstrap/state.py)与[law.py](bases/U1/G14J/source/asm_core/_bootstrap/law.py)表明T/r选择供体、数据进入后继T、旧供体r可成为新r；[§57 B数学](mathematics/U1_RULE_BRIDGE.md)固定q差分、间接rule传播为待独立验收的数学交付；[C](science/U1_RULE_BRIDGE_EVIDENCE.md)实读UID1两出生边界值，UID2内容仍派生|旧G14/B/M已有相关研究，不能称新方向；路由变化≠数值/功能差异，规则复制≠持续功能；B/C新颖性及独立审计待定|
|K2 历史差异如何进入实际控制|[NL54-R2](artifacts/NL54R2/REPORT.md)内容→状态律→门71→JUMP下一PC双向局部中介|撤销自然门改写后可汇合并保留生产；恢复局部PC不保证生产。不能再证普通内容→程序变化当作突破|
|K3 自然遗传与功能保持|[NL54-R](artifacts/NL54R/REPORT.md)310万自然拍、NL52/53/71共133出生身份/程序匹配；27真实读写链；[R6 D审计](science/NL54R6/AUDIT.md)四格程序源链|源出生值连续保持0/27；同值重写≠事件版本保持，改变≠功能灭失；R6原NL53独立出生指纹OPEN，UID43后继表达未证，不再局部追踪|
|K4 动态组织反馈与生产贡献|[E5-S7](artifacts/E5S7/REPORT.md)验证/租约实际约束；[E5-S8](artifacts/E5S8/REPORT.md)潜在材料激活；[E5-S9](artifacts/E5S9/REPORT.md)关系→材料→新关系→实际门作用；[R6审计§6](science/NL54R6/AUDIT.md)636391单次保护经程序字参与限定生产|E5S9指定T3诊断/DriftProbe非原生默认轨迹，三次出生无第四，第二次relay复算超时；R6为派生恢复历史，非原始NL53身份认证。同类关系再生不等于独立新角色；直接pair失活不证明历史贡献消失|
|K5 多机制联合|NL54-R P11析因非加性、背景依赖；NL71整格必要与首READ输出必要分离；[R5B数学](mathematics/NL54_R5B_HISTORICAL_CONTRIBUTION.md)功能保持/灭失/替换与积累条件|匹配背景对照限制，不证明P11特异性；共同出现或同值保持不等于共同因果。旧A与新B须同一合法生产路径|
|K6 资源与真实生产端口|[原生跨代C](science/U1_NATIVE_CROSS_GENERATION_FUNCTION.md)、[组织D](science/U1_ORGANIZATION_FORMATION_AUDIT.md)：同父两次生产(8132/11586)，后继89格加工、无live终止；213来源独立核对，197/202 LOAD子写同一来源；四READ先被BRANCH消费再覆盖；[生产不变量](mathematics/U1_PRODUCTION_REACHABILITY_INVARIANTS.md)、[有限控制](mathematics/U1_NATIVE_CONTROL_REACHABILITY.md)期限槽下界与有序可达|无新validated不推出生产必失败；资源释放时可能无WRITE端口；有限观测不能当全未来不可达，三孔/延寿/旧轨迹扩窗已停|
|K7 整体未来有效状态与贡献闭包|[未来闭包](mathematics/U1_FUTURE_STATE_CLOSURE_REACHABILITY.md)限定定理、残余允许语言等价；[组织发展原则](mathematics/U1_ORGANIZATION_DEVELOPMENT_PRINCIPLES.md)生成桥D1、形成D2、旧新共同可达、第二递归周期；[阶段契约](science/U1_PHASE_STATE_CONTRACT.json)实际状态层与父代出生后写|纯观察历史与有效动态状态须分开；当前语义等价≠未来等价，局部关系消失不能替代完整闭包；旧证明修正及独立审计范围继承旧CURRENT §19—34|
|K8 新机器发展与能力继承|允许独立候选，须基于已验证端口/约束、真实资源及可辨别消费者，比较冻结基座|PGL主替换等旧失败按历史待核；§51人工13拍路径未闭合、1002归一化错误；不得以外部预装学习、功能终点、关系标签或修例成功代替内生生成。新候选未批准|

## 3. 早期历史研究：已知线索不等于本次原件验收
本节依据历史会话检索及《粘贴的文本 (1)(2).txt》；后者记载G14相关七包曾解包、CRC和部分SHA核验，但本次未取得那些原始报告。以下均标REPORTED，不能跨45态/48态候选/U1/L567/CEG等拼接。
|历史研究|必须继承的待核认识|避免重复/原件缺口|
|---|---|---|
|G14-H/H5/H6/H7、G14-V2-R、M6c16-A|局部代数、状态决定读取、历史进入加工、有效状态规范化及动力学等价|不要再次从零定义相同概念；对照§57具体差分新颖性，原始数学待取|
|B26T/B27T/B28T/B29T|45态可写T、内容↔拓扑反馈；隔离后拓扑差异不独立保持的旧纠偏；对称性/同余|不要把内生路由本身当新发现；原始条件与数学范围待取|
|B56T—B60T|48态规则带候选及人为复制原语的有限传递|不能并入45态原生证据；复制不等于组织遗传|
|M52-B/M52-D、M53-A/B/C|旧记录16条续算、5自然写中4次后继拓扑改变；资源增加不保证发展；访问失联及哈希生成条件差异|先核版本、原始对照、负证；不先验宣称哈希门/TTL为根因|
|CEG2 C/E及L2；RC15/RC16|历史功能参与新机制形成/联合组织；跨代加工及功能复用|当前原始因果报告待迁入，不能视为U1同一自然链闭合|
|L567/D225|历史自然生产/继续生产，独立基座；[E2D](artifacts/E2D_L567/REPORT.md)指定profile 5切点恢复到同一自然终点|不将工程复算当递归积累；其他版本及自然证据待核|
缺原件≠未研究。已知精确归档名、定位及优先级见[§58裁决](decisions/U1_FUTURE_STATE_CLOSURE.md)与[当前HANDOFF](artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md)，不重复上传已存在的资料。

## 4. 可直接继承的工程能力及停止路线
- 原生基座 [U1](bases/U1/G14J)、[119项清单](bases/U1/G14J_mirror.sha256)、[源码审计](engineering/audits/U1_E1_SOURCE_AUDIT.md)；[L567独立基座](bases/L567/D222/G1-C4)。旧CURRENT记录U1 119/119、47测试、5切点与L567 18源、5世界、8测试及[CI](https://github.com/www51cy/chatgpt_asm/actions/runs/47826304097)、[后续CI](https://github.com/www51cy/chatgpt_asm/actions/runs/47827107003)限定通过，非本次独立重验。
- [已有接口](engineering/interfaces/README.md)：state_matrix、state_runtime、checkpoint、streaming、transitions、incremental_checkpoint；[既有阶段观察器](engineering/observation/phase_observer.py)T3配对24271拍的限定验证，不推广所有MRO；[既有复算入口](tools/verify_g14j_e4i.py)，无需重新开发平台。E5-S5/S6联合外置、实际恢复全域、完整非干扰与资源有界仍OPEN。
- [§52 D合同审计](science/U1_ORGANIZATION_CONTRACT_AUDIT.md)：52拍/28实际槽，24外SHA、8内SHA；人工示例非自然。81词[有效语义契约](science/U1_EFFECTIVE_EXECUTION_CONTRACT.json)静态成果保留；[E6审计](science/U1_EFFECTIVE_EXECUTION_AUDIT.md)164/81 fetch超额、checker FAIL；[GATE-FIX审计](science/U1_EFFECTIVE_EXECUTION_GATE_FIX_AUDIT.md)通用门禁仍FAIL，不作准入工具。停止第三版及重复补跑。
- WN1原版及[v2准入](science/U1_WN1_PREFLIGHT_V2.md)均BLOCKED，条件性自然运行授权撤销，零新增自然拍。保留既有输入/取证改进，不批准WN1-V3。旧散列/门前像/完整恢复/非干扰等OPEN见旧CURRENT对应裁决，不因缩短CURRENT而消失。
- 保留全部冻结基座、历史原始资产、B/C/D证据和详细裁决；不得在新任务中复制历史大包。未来计算使用明确科学问题所需最小原生入口与证据，身份/预算/必要数据先校准，不能为追求通用完美长期停工，也不能丢核心科学证据。

## 5. 第九阶段的唯一核心缺口与下一轮决策标准
在同一合法自然历史中，旧的可辨别有效功能A的实际贡献进入新B形成，B形成后A仍有效且A/B共同参与实际生产，后继再次保留并生成新的可辨别贡献。形成桥、后继实际消费、旧新共同生产和下一递归周期须分账；可分离匹配因果及恢复条件须实际成立，不能以同类关系计数、代码字、材料值、出生数、更多资源、反事实植入代替。未识别不等于全域不可达。工程可提出独立候选以继承和发展已知能力，但不能以改变元法则追求预设终点；比较历史候选及反证后才决定。每个新任务须用已有能力解决新缺口，并说明阳性/阴性各自改变何种科研决定。没有决策增量，NO_NEW_INCREMENT，结束而不转给下一角色。

## 6. 科研方法资产：从历史结论到下一轮实际工作
本表原位维护，区别RECORDED（已提取、未验证新轮次复用）、REUSED（有后续不同问题的实际应用证据）、REJECTED（有反证）；复用效果不得凭自评升级。所有条目当前均为RECORDED，已有案例只为来源，不是新会话复用验收。
|方法|适用时的实际动作与停止条件|来源及后继检验|
|---|---|---|
|RM1 历史先验消重|先按科学命题检索K1—K8及相关历史原件，把已经解决的现象作为前提；只有新增命题和可改变决策的反证才启动。缺关键历史原件先有限定位，不宣称首次发现|§57重复问题→§58知识综合；后继检验：新任务实际引用前例并改变/排除重复方案|
|RM2 用真实消费者区分历史材料与功能|从真实加工端口开始，以匹配反事实和生产输出区分材料值、控制中介及功能必要性；先继承NL54-R/R2、R6及K2—K5的既有证据和程序。局部中介不能支持全局必要性，不再沿同一单地址无限追踪|[NL54R2](artifacts/NL54R2/REPORT.md)、[R6](science/NL54R6/AUDIT.md)；后继检验：实际采用该判据构造有区分力的新问题或拒绝无区分力方案|
|RM3 科学事实反馈工程而非反复诊断|已有数学/因果证据若足够，直接比较可继承的机器结构与最小独立候选，列保留能力与能反证的新能力；不预装功能终点、不改冻结基座。缺因果依据则明确未解约束，不能仅为完成螺旋而造候选|K6—K8与§49—57的停滞；尚无本方法成功发展机器的新增证据；后继检验：可核的结构构造、测试或因果事实导致的明确否决，而非新的诊断编号|
|RM4 一次授权、原子交接与有界停止|继承现有接口和V2实际授权链；A在有新科学决策时介入，管理更新以同一原子提交验证读回；通用门禁与WN1反例已确立停止，不追加第三版或以模拟PASS替代真实入口|§53—58；后继检验：实际复用既有程序/约束，不重复建设，并在失败后真正改变研究路线|
方法复用记在实际裁决或成果中的证据链接，不新增流水账。下一次A处理当前任务结果时，须实际消费RM1（历史原件与已知缺口）及RM3（知识如何进入下一机器构造），给出因此改变的科学决定；如果仅回读仓库、转派任务或重复上述原则，不算方法复用成功。方法必须能在后来不同任务重新执行，而非依赖本次对话中的提醒。无法完成时标实际阻塞，不承诺自动执行或能力永久不变。

## 7. 历史原件继承及当前唯一任务
[七包原文与索引](artifacts/U1_FUTURE_STATE_CLOSURE/knowledge_recovery/RESULT.md)已恢复，历史实验REPORTED；M52-D/B/G14原件及M53A DATA仍缺。B26T有限拓扑反馈、CEG2-C/E因果生成但同一程序字替换（E路径非终端SCC且不可达终端生产SCC）、L2-K边际与联合能力不等价、M53A全27拓扑/15指令类别无积累直接证据，排除重复研究普通规则变化或资源数量。A实际[首拍差分程序](artifacts/U1_FUTURE_STATE_CLOSURE/knowledge_recovery/analyze_m52b.mjs)与[数值结果](artifacts/U1_FUTURE_STATE_CLOSURE/knowledge_recovery/m52b_first_step_analysis.json)：M52B两环境交互e6+e42、T单改首拍仅42，非门/拓扑因果分离；自然shuffle none两连续出生64702/68244，程序差8地址，不证明功能积累。
当前§59 M52B-RETENTION：Codex直接使用已解包原自然shuffle51042 none后缀与原生账本，检验UID6旧有效角色在新角色形成后是否实际共同参与UID7生产，复用现有程序，交小型可运行分析及证据表。固定唯一历史，不再扫谱系、无机器step/fetch/恢复/反事实、新运行授权为零。无可分离候选即NOT_IDENTIFIABLE；结果回A亲自裁决新因果或独立候选，不调度额外角色。详见[HANDOFF](artifacts/U1_FUTURE_STATE_CLOSURE/HANDOFF.md)。U1冻结，历史profile分账；第9b、10仍未证。
