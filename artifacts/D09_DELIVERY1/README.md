# D09 工程交付1｜固定候选的装配、单元计算与本地发布

A，2026-12-15。设计受审提交 be71a85fffb30141f752d59a9ec0885282c1bdd5，[D增量审查](../../science/D04_ARCHITECTURE/REVIEW_SYSTEM_INCREMENT.md)及[工程范围](PROTOCOL.md)已于45f0ad2bce3873d421f84ff1e2970a32beec3124回读。以D08_SYSTEM_REVISION.json所绑定的现行增补为准，保留先前解释的适用域。

## 可用入口

[工程模块](../../engineering/d09/assembly.js)由Node 24加载，在载入候选前校验D08清单及38件摘要、原始映射器和证据。设计源及21源引擎、规范字节和旧日志均不改。使用受信固定工作树、单写进程、支持硬链接和目录同步的本地文件系统。不信任外部提供的代码、目录或回调的场景不在本交付范围内。

- origin() 读取原§200起点、协议、根及词带，校验codec、上下文与Q+，只返回身份、根摘要与0额度。inspect(bytes,expected,words)只核局部ADMIT；调用者负责预先认证expected，不能据此执行任意根。
- configureDense(dir) 只允许已冻结的dense-word测试身份。新目录必须不存在。预检1217份单元的行限与数据空间及可用inode，不能替代整机资源测量。仅测试可传inject模拟故障。advance(i,previousDigest) 一次只处理紧邻单元或读取旧回执。返回index、digest、row，row含原计量、事件和后态。head() 返回本地进度、测试确认位置及锁停状态。
- 原journal先写独立stage，核对前驱、原字节、后像、Q+与原合成摘要，再通过无覆盖链接发布到units并同步目录。两处是同一文件的链接，stage与units均在受信单写目录中。计算或发布失败锁停，不以自动重算覆盖。发布后遇外部失败仍须保留现存文件、核对后恢复。此处无故障恢复授权。
- acceptFixture(i,digest) 以只读原件为合成确认依据，至多一个在途。返回FIXTURE_ONLY，不产生U/A。后续I-04须接入独立持久权威，生产路径不得依赖预知未来输出。I-05承担恢复和失败后重新准入。未实现跨进程互斥、设备断电保护、REQUIRED观察部署或自然运行。

## 复算

仓库根，Node 24.24.0。第一条只执行固定合成回归，重建阶段CSV；第二条独立验证不覆盖与暂存破坏。测试使用临时目录，成功后移除本次测试副本，若中途失败保留现场。

    node artifacts/D09_DELIVERY1/verify.js | cmp - artifacts/D09_DELIVERY1/result.json
    node artifacts/D09_DELIVERY1/collision.js | cmp - artifacts/D09_DELIVERY1/collision.json

[原合成档案](../../design/d04_word_dense.jsonl.gz)按原始JSON行作为逐单元外部基准。解压摘要a8c82d1cf2611abce8f5bd1bc303a385e7a9d7365c39ec0b161a6edd6c551af6。只引用一致原件。另用相同内核的无观察路径核对状态和信用，不能视为独立物理实现。旧五臂与changed、same、age 三探针的待封存体r0均预置1，均仅作Q+准入反例，不能作为本版自然开局。

## A 实测与裁决

[实际结果](result.json) · [分阶段表](phases.csv) · [文件冲突](collision.json)。243槽原始合成整拍1217单元的21095490字节与旧档逐条一致，1217次重复读取及测试确认返回同一原回执；1633025信用，34531339模型动作，单条峰值32。16项拒绝测试、7处单元异常注入和两项文件冲突/破坏检查通过。异常注入是抛错锁停，不是进程强杀。另经Python复核七阶段合计、原件序号与前驱链直至b7518b40。自然根0单元。

接受交付1的限定工程结果。下一项为I-04/05真实独立确认与全前缀恢复，重点为回执丢失、观察未确认、归档后回收与冲突后禁止推进。不得把当前合成确认器直接用于生产。I1/I2完整验收、自然实验和科学结论分别保留。CI继续暂停。
