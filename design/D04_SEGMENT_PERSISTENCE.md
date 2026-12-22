# D04/D05 分段持久化接口详细设计（A）

> **历史状态注记（2026-12-22）** 本页保留其形成时的设计/审查记录；文中出现的 `Draft PR #1`、`CI暂停`、`未冻结`、`待D`、`未授权自然运行` 等均为当时状态。当前状态与任务以 [CURRENT](../CURRENT.md) 和 [design/README](README.md) 为准。
2026-12-15；输入 43784605dcf1cda054e903a6914ab2380ed051ed；预注册 0b29d811ecbdc6d8eff6ccdbfd228a2649b37ac3 [协议](D04_SEGMENT_PERSISTENCE_PROTOCOL.md)。继承 D04_VERSION_ARCHIVE.md、D04_WORD_JOURNAL.md、原始五臂及D原始开局复审。固定字控制268a4482、原日志身份和全部原件。系统详细设计阶段，未启动新机器。
## 本轮真实验证
容器Linux/Python3.13.5，文件系统overlay约30GB可用，约209.7万可用inode；直接api.github.com DNS失败，未运行Actions或新Bridge工作流。连接器取得原d04_word_arms.jsonl.gz Blob 672fa4a5c4b6219925948194b186461ee4952bac，解压1551343 bytes CRC ae961c9a；前轮已核原始SHA。本轮直接提取第一臂delivery-211的根及前4单元，后继第5条prev作为固定末端锚。通过前缀/共同后缀重建精确规范字节，根、四个状态及四条单元摘要全部吻合，不将转录当无校验原件。fixture.py及verify_d04_segment_persistence.py为容器实际执行的原字节入库。源Git Blob分别2eae95fc766e416d7814dc836674b9118d1ed4f7、9ee0100fc9455022da7a0e28f7ca848623857037；原输出 result.txt Blob 3494aede2620cffe04dacf7bb68b8d625d7565fa。SHA256依次0b22f5f80116d0548fa4c37493573637563f48d9fb08187268c4f8003f87f2f4、e95030d7cde184e6d58ec1d119c3a2f587c4a0578708f8b1e1e0ae92ad02cd27、2c16d134d56d809254152fc863428f259b49c83a62869bbc5f34b2f55b6d61f3。
两段各2单元，6429 raw bytes、1518 gzip bytes。实际本地单写文件协议：先按原unit链验证，构造固定manifest；body临时文件半写/写完/fsync、硬链接不可覆盖发布、目录fsync，再同法发布manifest；readback验证原raw字节与链；外部可信确认相等方可回收该段源unit（先验证所有尚存源，再删除，目录sync）。已有文件重试要求字节相同。未确认孤立body不作为已完成段；manifest缺body拒绝。末端完整state字节可取，并非调用机器恢复。
真实22次SIGKILL：两段各10个发布切点（body/manifest各半写、写完、fsync、link、dirsync），另2个已确认源回收切点；每次重试得到相同链及末状态，后段中断保留已确认前段。7项拒绝：错误确认下回收、错末索引/摘要、manifest缺body、gzip截断、缺已确认manifest、重复unit。分段末端与原第5条prev/ before精确相符。已可信第一段直接读第二段恢复末状态，无机器调用。实际Python运行产生fork多线程DeprecationWarning，22个子进程正常按SIGKILL退出；未来正式实现改独立进程启动并重新验证，不视为已完成跨平台持久化。
## 边界与设计裁决
本轮是在真实文件系统上验证小段发布和回收的外部存储原型，不是全带性能/磁盘空间/掉电/并发写者/独立持久可信确认服务/实际机器恢复验收。4条均ADMIT/SNAPSHOT，无材料事件；不得据此补齐版本观察器GATE/AGE覆盖或称自然生产。测试脚本为固定fixture，scan目录读取及gzip整段内存解压仍不是最终流式读取器，忽略未确认孤立body，不证明未确认尾部完整；未清理强杀留下临时名，不自动回收未确认源。后缀锚必须外部可信，不从待核数据自签；尚需真实集成到原d04_word_journal.js与d04_origin.js（保持原单元身份）并验收256拍/4352单元、资源上限和源删除策略。D03 v1.1、字控制全路径成本/Q、D04整体验收均待；下一步以已存专门夹具补齐逐格版本边和GATE/AGE等通道，综合完整接口。前期§1—230事实继续约束D01—D09，不重复历史或另造平台。零新增机器单元/restore/ISA/CI；D04未冻结、D05限接口、9a有界，9b/10未过。
## 复算
Linux独占本地文件系统，Python3.13：
    python design/segment_persistence/verify_d04_segment_persistence.py
标准输出与 result.txt 比较。独立D待复核。
