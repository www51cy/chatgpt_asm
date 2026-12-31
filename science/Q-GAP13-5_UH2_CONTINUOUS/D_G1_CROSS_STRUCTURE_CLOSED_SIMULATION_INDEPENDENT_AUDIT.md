# D · G1 跨结构闭合动态模拟独立审计

- 角色 D；受审精确提交 c4bb6b37e485beecf3d9fa8258026b935e787da7，F2 D 基线 d9eff5eb9020b5fd5b2dbb15fb68e868042d9878。
- A 决议 A_F2_INHERITANCE_AUDIT_ADJUDICATION_AND_G1_CROSS_STRUCTURE_CLOSED_SIMULATION_CONSTRUCTION；增量3 commits/12 paths，无冻结基座差异。
- 裁决 LIMITED_ACCEPTANCE_G1_CANONICAL_REPRESENTATION_CONJUGACY_BLOCKED_STRICT_STATE_AND_ARCHIVE_GATE_AND_NEW_COMPOSITION。
- 无新自然运行；仅既有归档固定窗口形式回归、codec/负控。无 M9、READY、D04、Stage9/10；不消耗新自然预算。

## FACT: 原件与独立复核
受审7项G1新增文件、A裁决、根入口及当前交接已读取；远端按受审SHA重取实际7个核心py、两个ROM、旧归档gzip、SHA256SUMS、D M8/F1/F2 gzip，核心/归档blob核验、ROM固定blob核验。G1 candidate/checker/test/result SHA256与合同一致。原始checker输出与归档json逐字节相同，原测试 G1_TESTS_PASS。
独立 verify_g1_independent.py 从40组8拍归档恢复完整起点，逐条使用原记录前界/原生后界及观察交叉核验：320/320 before digest、320/320完整after+digest、320/320全部当前观察字段匹配原记录；使用归档原始after作为下一前界；每前后界六priority映射1920/1920、规范恢复1920/1920（同时验证与原capsule对象相等）。原archive gzip 4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c, logical 519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80。另实际改变D8 gzip mtime byte4，gunzip内容不变，完整checker拒；非法gzip完整checker拒。F2原D8双hash和F1/F2绑定、复合键重复拒绝的固定证据门限定接受。原malformed_input_control只比较hash并自行标FAIL，D实际主入口补强；未声称独立执行所有CLI负控。

## 数学资产及边界
在规范图像域 G_rho=E_rho(D_frozen) 上，全部行/历史字段完整拆装，handle合法槽映射及epoch保持，逆置换反演；D(E_rho(s))=s。L_rho=E_rho o T o D，故匹配的正常step（record True/False）及冻结step本身抛出的异常，在规范状态、同一固定priority、相同旧输入条件下，任意合法长度归纳闭合。恢复规范checkpoint保持图像。此为由定义导出的共轭/重表达，不是新的统一组合物理，也不是独立实现对照。旧逻辑ALLOC仍为旧有序视图，priority变化仅坐标重编码；所有priority在decode后同一旧状态，不能理解为真实优先级竞争变化。全S3冻结自同构仅恒等的F2反证不被推翻；跨不同坐标的共轭与旧T自身等变是不同命题。固定priority图像上可接受双向解码；完整所有G1接受域与完整动作/干预/资源变更的E2/E3声明未证。公开API只有step(record)及with_priority，未明确共同合法动作字母表、一般干预映射、历史右同余全域/终止等；输出为旧坐标观察，非新结构原生真实消费者。六priority若保留为独立完整状态至少3bit区分，但在decode等价下为冗余坐标，不是新增功能; 成本D04尚无实现精化。

## D-G1-01 BLOCK: 320样本归档证据未认证
g1_checker.simulate_closed只读world.jsonl.gz、取前320行、每8行用首行history构造并用token推进，既未校验归档hash，也未核对before/after/image/accepted等原记录。D在隔离临时根用原8条有效记录重复40次代替原320条，gzip身份变化，其他D8/F1/F2证据仍为真正原件；完整ck.main实际仍G1_FORMAL_CHECKS_PASS、报告1920 mapped transitions。这是有效重复输入，不是320个真实历史记录的独立覆盖。非拒绝不是原始320数据不真实，D上述独立交叉核验确认原始数据正确。要求修正限定结果标签并认证gzip+logical+窗口唯一身份及逐条原证据一致；不得把门禁修补当新科研任务。

## D-G1-02 BLOCK: 实际接受域严格性弱于旧机器
G1World.restore对profile/数值用str/int强制转换；不拒绝JSON重复key；D使用正确重算内部hash的非法字段：fractional_tick、string_token、boolean_priority、fractional_material均接受并归一成旧合法状态，duplicate_key也接受。旧冻结state严格type int且unique object hook拒绝duplicate。不是外部签名绕过，乃合法schema缺陷、自哈希不等于原件认证。D另直接用dataclasses.replace将规范tape替换为list，G1通过__post_init__（to_legacy tuple转换），对象虽frozen，其list仍可改变，D实际修改首token后decode digest改变；该对象与规范encode图像不相等。故 R_rho 图像上的共轭成立，但实际公开接受域不等于图像域，完整状态不可称严格不可变/恢复拒绝等价。禁止将本原型作为机器准入；若用于后续构造须严格schema类型、tuple嵌套、原始checkpoint唯一键、全域规范化拒绝，且清楚分离可信原件身份与合法状态。

## A 应裁决的真实科研增量
G1落实F2闭合映射的可执行规范表示，属于工程继承工具，零新加工机制/新生产贡献。92格及三槽材料、原调度和已知失败均保持原样；此结果既非要求扩格也非证明92格足够。A G1任务所需新的最小单元组合/真实功能因果/局部资格/多源非退化/共同资源动作闭包/成本未交付。停止把旧T包裹、改名或重复旧窗口当作下一台机器，保留映射资产；下一实质构造必须让至少一个关系由同一固定普通物理内生形成、被真实读者消费并贡献后继生产，同时继承旧功能或给严格结构性反证；优先依据M1-M8原反证而非新增包装，若无构造证据则记录未解，不自动M9或自然预算。D不替A裁决，不修改CURRENT/HANDOFF/冻结源码。
