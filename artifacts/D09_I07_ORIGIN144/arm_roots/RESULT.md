# A｜I-07 真实材料消费的合法匹配根构造（零推进，非运行授权）
2026-12-17；输入 e84d21b3f46d28251ec4883ab504da7a8832a1e8；Draft PR #1，分支 engineering/e1-e2-u1-matrix-contract。上一轮I06跨层补证授权已入库但尚无新结果，D终点及I06/I07后审仍待，不重复派发或重跑全史。按D06/D07匹配反事实实际接入规格与D03 M07/M09继承真实消费证据，解决“已实际访问的自然材料如何形成合法匹配起点”这一I07缺口，而不是先假定有效角色或扩大工程窗口。

## 实测
原M5 CORE、2448终库、g8包、上一轮consumption_result.json均实际核原SHA（分别见脚本M5/DB/PACK/CONS）；原结果本地Git Blob 5c7fbb0d9b306cba6f905aa3038c8cc9686c0afd与远端同。实际读取SQLite只读副本 integrity_check=ok、U=A2448/v5040，固定根；从原M5及g8逐个提取形成事件、真实读取unit/sidecar、读前最近完整FINISH后态，与units/obs/issued实际原字节身份对应。全部五次已识别读取不挑阳性：内容33格2102形成→2113精确读取，程序49格538形成→1082/1728/2102/2425四次块读取。对每次读取选择cut=17*floor((i-1)/17)的真实ADMIT起点。实际LD原字段及对应2位均读到1。使用M5原冻结d04_resume、d04_word_guard、d04_word_journal context与原68488词带，不调用advance/session/open；原态经r.restore及invariant=0，slot0 epoch1 status2，tick不改。每例在独立副本构造SHAM原态、COUNTERFACTUAL目标格1→0、RESTORE_CONTROL同一副本1→0→1再编码；三个独立run身份。逐规范状态全部位比较，SHAM及恢复控制零差异，反事实唯一变化位分别2765或2797，保留原其他字段、容量、时钟、完整词带和物理。15个根均经原codec seal/restore/invariant验证，15个根摘要互异。恢复控制只是根状态变换逆操作验证，不是已验证效应恢复。合法根不等于反事实自然可达、选择性成立或可证明功能，完整ArmSpec资源期限、正式判据、独立准入、因果观察仍待；标ROOT_VALID_NOT_AUTHORIZED，authorization NONE。实际拒绝20例（每起点错源摘要、非法目标值、额外非目标格改动、错绝对tick各一），是codec/匹配检查拒绝，不是物理实验。两次运行输出32222B逐字节相同，SHA256 a1f44f0fe7e08e28654fe4b34d886cb50a58b6d1a78647ccf05ead9d7fa07775。0新增advance/事务/参考、0功能因果证书/严格扩张，未更改原机器或原件。完整派生结果含15根规范状态及每个源/读unit与sidecar身份，由脚本确定性再生，无需重复入库大历史；摘要保留各根身份。此为候选根检查，不是完整Q归纳、D审计或实际反事实运行。

## 复算
在固定仓库，使用已验原M5 ZIP（SHA见源码），执行：
    python3 -B artifacts/D09_I07_ORIGIN144/arm_roots/arm_candidates.py /actual/ASM_M5_ORIGIN128_complete_CORE.zip artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448 artifacts/D09_I07_ORIGIN144/consumption_result.json artifacts/D09_I07_ORIGIN144/arm_roots/validate_roots.js > /tmp/i07_roots.json
核32222B及summary.json给定SHA。两个源码已与本地Git对象核对，原引擎及原词带由固定M5 ZIP抽取到临时目录。派生文件不写原现场。

## 裁决
已有五个候选匹配起点，不另批准反事实、145拍或新宿主任务。前一轮[明确补证授权](../SEMANTIC_RECONCILIATION_AUTHORIZATION.md)仍是唯一外部工程计算任务；请用户如尚未调度则直接调度该任务，不新增同类任务。D独立终点后审与I06/I07增量审计并行，核本候选根。I-07须待跨层实际收据及真实控制/资源依赖证明，再决定哪一最小匹配试验有科学价值；不以块读/覆盖材料强行定义角色，亦不让缺自然生产的局部反事实拖延I08整体集成和正式长程准入。源根和原自然历史不得覆盖。本轮科学9a有界、9b/10/I1/I2未过，M5仍唯一正式权威，CI/部署暂停。
