# A｜D-SYS-01—03 定向修订与增量复审裁决

2026-12-15，原[D整体审查](../science/D04_ARCHITECTURE/REVIEW_SYSTEM_DESIGN.md) 0f309ae99fdc008f77a9bf1fa2506eb3309492f9，受复审修订 a5f23f3dd01f05009022ed5cdaafa5a9fd8309e3。Bridge doctor及原546文件缓存通过，核对后续D五项增量，修订提交16项回读一致。[本版38项绑定](D08_SYSTEM_REVISION.json)含现行增补、检查及不变的21源和日志。原G/I/S矩阵保留历史状态，当前意见见本页。此次为经理本人增量复算，不能代签独立D。

**裁决：三项已知缺口的定向回归通过，保留同一候选。暂不冻结整体设计，不批准D09正式实施。** 原因是G3仍须独立审查七阶段精化与前缀准入，G2/G4/G5的修订也尚未取得D增量签批。真实设备、线上服务、非干扰及故障验收归I1/I2，不以尚无自然阳性作为设计退修理由。未调用机器推进、restore或取指，无自然对照或科研CI。9a有界，9b及10未通过。

|关口|A本轮实测及边界|
|---|---|
|G1|沿用D的开放增补设计通过，环境边界回归一致。|
|G2/G5|[D03结果](verified_d03_revision.json)25项，另原15项不变。[直接复用D反例](rechecked_system_revision.json)正常两轮通过，删初始锚及来源版本OPEN且0轮，漏报OPEN，明确丢失FAIL。36种来源破坏未获对应晋级。符号布尔前提不能认证自然因果。|
|G3|[推导](D04_REFINEMENT_PROOF.md)与[计算](verified_d04_refinement.json)覆盖INPUT区间、ISA寻址及分派、别名、控制字、Q+。2727432个容量/槽/格组合，11886次ISA模板探针。六组有序槽对中旧局部检查接受而新域拒绝48个变体。另[符号对照](verified_d04_symbolic_sha.json)逐表达式核对SHA48的3889操作、8个摘要字及3个余数。已复算原存活、信用、SHA、微程序及63项496引用。模板探针不能单独证明全路径，手工推导尚待独立复审。|
|G4|[SQLite模型](verified_d05_observation.json)15项；[增量枚举](rechecked_observation.json)遍历长度0至3、缺失/丢原件/改原件/有效/冲突、确认尾和终止组合467例，4例READY，所有不完整或冲突前缀均未放行。单运行单分片模型，非在线部署。|
|G6|D04 §9、D05 §9、D06/D07增补及D09 §9共同生效。历史JSON仍是冻结候选身份的一部分，不能单独用它推导当前准入。D08新增绑定覆盖修订。|

## 不可忽略的证据边界

按原根1、五臂940、dense 1218共2159个边界检查，1575局部符合，584个待封存r0非零。原[JOURNAL](D04_JOURNAL.md)明确预置r0=1。四臂各99个、第五臂188个边界不满足Q+。这是旧试具与自然域的差异，不能推为584次运行故障。即使后续局部状态符合，也不得抹去开头人工预置。保留原有限63/68结论，禁止将其作为自然完整生产见证。

## 交接与复算

D仅对受影响项复审。重点核对第一边界认证与真实来源绑定、旧域和Q+增补优先级、微程序到规范的逐阶段推导、观察确认冲突与恢复拒绝。旧D程序在受审旧提交上运行，其断言记录旧错误行为，不修改以制造通过。新程序抽取旧输入并按修订判据比较。若D确认无剩余设计阻断，A再裁决是否开启D09交付1；不自动授权自然运行。

仓库根执行，Node 24及Python 3.12，各自标准输出与对应JSON比较。后两项为经理增量审查。

    node design/verify_d03_revision.js .
    node design/verify_d04_refinement.js
    python -B design/verify_d04_symbolic_sha.py
    python -B design/verify_d05_observation.py
    node design/recheck_system_revision.js
    python -B design/recheck_observation.py
