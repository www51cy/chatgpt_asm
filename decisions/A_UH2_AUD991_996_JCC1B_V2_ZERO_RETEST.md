# A · Q-GAP13-5 AUD-991—996 | JCC1b v2 有限验收修复、零原生转移自复核与下一步裁决

**限定软件验收；WAIT_EXPLICIT_REVIEW_AND_USER_AUTHORIZATION；NO_NATIVE_RUN；GAP13/U10/Φ OPEN，Stage9/10未通过。** 受审/继承 main `6e696162901174722ef374bb54f591b04c3fd849`；原v61 `9dfda356a3d4d15be730a8ea106f83ed1fddfc1d`；新版协议/程序/零转移结果已入库于 `27e9a0df2617b819b2f39ce176a27aa96c53635a`。主线坐标S01不变。PR #9为地图草稿，不接管。此轮A亲自实现与复核，未委托代理，不冒充第三方D；保持实际用户授权和真实准入边界。

## 五问：为何是这一步

1. 上一步D已验证原v61两候选22/22完整边界、20/20成本；v1运行器三处确定阻断，若只修身份/path再运行将错误消耗唯一预算。必须使已存在的可证伪模型能被原生整机验证；不继续分析周期或加格。
2. 实际继承 [D v61拒绝审计](../science/Q-GAP13-5_UH2_CONTINUOUS/JCC1B_PREREG_V1_ADMISSION_BLOCKED_AUDIT.md)、[D v60独立预测](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1_v60_independent_result.json)、[构造检查点](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_absent10_prestart_d_verified.json)、[v1预注册](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native_acceptance_prereg_v1.json)及同一冻结UH2源码/ROM。v1保持不可变且BLOCKED。
3. 新问题：冻结整机给定合法外构前像及固定ABSENT环境，是否真正逐拍产生条件模型预测的完整状态、成本、读写和历史？前置的工程必要条件是完整保真、一次性、可反证的实际验收。此轮解决前置软件问题，未执行原生实验。
4. 阳性仅意味着外构JCC1b在实际原生整机10拍的生产性复用能够被验证；在真实输入及自然开局/历史形成方面另有研究义务。若原生实际运行通过，优先提取生产者—读者—新组织的实际事件约束而非扩大周期。
5. 任何真实不符保留原始首次失败事件及完整前/后像；区分执行系统故障、资源/物理准备不同、关系/历史或条件数学反例，禁止把工程误判当机器反证，禁止以修改物理或重跑遮蔽。运行中断/不确定返回即停止；不得扩预算。

## 实际继承关系和修复

用D v60中JCC1b的11个完整预测images/10个阶段（真实源文件已绑定）作为**实际可计算输入**，与v1预注册逐项交叉验证。规范 `C(s)=canonical JSON complete image`，`digest=SHA256(C(s))`，`checkpoint=envelope(C(s),digest)`，每一边界恢复、再序列化、字节与SHA均相等；固定ABSENT、tick/cursor逐一递增、credit=GRANT−cost。初始checkpoint SHA `fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681`；预测终点(10,10,12527)、digest `c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f`、checkpoint SHA `c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675`；**皆为既有数学预测，不是新机器实测**。宽字符归档W8/W12的4/4及3/4修正不变；不把10×ABSENT推广为持续宽字符生产。

- 修复SHA锁读取层级、repo根、tuple/list比较；全态规范bytes及每拍checkpoint SHA校验。
- D v60的阶段offers/eligible/committed关系（含真实读值/写值/word/actor/address）、material change及latent_cleared是实际验收输入。由相邻完整预测状态算出全102列变化、历史delta、已提交写入字段（含同值、组合）、pre_rel、history before/after；严格检查27个真实event字段，含input_changes/age_releases/gate、status、cost及完整image。全raw event与精确checkpoint按gzip无损落盘，过程每次持久attempt在调用前、实际event/checkpoint在验证前、verified marker在验证后；分别计数attempted/returned/event_persisted/boundary_persisted/verified。硬中断可能不能保存已返回而未落盘的证据，必须保留未知，绝不补跑；结果与SHA256SUMS记录原始解压字节。未新建通用平台。
- 仅使用当前直接可运行宿主的实测Python、平台、boot及固定路径身份；原d282-run不可在本宿主执行，v2明确重新绑定当前宿主，不更换候选、输入或预算。原v1锁及D结果仍逐字节继承。宿主或目录失效将拒绝，不迁移/重跑；在任何预算认领前若宿主失效须另作显式准入决定。
- 真实权威主线通过已实测的GitHub HTTPS读取固定commit的prereg/runner、审阅报告及凭证；拒绝任意调用者自称凭证、字符串范围、伪造commit形状。结构化绑定protocol/candidate/10/once/no-retry、prereg、runner、host；用户凭证绑定准确review bytes与实际用户授权原文。主线授权写入者与用户原文真实性仍由科研治理负责，HTTPS只能证明远端原件，不证明作者独立性、现实用户身份或防恶意仓库管理员。
- 单宿主固定checkout外的持久排他lock，且跨版本唯一远端claim路径 `science/Q-GAP13-5_UH2_CONTINUOUS/JCC1B_NATIVE_ONE_SHOT_CLAIM.json`。只在实际review与user已验证、远端claim不存在时启动同一个活进程，先持久认领本地，然后发出一次challenge，经理通过GitHub create-file原子创建唯一远端claim并回读；runner直接核验准确challenge/绑定及最新主线授权，才允许实际调用。不可update/delete该claim、不可从已有claim恢复、超时/中断不重跑；若远端失败，本地认领已消耗，不重新启动。本轮无认领。此约束依赖受控宿主及远端不恶意删除/重写，不声称恶意root/管理员下不可绕过。
- v2允许严格独立D准入，或者在委方**明确接受非第三方复核的限制且单次授权**后采用MANAGER_REVIEW_USER_ACCEPTED；本轮自复核不构成二者任何正式签发，未写REVIEW/USER/CLAIM。用户禁止依赖其它代理，故不擅自虚构D或默认改变独立审计要求。下一步需要委方明确该具体版本和宿主是否接受经理复核并授权仅一次10拍。

## 零原生转移实际结果

[runner](../science/Q-GAP13-5_UH2_CONTINUOUS/run_jcc1b_native_acceptance_v2.py) SHA256 `fd9a2246fb4a6dec6aa31188852d95c280988568610bae15e90ad7da41696a66`；[prereg v2](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native_acceptance_prereg_v2.json) SHA256 `8810dd9f3d0c2e9e468b0ff457306de818a77925493c12c8e16aedbe5138e0b4`；[零转移程序](../science/Q-GAP13-5_UH2_CONTINUOUS/verify_jcc1b_native_acceptance_v2_zero.py) SHA256 `b4883ae0c849eb7dca47e242c5d9dcbe1f838893fa1c8d4d0a2e8995d90834e9`；[计算证据](../science/Q-GAP13-5_UH2_CONTINUOUS/jcc1b_native_acceptance_v2_zero_result.json) SHA256 `9ec3997d9507780ca42081670e1a9d03926ae826b0030b56413af991df0f7f5c`。PYTHONHASHSEED17/314两次一致；18锁文件通过；11/11完整合法restore/canonical/logical identity，11/11错误checkpoint SHA拒绝；10阶段×27 event字段=270/270合成负控拒绝；合成10次返回的41个日志/检查点原字节manifest核验；合成首次不符保留未筛选event和后checkpoint、无第二调用，合成调用过程KeyboardInterrupt仅前attempt留存并明确返回未知；排他写/目录重复拒绝；错误receipt形状拒绝(仅内存synthetic，未生成可用凭证)；旧v1执行参数拒绝。禁止原生入口调用守卫无命中；**实际原生转移=0**。合成返回不是实际机器事件，不能当科学实证或独立D审计。

同一当前宿主执行 `--check-remote` 从GitHub main `27e9a0df2617b819b2f39ce176a27aa96c53635a` 直接核验runner/prereg精确SHA；review、user、唯一remote claim路径均缺失。随后实际调用只读authoritative预检在REVIEW读取处HTTP404拒绝，未执行main arm/原生入口，本地claim与运行目录仍不存在。此调用无原生转移。源码与原v1证据不修改。

## 下一科学行动（不再循环门禁研究）

A裁决只取缩减JCC1b一次10拍的既定候选。当前不是正式准入或用户授权；持有足够的软件证据等待委方明确review限制/授权。若获得明确授权，按锁定版本、真实review及授权原件入库回读、受控同一进程认领、执行一次，逐拍验收和归档回读；如不授权则停止新原生计算，保留预测。若通过，直接消费真实原生账本研究旧机制如何支持新非周期组织产生并保留旧生产贡献，随后由另行合法宽字符输入预注册检验发展；若失败先将实际首个偏差判因，不擅自重跑。既有数值、模型周期、恢复和验收工程不代表自然起源、递归积累、开放演化或阶梯升级。无冻结物理改动、无新预算、未修改MAP。
