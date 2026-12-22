# D04/D05 既有单元流式分段持久化详细设计（A）

> **历史状态注记（2026-12-22）** 本页保留其形成时的设计/审查记录；文中出现的 `Draft PR #1`、`CI暂停`、`未冻结`、`待D`、`未授权自然运行` 等均为当时状态。当前状态与任务以 [CURRENT](../CURRENT.md) 和 [design/README](README.md) 为准。
2026-12-15，输入 f62ee4bb698e51177af943b6ddbf11b273d8d708，预注册 87b937538538639dca7ad7cafe5ff2d1bf5e34ea [协议](D04_STREAM_ARCHIVE_PROTOCOL.md)。继承 D04_VERSION_ARCHIVE.md、D04_SEGMENT_PERSISTENCE.md、D04_WORD_JOURNAL.md；字控制268a4482、原单元身份、冻结U1/L567及历史原件均不变。前期§1—230为需求及科研资产，不重复动力学。

## Bridge真实恢复（RM1）
python bridge39.py doctor 实际PASS，Python3.13.5，传输3.7/恢复3.9；沿START_HERE.md增加design、science/D04_ARCHITECTURE、science/D03_MATHEMATICS、science/D01_D02_DESIGN、历史§200及§227/228必要原件范围。固定树f01b179d80b5af2c1aea73030ce6265f45200b55，532文件（design165）、18950286原始字节、manifest SHA256 b4b62bd4c32e45a102bd5ea8092b1fb0c1c752d6625c854e886c2db98ca56d58；默认公共DNS失败，专用文件传输Actions成功，非科研CI。请求提交203695c6b4bb333d0e0db5affbda2fc9a2dd9261、run49517747165、artifact16868040359，ZIP12612836 bytes，SHA256 1e0dbf86e2f5cf997e439395d80d86b7e012fea07a1d255cf95d68737e3c881a。ingest及本地verify确认532/532，FILES_VERIFIED、machineReady=false。未改Bridge内核或默认profile；本次明确扩展范围。缓存只读，输出在独立目录；无新机器运行授权。

## 实际本地计算（RM2/RM3）
Node v22.16.0直接运行原verify_d04_version_archive.js并与原verified_d04_version_archive.json逐字节cmp一致（既有2152单元，非新机器运行）。继承原段manifest及四条小段22次SIGKILL事实；本轮不再重做小段强杀。原始两份gzip SHA和解压长度实核，原unit规范JSON+LF/prev/before/after/身份/事件序号均保持。新增[d04_stream_archive.py](d04_stream_archive.py)在Linux/Python3.13.5实际文件系统完成逐行有界读、gzip流式写、临时文件fsync、body硬链接不覆盖、目录fsync、manifest最后发布、readback；重试核对原内容。分段使用已提交的原manifest作为可信目标，不重新定义单元。六个原运行的固定可信末端逐一相等；首五臂每34单元（末段17），dense1217单元一段。原始归档保持，测试单元副本按段核验后回收，未删原始文件。

实测 [完整JSON](verified_d04_stream_archive.json)：2152单元，31段，25个边界后缀恢复完整状态对象，35个异常拒绝（各运行缺已确认尾段、错确认、截断、行限、错误回收确认；五臂另错序），2152份测试源副本回收，6末端完全一致。raw22640883 bytes，实际gzip425478 bytes（仅body，不含manifest和文件系统开销）；五臂raw1545393/gzip135628 bytes，dense raw21095490/gzip289850。上述原件重复封装属于派生验证产物，可由程序及原始链精确复算，不在git复制原历史原件。
容量反例：C3样本最大unit2123 bytes，C243样本17699 bytes，超过原C3门限16384。本轮独立设置dense行限65536，段raw仍71303168且最多4352单元；实际证据拒绝全容量统一16KiB。上限仅外部存储接收合同，不是物理限制或全域记录大小证明。正式三槽原始全带1164297单元/268段，仍待真实全带接收预算与运行验收；不以样本压缩率保证未来存储。若超限，外部归档停止并保留未确认原件，不能改物理或丢证据。

## 边界与收敛裁决
本轮是归档接口的实测细化，不是新机动力学、正式实施、掉电或跨平台并发保证。无新增SIGKILL试验；流式模块依赖先验可信manifest/末端，尚未实现生产中独立持久确认服务、原journal的在线接续及未知未来段自动可信封存。测试将五臂各一行原JSON解包（非全带流式源证明），保留若干检查点状态；spool为测试副本，不是新机持久writer。未调用实际机器restore，返回原完整状态字节须另行用原context/Q验证才可续算。外部观察不得反馈物理。全部源码与结果按本地真实Git Blob核验：程序3eac197ae42981f0a41c4f96e384819ddadede09，SHA256 c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586；结果7ffbc68b386fb15e65975bb0dee7934706dc3d40，SHA256 f749689cfd61fa28f3f25dce564f5e61765bd2f34442470b24518ee2f7dc1832。
保留参考流式存储设计，送D复审。停止重复归档小段研究；下一步补齐实际材料版本边导出与已存GATE/AGE专门夹具，形成D05工程接口统一验收矩阵；对D03数学前提、字控制/Q、D04全合同及D06/D07验收设计综合收口。后续在线确认/接续为D05/D09明确未验收接口，不把详细设计拖成无边界的新研究。D04未最终冻结，D05限接口，D03 v1.1及字控制/Q完整复审仍待；0新机器单元/restore/ISA/科研CI，9a有界、9b/10未过。

## 复算
在通过Bridge核验的固定仓库根运行（输出目录必须不存在）：
    node design/verify_d04_version_archive.js . | cmp - design/verified_d04_version_archive.json
    python design/d04_stream_archive.py . /tmp/d04-stream-check
第二条标准输出与verified_d04_stream_archive.json比较。Python gzip压缩字节数受运行环境影响，原raw摘要和原unit/state链才是跨环境证据身份。
