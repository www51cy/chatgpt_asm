# D04/D05 逐格版本与消费边详细设计（A）

> **历史状态注记（2026-12-22）** 本页保留其形成时的设计/审查记录；文中出现的 `Draft PR #1`、`CI暂停`、`未冻结`、`待D`、`未授权自然运行` 等均为当时状态。当前状态与任务以 [CURRENT](../CURRENT.md) 和 [design/README](README.md) 为准。
2026-12-15；输入 ddebda27030afa1d1b74082df30269fc31ec3bc7；预注册 544cb31eaa8ea36c0a2f6b20548dc047f0ff99c2 [协议](D04_VERSION_EDGES_PROTOCOL.md)。继承[D03 M03/M07/M09](D03_MATHEMATICS.md)、[D历史版本复审](../science/D04_ARCHITECTURE/REVIEW_ORIGIN_INHERITANCE.md)、[既有版本](D04_VERSION_ARCHIVE.md)、[流式分段](D04_STREAM_ARCHIVE.md)与原字控制引擎268a4482、日志6afba19e。前期§1—230需求资产保持，不重复小段归档、不改变物理、冻结U1/L567、§200原件或自然开局。

## 真实恢复与计算范围
实际执行 python bridge39.py doctor，PASS，Python3.13.5，恢复3.9/传输3.7；status FILES_VERIFIED、machineReady=false。对前轮固定 f62ee4bb698e51177af943b6ddbf11b273d8d708 缓存532项逐文件Git Blob、长度、SHA256全部重新核验，零差异。远端树比较到输入HEAD仅8项流式设计/入口改变，无原字控制、原账本、数学、冻结源变动，故复用已验收实际依赖，不重复传输；本轮不是最新全树重新FILES_VERIFIED。当前文档读最新远端。Node22.16.0及Python3.13.5本地实际执行；输出独立目录，不改Bridge缓存。CI暂停。

原[verify_d04_word_journal.js](verify_d04_word_journal.js)三个固定夹具 changed/same/age，复用五臂第一臂原根，原E5 48格、76格0或1、AGE tick40000、固定ABSENT词带；[程序](d04_version_probes.js)（Blob99a43a1d5069cb8098715663df8f89fe055d1a88）实际用原journal与plain各执行51个单元，逐单元后像和receipt完全相同，原报告关键probe事件逐项相同。3次固定根投影/restore及引擎内部恢复实际发生；仅设计试具，无自然开局或新自然拍，不把预填当演化。全51条观察单元/根/末端归档在[原始探针](version_edges/d04_version_probes.jsonl.gz)，Blob443ccbdfbbb63ff8f259625b6a4880f93dd865e2，解压87315 bytes、SHA256 75dcbdefe52042375b10c14b076f8d8f93596e554a066d96d2d14cefa02c8fe4；[配对结果](version_edges/probes.json)绑定三个实际末端。

## 数学接口与实际导出
外部材料坐标(root摘要,run,slot,epoch,cell)，事件标签(unit,ordinal,subindex)，根及分配初始版本独立；实际写入标签W、最近改值标签V、材料值m。对提交写入 e，W'=e、m'=v、V'=e当且仅当v≠m，否则V'=V；GATE同值尝试单独输出attempt，不生成commit或改V。根/ALLOC标签是初始锚而非历史实际写事件。读取固定槽前版本，SEAL引用当下全部92格的版本（不是再次写入）。释放输出旧身份及旧版本、移除驻留版本；分配增epoch并建立空材料新身份。外部版本关系不是运行时可查询数据。记录中的source/change是旧写入/改值（或初始锚），不代表所有物理输入和因果父节点。

[导出程序](d04_version_edges.py)（Blob e1094cdfe1747096186ac7204ff82e2f8ca2e39e）实际读五臂935、dense1217及新51个观察单元，九运行全部原raw SHA/根/单位摘要/末端通过；逐格版本及驻留状态与全部后像比较。初版整机大整数逐格移位在243槽账本超时；改为逐驻留切片解码，保持相同语义后本地成功。共2203单元、27479388格比较零差异；64284条外部版本记录（包含初始顶点、尝试、提交、消费、封存、释放，不是64284条独立因果边），14506791 bytes，SHA256 d0024b7381ef532bedb449a3df5484349a52d3c97748f06085d91c144b656422；实际另检查全部64284个(root,id)唯一且source/change非空引用均先出现，0错误。完整派生JSONL可从原件复算，不重复入库14.5MB；[24条精确样例](version_edges/version_samples.jsonl)及[完整计数/摘要](version_edges/edges.json)远端保存。

|事件|实测数量|
|---|---:|
|INPUT实际提交|11664|
|WRITE实际提交|21|
|GATE尝试/实际提交|2/1|
|全部同值实际提交|6077|
|GATE读格/FETCH读格/READ/LOAD|14592/1196/5/2|
|消费此前事件版本|11680|
|SEAL格/AGE清除格/RELEASE清除格/ALLOC初始格|368/184/368/368|
|完整自主生产|0|

缺同值事件（保持原可信末端）、错epoch、错旧值、错序4项拒绝；同值事件删除不是单靠物质差分可发现，摘要链是必要证据。现有释放后复用0:2与旧0:1分离。无全合法状态枚举或所有权Q机械证明；程序只对原合法试具的完整后像与事件认证，不替代物理守卫验证。无寄存器传播、控制/资源完整因果依赖图，不能当T3-R已验收。

## 对北极星的实际判断
四个预填子体(1,1)在单元99封存、117第一次取指；63/68格分别由82/14单元交付，134/168实际取指，四臂材料版本边均建立。delivery-201/101父体63格的同值写版本实际被消费，仍与初始改值锚不同；不能将版本事件消费等同新增功能。继承已有[15行配对矩阵](d04_consumption.csv)：68格改变后继写，63格差异仅留指针，联合贡献仍阴性；不重新跑五臂或改变目标规则。完整自主生产仍0，9a有界、9b/10未过。当前工程增量是完整材料来源及实际消费的外部验收接口（样本覆盖GATE/AGE新增），不增加机器自身演化机制。

## 裁决
保留版本接口及本轮固定试具原始证据，进入D增量复审；停止重复观察器、日志和原三探针测试。下一实质工作整合D01—D04/D05详细设计验收矩阵，明确D03 T1/T2/T3-R实例化边界、字控制成本/活跃状态/Q、完整在线可信确认/续算和D06/D07的因果功能验收协议；不默认要求新自然实验或把接口测试当完整系统验收。D03独立复审、D04最终冻结、D05正式接受、D09实施仍未完成。无自然运行授权。

## 复算
在经Bridge验证的仓库根，输出目录独立。复算探针是已限定的51+51设计单元，不是自然运行。
    mkdir -p /tmp/d04-edges
    node design/d04_version_probes.js . /tmp/d04-edges > /tmp/d04-edges/probes.json
    python design/d04_version_edges.py . /tmp/d04-edges > /tmp/d04-edges/edges.json
    cmp /tmp/d04-edges/probes.json design/version_edges/probes.json
    cmp /tmp/d04-edges/edges.json design/version_edges/edges.json
    cmp /tmp/d04-edges/version_samples.jsonl design/version_edges/version_samples.jsonl
只读复算可直接复制远端 version_edges/ 的已存探针gzip及probes.json到独立目录，跳过Node，不执行任何机器单元。gzip压缩容器可因环境变化，原始解压SHA/单元摘要为准。
